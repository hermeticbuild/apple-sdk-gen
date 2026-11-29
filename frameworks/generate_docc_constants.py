"""Project selected anonymous C enum constants with independently verified values."""

import argparse
import asyncio
from collections import defaultdict
from pathlib import Path
import re

from tools.apple_sdk_gen.crawler.cache import CacheDB
from tools.apple_sdk_gen.crawler.client import APIClient
from tools.apple_sdk_gen.crawler.symbol import parse_symbol
from tools.apple_sdk_gen.models.availability import availability_macro, is_available
from tools.apple_sdk_gen.models.types import PlatformName


CONSTANT = re.compile(r"([A-Za-z_]\w*) (-?(?:0x[0-9a-f]+|[0-9]+))")
ANONYMOUS_ENUM_CASE = re.compile(r"c:@Ea@([A-Za-z_]\w*)@([A-Za-z_]\w*)")


async def project(
    cache_dir: Path, framework: str, sdk_version: str, selection: Path, enum_bases: Path | None = None,
) -> str:
    if not (cache_dir / "cache.db").is_file():
        raise ValueError(f"Missing pinned DocC cache at {cache_dir}")
    entries = {}
    for line in selection.read_text().splitlines():
        if line.startswith("#"):
            continue
        entry = CONSTANT.fullmatch(line)
        if not entry or entry[1] in entries:
            raise ValueError(f"{selection}: invalid constant entry {line!r}")
        entries[entry[1]] = entry[2]
    if not entries:
        raise ValueError(f"{selection}: expected at least one verified constant")

    bases = {}
    if enum_bases:
        for line in enum_bases.read_text().splitlines():
            if line.startswith("#"):
                continue
            fields = line.split()
            if len(fields) != 2 or not all(field.isidentifier() for field in fields) or fields[0] in bases:
                raise ValueError(f"{enum_bases}: invalid enum base entry {line!r}")
            bases[fields[0]] = fields[1]

    groups = defaultdict(list)
    observed_groups = set()
    cache = CacheDB(cache_dir, ttl=None)
    try:
        async with APIClient(cache=cache, cache_only=True) as client:
            for name, value in entries.items():
                path = f"/documentation/{framework.lower()}/{name.lower()}"
                symbol = await parse_symbol(client, path, framework)
                symbol = symbol.for_platform(PlatformName.MACOS).for_objc() if symbol else None
                case = ANONYMOUS_ENUM_CASE.fullmatch(symbol.usr or "") if symbol else None
                if not case or case[2] != name or symbol.objc_name != name:
                    raise ValueError(f"{path}: expected an Objective-C anonymous enum case for {name}")
                observed_groups.add(case[1])
                if is_available(symbol, PlatformName.MACOS, sdk_version):
                    available = availability_macro(symbol)
                    suffix = f" {available}" if available else ""
                    groups[case[1]].append(f"    {name}{suffix} = {value},")
    finally:
        cache.close()

    if missing := bases.keys() - observed_groups:
        raise ValueError(f"{enum_bases}: no selected cases in groups {', '.join(sorted(missing))}")
    definitions = ["/* Generated from the pinned DocC snapshot. */\n#pragma once"]
    if bases:
        definitions.append("#include <CoreFoundation/CFBase.h>")
    for group, cases in groups.items():
        base = f" : {bases[group]}" if group in bases else ""
        definitions.append("\n".join([f"enum{base} {{", *cases, "};"]))
    return "\n\n".join(definitions) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("framework")
    parser.add_argument("sdk_version")
    parser.add_argument("selection", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--enum-bases", type=Path)
    args = parser.parse_args()
    try:
        args.output.write_text(asyncio.run(project(args.cache, args.framework, args.sdk_version, args.selection,
                                                   args.enum_bases)))
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error

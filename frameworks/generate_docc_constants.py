"""Project selected anonymous C enum constants with independently verified values."""

import asyncio
from collections import defaultdict
from pathlib import Path
import re
import sys

from tools.apple_sdk_gen.crawler.cache import CacheDB
from tools.apple_sdk_gen.crawler.client import APIClient
from tools.apple_sdk_gen.crawler.symbol import parse_symbol
from tools.apple_sdk_gen.models.availability import availability_macro, is_available
from tools.apple_sdk_gen.models.types import PlatformName


CONSTANT = re.compile(r"([A-Za-z_]\w*) (-?(?:0x[0-9a-f]+|[0-9]+))")
ANONYMOUS_ENUM_CASE = re.compile(r"c:@Ea@([A-Za-z_]\w*)@([A-Za-z_]\w*)")


async def project(cache_dir: Path, framework: str, sdk_version: str, selection: Path) -> str:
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

    groups = defaultdict(list)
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
                if is_available(symbol, PlatformName.MACOS, sdk_version):
                    available = availability_macro(symbol)
                    suffix = f" {available}" if available else ""
                    groups[case[1]].append(f"    {name}{suffix} = {value},")
    finally:
        cache.close()

    definitions = ["\n".join(["enum {", *cases, "};"]) for cases in groups.values()]
    return "\n\n".join(["/* Generated from the pinned DocC snapshot. */\n#pragma once", *definitions]) + "\n"


if __name__ == "__main__":
    cache, framework, sdk_version, selection, output = sys.argv[1:]
    try:
        Path(output).write_text(asyncio.run(project(Path(cache), framework, sdk_version, Path(selection))))
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error

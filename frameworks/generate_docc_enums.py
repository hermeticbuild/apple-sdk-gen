"""Project selected fixed-width DocC enums with verified case values."""

import argparse
from pathlib import Path
import re

from frameworks.foundation_appkit_enum_values import MACOS_INTRODUCTIONS, VALUES
from frameworks.generate_docc_externs import ATTRIBUTES, C_TYPEDEF
from tools.apple_sdk_gen.supplements.enum_values import ENUM_CASE_MACOS_INTRODUCTIONS, get_case_value, guard_shared_enum


DEFINITION = re.compile(
    r"^enum(?P<availability>[^\n]*?)\s+(?P<name>\w+)\s*:\s*(?P<base>[^\n]+?)\s*\{\n"
    r"(?P<cases>.*?)^\};\ntypedef enum (?P=name)[^\n]*;",
    re.MULTILINE | re.DOTALL,
)
CASE = re.compile(r"^\s*(\w+)(?P<availability> API_[^=]+)? = .+,$")


def render_case(name: str, availability: str = "") -> str:
    value = VALUES.get(name)
    if value is None:
        value = get_case_value(name)
    if value is None:
        raise ValueError(f"unverified case: {name}")
    introduction = MACOS_INTRODUCTIONS.get(name) or ENUM_CASE_MACOS_INTRODUCTIONS.get(name)
    if introduction:
        availability = f" API_AVAILABLE(macos({introduction}))"
    return f"    {name}{availability} = {value},\n"


def project(header: Path, selection: Path, *, anonymous: Path | None = None,
            options_macro: str = "NS_OPTIONS", type_aliases=(), verified_only: bool = False) -> str:
    modes = {}
    for entry in selection.read_text().splitlines():
        name, space, mode = entry.partition(" ")
        if not name.isidentifier() or (space and mode not in ("cf-enum", "cf-options", "integer", "objc", "options", "options-alias-availability")) or name in modes:
            raise ValueError(f"{selection}: invalid enum selection {entry!r}")
        modes[name] = mode

    selected = {}
    seen = set()
    source = header.read_text()
    for match in DEFINITION.finditer(source):
        name = match["name"]
        if name not in modes:
            continue
        if name in selected:
            raise ValueError(f"{header}: multiple enum definitions for {name}")
        lines = []
        for line in match["cases"].splitlines():
            case = CASE.fullmatch(line)
            if not case or case[1] in seen:
                raise ValueError(f"{header}: {name} has an unverified case: {line.strip()}")
            seen.add(case[1])
            try:
                lines.append(render_case(case[1], case["availability"] or ""))
            except ValueError as error:
                if verified_only:
                    continue
                raise ValueError(f"{header}: {name} has an {error}") from error
        if not lines:
            raise ValueError(f"{header}: {name} has no cases")
        body = "".join(lines)
        if modes[name] == "cf-enum":
            selected[name] = f'typedef CF_ENUM({match["base"]}, {name}) {{\n{body}}}{match["availability"]};'
        elif modes[name] in ("cf-options", "options"):
            macro = "CF_OPTIONS" if modes[name] == "cf-options" else options_macro
            selected[name] = f'typedef {macro}({match["base"]}, {name}) {{\n{body}}}{match["availability"]};'
        elif modes[name] == "options-alias-availability":
            base = match["base"]
            selected[name] = (
                "#ifdef __cplusplus\n"
                f'typedef {base} {name}{match["availability"]};\n'
                f'enum : {base} {{\n'
                "#else\n"
                f'enum {name} : {base};\n'
                f'typedef enum {name} {name}{match["availability"]};\n'
                f'enum {name} : {base} {{\n'
                "#endif\n"
                f'{body}}};'
            )
        elif modes[name] == "integer":
            selected[name] = (
                f'typedef {match["base"]} {name}{match["availability"]};\n'
                f'enum{match["availability"]} {{\n{body}}};'
            )
        else:
            start, end = match.span("cases")
            offset = match.start()
            selected[name] = match[0][:start - offset] + body + match[0][end - offset:]
            if modes[name] == "objc":
                selected[name] = f"#ifdef __OBJC__\n{selected[name]}\n#endif"
        selected[name] = guard_shared_enum(name, selected[name])

    missing = modes.keys() - selected.keys()
    if missing:
        raise ValueError(f"{header}: missing enum definitions: {', '.join(sorted(missing))}")
    declarations = ["/* Generated from the pinned DocC snapshot. */\n#pragma once"]
    anonymous_groups = anonymous.read_text().strip().split("\n\n") if anonymous else ()
    if (options_macro == "CF_OPTIONS" or "cf-enum" in modes.values()
            or any(group.startswith("type=") for group in anonymous_groups)):
        declarations.append("#include <CoreFoundation/CFAvailability.h>\n#include <os/availability.h>\n#include <stdint.h>")
    if type_aliases:
        aliases = {name: [] for name in type_aliases}
        for line in source.splitlines():
            if line.startswith("typedef ") and line.endswith(";"):
                match = C_TYPEDEF.fullmatch(ATTRIBUTES.split(line[:-1], maxsplit=1)[0])
                if match and match[1] in aliases:
                    aliases[match[1]].append(line)
        for name, lines in aliases.items():
            if len(lines) != 1:
                raise ValueError(f"{header}: expected one typedef for {name}, found {len(lines)}")
            declarations.extend(lines)
    declarations.extend(selected[name] for name in modes)
    for group in anonymous_groups:
        cases = group.splitlines()
        heading = "enum {\n"
        if cases and cases[0].startswith("type="):
            base = cases.pop(0).removeprefix("type=")
            if not base.isidentifier():
                raise ValueError(f"{anonymous}: invalid anonymous enum base {base!r}")
            # The system CF enum macro exposes fixed bases in C++ and Objective-C.
            # Preserve C's default integer enumerator types even if the local macro
            # recognizes Clang's fixed-enum extension in C11.
            heading = ("#if defined(__cplusplus) || __has_feature(objc_fixed_enum)\n"
                       f"CF_ENUM({base}) {{\n#else\nenum {{\n#endif\n")
        if not cases or any(not case.isidentifier() or case in seen for case in cases) or len(set(cases)) != len(cases):
            raise ValueError(f"{anonymous}: expected unique identifiers in each enum group")
        seen.update(cases)
        declarations.append(heading + "".join(map(render_case, cases)) + "};")
    return "\n\n".join(declarations) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("header", type=Path)
    parser.add_argument("selection", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--anonymous", type=Path, help="selected anonymous enum groups separated by blank lines, optionally starting with type=Type")
    parser.add_argument("--options-macro", choices=("CF_OPTIONS", "NS_OPTIONS"), default="NS_OPTIONS")
    parser.add_argument("--type-aliases", nargs="+", default=())
    parser.add_argument("--verified-only", action="store_true", help="omit cases with no independently verified value")
    args = parser.parse_args()
    try:
        args.output.write_text(project(args.header, args.selection, anonymous=args.anonymous,
                                       options_macro=args.options_macro, type_aliases=args.type_aliases,
                                       verified_only=args.verified_only))
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error

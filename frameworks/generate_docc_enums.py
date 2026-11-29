"""Project selected fixed-width DocC enums with verified case values."""

from pathlib import Path
import re
import sys

from tools.apple_sdk_gen.supplements.enum_values import get_case_value


DEFINITION = re.compile(
    r"^enum(?P<availability>[^\n]*?)\s+(?P<name>\w+)\s*:\s*(?P<base>[^\n]+?)\s*\{\n"
    r"(?P<cases>.*?)^\};\ntypedef enum (?P=name)[^\n]*;",
    re.MULTILINE | re.DOTALL,
)
CASE = re.compile(r"^\s*(\w+) = .+,$")


def project(header: Path, selection: Path) -> str:
    modes = {}
    for entry in selection.read_text().splitlines():
        name, space, mode = entry.partition(" ")
        if not name.isidentifier() or (space and mode not in ("cf-options", "integer", "options")) or name in modes:
            raise ValueError(f"{selection}: invalid enum selection {entry!r}")
        modes[name] = mode

    selected = {}
    for match in DEFINITION.finditer(header.read_text()):
        name = match["name"]
        if name not in modes:
            continue
        if name in selected:
            raise ValueError(f"{header}: multiple enum definitions for {name}")
        lines = []
        for line in match["cases"].splitlines():
            case = CASE.fullmatch(line)
            value = get_case_value(case[1]) if case else None
            if value is None:
                raise ValueError(f"{header}: {name} has an unverified case: {line.strip()}")
            lines.append(f"    {case[1]} = {value},\n")
        if not lines:
            raise ValueError(f"{header}: {name} has no cases")
        body = "".join(lines)
        if modes[name] in ("cf-options", "options"):
            macro = "CF_OPTIONS" if modes[name] == "cf-options" else "NS_OPTIONS"
            selected[name] = f'typedef {macro}({match["base"]}, {name}) {{\n{body}}}{match["availability"]};'
        elif modes[name] == "integer":
            selected[name] = (
                f'typedef {match["base"]} {name}{match["availability"]};\n'
                f'enum{match["availability"]} {{\n{body}}};'
            )
        else:
            start, end = match.span("cases")
            offset = match.start()
            selected[name] = match[0][:start - offset] + body + match[0][end - offset:]

    missing = modes.keys() - selected.keys()
    if missing:
        raise ValueError(f"{header}: missing enum definitions: {', '.join(sorted(missing))}")
    return "\n\n".join(["/* Generated from the pinned DocC snapshot. */\n#pragma once",
                       *(selected[name] for name in modes)]) + "\n"


if __name__ == "__main__":
    header, selection, output = map(Path, sys.argv[1:])
    try:
        output.write_text(project(header, selection))
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error

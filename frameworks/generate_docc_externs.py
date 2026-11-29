"""Project selected extern declarations from a generated DocC umbrella."""

import argparse
import re
from pathlib import Path


IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
ATTRIBUTES = re.compile(r"\s+(?:API_|__attribute__|NS_SWIFT_)")


def project(header: Path, selection: Path, string_aliases=()) -> str:
    names = selection.read_text().splitlines()
    if (not names or any(not IDENTIFIER.fullmatch(name) for name in names)
            or names != sorted(set(names))):
        raise ValueError(f"{selection}: expected sorted, unique C identifiers")

    aliases = {name: [] for name in string_aliases}
    declarations = {name: [] for name in names}
    for line in header.read_text().splitlines():
        if aliases and line.startswith("typedef ") and line.endswith(";"):
            declarator = ATTRIBUTES.split(line[:-1], maxsplit=1)[0]
            match = re.fullmatch(r"typedef NSString\s*\*\s*(\w+)", declarator)
            if match and match[1] in aliases:
                aliases[match[1]].append(line)
            continue
        if not line.startswith("extern ") or not line.endswith(";"):
            continue
        # The raw generator emits one declaration per line. Take the final
        # identifier before a parameter list or trailing availability.
        declarator = ATTRIBUTES.split(line[:-1], maxsplit=1)[0].split("(", 1)[0]
        identifiers = IDENTIFIER.findall(declarator)
        if identifiers and identifiers[-1] in declarations:
            declarations[identifiers[-1]].append(line)

    mismatches = [f"{name}: {len(lines)}" for name, lines in (*aliases.items(), *declarations.items())
                  if len(lines) != 1]
    if mismatches:
        raise ValueError(f"{header}: expected one declaration per name in {selection}; "
                         f"found {', '.join(mismatches)}")

    return "\n".join([
        "/* Generated from the pinned DocC snapshot. */",
        "#pragma once",
        "",
        *(lines[0] for lines in aliases.values()),
        *([""] if aliases else []),
        "#ifdef __cplusplus",
        'extern "C" {',
        "#endif",
        "",
        *(declarations[name][0] for name in names),
        "",
        "#ifdef __cplusplus",
        "}",
        "#endif",
        "",
    ])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("header", type=Path)
    parser.add_argument("selection", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("string_aliases", metavar="NSStringTypedef", nargs="*",
                        help="selected NSString pointer typedefs needed by these externs")
    args = parser.parse_args()
    try:
        args.output.write_text(project(args.header, args.selection, args.string_aliases))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()

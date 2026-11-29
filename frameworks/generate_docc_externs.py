"""Project selected extern declarations from a generated DocC umbrella."""

import argparse
import re
from pathlib import Path


IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
ATTRIBUTES = re.compile(r"\s+(?:API_|__attribute__|NS_SWIFT_)")
STRING_TYPEDEF = re.compile(r"typedef NSString\s*\*\s*(\w+)")
# A named scalar or a pointer to a named type or tag.
C_TYPEDEF = re.compile(r"typedef (?:const )?(?:(?:(?:struct|union) )?\w+\s*\*\s*|\w+\s+)([A-Za-z_]\w*)")
CALLBACK_TYPEDEF = re.compile(r"typedef [^()]+\(\s*([*^])\s*([A-Za-z_]\w*)\s*\)\s*\([^;]*\)")
EMPTY_BLOCK_PARAMETERS = re.compile(r"(\(\^[A-Za-z_]\w*\))\(\)")


def project(header: Path, selection: Path, string_aliases=(), c_aliases=(),
            void_prototypes=(), void_block_prototypes=(), callback_aliases=()) -> str:
    names = selection.read_text().splitlines()
    if (not names or any(not IDENTIFIER.fullmatch(name) for name in names)
            or names != sorted(set(names))):
        raise ValueError(f"{selection}: expected sorted, unique C identifiers")

    aliases = {name: [] for name in (*string_aliases, *c_aliases, *callback_aliases)}
    block_aliases = set()
    declarations = {name: [] for name in names}
    for line in header.read_text().splitlines():
        if aliases and line.startswith("typedef ") and line.endswith(";"):
            declarator = ATTRIBUTES.split(line[:-1], maxsplit=1)[0]
            match = C_TYPEDEF.fullmatch(declarator)
            if match and (match[1] in c_aliases or
                          match[1] in string_aliases and STRING_TYPEDEF.fullmatch(declarator)):
                aliases[match[1]].append(line)
            if (callback := CALLBACK_TYPEDEF.fullmatch(declarator)) and callback[2] in callback_aliases:
                aliases[callback[2]].append(line)
                if callback[1] == "^":
                    block_aliases.add(callback[2])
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

    for name in void_prototypes:
        if name not in declarations:
            raise ValueError(f"{selection}: no declaration selected for {name}")
        line = declarations[name][0]
        declarator = ATTRIBUTES.split(line[:-1], maxsplit=1)[0]
        empty_parameters = f"{name}()"
        if not declarator.endswith(empty_parameters):
            raise ValueError(f"{header}: expected an empty parameter list for {name}")
        declarations[name][0] = line.replace(empty_parameters, f"{name}(void)", 1)

    for name in void_block_prototypes:
        if name not in declarations:
            raise ValueError(f"{selection}: no declaration selected for {name}")
        line = declarations[name][0]
        declarator = ATTRIBUTES.split(line[:-1], maxsplit=1)[0]
        replacement, count = EMPTY_BLOCK_PARAMETERS.subn(r"\g<1>(void)", declarator)
        if count != 1:
            raise ValueError(f"{header}: expected one empty block parameter list for {name}")
        declarations[name][0] = replacement + line[len(declarator):]

    externs = []
    for name in names:
        line = declarations[name][0]
        declarator = ATTRIBUTES.split(line[:-1], maxsplit=1)[0]
        if "(^" in declarator or block_aliases.intersection(IDENTIFIER.findall(declarator)):
            externs.extend(["#ifdef __BLOCKS__", line, "#endif"])
        else:
            externs.append(line)

    alias_lines = []
    for name, (declaration,) in aliases.items():
        if name in block_aliases:
            alias_lines.extend(["#ifdef __BLOCKS__", declaration, "#endif"])
        else:
            alias_lines.append(declaration)

    return "\n".join([
        "/* Generated from the pinned DocC snapshot. */",
        "#pragma once",
        "",
        *alias_lines,
        *([""] if aliases else []),
        "#ifdef __cplusplus",
        'extern "C" {',
        "#endif",
        "",
        *externs,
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
    parser.add_argument("--c-typedefs", metavar="TYPE", nargs="+", default=(),
                        help="selected scalar and pointer typedefs in dependency order")
    parser.add_argument("--callback-typedefs", metavar="TYPE", nargs="+", default=(),
                        help="selected function pointer and block typedefs in dependency order")
    parser.add_argument("--void-prototypes", metavar="FUNCTION", nargs="+", default=(),
                        help="selected functions documented to take no arguments")
    parser.add_argument("--void-block-prototypes", metavar="FUNCTION", nargs="+", default=(),
                        help="selected functions with a block documented to take no arguments")
    args = parser.parse_args()
    try:
        args.output.write_text(project(args.header, args.selection, args.string_aliases,
                                       args.c_typedefs, args.void_prototypes, args.void_block_prototypes,
                                       args.callback_typedefs))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()

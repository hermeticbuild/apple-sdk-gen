"""Project reviewed Objective-C interface definitions from a DocC umbrella.

Each manifest row lists an interface, optional source-backed <Protocol>
conformances, and +selectors, -selectors, or .properties to omit. A protocol
row uses the @Protocol spelling and may mark all its members @optional.
"""

from pathlib import Path
import re
import sys


INTERFACE = re.compile(
    r"^((?:(?:API_AVAILABLE|API_DEPRECATED|API_UNAVAILABLE)[^\n]+\n)?)"
    r"(@(interface|protocol) ([A-Za-z_]\w*)(?:[^;\n]*))\n(.*?)^@end$", re.M | re.S,
)
PROTOCOL_TOKEN = re.compile(r"<([A-Za-z_]\w*)>")
HEADING_PROTOCOLS = re.compile(r"\s+<([^<>]+)>$")


def member_key(line: str) -> str:
    declaration = re.split(r"\s+(?:API_|__attribute__|NS_SWIFT_)", line.strip().rstrip(";"), maxsplit=1)[0]
    if declaration.startswith("@property "):
        return "." + re.search(r"\b([A-Za-z_]\w*)$", declaration)[1]
    if not declaration.startswith(("+ (", "- (")):
        raise ValueError(f"unexpected interface member: {line}")
    pieces = re.findall(r"\b(\w+):\s*\(", declaration)
    if pieces:
        return declaration[0] + ":".join(pieces) + ":"
    return declaration[0] + re.search(r"\b(\w+)$", declaration)[1]


def add_conformances(declaration: str, protocols: list[str]) -> str:
    if not protocols:
        return declaration
    if match := HEADING_PROTOCOLS.search(declaration):
        protocols = [*(protocol.strip() for protocol in match[1].split(",")), *protocols]
        declaration = declaration[:match.start()]
    return f"{declaration} <{', '.join(dict.fromkeys(protocols))}>"


def project(source: str, selection: str) -> str:
    rows = [line.split() for line in selection.splitlines() if line.strip()]
    names = [row[0] for row in rows]
    if not names or names != sorted(set(names)):
        raise ValueError("expected sorted, unique interface names")
    selections = {row[0]: row[1:] for row in rows}
    forwards = re.findall(r"^@(?:class|protocol) \w+;$", source, re.M)
    projected = []
    for attributes, declaration, kind, name, body in INTERFACE.findall(source):
        key = "@" + name if kind == "protocol" else name
        if key not in selections:
            continue
        excluded = set()
        protocols = []
        optional = False
        for token in selections.pop(key):
            if match := PROTOCOL_TOKEN.fullmatch(token):
                protocols.append(match[1])
            elif token == "@optional" and kind == "protocol":
                optional = True
            else:
                excluded.add(token)
        members = ["@optional"] if optional else []
        seen = set()
        for line in body.splitlines():
            member = member_key(line)
            seen.add(member)
            if member not in excluded:
                members.append(line)
        if missing := excluded - seen:
            raise ValueError(f"missing source members of {name}: {', '.join(sorted(missing))}")
        projected.append("\n".join([attributes + add_conformances(declaration, protocols), *members, "@end"]))

    if selections:
        raise ValueError(f"missing source interfaces: {', '.join(selections)}")
    return "\n\n".join(["/* Generated from the pinned DocC snapshot. */\n#pragma once",
                         "\n".join(forwards), *projected]) + "\n"


if __name__ == "__main__":
    header, manifest, output = map(Path, sys.argv[1:])
    output.write_text(project(header.read_text(), manifest.read_text()))

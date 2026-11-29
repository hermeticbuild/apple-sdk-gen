"""Project reviewed Objective-C interface definitions from a DocC umbrella.

Each manifest row lists a class and the +selectors, -selectors, or .properties
to omit. Source-backed additions may specify <Protocol>, root, or generic
parameters as params=Type,+CovariantType and parent=Type.
A protocol row uses @Protocol and may mark its members @optional.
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
BLOCK_PROPERTY = re.compile(r"\(\^\s*([A-Za-z_]\w*)\)")
GENERIC_PARAMETER = re.compile(r"([+-]?)([A-Za-z_]\w*)")


def member_key(line: str) -> str:
    declaration = re.split(r"\s+(?:API_|__attribute__|NS_SWIFT_)", line.strip().rstrip(";"), maxsplit=1)[0]
    if declaration.startswith("@property "):
        name = BLOCK_PROPERTY.search(declaration) or re.search(r"\b([A-Za-z_]\w*)$", declaration)
        if name:
            return "." + name[1]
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


def add_type_parameters(declaration: str, name: str, own: str, parent: str) -> str:
    if own:
        parameters = []
        for token in own.split(","):
            if not (match := GENERIC_PARAMETER.fullmatch(token)):
                raise ValueError(f"invalid generic parameter of {name}: {token}")
            variance = {"": "", "+": "__covariant ", "-": "__contravariant "}[match[1]]
            parameters.append(variance + match[2])
        declaration = declaration.replace(f"@interface {name}", f"@interface {name}<{', '.join(parameters)}>", 1)
    if parent:
        arguments = parent.split(",")
        if not own or not all(re.fullmatch(r"[A-Za-z_]\w*", arg) for arg in arguments):
            raise ValueError(f"invalid generic superclass arguments of {name}: {parent}")
        declaration, replacements = re.subn(
            r"(:\s*[A-Za-z_]\w*)(?=\s|$)",
            lambda match: f"{match[1]}<{', '.join(arguments)}>", declaration, count=1,
        )
        if not replacements:
            raise ValueError(f"missing non-parameterized superclass of {name}")
    return declaration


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
        own = parent = ""
        for token in selections.pop(key):
            if match := PROTOCOL_TOKEN.fullmatch(token):
                protocols.append(match[1])
            elif token == "@optional" and kind == "protocol":
                optional = True
            elif token == "root" and kind == "interface":
                if ":" in declaration:
                    raise ValueError(f"{name} has a superclass")
                attributes += "__attribute__((objc_root_class))\n"
            elif token.startswith("params="):
                optional = False
        own = token.removeprefix("params=")
            elif token.startswith("parent="):
                parent = token.removeprefix("parent=")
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
        declaration = add_type_parameters(declaration, name, own, parent)
        projected.append("\n".join([attributes + add_conformances(declaration, protocols), *members, "@end"]))

    if selections:
        raise ValueError(f"missing source interfaces: {', '.join(selections)}")
    return "\n\n".join(["/* Generated from the pinned DocC snapshot. */\n#pragma once",
                         "\n".join(forwards), *projected]) + "\n"


if __name__ == "__main__":
    header, manifest, output = map(Path, sys.argv[1:])
    output.write_text(project(header.read_text(), manifest.read_text()))

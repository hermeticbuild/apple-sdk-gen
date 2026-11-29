"""Project reviewed Objective-C interface definitions from a DocC umbrella.

Each manifest row lists a class and the +selectors, -selectors, or .properties
to omit. Source-backed additions may specify <Protocol>, root, or generic
parameters as params=Type,+CovariantType and parent=Type.
A protocol row uses @Protocol and may mark its members @optional.
"""

import argparse
from graphlib import TopologicalSorter
from pathlib import Path
import re


INTERFACE = re.compile(
    r"^((?:(?:API_AVAILABLE|API_DEPRECATED|API_UNAVAILABLE)[^\n]+\n)?)"
    r"(@(interface|protocol) ([A-Za-z_]\w*)(?:[^;\n]*))\n(.*?)^@end$", re.M | re.S,
)
PROTOCOL = re.compile(
    r"^((?:API_\w+[^\n]+\n)*@protocol ([A-Za-z_]\w*)[^;\n]*)\n(.*?)^@end$", re.M | re.S,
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


def selected_rows(selection: str) -> dict[str, list[str]]:
    rows = [line.split() for line in selection.splitlines() if line.strip()]
    names = [row[0] for row in rows]
    if not names or names != sorted(set(names)):
        raise ValueError("expected sorted, unique declaration names")
    return {row[0]: row[1:] for row in rows}


def project(source: str, selection: str) -> str:
    selections = selected_rows(selection)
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


def project_protocols(source: str, selection: str, *, complete: bool = False) -> str:
    """Read ?optional and !required members from a reviewed protocol selection."""
    selections = selected_rows(selection)
    projected = {}
    dependencies = {}
    for declaration, name, body in PROTOCOL.findall(source):
        if name not in selections:
            continue
        selected = {}
        for token in selections.pop(name):
            if not re.fullmatch(r"[?!][+.^-]\w[\w:]*", token) or token[1:] in selected:
                raise ValueError(f"invalid protocol selection for {name}: {token}")
            selected[token[1:]] = "@required" if token[0] == "!" else "@optional"
        members = []
        requirement = None
        for line in body.splitlines():
            key = member_key(line)
            if re.match(r"@property\s+\([^)]*\bclass\b", line):
                key = "^" + key[1:]
            if key not in selected:
                if complete:
                    raise ValueError(f"unreviewed source member of {name}: {key}")
                continue
            selected_requirement = selected.pop(key)
            if selected_requirement != requirement:
                members.append(selected_requirement)
                requirement = selected_requirement
            members.append(line)
        if selected:
            raise ValueError(f"missing source members of {name}: {', '.join(sorted(selected))}")
        projected[name] = "\n".join([declaration, *members, "@end"])
        parents = HEADING_PROTOCOLS.search(declaration)
        dependencies[name] = [parent.strip() for parent in parents[1].split(",")] if parents else ()
    if selections:
        raise ValueError(f"missing source protocols: {', '.join(selections)}")
    headings = []
    if complete:
        order = TopologicalSorter({
            name: [parent for parent in parents if parent in projected]
            for name, parents in dependencies.items()
        }).static_order()
        projected = {name: projected[name] for name in order}
        tokens = set(re.findall(r"\b[A-Za-z_]\w*\b", "\n".join(projected.values())))
        forwards = re.finditer(r"^@(?:class|protocol) ([A-Za-z_]\w*);$", source, re.M)
        headings = [match[0] for match in forwards if match[1] in tokens]
    return "\n\n".join(["/* Generated from the pinned DocC snapshot. */\n#pragma once",
                        *headings, *projected.values()]) + "\n"


def project_members(source: str, selection: str) -> str:
    """Add reviewed selectors to types already defined by the local umbrella."""
    blocks = re.split(r"\n(?=\S)", selection.strip())
    selections = selected_rows("\n".join(" ".join(block.split()) for block in blocks))
    projected = []
    for _, _, kind, name, body in INTERFACE.findall(source):
        if kind != "interface" or name not in selections:
            continue
        entries = selections.pop(name)
        parameters = ""
        if entries and entries[0].startswith("params="):
            parameters = entries.pop(0).removeprefix("params=")
        wanted = set(entries)
        if not wanted or len(entries) != len(wanted):
            raise ValueError(f"expected unique members of {name}")
        declaration = add_type_parameters(f"@interface {name}", name, parameters, "")
        members = {}
        for line in body.splitlines():
            key = member_key(line)
            if key in wanted:
                if key in members:
                    raise ValueError(f"repeated source member of {name}: {key}")
                members[key] = line
        if missing := wanted - members.keys():
            raise ValueError(f"missing source members of {name}: {', '.join(sorted(missing))}")
        projected.append("\n".join([f"{declaration} (SDKGenDocCMembers)", *members.values(), "@end"]))
    if selections:
        raise ValueError(f"missing source interfaces: {', '.join(selections)}")
    return "\n\n".join(["/* Generated from the pinned DocC snapshot. */\n#pragma once",
                        *projected]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("header", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    kind = parser.add_mutually_exclusive_group()
    kind.add_argument("--protocols", dest="projector", action="store_const", const=project_protocols)
    kind.add_argument("--members", dest="projector", action="store_const", const=project_members)
    parser.set_defaults(projector=project)
    parser.add_argument("--complete", action="store_true", help="require all protocol members and include their forward declarations")
    args = parser.parse_args()
    if args.complete and args.projector is not project_protocols:
        parser.error("--complete requires --protocols")
    options = {"complete": True} if args.complete else {}
    args.output.write_text(args.projector(args.header.read_text(), args.manifest.read_text(), **options))

"""Inventory declarations through real framework include routes."""

from functools import lru_cache
from pathlib import Path
import re
import subprocess
import tempfile

LANGUAGES = {"c": "c11", "objective-c": "c11", "objective-c++": "c++20", "c++": "c++20"}
OBJC = {"objective-c", "objective-c++"}
CXX = {"c++", "objective-c++"}
LOCATION = re.compile(r"(?:^|[ <,])(/[^<>\n]*?\.h):\d+")
NODE = re.compile(r"^((?:\| |  )*)(?:\|-|`-)([A-Za-z]\w*)(.*)")
QUOTED = re.compile(r"'([^']*)'(?:\s*:\s*'([^']*)')?")
NAME = re.compile(r"([A-Za-z_]\w*)\s*$")
METHOD = re.compile(r"\s([+-])\s+([\w:]+)\s+'")
INCLUDE = re.compile(r"^\.+ (.+)$")
LINE_MARKER = re.compile(r'^# \d+ "(.*?)"')
MACRO = re.compile(r"#(define|undef) ([A-Za-z_]\w*)(.*)")
MAC_AVAIL = re.compile(r"\bmacos (\S+) (\S+) (\S+)( Unavailable)?")


def bundle_headers(bundle):
    directory = bundle / "Headers"
    if not directory.is_dir():
        return {}
    return {p.relative_to(directory).as_posix(): p for p in sorted(directory.rglob("*.h"))
            if p.is_file()}


def umbrella(bundle, headers):
    conventional = f"{bundle.stem}.h"
    if conventional in headers:
        return conventional
    modulemap = bundle / "Modules/module.modulemap"
    if modulemap.is_file():
        match = re.search(r'\bumbrella header "([^"]+)"', modulemap.read_text(errors="replace"))
        if match and match[1] in headers:
            return match[1]
    if len(headers) == 1:
        return next(iter(headers))
    return None


def compiler(clang, sdk, target, language, overlay=None, modules=None):
    cmd = [str(clang), "--no-default-config", "-target", target, "-isysroot", str(sdk),
           "-x", language, f"-std={LANGUAGES[language]}", "-fblocks",
           "-fno-color-diagnostics", "-ferror-limit=8", "-nostdinc"]
    if language in OBJC:
        cmd.append("-fobjc-arc")
    if overlay:
        cmd += ["-F", str(overlay)]
    if language in CXX:
        cmd += ["-isystem", str(sdk / "usr/include/c++/v1")]
    cmd += ["-isystem", str(resource_dir(clang) / "include"),
            "-isystem", str(sdk / "usr/include"),
            "-iframework", str(sdk / "System/Library/Frameworks")]
    if modules:
        cmd += ["-fmodules", "-fcxx-modules", f"-fmodules-cache-path={modules}"]
    return cmd


@lru_cache(maxsize=None)
def resource_dir(clang):
    return Path(subprocess.check_output([str(clang), "--no-default-config", "-print-resource-dir"],
                                        text=True).strip())


def diagnostic(stderr):
    lines = [line for line in stderr.splitlines() if "error:" in line or "fatal error:" in line]
    return lines[:8] or stderr.splitlines()[-3:]


def path_owner(bundle):
    bundle = bundle.resolve()
    directory = (bundle / "Headers").resolve()

    @lru_cache(maxsize=None)
    def owned(path):
        if not path.startswith("/"):
            return None
        target = Path(path).resolve()
        if not target.is_relative_to(directory) or not target.is_relative_to(bundle):
            return None
        return target.relative_to(bundle).as_posix()

    return owned


def types(text):
    match = QUOTED.search(text)
    if not match:
        return None
    written, canonical = match.groups()
    canonical = re.sub(r"\(anonymous (?:struct|union|enum) at [^)]*\)", "(anonymous)", canonical or written)
    # Preserve generic arguments, but ignore whitespace and the ARC spelling of pointer types.
    return re.sub(r"\b(?:__strong|__autoreleasing|__unsafe_unretained)\b|\s+", "", canonical)


class AST:
    def __init__(self, owned):
        self.owned = owned
        self.rows = {}
        self.stack = {}
        self.file = ""
        self.root = None
        self.category = None
        self.category_name = None
        self.linkage = []

    def add(self, identity, kind, tail, groups=None):
        row = {"kind": kind, "header": self.owned(self.file), "type": types(tail)}
        if groups:
            row.update(groups)
        previous = self.rows.get(identity)
        if previous and previous.get("type") and not row["type"]:
            return previous
        self.rows[identity] = row
        return row

    def root_node(self, kind, tail):
        self.root = None
        self.category = None
        self.category_name = None
        if not self.owned(self.file) or " implicit " in tail:
            return
        name = NAME.search(tail.split(" '", 1)[0])
        if not name:
            return
        name = name[1]
        if kind == "ObjCCategoryDecl":
            self.category_name = name
        elif kind == "ObjCInterfaceDecl":
            location = tail.split(">", 1)[0]
            if ", line:" in location or re.search(r", /", location):
                self.root = name
                self.stack[0] = self.add(f"class {name}", "class", tail)
        elif kind == "ObjCProtocolDecl" and ", line:" in tail.split(">", 1)[0]:
            self.root = f"<{name}>"
            self.stack[0] = self.add(f"protocol {name}", "protocol", tail)
        elif kind in {"FunctionDecl", "VarDecl", "TypedefDecl", "TypeAliasDecl"}:
            if " static " not in tail or kind == "FunctionDecl":
                self.stack[0] = self.add(f"{kind} {name}", kind, tail)
        elif kind in {"RecordDecl", "CXXRecordDecl", "EnumDecl"}:
            if name == "definition":
                name = tail.rsplit(None, 2)[-2]
            if name not in {"struct", "union", "class", "enum"}:
                self.stack[0] = self.add(f"{'EnumDecl' if kind == 'EnumDecl' else 'RecordDecl'} {name}",
                                         kind, tail)

    def line(self, text):
        match = NODE.match(text)
        if not match:
            return
        indent, kind, tail = match.groups()
        physical_depth = len(indent) // 2
        locations = LOCATION.findall(tail)
        # Availability and other macro attributes can be located in a
        # different header from the declaration they annotate.
        if locations and not kind.endswith("Attr"):
            self.file = locations[-1]
        while self.linkage and self.linkage[-1] >= physical_depth:
            self.linkage.pop()
        if kind in {"LinkageSpecDecl", "ExportDecl"}:
            self.linkage.append(physical_depth)
            return
        depth = physical_depth - len(self.linkage)
        if depth == 0:
            self.stack.clear()
            self.root_node(kind, tail)
            return
        self.stack.pop(depth, None)
        if depth == 1 and self.category_name and kind == "ObjCInterface":
            self.root = QUOTED.search(tail)[1] if QUOTED.search(tail) else None
            self.category = self.category_name
        if depth == 1 and self.root and self.owned(self.file):
            method = METHOD.search(tail) if kind == "ObjCMethodDecl" else None
            if method:
                sign, selector = method.groups()
                self.stack[1] = self.add(f"{self.root} {sign}{selector}", "selector", tail,
                                         {"category": self.category, "parameters": []})
            if kind == "ObjCPropertyDecl":
                name = NAME.search(tail.split(" '", 1)[0])
                if name:
                    attributes = tail.rsplit("'", 1)[-1].split()
                    sign = "+" if "class" in attributes else "-"
                    self.stack[1] = self.add(f"{self.root} property {sign}{name[1]}", "property", tail,
                                             {"readonly": "readonly" in attributes})
        if kind == "value":
            constant = re.fullmatch(r": Int (-?\d+)", tail)
            ancestor = next((self.stack[k] for k in range(depth - 1, -1, -1)
                             if k in self.stack and "value" in self.stack[k]), None)
            if constant and ancestor is not None:
                ancestor["value"] = int(constant[1])
            return
        parent = self.stack.get(depth - 1)
        if not parent:
            return
        if kind == "AvailabilityAttr":
            availability = MAC_AVAIL.search(tail)
            if availability:
                parent["availability"] = list(availability.groups())
        elif kind in {"DeprecatedAttr", "UnavailableAttr"}:
            parent[kind] = True
        elif kind in {"FieldDecl", "EnumConstantDecl"}:
            name = NAME.search(tail.split(" '", 1)[0])
            if name:
                member = {"name": name[1], "type": types(tail)}
                children = parent.setdefault("fields" if kind == "FieldDecl" else "cases", [])
                if kind == "EnumConstantDecl":
                    member["value"] = children[-1]["value"] + 1 if children else 0
                children.append(member)
                self.stack[depth] = member
        elif kind == "ParmVarDecl" and parent.get("kind") == "selector":
            parent["parameters"].append(types(tail))
        elif kind in {"super", "ObjCProtocol"} and self.root and parent.get("kind") in {"class", "protocol"}:
            match = QUOTED.search(tail)
            if match:
                parent.setdefault("inherits", []).append(match[1])
        elif kind in {"getter", "setter"} and parent.get("kind") == "property":
            match = QUOTED.search(tail)
            if match:
                parent[kind] = match[1]


def preprocess_macros(command, source, owned):
    result = subprocess.run([*command, "-E", "-dD", "-"], input=source, text=True,
                            capture_output=True, errors="replace")
    if result.returncode:
        return {}
    macros = {}
    header = None
    for line in result.stdout.splitlines():
        marker = LINE_MARKER.match(line)
        if marker:
            header = owned(marker[1])
            continue
        match = MACRO.match(line)
        if match:
            action, name, body = match.groups()
            if action == "undef":
                macros.pop(f"macro {name}", None)
            elif header:
                macros[f"macro {name}"] = {"kind": "macro", "header": header, "type": body.strip()}
    return macros


def compile_header(command, source, owned, directory):
    with tempfile.TemporaryFile() as ast, tempfile.TemporaryFile() as errors:
        result = subprocess.run([*command, "-H", "-fsyntax-only", "-Xclang", "-ast-dump", "-"],
                                cwd=directory, input=source.encode(), stdout=ast, stderr=errors)
        errors.seek(0)
        stderr = errors.read().decode(errors="replace")
        included = {match[1] for line in stderr.splitlines() if (match := INCLUDE.match(line))}
        if result.returncode:
            return {}, included, diagnostic(stderr)
        inventory = AST(owned)
        ast.seek(0)
        for line in ast:
            inventory.line(line.decode(errors="replace"))
    return inventory.rows, included, []


def compare_layouts(command, source, rows):
    records = {key.removeprefix("RecordDecl "): row for key, row in rows.items()
               if key.startswith("RecordDecl ") and row.get("fields")}
    if not records:
        return {"status": "no records", "count": 0}
    result = subprocess.run([*command, "-fsyntax-only", "-Xclang", "-fdump-record-layouts-simple",
                             "-Xclang", "-fdump-record-layouts-complete", "-"],
                            input=source, text=True, capture_output=True, errors="replace")
    if result.returncode:
        return {"status": "blocked", "count": 0, "diagnostics": diagnostic(result.stderr)}
    pattern = r"Type: (?:struct|union) (\w+)\s+Layout: <ASTRecordLayout\s+Size:(\d+)\s+DataSize:\d+\s+Alignment:(\d+)\s+FieldOffsets: \[([^]]*)\]>"
    measured = set()
    for name, size, align, offsets in re.findall(pattern, result.stdout):
        if name in records:
            records[name]["layout_bits"] = [int(size), int(align), *map(int, re.findall(r"\d+", offsets))]
            measured.add(name)
    return {"status": "ok", "count": len(measured)}


def measure(clang, sdk, bundle, target, language, original=None, modules=None, nested=False):
    """Compare the umbrella and the remaining public headers, keeping failed routes visible."""
    headers = bundle_headers(bundle)
    primary = umbrella(bundle, headers)
    if not headers:
        return {"status": "missing", "diagnostics": [], "unmeasured": [], "rows": {}, "reachable": []}
    owned = path_owner(original or bundle)
    search = bundle.parent if original or nested else None
    route = f"<{bundle.stem}/…> with the nested framework search directory" if nested else None
    with tempfile.TemporaryDirectory(prefix="framework-audit-") as directory:
        command = compiler(clang, sdk, target, language, search)
        include = "#import" if language in OBJC else "#include"

        def include_source(names):
            return "".join(f"{include} <{bundle.stem}/{p}>\n" for p in names)

        first = [primary] if primary else list(headers)
        source = include_source(first)
        rows, included, diagnostics = compile_header(command, source, owned, directory)
        reached = {Path(p).resolve() for p in included if owned(p)}
        extra = [name for name, p in headers.items() if p.resolve() not in reached and name != primary
                 and not forwards(p, bundle.stem, primary)]
        unmeasured = []
        if not diagnostics and extra:
            extended = source + include_source(extra)
            additional, more, blocked = compile_header(command, extended, owned, directory)
            if blocked:
                unmeasured = extra
                diagnostics = blocked
            else:
                source, rows = extended, additional
                reached.update(Path(p).resolve() for p in more if owned(p))
        layout = {"status": "not measured", "count": 0}
        if rows or not diagnostics:
            rows.update(preprocess_macros(command, source, owned))
            if language not in CXX:
                layout = compare_layouts(command, source, rows)
        module = None
        if modules and language in OBJC:
            parts = [Path(part).stem for part in bundle.relative_to(sdk).parts if part.endswith(".framework")]
            modulemap = sdk / "System/Library/Frameworks" / (parts[0] + ".framework") / "Modules/module.modulemap"
            if all(part.isidentifier() for part in parts) and modulemap.is_file():
                name = ".".join(parts)
                result = subprocess.run([*compiler(clang, sdk, target, language,
                                                  modules=modules), "-fsyntax-only", "-"],
                    input=f"@import {name};\n", text=True, capture_output=True, errors="replace")
                module = {"name": name, "status": "blocked" if result.returncode else "ok",
                          "diagnostics": diagnostic(result.stderr) if result.returncode else []}
            else:
                module = {"status": "missing module map"}
    return {"status": "partial" if unmeasured else "blocked" if diagnostics else "ok",
            "rows": rows, "diagnostics": diagnostics, "unmeasured": unmeasured,
            "reachable": [name for name, p in headers.items() if p.resolve() in reached],
            "module": module, "layouts": layout, "route": route, "entry_headers": first}


@lru_cache(maxsize=None)
def forwards(path, framework, primary):
    if primary is None or path.name == primary or path.stat().st_size > 350:
        return False
    text = re.sub(r"(?m)^\s*//.*$", "", path.read_text(errors="replace")).strip()
    return text in {f"#import <{framework}/{primary}>", f"#include <{framework}/{primary}>"}


def generated_candidates(bundle):
    header = bundle / "Headers" / f"{bundle.stem}.h"
    if not header.is_file():
        return set(), set()
    declared, words = set(), set()
    interface = None
    for text in header.read_text(errors="replace").splitlines():
        words.update(re.findall(r"\b[A-Za-z_]\w*\b", text))
        match = re.match(r"^@(interface|protocol) (\w+)(?:\s*[:<].*)?$", text)
        if match:
            interface = match[2] if match[1] == "interface" else f"<{match[2]}>"
            declared.add(f"{'class' if match[1] == 'interface' else 'protocol'} {match[2]}")
        elif text == "@end":
            interface = None
        elif interface:
            method = re.match(r"^([+-])\s*\([^)]*\)\s*(\w+)", text)
            if method:
                keywords = re.findall(r"\b(\w+)\s*:", text.split(" API_", 1)[0])
                selector = "".join(f"{key}:" for key in keywords) if keywords else method[2]
                declared.add(f"{interface} {method[1]}{selector}")
    return declared, words

"""Compile reference-derived clients against three macOS framework providers."""

import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit

from .__main__ import FRAMEWORKS, input_identity
from .collect_framework_use import depfile_paths
from .headers import path_owner

SIDES = ("reference", "composed", "generated")
STANDARDS = {"c": "c11", "objective-c": "c11", "c++": "c++20", "objective-c++": "c++20"}
EXTENSIONS = {"c": "c", "objective-c": "m", "c++": "cc", "objective-c++": "mm"}
IDENTIFIER = r"[A-Za-z_]\w*"
DIAGNOSTIC = re.compile(r"^(.+?):(\d+):\d+: (?:fatal )?error: (.*)$", re.MULTILINE)
ERROR = re.compile(r"^.*\berror:", re.MULTILINE)
BATCH_SIZE = 128


@dataclass(frozen=True, order=True)
class Declaration:
    kind: str
    name: str
    spelling: str

    @property
    def operation(self):
        return {"struct": "complete-type", "union": "complete-type",
                "record.alias": "complete-alias", "typealias": "type-name",
                "enum.case": "enum-value", "func": "addressable-name",
                "var": "addressable-name", "class": "class-definition",
                "method": "objc-message", "type.method": "objc-message"}[self.kind]


def declaration(category, identity, names, language):
    kind = category.partition(".")[2]
    if not names or any(not re.fullmatch(IDENTIFIER, name, re.ASCII) for name in names):
        return None
    objc = language.startswith("objective-")
    name = names[-1]
    if kind in {"method", "type.method"} and objc and len(names) == 2 and ":objc(cs)" in identity:
        sign = "+" if kind == "type.method" else "-"
        return Declaration(kind, f"{names[0]} {sign}{name}", f"{names[0]} {name}")
    if len(names) != 1 and not (kind == "enum.case" and len(names) == 2 and not language.endswith("++")):
        return None
    if kind in {"struct", "union"}:
        tag = "S" if kind == "struct" else "U"
        if identity.endswith(f"@{tag}@{name}"):
            return Declaration(kind, name, f"{kind} {name}")
    elif kind in {"enum.case", "func", "var", "typealias"} or (kind == "class" and objc and ":objc(cs)" in identity):
        return Declaration(kind, name, name)
    return None


def setup_replay(args, roots):
    out = args.output
    inputs = out / "inputs"
    inputs.mkdir()
    for side, path in zip(SIDES, roots):
        (inputs / side).symlink_to(path, target_is_directory=True)
    (inputs / "llvm").symlink_to(args.llvm.resolve(), target_is_directory=True)
    # The generated check gets one replacement in the explicit framework
    # search directory. Searching the composed directory afterwards could
    # satisfy a missing generated header with the very bundle being tested.
    search = out / "raw-frameworks"
    search.mkdir()
    name = f"{args.framework}.framework"
    for entry in sorted((roots[1] / FRAMEWORKS).glob("*.framework")):
        if entry.name != name and entry.is_dir():
            (search / entry.name).symlink_to(entry, target_is_directory=True)
    raw = roots[2] / FRAMEWORKS / name
    if raw.is_dir():
        (search / name).symlink_to(raw, target_is_directory=True)

    flags = ["-target", args.target, "-x", args.language, f"-std={STANDARDS[args.language]}",
             "-fblocks", "-nostdinc", "-fno-color-diagnostics", "-ferror-limit=0"]
    if args.language.startswith("objective-"):
        flags.append("-fobjc-arc")
    cpp = ' -isystem "$sdk/usr/include/c++/v1"' if args.language.endswith("++") else ""
    modules = (
        ' -fmodules -fcxx-modules -Xclang -fno-modules-error-recovery'
        ' "-fmodules-cache-path=$PWD/work/$side/modules"'
        if args.module else " -fno-modules"
    )
    (out / "replay.sh").write_text(f"""#!/bin/bash
set -eu
cd "$(dirname "$0")"
side=$1
shift
case "$side" in
  reference|composed)
    sdk="$PWD/inputs/$side"
    frameworks="$sdk/{FRAMEWORKS}"
    ;;
  generated)
    sdk="$PWD/inputs/composed"
    frameworks="$PWD/raw-frameworks"
    [[ -d "$frameworks/{name}" ]] || {{ echo "generated framework is absent" >&2; exit 2; }}
    ;;
  *) echo "expected reference, composed or generated" >&2; exit 2 ;;
esac
clang="$PWD/inputs/llvm/bin/clang"
mkdir -p "$PWD/work/$side/tmp"
res=$(env -i PATH=/usr/bin:/bin LC_ALL=C "$clang" --no-default-config -print-resource-dir)
exec env -i PATH=/usr/bin:/bin LC_ALL=C TZ=UTC TMPDIR="$PWD/work/$side/tmp" \\
  "$clang" --no-default-config {shlex.join(flags)} -isysroot "$sdk"{cpp} \\
  -isystem "$res/include" -isystem "$sdk/usr/include" -iframework "$frameworks"{modules} \\
  -fsyntax-only "$@"
""")
    return raw


def replay(side, source):
    return ["bash", "replay.sh", side, source]


def compile_client(out, side, source, *flags):
    command = [*replay(side, source), *flags]
    return subprocess.run(command, cwd=out, capture_output=True, text=True, errors="replace")


def save_log(out, name, run):
    log = f"evidence/{name}.log"
    (out / log).write_text(run.stderr)
    return log


def source_errors(run):
    """Recognize ordinary Clang source errors, including multiple errors per witness."""
    locations = DIAGNOSTIC.findall(run.stderr)
    if run.returncode == 1 and locations and len(locations) == len(ERROR.findall(run.stderr)):
        return locations
    return []


def compile_import(out, side, raw, composed_bundle):
    deps = f"work/{side}/import.d"
    run = compile_client(out, side, "import", "-MD", "-MF", deps)
    log = save_log(out, f"import.{side}", run)
    if side == "generated" and not raw.is_dir():
        return "provider_missing", log
    if run.returncode:
        return ("compile_error" if source_errors(run) else "tool_failure"), log
    if side == "generated":
        if not (out / deps).is_file():
            return "provider_unverified", log
        paths = {out / path for path in depfile_paths(out / deps)}
        raw_root = raw.resolve()
        composed_root = composed_bundle.resolve()
        overlay = out / "raw-frameworks" / raw.name
        raw_provider = any(p.is_relative_to(overlay) and p.resolve().is_relative_to(raw_root)
                           for p in paths)
        composed_provider = any(p.is_relative_to(out / "inputs/composed" / FRAMEWORKS / raw.name)
                                or (composed_root != raw_root and p.resolve().is_relative_to(composed_root))
                                for p in paths)
        if not raw_provider or composed_provider:
            return "provider_unverified", log
    return "pass", log


def reference_declarations(out, bundle, language):
    """Read the public declarations Clang actually sees through the chosen route."""
    owns = path_owner(bundle)
    with tempfile.TemporaryDirectory(prefix="framework-check-graph-") as directory:
        run = compile_client(out, "reference", "import", "-Xclang", "-emit-symbol-graph",
                             "-Xclang", f"--symbol-graph-dir={directory}")
        save_log(out, "reference-inventory", run)
        graphs = sorted(Path(directory).glob("*.json"))
        if run.returncode or not graphs:
            return "tool_failure", [], Counter(), Counter()
        declarations = set()
        observed, unsupported = Counter(), Counter()
        seen = set()
        for graph in graphs:
            for symbol in json.loads(graph.read_text())["symbols"]:
                uri = urlsplit(symbol.get("location", {}).get("uri", ""))
                if uri.scheme != "file" or not owns(unquote(uri.path)):
                    continue
                identity = symbol["identifier"]["precise"]
                if identity in seen:
                    continue
                seen.add(identity)
                category = symbol["kind"]["identifier"]
                observed[category] += 1
                decl = declaration(category, identity, symbol["pathComponents"], language)
                if decl is not None:
                    declarations.add(decl)
                else:
                    unsupported[category] += 1
    return "pass", sorted(declarations), observed, unsupported


def enum_values(out, source, declarations):
    """Evaluate the reference's local enum names with its compiler and target."""
    values = {}
    for offset in range(0, len(declarations), BATCH_SIZE):
        batch = declarations[offset:offset + BATCH_SIZE]
        path = f"work/enum-values-{offset}.c"
        enumerators = "".join(f"  sdk_audit_value_{i} = ({decl.spelling}),\n"
                              for i, decl in enumerate(batch))
        (out / path).write_text(f"{source}enum sdk_audit_values {{\n{enumerators}}};\n")
        run = compile_client(out, "reference", path, "-Xclang", "-ast-dump=json",
                             "-Xclang", "-ast-dump-filter=sdk_audit_values")
        save_log(out, f"enum-values-{offset}.reference", run)
        if run.returncode not in {0, 1}:
            continue
        try:
            ast = json.loads(run.stdout)
        except json.JSONDecodeError:
            continue
        for node in ast.get("inner", []):
            if node.get("kind") != "EnumConstantDecl" or node.get("isInvalid"):
                continue
            children = node.get("inner", [])
            # Clang may add a promotion around the initializer after evaluating it.
            while len(children) == 1 and children[0]["kind"] == "ImplicitCastExpr":
                children = children[0].get("inner", [])
            if len(children) == 1 and children[0]["kind"] == "ConstantExpr":
                value = int(children[0]["value"])
                if -(2**63) <= value < 2**64:
                    index = int(node["name"].removeprefix("sdk_audit_value_"))
                    values[batch[index]] = value
    return values


def statement(decl, assert_, value=None):
    name = decl.spelling
    if decl.operation == "complete-type":
        test = f"sizeof({name}) > 0"
    elif decl.operation == "complete-alias":
        test = f"sizeof({name} *) > 0 && sizeof({name}[1]) > 0"
    elif decl.operation == "type-name":
        test = f"sizeof({name} *) > 0"
    elif decl.operation == "addressable-name":
        test = f"sizeof(&({name})) > 0"
    elif decl.operation == "class-definition":
        # @encode requires a complete interface. The conversion additionally
        # establishes that the name denotes an Objective-C object type.
        return (f"static void sdk_audit_class_{name}(void) {{ id object = ({name} *)0; "
                f"(void)object; (void)@encode({name}); }}\n")
    elif decl.operation == "objc-message":
        cls, selector = name.split()
        check = f"sdk_audit_{decl.kind.replace('.', '_')}_{len(cls)}{cls}_{selector}"
        if decl.kind == "type.method":
            return f"static void {check}(void) {{ (void)[{cls} {selector}]; }}\n"
        return f"static void {check}({cls} *receiver) {{ (void)[receiver {selector}]; }}\n"
    else:
        if value == -(2**63):
            literal = "(-9223372036854775807LL - 1)"
        else:
            literal = f"{value}{'ULL' if value >= 2**63 else 'LL'}"
        integral = f"(({name}) | 0)"
        test = f"({integral} < 0) == {int(value < 0)} && {integral} == {literal}"
    return f'{assert_}({test}, "framework audit: {decl.operation} {decl.name}");\n'


def run_batch(out, side, index, source, statements):
    path = f"work/batch-{index}"
    text = source + "".join(f'#line 2 "{client}"\n{check}' for client, check in statements.items())
    (out / path).write_text(text)
    run = compile_client(out, side, path)
    log = save_log(out, f"batch-{index}.{side}", run)
    if run.returncode == 0:
        return {client: ("pass", log, None) for client in statements}
    errors = source_errors(run)
    if errors and all(file in statements and line == "2" for file, line, _ in errors):
        failures = {}
        for file, _, message in errors:
            if "static assertion failed" in message and "framework audit: enum-value" in message:
                failures[file] = "enum_value_mismatch"
            else:
                failures.setdefault(file, "source_error")
        return {client: ("compile_error" if client in failures else "pass", log, failures.get(client))
                for client in statements}
    # A diagnostic outside the witness lines, a crash or an error limit
    # cannot establish whether any of the clients in this batch worked.
    return {client: ("tool_failure", log, None) for client in statements}


def reference_record_aliases(out, source, declarations):
    """ExtractAPI can collapse typedef struct Name Name into a single tag entry."""
    records = [decl for decl in declarations if decl.kind in {"struct", "union"}]
    aliases = []
    blocked = 0
    for index in range(0, len(records), BATCH_SIZE):
        batch = {f"{d.kind}-{d.name}": d for d in records[index:index + BATCH_SIZE]}
        statements = {
            key: f"_Static_assert(__builtin_types_compatible_p({decl.name}, {decl.spelling}), \"alias\");\n"
            for key, decl in batch.items()
        }
        outcomes = run_batch(out, "reference", f"record-aliases-{index}", source, statements)
        for key, (status, _, _) in outcomes.items():
            decl = batch[key]
            if status == "pass":
                aliases.append(Declaration("record.alias", decl.name, decl.name))
            elif status == "tool_failure":
                blocked += 1
    return aliases, blocked


def result(framework, profile, route, operation, symbol, client, evidence, **fields):
    outcomes = {side: outcome for side, (outcome, _, _) in evidence.items()}
    diagnostics = {side: path for side, (_, path, _) in evidence.items() if path}
    failures = {side: detail for side, (_, _, detail) in evidence.items() if detail}
    status = "unmeasured"
    if outcomes["reference"] == "pass":
        status = {"pass": "pass", "compile_error": "confirmed_gap"}.get(outcomes["composed"], status)
    probe_name = fields["spelling"] if operation == "complete-type" else symbol
    identity = "/".join((framework, profile["target"], profile["language"], profile["mode"],
                         route["entrypoint"], operation, probe_name))
    return {"id": identity, "operation": operation, "symbol": symbol, "route": route, "status": status,
            "outcomes": outcomes, "client": client, "diagnostics": diagnostics, "failures": failures,
            "replay": {side: replay(side, client) for side in SIDES} if client else {}, **fields}


def run_checks(args, roots):
    out = args.output
    raw = setup_replay(args, roots)
    (out / "work").mkdir()
    (out / "clients").mkdir()
    (out / "evidence").mkdir()
    source = f"@import {args.module};\n" if args.module else f"#include <{args.header}>\n"
    (out / "import").write_text(source)
    clang = args.llvm.resolve() / "bin/clang"
    version = subprocess.check_output([clang, "--version"], text=True).splitlines()[0]
    mode = "module" if args.module else "text"
    route = {"mode": mode, "entrypoint": args.module or args.header}
    profile = {"mode": mode, "language": args.language, "standard": STANDARDS[args.language],
               "target": args.target, "clang": version}
    bundle = FRAMEWORKS / f"{args.framework}.framework"
    imports = {side: (*compile_import(out, side, raw, roots[1] / bundle), None) for side in SIDES}
    results = [result(args.framework, profile, route, "import", route["entrypoint"], "import", imports)]
    inventory = "blocked_import"
    declarations, observed, unsupported = [], Counter(), Counter()
    blocked_aliases = 0
    if imports["reference"][0] == "pass":
        inventory, declarations, observed, unsupported = reference_declarations(
            out, roots[0] / bundle, args.language)
        if args.language in {"c", "objective-c"}:
            aliases, blocked_aliases = reference_record_aliases(out, source, declarations)
            declarations = sorted(set(declarations + aliases))
    values = enum_values(out, source, [d for d in declarations if d.kind == "enum.case"])
    assert_ = "static_assert" if args.language.endswith("++") else "_Static_assert"
    extension = EXTENSIONS[args.language]
    clients, statements = {}, {}
    for decl in declarations:
        if decl.kind == "enum.case" and decl not in values:
            continue
        client = f"clients/{decl.kind}-{decl.name.replace(' ', '-')}.{extension}"
        check = statement(decl, assert_, values.get(decl))
        clients[decl] = client
        statements[client] = check
        (out / client).write_text(source + check)
    trial = {side: {} for side in SIDES}
    paths = list(statements)
    for side in SIDES:
        if imports[side][0] == "pass":
            for index in range(0, len(paths), BATCH_SIZE):
                batch = {p: statements[p] for p in paths[index:index + BATCH_SIZE]}
                trial[side].update(run_batch(out, side, index, source, batch))
    for decl in declarations:
        client = clients.get(decl)
        evidence = {side: trial[side].get(client, ("blocked_import", imports[side][1], None))
                    for side in SIDES}
        fields = {"kind": decl.kind, "spelling": decl.spelling}
        if decl in values:
            fields["expected_value"] = values[decl]
        if client is None:
            evidence = {side: ("no_reference_value", None, None) for side in SIDES}
        results.append(result(args.framework, profile, route, decl.operation, decl.name, client,
                              evidence, **fields))
    coverage = {
        "inventory": inventory,
        "observed_declarations": observed,
        "unsupported_declarations": unsupported,
        "unmeasured_record_alias_discovery": blocked_aliases,
        "planned_operations": Counter(row["operation"] for row in results),
        "unmeasured_operations": Counter(row["operation"] for row in results if row["status"] == "unmeasured"),
    }
    identities = {side: input_identity(root) for side, root in zip(SIDES, roots)}
    for identity in identities.values():
        del identity["path"]
    if args.composed_archive:
        with args.composed_archive.open("rb") as file:
            identities["composed"]["archive_sha256"] = hashlib.file_digest(file, "sha256").hexdigest()
    report = {"format_version": 1, "framework": args.framework, "profile": profile, "route": route,
              "inputs": identities, "coverage": coverage, "results": results}
    (out / "checks.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("reference-sdk", "composed-sdk", "generated-sdk", "llvm", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--composed-archive", type=Path, help="archive that provided the composed SDK")
    parser.add_argument("--framework", required=True, help="top-level public framework")
    parser.add_argument("--target", required=True)
    parser.add_argument("--language", choices=STANDARDS, required=True)
    route = parser.add_mutually_exclusive_group(required=True)
    route.add_argument("--header", help="header include spelling, e.g. Foo/Foo.h")
    route.add_argument("--module", help="Objective-C module or submodule name")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_+. -]+", args.framework) or args.framework in {".", ".."}:
        parser.error("--framework must name one top-level public framework")
    if not re.fullmatch(r"(?:arm64|x86_64)-apple-macos\d+(?:\.\d+){0,2}", args.target):
        parser.error("--target must specify arm64 or x86_64 macOS and a deployment version")
    if args.module and (not args.language.startswith("objective-") or not re.fullmatch(
            rf"{IDENTIFIER}(?:\.{IDENTIFIER})*", args.module, re.ASCII)):
        parser.error("--module requires an Objective-C language and a dotted module name")
    if args.header and (not re.fullmatch(r"[A-Za-z0-9_+./ -]+", args.header)
                        or not args.header.startswith(f"{args.framework}/")
                        or any(part in {"", ".", ".."} for part in args.header.split("/"))):
        parser.error("--header must be a path rooted at the named framework")
    roots = tuple(path.resolve() for path in (args.reference_sdk, args.composed_sdk, args.generated_sdk))
    if any(not (root / FRAMEWORKS).is_dir() or not (root / "SDKSettings.json").is_file() for root in roots):
        parser.error("all three inputs must be macOS SDK trees with SDKSettings.json")
    if not (args.llvm / "bin/clang").is_file():
        parser.error("--llvm must contain bin/clang")
    if args.composed_archive and not args.composed_archive.is_file():
        parser.error("--composed-archive must name an existing file")
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    run_checks(args, roots)


if __name__ == "__main__":
    main()

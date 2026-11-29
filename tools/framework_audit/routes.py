"""Check independent, reference-derived header and module imports."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from . import headers
from .__main__ import bundle_path, input_identity
from .scope import valid_framework

MODULE_MAP = "Modules/module.modulemap"
MODULE_CACHE = "@MODULE_CACHE@"
HEADER_SUFFIXES = {".h", ".hh", ".hpp", ".hxx"}
CLANG_ENV_IGNORED = {"CCC_OVERRIDE_OPTIONS", "CPATH", "C_INCLUDE_PATH", "CPLUS_INCLUDE_PATH",
                     "OBJC_INCLUDE_PATH", "OBJCPLUS_INCLUDE_PATH"}
MODULE_TOKENS = re.compile(
    r'(?P<framework>\bframework\s+)?\bmodule\s+(?P<module>[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*|\*)'
    r'\s*(?:\[[^\]]*\]\s*)*\{'
    r'|\b(?P<directive>(?:(?:private|textual|umbrella|exclude)\s+)*)header\s+"(?P<header>[^"\n]+)"'
    r'|(?P<unavailable>\brequires\s+unavailable\b)'
    r'|[{}]|"(?:\\.|[^"\\])*"')


@dataclass(frozen=True)
class Route:
    kind: str
    route: str
    search: bool = False
    header: str = ""

    @property
    def id(self):
        return f"{self.kind}:{self.route}"

    @property
    def profile(self):
        return self.kind + ("-nested" if self.search else "")

    def source(self, language):
        if self.kind == "header":
            return f"#include <{self.route}>\n"
        if language in headers.OBJC:
            return f"@import {self.route};\n"
        return f"#pragma clang module import {self.route}\n"


@lru_cache(maxsize=None)
def module_map(path, owner):
    if not path.is_file():
        return [], set(), set()
    text = re.sub(r'/\*.*?\*/|//[^\n]*|("(?:\\.|[^"\\])*")',
                  lambda match: match[1] or " ", path.read_text(errors="replace"), flags=re.S)
    stack = []
    modules, declared, private, unavailable = [], set(), set(), set()
    for token in MODULE_TOKENS.finditer(text):
        parent, parent_owner = stack[-1] if stack else ("", owner)
        name = token["module"]
        if name is not None:
            nested_framework = bool(parent and token["framework"] and name != "*")
            current_owner = f"{parent_owner}/{name}" if nested_framework else parent_owner
            qualified = f"{parent}.{name}" if parent and "." not in name else name
            stack.append((qualified, current_owner))
            if "*" not in qualified:
                modules.append((current_owner, qualified))
        elif token["header"] is not None:
            directive = token["directive"].split()
            if "private" in directive:
                private.add((parent_owner, token["header"]))
            elif "exclude" not in directive:
                declared.add((parent_owner, token["header"]))
        elif token["unavailable"] is not None:
            unavailable.add(parent)
        elif token[0] == "{":
            stack.append((parent, parent_owner))
        elif token[0] == "}" and stack:
            stack.pop()
    modules = [(owner, name) for owner, name in modules
               if not any(name == hidden or name.startswith(hidden + ".") for hidden in unavailable)]
    return modules, declared, private


def discover(sdk, name):
    parts = name.split("/")
    bundle = bundle_path(sdk, name)
    module_routes, declared, private = {}, set(), set()
    for depth in range(1, len(parts) + 1):
        ancestor = "/".join(parts[:depth])
        modules, declared_headers, private_headers = module_map(bundle_path(sdk, ancestor) / MODULE_MAP, ancestor)
        declared.update(header for owner, header in declared_headers if name == owner)
        private.update(header for owner, header in private_headers if name == owner)
        for owner, module in modules:
            if owner == name:
                # A module in a top-level map uses the default SDK search path.
                module_routes.setdefault(module, depth > 1)
    directory = bundle / "Headers"
    public = []
    for path in directory.rglob("*"):
        header = path.relative_to(directory).as_posix()
        if header not in private and (path.suffix.lower() in HEADER_SUFFIXES or header in declared) and path.is_file():
            public.append(header)
    routes = [Route("header", f"{bundle.stem}/{header}", len(parts) > 1, header) for header in sorted(public)]
    routes.extend(Route("module", module, search) for module, search in sorted(module_routes.items()))
    return routes


def commands(clang, sdk, name, target, language, routes):
    search_path = bundle_path(sdk, name).parent
    return {route.profile: [*headers.compiler(clang, sdk, target, language,
                                              overlay=search_path if route.search else None,
                                              modules=MODULE_CACHE if route.kind == "module" else None),
                            "-H" if route.kind == "header" else "-Werror=unknown-pragmas", "-fsyntax-only", "-"]
            for route in {route.profile: route for route in routes}.values()}


def observe(command, source, route, bundle, cache):
    result = subprocess.run([arg.replace(MODULE_CACHE, str(cache)) for arg in command],
                            input=source, capture_output=True, text=True, errors="replace",
                            env={key: value for key, value in os.environ.items() if key not in CLANG_ENV_IGNORED})
    if result.returncode:
        crashed = result.returncode < 0 or "clang frontend command failed" in result.stderr
        return "unmeasured" if crashed else "fail", headers.diagnostic(result.stderr)
    if route.kind == "header":
        path = bundle / "Headers" / route.header
        direct = [Path(line[2:].rstrip()) for line in result.stderr.splitlines() if line.startswith(". ")]
        if not path.is_file() or not any(value.resolve() == path.resolve() for value in direct):
            return "fail", [f"{route.route} did not resolve to the selected bundle ({path})"]
    return "pass", []


def check(route, name, profiles, roots, cache, language):
    source = route.source(language)
    outcomes, diagnostics = {}, {}
    for side, sdk in roots.items():
        status, messages = observe(profiles[side][route.profile], source, route,
                                   bundle_path(sdk, name), cache / side)
        outcomes[side] = status
        if messages:
            diagnostics[side] = messages
    status = "unmeasured"
    if outcomes["reference"] == "pass":
        if outcomes["composed"] == "pass":
            status = "pass"
        elif outcomes["composed"] == "fail":
            status = "confirmed_gap"
    return {"id": route.id, "kind": route.kind, "route": route.route,
            "profile": route.profile, "status": status, "outcomes": outcomes}, diagnostics


REPLAY = '''#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

directory = Path(__file__).resolve().parent
report = json.loads((directory / "routes.json").read_text())
parser = argparse.ArgumentParser(description="Replay one import check with pinned Clang")
parser.add_argument("side", choices=("reference", "composed"))
parser.add_argument("route_id", help="id from routes.json")
args = parser.parse_args()
item = next((item for item in report["results"] if item["id"] == args.route_id), None)
if item is None:
    parser.error(f"unknown route {args.route_id!r}")
command = report["commands"][args.side][item["profile"]]
with tempfile.TemporaryDirectory(prefix="framework-route-replay-") as cache:
    argv = [arg.replace("@MODULE_CACHE@", cache) for arg in command]
    env = {key: value for key, value in os.environ.items() if key not in report["ignored_environment"]}
    result = subprocess.run(argv, input=item["source"], text=True, env=env)
raise SystemExit(result.returncode)
'''


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("scope", "reference-sdk", "composed-sdk", "llvm", "output"):
        parser.add_argument(f"--{option}", type=Path, required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--language", default="objective-c", choices=headers.LANGUAGES)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    if args.jobs < 1 or not re.fullmatch(r"(?:arm64|x86_64)-apple-macos\d+(?:\.\d+){0,2}", args.target):
        parser.error("specify a positive job count and a macOS target with a deployment version")
    clang = args.llvm.resolve() / "bin/clang"
    if not clang.is_file():
        parser.error("--llvm must contain clang")
    roots = {"reference": args.reference_sdk.resolve(), "composed": args.composed_sdk.resolve()}
    try:
        scope = json.loads(args.scope.read_text())
        names = [item["name"] for item in scope["frameworks"]]
        inputs = {side: input_identity(root) for side, root in roots.items()}
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    if not names or not all(valid_framework(name) for name in names):
        parser.error("scope must contain at least one valid public framework name")
    names = sorted(set(names))
    if len({info["version"] for info in inputs.values()}) != 1:
        parser.error("comparison SDKs must have the same version")
    missing = [name for name in names if not bundle_path(roots["reference"], name).is_dir()]
    if missing:
        parser.error(f"public frameworks absent from the local reference SDK: {', '.join(missing)}")

    inventory = {name: discover(roots["reference"], name) for name in names}
    profiles = {name: {side: commands(clang, sdk, name, args.target, args.language, inventory[name])
                       for side, sdk in roots.items()}
                for name in names}
    args.output.mkdir(parents=True, exist_ok=False)
    write_json(args.output / "scope.json", scope)
    write_json(args.output / "inputs.json", {"sdks": inputs, "target": args.target, "language": args.language,
        "clang": subprocess.check_output([str(clang), "--version"], text=True).splitlines()[0]})
    with tempfile.TemporaryDirectory(prefix="framework-routes-") as work, ThreadPoolExecutor(args.jobs) as pool:
        cache = Path(work)
        # Each side has a fresh module cache. Clang locks PCM creation across concurrent checks.
        tasks = [(name, route) for name in names for route in inventory[name]]
        checked = pool.map(lambda task: check(task[1], task[0], profiles[task[0]], roots, cache, args.language), tasks)
        for index, name in enumerate(names, 1):
            results, diagnostics = [], {}
            for route in inventory[name]:
                result, messages = next(checked)
                results.append({**result, "source": route.source(args.language)})
                if messages:
                    diagnostics[route.id] = messages
            directory = args.output / "frameworks" / name
            directory.mkdir(parents=True, exist_ok=True)
            write_json(directory / "routes.json", {"framework": name, "language": args.language,
                       "results": results, "commands": profiles[name],
                       "ignored_environment": sorted(CLANG_ENV_IGNORED)})
            write_json(directory / "diagnostics.json", diagnostics)
            (directory / "replay.py").write_text(REPLAY)
            print(f"{index}/{len(names)} {name} ({len(results)} routes)", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()

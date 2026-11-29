"""Compare a framework's effective Mach-O exports and reexports."""

from collections import deque
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import tempfile

from tools.read_tbd import parse_v5


def framework_stub(bundle):
    name = bundle.stem
    for path in (bundle / f"{name}.tbd", bundle / "Versions/Current" / f"{name}.tbd",
                 bundle / "Versions/A" / f"{name}.tbd", bundle / "Versions/C" / f"{name}.tbd"):
        if path.is_file():
            return path
    return None


@lru_cache(maxsize=None)
def read_stub(path, reader, architecture):
    # TAPI uses an arm64e slice for many ordinary arm64 client links in Xcode.
    # Keep that substitution visible. A link probe can verify it end to end.
    options = [architecture, "arm64e"] if architecture == "arm64" else [architecture]
    for option in options:
        result = subprocess.run([str(reader), "-extract", f"--arch={option}", "--filetype=tbd-v5",
                                 str(path)], capture_output=True, text=True)
        if result.returncode == 0:
            format_version = 5 if path.open("rb").read(1) == b"{" else 4
            return parse_v5(result.stdout, format_version), option
        if f"doesn't have architecture '{option}'" not in result.stderr:
            break
    raise ValueError(result.stderr.strip() or f"could not read {path}")


def provider_path(sdk, name, providers):
    for entry in providers.get(name, []):
        candidate = sdk / entry
        if candidate.is_file():
            return candidate
    if name.startswith("/"):
        path = sdk / name.lstrip("/")
        # Framework install names omit the suffix. Dylib version numbers stay.
        candidate = path.with_suffix(".tbd") if name.endswith(".dylib") else Path(f"{path}.tbd")
        if candidate.is_file():
            return candidate
    return None


def inventory(sdk, bundle, reader, architecture, providers):
    path = framework_stub(bundle)
    empty = {"status": "missing stub", "rows": {}, "unresolved": [], "slices": {},
             "reexports": [], "install_name": None, "metadata": {}}
    if path is None:
        return empty
    try:
        root, selected = read_stub(path.resolve(), reader, architecture)
    except (OSError, ValueError) as exc:
        return {**empty, "status": "blocked", "unresolved": [str(exc)]}
    libraries = dict(root.libraries)
    queue = deque([(root.main, [])])
    visited, unresolved, rows, slices, links = set(), [], {}, {}, []
    while queue:
        name, route = queue.popleft()
        if name in visited:
            continue
        visited.add(name)
        if name not in libraries:
            child = provider_path(sdk, name, providers)
            if child is None:
                unresolved.append(f"missing provider {name}")
                continue
            try:
                stub, _ = read_stub(child.resolve(), reader, architecture)
            except (OSError, ValueError) as exc:
                unresolved.append(str(exc))
                continue
            for install_name, library in stub.libraries.items():
                libraries.setdefault(install_name, library)
            if name not in libraries:
                unresolved.append(f"{child.relative_to(sdk)} advertises {stub.main} instead of {name}")
                continue
        choices = libraries[name]
        target = next((f"{arch}-macos" for arch in (architecture, selected, "arm64e")
                       if f"{arch}-macos" in choices and (arch != "arm64e" or architecture in {"arm64", "arm64e"})), None)
        if target is None:
            unresolved.append(f"no macOS {architecture} slice for {name}")
            continue
        slices[name] = target
        entry = choices[target]
        for (kind, symbol), attributes in sorted(entry.symbols.items()):
            if attributes["role"] == "undefined" or symbol.startswith(("_$s", "_$S")):
                continue
            key = f"{kind} {symbol}"
            details = {"provider": name, "via": route, **attributes}
            rows.setdefault(key, []).append(details)
        for edge in sorted(entry.reexports):
            links.append([name, edge])
            queue.append((edge, [*route, name]))
    return {"status": "partial" if unresolved else "ok", "rows": rows,
            "unresolved": unresolved, "slices": slices, "reexports": links,
            "install_name": root.main,
            "metadata": root.libraries[root.main][slices[root.main]].metadata if root.main in slices else {}}


def probe(clang, sdk, target, bundle, symbol, *, nested=False):
    linkage = ["-framework", bundle.stem]
    if nested:
        stub = framework_stub(bundle)
        if stub is None:
            return {"status": "missing stub", "diagnostics": []}
        linkage = [str(stub)]
    assembly = symbol
    if symbol.startswith("objc_class "):
        assembly = "_OBJC_CLASS_$_" + symbol.split(" ", 1)[1]
    elif symbol.startswith("global "):
        assembly = symbol.split(" ", 1)[1]
    source = (f'extern char value __asm({json.dumps(assembly)});\n'
              "void *volatile address = &value;\n"
              "int main(void) { return address == 0; }\n")
    with tempfile.TemporaryDirectory(prefix="framework-link-") as tmp:
        result = subprocess.run([str(clang), "--no-default-config", "-target", target, "-isysroot",
                                 str(sdk), "-fuse-ld=lld", "-x", "c", "-", "-x", "none", *linkage,
                                 "-o", str(Path(tmp) / "probe")], input=source, text=True, capture_output=True, errors="replace")
    return {"status": "linked" if result.returncode == 0 else "link failed",
            "diagnostics": result.stderr.splitlines()[:10] if result.returncode else []}

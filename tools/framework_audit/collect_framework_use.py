"""Print SDK framework names observed in build evidence. Keep private build logs local."""

import argparse
from pathlib import Path
import re
import sys

FRAMEWORK = re.compile(r"(?:^|/)([A-Za-z0-9_+. -]+)\.framework(?=/)")
LIBRARY = re.compile(r"(?:^|/)System/Library/(Frameworks|PrivateFrameworks)/")
LOAD_COMMANDS = {
    "LC_LOAD_DYLIB": "binary-load",
    "LC_LOAD_WEAK_DYLIB": "binary-weak-load",
    "LC_REEXPORT_DYLIB": "binary-reexport",
    "LC_LOAD_UPWARD_DYLIB": "binary-upward-load",
    "LC_LAZY_LOAD_DYLIB": "binary-lazy-load",
}


def framework(path, marker):
    match = LIBRARY.search(path)
    if not match or (marker and marker not in path[:match.start()]):
        return None
    names = FRAMEWORK.findall(path[match.end():])
    if names:
        return ("private" if match[1] == "PrivateFrameworks" else "public",
                "/".join(names))


def depfile_paths(path):
    # Clang emits Make escapes for spaces, '#', '$' and line continuations.
    for line in path.read_text().replace("\\\n", " ").splitlines():
        split = re.split(r"(?<!\\):(?:\s|$)", line, maxsplit=1)
        if len(split) == 2:
            for word in re.findall(r"(?:\\.|[^\s\\])+", split[1]):
                yield re.sub(r"\\(.)", r"\1", word).replace("$$", "$")


def linker_inputs(path):
    data = path.read_bytes()
    pos = 0
    while pos < len(data):
        opcode = data[pos]
        end = data.find(b"\0", pos + 1)
        if end < 0 or opcode not in {0, 0x10, 0x11, 0x40}:
            raise ValueError(f"malformed Mach-O linker dependency record in {path}")
        if opcode == 0x10:
            yield data[pos + 1:end].decode()
        pos = end + 1


def collect(args, *, sdk_root=None):
    rows = set()

    def add(kind, path, marker):
        if marker and sdk_root is not None and not path.startswith(f"{sdk_root}/"):
            return
        identity = framework(path, marker)
        if identity:
            rows.add((kind, *identity))

    for path in args.trace:
        with path.open(errors="replace") as lines:
            for line in lines:
                text = line.strip()
                header = re.fullmatch(r"\.+ (.+)", text)
                if header:
                    add("header-read", header[1], args.sdk_marker)
                # ld64.lld -t prints an input pathname, sometimes with (install name).
                elif text.endswith((".tbd", ")")) and ".tbd" in text:
                    stub = text.partition(".tbd")[0] + ".tbd"
                    if text == stub or text.startswith(stub + "("):
                        if text.startswith(("/", "./", "../", "external/", "bazel-out/")):
                            add("stub-read", stub, args.sdk_marker)
    for path in args.depfile:
        for filename in depfile_paths(path):
            if not filename.endswith((".modulemap", ".pcm")):
                add("header-input", filename, args.sdk_marker)
    for path in args.link_info:
        for filename in linker_inputs(path):
            add("link-input", filename, args.sdk_marker)
    for path in args.loads:
        kind = None
        for line in path.read_text().splitlines():
            fields = line.strip().split(maxsplit=1)
            if len(fields) != 2:
                continue
            if fields[0] == "cmd":
                kind = LOAD_COMMANDS.get(fields[1])
            elif fields[0] == "name" and kind:
                name, sep, _ = fields[1].rpartition(" (offset ")
                if sep and name.startswith("/System/Library/"):
                    add(kind, name, None)
    return sorted(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sdk-marker", required=True, help="distinctive substring of the SDK root used in worker paths")
    for option in ("trace", "depfile", "link-info", "loads"):
        p.add_argument("--" + option, nargs="+", action="extend", type=Path, default=[])
    args = p.parse_args()
    if not args.sdk_marker or not any((args.trace, args.depfile, args.link_info, args.loads)):
        p.error("supply an SDK path marker and at least one evidence file")
    rows = collect(args)
    if not rows:
        sys.exit("no matching evidence; check SDK marker, action execution and log capture")
    for row in rows:
        print("\t".join(row))


if __name__ == "__main__":
    main()


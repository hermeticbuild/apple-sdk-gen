"""Audit public framework headers and linker stubs in three macOS SDK trees."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import plistlib
import re
import subprocess
import sys
import tempfile

from . import headers, stubs

FRAMEWORKS = Path("System/Library/Frameworks")
LANGUAGES = tuple(headers.LANGUAGES)


def sdk_version(root):
    return json.loads((root / "SDKSettings.json").read_text())["Version"]


def bundles(sdk):
    return {p.stem for p in (sdk / FRAMEWORKS).glob("*.framework") if p.is_dir()}


def header_paths(bundle):
    paths = headers.bundle_headers(bundle)
    primary = headers.umbrella(bundle, paths)
    return {name: "forwarder" if headers.forwards(path, bundle.stem, primary) else "header"
            for name, path in paths.items()}


def spelling(row):
    return {k: v for k, v in row.items() if k not in {"header", "category"}}


def diff_rows(reference, candidate, generated, raw_names, raw_words, *, stub=False):
    exact_reference = reference["status"] == "ok"
    exact_candidate = candidate["status"] in {"ok", "missing", "missing stub"}
    a, b, g = (item["rows"] for item in (reference, candidate, generated))
    compare = (lambda row: row) if stub else spelling
    changes = []
    for name in sorted(a.keys() | b.keys()):
        expected, actual = a.get(name), b.get(name)
        if expected is not None and actual is not None and compare(expected) == compare(actual):
            continue
        if expected is None:
            reason = "composed only" if exact_reference else "reference coverage incomplete"
        elif actual is not None:
            reason = "different declaration or binding"
        elif not exact_candidate:
            reason = "composed coverage incomplete"
        elif name in g:
            if stub:
                reason = "generated binding missing from composition"
            elif compare(expected) == compare(g[name]):
                reason = "generated declaration missing from composition"
            else:
                reason = "generated declaration needs review"
        elif name in raw_names:
            reason = "generated declaration found in text; compile probe needed"
        elif not stub and name.split()[-1] in raw_words:
            reason = "name found in generated text, compatibility unverified"
        elif generated["status"] not in {"ok", "missing", "missing stub"}:
            reason = "generated coverage incomplete"
        else:
            reason = "public source investigation needed"
        changes.append({"name": name, "reason": reason, "reference": expected,
                        "composed": actual, "generated": g.get(name)})
    return changes


def raw_overlay(work, framework, bundle):
    directory = work / "raw" / framework
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / bundle.name
    path.symlink_to(bundle, target_is_directory=True)
    return path


def audit_one(name, args, roots, composition):
    ref, composed, generated = roots
    rb, cb, gb = (root / FRAMEWORKS / f"{name}.framework" for root in roots)
    variants = [header_paths(bundle) for bundle in (rb, cb, gb)]
    overlay = raw_overlay(args.work, name, gb) if gb.is_dir() else gb
    raw_names, raw_words = headers.generated_candidates(gb)
    result = {"framework": name, "bundles": [p.is_dir() for p in (rb, cb, gb)],
              "headers": {
                  "reference_only": sorted(variants[0].keys() - variants[1].keys()),
                  "composed_only": sorted(variants[1].keys() - variants[0].keys()),
                  "reference_count": len(variants[0]), "composed_count": len(variants[1]),
                  "generated_count": len(variants[2]),
                  "generated_forwarders": sum(kind == "forwarder" for kind in variants[2].values()),
              }, "languages": {}}
    prefix = (FRAMEWORKS / f"{name}.framework").as_posix() + "/"
    result["composition_layers"] = dict(Counter(
        row["layer"] for path, row in composition.get("files", {}).items() if path.startswith(prefix)))
    for language in args.languages:
        left = headers.measure(args.clang, ref, rb, args.target, language,
                               modules=args.work / "modules/reference")
        right = headers.measure(args.clang, composed, cb, args.target, language,
                                modules=args.work / "modules/composed")
        raw = headers.measure(args.clang, composed, overlay, args.target, language, original=gb)
        changes = diff_rows(left, right, raw, raw_names, raw_words)
        result["languages"][language] = {"differences": changes,
            "counts": {side: len(item["rows"]) for side, item in zip(("reference", "composed", "generated"), (left, right, raw))},
            **{side: {k: v for k, v in item.items() if k != "rows"}
               for side, item in zip(("reference", "composed", "generated"), (left, right, raw))}}
        if name == "AppKit":
            result["languages"][language]["NSImage"] = {
                side: sum(row["kind"] == "selector" and key.startswith("NSImage ")
                          for key, row in item["rows"].items())
                for side, item in zip(("reference", "composed", "generated"), (left, right, raw))}
    architecture = args.target.partition("-")[0]
    linkage = [stubs.inventory(sdk, bundle, args.reader, architecture, providers)
               for sdk, bundle, providers in zip(roots, (rb, cb, gb), ({}, composition.get("providers", {}), {}))]
    result["linkage"] = {"differences": diff_rows(*linkage, set(), set(), stub=True),
        "counts": {side: len(item["rows"]) for side, item in zip(("reference", "composed", "generated"), linkage)},
        **{side: {k: v for k, v in item.items() if k != "rows"}
           for side, item in zip(("reference", "composed", "generated"), linkage)}}
    result["linkage"]["probes"] = {symbol: {
        "reference": stubs.probe(args.clang, ref, args.target, name, symbol),
        "composed": stubs.probe(args.clang, composed, args.target, name, symbol),
    } for framework, symbol in args.probes if framework == name}
    return result


def render_details(report):
    name = report["framework"]
    lines = [f"# {name}", "", "[Summary](../summary.md) · [Full differences and diagnostics]("
             f"{name}.json)", "", f"Composition layers: `{report['composition_layers']}`", "",
             f"Header paths: {report['headers']['reference_count']} reference, "
             f"{report['headers']['composed_count']} composed, {report['headers']['generated_count']} generated.", ""]
    for label, section in (*report["languages"].items(), ("Linker exports", report["linkage"])):
        lines.extend([f"## {label}", ""])
        for side in ("reference", "composed", "generated"):
            details = section[side]
            module = f", module {details['module']['status']}" if details.get("module") else ""
            lines.append(f"- {side}: {details['status']}{module}, {section['counts'][side]} observed entries.")
            if details.get("diagnostics"):
                lines.append(f"  First diagnostic: `{details['diagnostics'][0]}`")
            if details.get("unmeasured"):
                lines.append(f"  {len(details['unmeasured'])} supplemental headers unmeasured.")
            if details.get("unresolved"):
                lines.append(f"  {len(details['unresolved'])} unresolved providers or stub errors.")
        if "NSImage" in section:
            lines.extend(["", f"NSImage selectors: `{section['NSImage']}`."])
        if section.get("probes"):
            lines.extend(["", "Differential links:", ""])
            for symbol, sides in section["probes"].items():
                lines.append(f"- `{symbol}`: {sides['reference']['status']} on reference, "
                             f"{sides['composed']['status']} on composed.")
        reasons = Counter(row["reason"] for row in section["differences"])
        lines.append("")
        lines.extend(f"- {reason}: {count}" for reason, count in sorted(reasons.items()))
        examples = sorted(
            (row for row in section["differences"]
             if row["reason"].startswith(("generated declaration", "generated binding"))
             and row["reference"] is not None),
            key=lambda row: (not row["name"].startswith(("class ", "objc_class ")), row["name"]),
        )
        if examples:
            lines.extend(["", "Examples with generated evidence:", ""])
            lines.extend(f"- `{row['name']}` — {row['reason']}" for row in examples[:15])
        lines.append("")
    return "\n".join(lines)


def summary(args, roots, reports):
    text = ["# macOS public framework audit", "",
            f"SDK {sdk_version(roots[0])} · `{args.target}` · {len(reports)} public frameworks", "",
            f"Clang: {subprocess.check_output([args.clang, '--version'], text=True).splitlines()[0]}", "",
            "References are local comparison inputs. See [input identities](inputs.json).",
            "Each framework report links to its full JSON.",
            "A blocked or partial route limits what can be concluded from its missing declarations.",
            "Counts include declared properties and their selectors as separate entries.", "",
            "| Framework | Composed bundle | C | ObjC | ObjC++ | Matching generated declarations* | Generated text candidates* | Generated binding candidates |",
            "| --- | --- | --- | --- | --- | ---: | ---: | ---: |"]
    for report in reports:
        name = report["framework"]
        languages = report["languages"]
        statuses = [languages[lang]["composed"]["status"] if lang in languages else "—" for lang in LANGUAGES]
        header_gaps = {row["name"] for entry in languages.values() for row in entry["differences"]
                       if row["reason"] == "generated declaration missing from composition"}
        text_candidates = {row["name"] for entry in languages.values() for row in entry["differences"]
                           if row["reason"] == "generated declaration found in text; compile probe needed"}
        stub_gaps = sum(row["reason"] == "generated binding missing from composition"
                        for row in report["linkage"]["differences"])
        text.append(f"| [{name}](frameworks/{name}.md) | {'yes' if report['bundles'][1] else 'missing'} | "
                    f"{' | '.join(statuses)} | {len(header_gaps)} | {len(text_candidates - header_gaps)} | {stub_gaps} |")
    text.extend(["", "* Deduplicated across measured languages. Generated text candidates and",
                 "binding candidates need source and client probes before they can ship.", ""])
    return "\n".join(text)


def write_report(out, report):
    name = report["framework"]
    (out / f"{name}.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    (out / f"{name}.md").write_text(render_details(report))


def input_identity(sdk):
    metadata = {"path": str(sdk), "version": sdk_version(sdk)}
    for name in ("SDKSettings.json", "composition.json"):
        path = sdk / name
        if path.is_file():
            metadata[f"{name}_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    system = sdk / "System/Library/CoreServices/SystemVersion.plist"
    if system.is_file():
        metadata["build"] = plistlib.loads(system.read_bytes()).get("ProductBuildVersion")
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("reference-sdk", "composed-sdk", "generated-sdk", "llvm", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--framework", action="append", help="Repeat to select public frameworks")
    parser.add_argument("--language", action="append", choices=LANGUAGES)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--link-probe", action="append", default=[], metavar="FRAMEWORK=KIND NAME")
    args = parser.parse_args()
    args.output = args.output.resolve()
    args.languages = args.language or LANGUAGES
    args.clang = args.llvm.resolve() / "bin/clang"
    args.reader = args.llvm.resolve() / "bin/llvm-readtapi"
    args.probes = [item.split("=", 1) for item in args.link_probe]
    roots = tuple(p.resolve() for p in (args.reference_sdk, args.composed_sdk, args.generated_sdk))
    if args.jobs < 1 or not re.fullmatch(r"(?:arm64|x86_64)-apple-macos\d+(?:\.\d+){0,2}", args.target):
        parser.error("specify a positive job count and a macOS target with a deployment version")
    if any(len(pair) != 2 or not pair[0] or not pair[1] for pair in args.probes):
        parser.error("--link-probe requires FRAMEWORK=KIND NAME")
    if len({sdk_version(root) for root in roots}) != 1 or any(not (root / FRAMEWORKS).is_dir() for root in roots):
        parser.error("the three SDK trees must have the same version and a public framework directory")
    names = sorted(set(args.framework or bundles(roots[0])))
    if not names or set(names) - bundles(roots[0]):
        parser.error("select frameworks from the local reference SDK")
    if any(not tool.is_file() for tool in (args.clang, args.reader)):
        parser.error("--llvm must contain clang and llvm-readtapi")
    composition = json.loads((roots[1] / "composition.json").read_text())
    args.output.mkdir(parents=True, exist_ok=False)
    output = args.output / "frameworks"
    output.mkdir()
    inputs = {side: input_identity(root) for side, root in zip(("reference", "composed", "generated"), roots)}
    inputs["target"] = args.target
    (args.output / "inputs.json").write_text(json.dumps(inputs, indent=2, sort_keys=True) + "\n")
    reports = []
    with tempfile.TemporaryDirectory(prefix="framework-audit-work-") as work, ThreadPoolExecutor(max_workers=args.jobs) as pool:
        args.work = Path(work)
        for report in pool.map(lambda name: audit_one(name, args, roots, composition), names):
            reports.append(report)
            write_report(output, report)
            print(f"{len(reports)}/{len(names)} {report['framework']}", file=sys.stderr, flush=True)
    (args.output / "summary.md").write_text(summary(args, roots, reports))


if __name__ == "__main__":
    main()

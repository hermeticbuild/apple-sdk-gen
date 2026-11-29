"""Audit public framework headers and linker stubs in three macOS SDK trees."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess
import sys
import tempfile

from . import CLANG_ENV_IGNORED, headers, stubs
from .scope import valid_framework

FRAMEWORKS = Path("System/Library/Frameworks")
LANGUAGES = tuple(headers.LANGUAGES)
DEFAULT_LANGUAGES = ("c", "objective-c", "objective-c++")
LANGUAGE_LABELS = {"c": "C", "c++": "C++", "objective-c": "ObjC", "objective-c++": "ObjC++"}


def sdk_version(root):
    return json.loads((root / "SDKSettings.json").read_text())["Version"]


def bundles(sdk):
    return {p.stem for p in (sdk / FRAMEWORKS).glob("*.framework") if p.is_dir()}


def bundle_path(root, name):
    return root / FRAMEWORKS / "/Frameworks/".join(f"{part}.framework" for part in name.split("/"))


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
    overlay = Path(tempfile.mkdtemp(prefix="raw-", dir=work))
    path = bundle_path(overlay, framework)
    path.parent.mkdir(parents=True)
    path.symlink_to(bundle, target_is_directory=True)
    return path


def composition_layers(sdk, bundle, composition):
    prefixes = [bundle.relative_to(sdk)]
    canonical = bundle.resolve()
    if canonical.is_relative_to(sdk) and canonical != bundle:
        prefixes.append(canonical.relative_to(sdk))
    counts = Counter()
    for path, row in composition.get("files", {}).items():
        for prefix in prefixes:
            suffix = path.removeprefix(prefix.as_posix() + "/")
            if suffix != path and not any(part.endswith(".framework") for part in suffix.split("/")):
                counts[row["layer"]] += 1
                break
    return dict(counts)


def audit_one(name, args, roots, composition):
    ref, composed, generated = roots
    rb, cb, gb = (bundle_path(root, name) for root in roots)
    nested = "/" in name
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
    result["composition_layers"] = composition_layers(composed, cb, composition)
    for language in args.languages:
        left = headers.measure(args.clang, ref, rb, args.target, language,
                               modules=args.work / "modules/reference", nested=nested)
        right = headers.measure(args.clang, composed, cb, args.target, language,
                                modules=args.work / "modules/composed", nested=nested)
        raw = headers.measure(args.clang, composed, overlay, args.target, language, original=gb, nested=nested)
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
        "reference": stubs.probe(args.clang, ref, args.target, rb, symbol, nested=nested),
        "composed": stubs.probe(args.clang, composed, args.target, cb, symbol, nested=nested),
    } for framework, symbol in args.probes if framework == name}
    return result


def render_details(report):
    name = report["framework"]
    summary_link = "../" * (name.count("/") + 1) + "summary.md"
    lines = [f"# {name}", "", f"[Summary]({summary_link}) · [Full differences and diagnostics]("
             f"{Path(name).name}.json)", "", f"Composition layers: `{report['composition_layers']}`", "",
             f"Header paths: {report['headers']['reference_count']} reference, "
             f"{report['headers']['composed_count']} composed, {report['headers']['generated_count']} generated.", ""]
    for label, section in (*report["languages"].items(), ("Linker exports", report["linkage"])):
        lines.extend([f"## {label}", ""])
        for side in ("reference", "composed", "generated"):
            details = section[side]
            module = f", module {details['module']['status']}" if details.get("module") else ""
            lines.append(f"- {side}: {details['status']}{module}, {section['counts'][side]} observed entries.")
            if details.get("route"):
                lines.append(f"  Route: `{details['route']}`.")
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
    languages = [language for language in LANGUAGES if language in args.languages]
    columns = " | ".join(LANGUAGE_LABELS[language] for language in languages)
    separators = " | ".join("---" for _ in languages)
    text = ["# macOS public framework audit", "",
            f"SDK {sdk_version(roots[0])} · `{args.target}` · {len(reports)} public frameworks", "",
            f"Clang: {subprocess.check_output([args.clang, '--version'], text=True).splitlines()[0]}", "",
            "References are local comparison inputs. See [input identities](inputs.json).",
            "Each framework report links to its full JSON.",
            "A blocked or partial route limits what can be concluded from its missing declarations.",
            "Counts include declared properties and their selectors as separate entries.", "",
            f"| Framework | Composed bundle | {columns} | Matching generated declarations* | Generated text candidates* | Generated binding candidates |",
            f"| --- | --- | {separators} | ---: | ---: | ---: |"]
    for report in reports:
        name = report["framework"]
        inventory = report["languages"]
        statuses = [inventory[lang]["composed"]["status"] for lang in languages]
        header_gaps = {row["name"] for entry in inventory.values() for row in entry["differences"]
                       if row["reason"] == "generated declaration missing from composition"}
        text_candidates = {row["name"] for entry in inventory.values() for row in entry["differences"]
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
    report_path = out / name
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.with_name(report_path.name + ".json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    report_path.with_name(report_path.name + ".md").write_text(render_details(report))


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
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--framework", action="append", help="Repeat to select public frameworks (Parent/Child for nested bundles)")
    selection.add_argument("--scope", type=Path, help="audit the public frameworks named in a receipt-derived scope JSON")
    parser.add_argument("--language", action="append", choices=LANGUAGES)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--link-probe", action="append", default=[], metavar="FRAMEWORK=KIND NAME")
    args = parser.parse_args()
    for name in CLANG_ENV_IGNORED:
        os.environ.pop(name, None)
    args.output = args.output.resolve()
    args.languages = tuple(dict.fromkeys(args.language or DEFAULT_LANGUAGES))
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
    scope = None
    if args.scope:
        try:
            scope = json.loads(args.scope.read_text())
            names = [item["name"] for item in scope["frameworks"]]
        except (OSError, KeyError, TypeError, ValueError) as exc:
            parser.error(f"invalid --scope {args.scope}: {exc}")
    else:
        names = args.framework or bundles(roots[0])
    if not names or not all(valid_framework(name) for name in names):
        parser.error("specify at least one valid public framework name")
    names = sorted(set(names))
    missing = [name for name in names if not bundle_path(roots[0], name).is_dir()]
    if missing:
        parser.error(f"public frameworks absent from the local reference SDK: {', '.join(missing)}")
    if any(not tool.is_file() for tool in (args.clang, args.reader)):
        parser.error("--llvm must contain clang and llvm-readtapi")
    receipt = roots[1] / "composition.json"
    if receipt.is_file():
        composition = json.loads(receipt.read_text())
    elif roots[0] == roots[1]:
        composition = {}  # A reference-against-itself control has no composition step.
    else:
        parser.error(f"composed SDK lacks its composition receipt: {receipt}")
    args.output.mkdir(parents=True, exist_ok=False)
    output = args.output / "frameworks"
    output.mkdir()
    inputs = {side: input_identity(root) for side, root in zip(("reference", "composed", "generated"), roots)}
    inputs["target"] = args.target
    (args.output / "inputs.json").write_text(json.dumps(inputs, indent=2, sort_keys=True) + "\n")
    if scope is not None:
        (args.output / "scope.json").write_text(json.dumps(scope, indent=2, sort_keys=True) + "\n")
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

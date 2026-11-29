"""Summarize scoped framework inventory coverage and client-check results."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
from urllib.parse import quote

from .headers import LANGUAGES


COMPLETE = {"ok", "missing", "missing stub"}
CHECK_STATUSES = ("pass", "confirmed_gap", "unmeasured")
LANGUAGE_LABELS = {"c": "C", "c++": "C++", "objective-c": "Objective-C", "objective-c++": "Objective-C++"}
ROUTE_KINDS = ("header", "module")
REPLAY_COUNTS = ("reference_pass", "composed_pass", "confirmed_gaps", "reference_declined",
                 "reference_unmeasured", "composed_unmeasured")
SDK_SIDES = ("reference", "composed", "generated")
PROFILE_KEYS = ("language", "mode", "standard", "target", "clang")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sdk_identities(inputs):
    return {side: {key: value for key, value in inputs[side].items()
                   if value is not None and (key in {"version", "build"} or key.endswith("_sha256"))}
            for side in SDK_SIDES if side in inputs}


def inventory_target(root, inputs):
    if "target" in inputs:
        return inputs["target"]
    # Older reports record the target in the SDK line of the summary.
    summary = root / "summary.md"
    match = re.search(r"^SDK [^\n]+ · `([^`]+)` · \d+ public frameworks$",
                      summary.read_text(encoding="utf-8"), re.MULTILINE) if summary.is_file() else None
    return match[1] if match else None


def verify_inputs(path, expected, target, receipt, receipt_target, *, source="inventory"):
    if target and receipt_target and target.split("-", 1)[0] != receipt_target.split("-", 1)[0]:
        raise ValueError(f"{path}: target architecture mismatch ({receipt_target} versus {source} {target})")
    checked = set()
    for side, fields in sdk_identities(receipt).items():
        inventory = expected.get(side, {})
        for field in sorted(fields.keys() & inventory.keys()):
            if fields[field] != inventory[field]:
                raise ValueError(f"{path}: {side} {field} does not match {source}")
            checked.add(side)
    return checked


def route_metadata(root):
    if root is not None and root.name == "frameworks":
        path = root.parent / "inputs.json"
        if path.is_file():
            return path, read_json(path)
    return None, {}


def verify_route_inputs(path, inputs, target, metadata):
    route_target = metadata.get("target")
    checked = verify_inputs(path, inputs, target, metadata.get("sdks") or {}, route_target)
    if not route_target or not {"reference", "composed"} <= checked:
        raise ValueError(f"{path}: route evidence needs a target and comparable reference and composed SDK identities")


def coverage(reference, composed, reference_total=None, matching=None):
    if reference not in COMPLETE and not reference_total:
        reference_total = None
        matching = None
    if composed not in COMPLETE and composed != "partial" and matching == 0:
        matching = None
    status = "measured" if reference in COMPLETE and composed in COMPLETE else "lower bound"
    if matching is None:
        status = "unmeasured"
    return {"reference_status": reference, "composed_status": composed,
            "status": status, "reference_observed": reference_total, "matching_observed": matching}


def count_entries(section, *, details=False):
    if section is None:
        count = coverage("not measured", "not measured")
        if details:
            count["matching_details_observed"] = None
        return count
    reference = section["counts"]["reference"]
    # The inventory omits identical pairs. Only differences with a reference row
    # can remove identities or matching details from the reference total.
    absent = sum(row["reference"] is not None and row["composed"] is None
                 for row in section["differences"])
    count = coverage(section["reference"]["status"], section["composed"]["status"],
                     reference, reference - absent)
    if details:
        changed = sum(row["reference"] is not None and row["composed"] is not None
                      for row in section["differences"])
        matching = count["matching_observed"]
        count["matching_details_observed"] = None if matching is None else matching - changed
    return count


def count_headers(report):
    if report is None:
        return coverage("not measured", "not measured")
    headers = report["headers"]
    reference, composed, _ = report["bundles"]
    total = headers["reference_count"]
    return coverage("ok" if reference else "missing", "ok" if composed else "missing",
                    total, total - len(headers["reference_only"]))


def record_replay(counts, status, reference):
    if reference == "pass":
        counts["reference_pass"] += 1
        counts[{"pass": "composed_pass", "confirmed_gap": "confirmed_gaps",
                "unmeasured": "composed_unmeasured"}[status]] += 1
    elif reference in {"fail", "compile_error"}:
        counts["reference_declined"] += 1
    else:
        counts["reference_unmeasured"] += 1


def count_checks(root, name, inputs, target):
    receipts, results = [], {}
    profiles = {}
    directory = root / name if root is not None else None
    if directory is not None:
        paths = sorted(directory.glob("*/checks.json"))
        primary = directory / "checks.json"
        if primary.is_file():
            paths.insert(0, primary)
        for path in paths:
            report = read_json(path)
            if report["framework"] != name:
                if path == primary:
                    raise ValueError(f"framework in {path} does not match {name}")
                continue  # A nested framework may keep its primary receipt here.
            profile = report.get("profile") or {}
            verify_inputs(path, inputs, target, report.get("inputs", {}), profile.get("target"))
            profile_key = json.dumps(profile, sort_keys=True)
            shown_profile = {key: profile[key] for key in PROFILE_KEYS if profile.get(key)}
            profiles[profile_key] = shown_profile
            unsupported = report.get("coverage", {}).get("unsupported_declarations", {})
            receipts.append((path, shown_profile, unsupported))
            for row in report["results"]:
                if row["status"] not in CHECK_STATUSES:
                    raise ValueError(f"unknown client check status in {path}: {row['status']}")
                key = (profile_key, row["id"])
                route = row.get("route", report.get("route"))
                previous, previous_route, previous_path = results.setdefault(key, (row, route, path))
                if previous != row or previous_route != route:
                    raise ValueError(f"{path}: duplicate client check ID {row['id']!r} differs from {previous_path}")
    routes, operations, by_operation = Counter(), Counter(), {}
    for row, _, _ in results.values():
        operation, status = row["operation"], row["status"]
        reference = row.get("outcomes", {}).get("reference")
        if reference is None and status in {"pass", "confirmed_gap"}:
            reference = "pass"  # These results require a reference pass.
        if operation == "import":
            routes[status] += 1
        else:
            operations[status] += 1
            record_replay(by_operation.setdefault(operation, Counter()), status, reference)
    return {"receipt_count": len(receipts),
            "profiles": [profile for _, profile in sorted(profiles.items())],
            "unsupported_declarations_by_receipt": sorted(
                ({"profile": profile, "counts": unsupported} for _, profile, unsupported in receipts if unsupported),
                key=lambda receipt: json.dumps(receipt, sort_keys=True)),
            "has_semantic_evidence": bool(operations["pass"] or operations["confirmed_gap"]),
            "routes": {status: routes[status] for status in CHECK_STATUSES},
            "operations": {status: operations[status] for status in CHECK_STATUSES},
            "by_operation": {name: {field: counts[field] for field in REPLAY_COUNTS}
                             for name, counts in by_operation.items()}}, receipts


def count_routes(root, name, inputs, target, metadata):
    path = Path(name) / "routes.json"
    if root is None or not (root / path).is_file():
        return {"evidence": None, **dict.fromkeys(ROUTE_KINDS)}
    receipt = read_json(root / path)
    if receipt["framework"] != name:
        raise ValueError(f"framework in {root / path} does not match {name}")
    for key in ("target", "language"):
        if key in receipt and key in metadata and receipt[key] != metadata[key]:
            raise ValueError(f"{root / path}: {key} does not match route run metadata")
    if "sdks" in receipt or "target" in receipt or not metadata:
        verify_route_inputs(root / path, inputs, target, receipt)
        if metadata:
            verify_inputs(root / path, sdk_identities(metadata["sdks"]), metadata["target"],
                          receipt["sdks"], receipt["target"], source="route run metadata")
    profile = {key: receipt.get(key, metadata.get(key)) for key in ("language", "target")}
    totals = {kind: Counter() for kind in ROUTE_KINDS}
    for row in receipt["results"]:
        counts = totals[row["kind"]]
        reference, composed = (row["outcomes"][side] for side in ("reference", "composed"))
        status = row["status"]
        if (status, composed) not in {("pass", "pass"), ("confirmed_gap", "fail")}:
            status = "unmeasured"
        record_replay(counts, status, reference)
    return {"evidence": path.as_posix(), "profile": {key: value for key, value in profile.items() if value},
            **{kind: {field: counts[field] for field in REPLAY_COUNTS} for kind, counts in totals.items()}}


def count_framework(inventory, name):
    path = Path("frameworks") / f"{name}.json"
    report = read_json(inventory / path) if (inventory / path).is_file() else None
    if report is not None and report["framework"] != name:
        raise ValueError(f"framework in {inventory / path} does not match {name}")
    languages = {} if report is None else report["languages"]
    linkage = None if report is None else report["linkage"]
    return {"framework": name, "inventory_evidence": path.as_posix() if report is not None else None,
            "headers": count_headers(report), "bindings": count_entries(linkage),
            "declarations": {lang: count_entries(languages.get(lang), details=True) for lang in LANGUAGES}}


def render_count(count):
    reference, matching = count["reference_observed"], count["matching_observed"]
    ref_status, comp_status = count["reference_status"], count["composed_status"]
    if ref_status == comp_status == "not measured":
        return "—"
    if reference is None:
        value = "—"
    elif matching is None:
        value = f"— / {reference}"
    elif reference == 0:
        value = "no reference entries"
    else:
        value = f"{matching}/{reference}"
        if count["status"] == "lower bound":
            value += " observed"
    notes = [f"{side} {status}" for side, status in (("reference", ref_status), ("composed", comp_status))
             if status != "ok"]
    if reference and count.get("matching_details_observed") is not None:
        notes.insert(0, f"{count['matching_details_observed']} same details")
    return f"{value} ({', '.join(notes)})" if notes else value


def link(label, path, output):
    return f"[{label}]({quote(os.path.relpath(path, output))})"


def profile_label(label, profile):
    parts = [profile[key] for key in ("language", "mode", "standard", "target") if key in profile]
    return f"{label} ({', '.join(parts)})" if parts else label


def render_checks(checks, field):
    if not checks["receipt_count"]:
        return "no receipt"
    counts = checks[field]
    if not sum(counts.values()):
        return "no semantic checks" if field == "operations" else "no route checks"
    result = f"{counts['pass']} pass, {counts['confirmed_gap']} gaps, {counts['unmeasured']} unmeasured"
    if len(checks["profiles"]) > 1:
        result += " (pooled profiles)"
    if field == "operations" and not checks["has_semantic_evidence"]:
        result += " (no semantic evidence)"
    return result


def render_replays(counts):
    if counts is None:
        return "no receipt"
    if not sum(counts.values()):
        return "no candidates"
    reference = counts["reference_pass"]
    if reference:
        result = f"{counts['composed_pass']}/{reference}"
        if counts["composed_unmeasured"] or counts["reference_unmeasured"]:
            result += " observed"
    else:
        result = "—" if counts["reference_unmeasured"] else "no reference passes"
    notes = [("confirmed_gaps", "gaps"), ("reference_declined", "reference declined"),
             ("reference_unmeasured", "reference unmeasured"), ("composed_unmeasured", "composed unmeasured")]
    parts = [f"{counts[field]} {label}" for field, label in notes if counts[field]]
    return f"{result} ({', '.join(parts)})" if parts else result


def render_report(frameworks, scope, jobs, inventory, routes, receipt_paths, output):
    columns = ["Framework", "Header paths", *(LANGUAGE_LABELS[lang] for lang in LANGUAGES), "Binding names",
               "Header routes", "Module routes", "Client imports", "Semantic checks", "Evidence"]
    incomplete = [f"{status.capitalize()} jobs — " + (", ".join(f"`{name}`" for name, outcome in sorted(jobs.items())
                                                                 if outcome == status) or "none")
                  for status in ("partial", "pending")]
    lines = ["# Scoped framework counts", "",
             f"{link('Scope', scope, output)} · {link('Broad inventory', inventory, output)}", "",
             " · ".join(incomplete) if jobs else "The scope records no job statuses.", "",
             "Each x/y compares composed entries with the reference entries observed in that inventory.",
             "`observed` marks a lower bound on matches when either side is incomplete. A partial",
             "reference denominator is also a lower bound. `—` marks unavailable measurements.",
             "Same details means the extracted declaration rows agree. Binding names include the",
             "effective exports and reexports recorded by the stub scanner. Use the inventory evidence",
             "to inspect differences and the client-check evidence for confirmed gaps in exercised routes",
             "and operations.", "",
             "Standalone header and module route denominators count routes that passed on the reference SDK.", "",
             "Unsupported declaration counts come from individual client receipts and can overlap across routes.", "",
             "| " + " | ".join(columns) + " |", "| " + " | ".join(["---"] * len(columns)) + " |"]
    for row in frameworks:
        evidence = []
        if row["inventory_evidence"] is not None:
            evidence.append(link("inventory", inventory / row["inventory_evidence"], output))
        route_checks = row["public_routes"]
        if route_checks["evidence"] is not None:
            label = profile_label("routes", route_checks["profile"])
            evidence.append(link(label, routes / route_checks["evidence"], output))
        receipt = row["client_checks"]
        for i, (path, profile, unsupported) in enumerate(receipt_paths[row["framework"]], 1):
            label = profile_label(f"checks {i}", profile)
            if unsupported:
                label += f" · {sum(unsupported.values())} unsupported"
            evidence.append(link(label, path, output))
        cells = [row["framework"], render_count(row["headers"]),
                 *(render_count(row["declarations"][lang]) for lang in LANGUAGES),
                 render_count(row["bindings"]), *(render_replays(route_checks[kind]) for kind in ROUTE_KINDS),
                 render_checks(receipt, "routes"),
                 render_checks(receipt, "operations"), " · ".join(evidence) or "—"]
        lines.append("| " + " | ".join(cells) + " |")
    if any(row["client_checks"]["by_operation"] for row in frameworks):
        lines.extend(["", "## Semantic client operations", "",
                      "Each denominator counts clients that passed on the reference SDK.", "",
                      "| Framework | Operation | Composed/reference |", "| --- | --- | --- |"])
        for row in frameworks:
            checks = row["client_checks"]
            pooled = " (pooled profiles)" if len(checks["profiles"]) > 1 else ""
            for name, counts in sorted(checks["by_operation"].items()):
                lines.append(f"| {row['framework']} | {name} | {render_replays(counts)}{pooled} |")
    return "\n".join([*lines, ""])


def framework_names(scope):
    names = set()
    for row in scope["frameworks"]:
        name = row["name"]
        path = Path(name)
        if not name or path.is_absolute() or path.as_posix() != name or ".." in path.parts or not path.parts:
            raise ValueError(f"invalid framework name: {name!r}")
        names.add(name)
    return sorted(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("inventory", "scope", "output"):
        parser.add_argument(f"--{flag}", type=Path, required=True)
    parser.add_argument("--routes", type=Path)
    parser.add_argument("--checks", type=Path)
    args = parser.parse_args()
    if not (args.inventory / "frameworks").is_dir():
        parser.error("--inventory must contain the framework inventory directory")
    if args.checks is not None and not args.checks.is_dir():
        parser.error("--checks must be a directory containing client-check receipts")
    if args.routes is not None and not args.routes.is_dir():
        parser.error("--routes must be a directory containing standalone route receipts")
    try:
        metadata = read_json(args.inventory / "inputs.json")
        inputs = sdk_identities(metadata)
        target = inventory_target(args.inventory, metadata)
        route_path, route_inputs = route_metadata(args.routes)
        if route_path is not None:
            verify_route_inputs(route_path, inputs, target, route_inputs)
        scope = read_json(args.scope)
        jobs = {name: job["status"] for name, job in (scope.get("jobs") or {}).items()}
        frameworks, receipt_paths = [], {}
        for name in framework_names(scope):
            row = count_framework(args.inventory, name)
            row["public_routes"] = count_routes(args.routes, name, inputs, target, route_inputs)
            row["client_checks"], receipt_paths[name] = count_checks(args.checks, name, inputs, target)
            frameworks.append(row)
        report = {"schema_version": 1, "sdk_identities": inputs, "inventory_target": target,
                  "scope_jobs": jobs, "frameworks": frameworks}
        markdown = render_report(frameworks, args.scope, jobs, args.inventory, args.routes, receipt_paths, args.output)
        args.output.mkdir(parents=True, exist_ok=False)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    (args.output / "counts.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (args.output / "counts.md").write_text(markdown, encoding="utf-8")


if __name__ == "__main__":
    main()

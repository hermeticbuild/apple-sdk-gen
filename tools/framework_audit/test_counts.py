import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def section(reference, composed, *differences, reference_status="ok", composed_status="ok"):
    return {"counts": {"reference": reference, "composed": composed},
            "reference": {"status": reference_status}, "composed": {"status": composed_status},
            "differences": [{"name": name, "reference": left, "composed": right}
                            for name, left, right in differences]}


class CountReportTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        (self.root / "inventory/frameworks").mkdir(parents=True)
        self.write("inventory/inputs.json", {"target": "arm64-apple-macos15.0",
            "reference": {"version": "26.5", "build": "25F70", "path": str(self.root)},
            "composed": {"version": "26.5", "composition.json_sha256": "original"}})

    def write(self, path, data):
        path = self.root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")

    def inventory(self, name, *, languages, linkage=None):
        self.write(f"inventory/frameworks/{name}.json", {
            "framework": name, "bundles": [True, True, True],
            "headers": {"reference_count": 2, "reference_only": ["Detail.h"],
                        "composed_count": 2, "composed_only": ["Other.h"]},
            "languages": languages,
            "linkage": linkage or section(0, 0, reference_status="missing stub", composed_status="missing stub"),
        })

    def checks(self, name, path, *results, profile=None, inputs=None):
        self.write(path, {"framework": name, "profile": profile or {"language": "objective-c"},
                          "inputs": inputs or {},
                          "results": [{"id": id_, "operation": operation, "status": status,
                                       "outcomes": {"reference": reference}}
                                      for id_, operation, status, reference in results]})

    def invoke_counts(self, *names, checks=False, routes=False, route_root="routes", jobs=None):
        self.write("scope.json", {"jobs": jobs or {}, "frameworks": [{"name": name} for name in names]})
        command = [sys.executable, "-m", "tools.framework_audit.counts",
                   "--inventory", self.root / "inventory", "--scope", self.root / "scope.json",
                   "--output", self.root / "output"]
        if checks:
            command.extend(["--checks", self.root / "checks"])
        if routes:
            command.extend(["--routes", self.root / route_root])
        return subprocess.run(command, text=True, capture_output=True)

    def run_counts(self, *names, **kwargs):
        result = self.invoke_counts(*names, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        encoded = (self.root / "output/counts.json").read_text(encoding="utf-8")
        self.assertNotIn(str(self.root), encoded)
        markdown = (self.root / "output/counts.md").read_text(encoding="utf-8")
        return json.loads(encoded)["frameworks"], markdown

    def test_counts_reference_intersection_and_changed_details_separately(self):
        self.inventory("Example", languages={"c": section(3, 3,
            ("added", None, {"type": "int"}),
            ("missing", {"type": "int"}, None),
            ("changed", {"type": "int"}, {"type": "short"}),
        )}, linkage=section(2, 2,
            ("global _missing", [{"role": "export"}], None),
            ("global _bind", [{"role": "export"}], [{"role": "reexport"}]),
            ("global _added", None, [{"role": "export"}]),
        ))
        (row,), markdown = self.run_counts("Example")

        c = row["declarations"]["c"]
        self.assertEqual((c["matching_observed"], c["reference_observed"], c["matching_details_observed"]),
                         (2, 3, 1))
        self.assertEqual(row["headers"]["matching_observed"], 1)
        self.assertEqual(row["bindings"]["matching_observed"], 1)
        self.assertEqual(row["declarations"]["objective-c"]["status"], "unmeasured")
        self.assertIn("| Example | 1/2 | 2/3 (1 same details) |", markdown)

    def test_blocked_composed_and_partial_reference_keep_denominators_visible(self):
        self.inventory("Example", languages={
            "c": section(1, 0, ("missing", {"type": "int"}, None), composed_status="blocked"),
            "objective-c": section(0, 0, reference_status="blocked", composed_status="blocked"),
            "objective-c++": section(1, 1, reference_status="partial"),
        })
        (row,), markdown = self.run_counts("Example")

        c, objc, objcpp = (row["declarations"][lang] for lang in ("c", "objective-c", "objective-c++"))
        self.assertEqual((c["status"], c["reference_observed"], c["matching_observed"]), ("unmeasured", 1, None))
        self.assertEqual((objc["reference_observed"], objc["matching_observed"]), (None, None))
        self.assertEqual((objcpp["status"], objcpp["reference_observed"], objcpp["matching_observed"]),
                         ("lower bound", 1, 1))
        self.assertIn("— / 1 (composed blocked)", markdown)
        self.assertIn("1/1 observed (1 same details, reference partial)", markdown)
        self.assertNotIn("0/0", markdown)

    def test_nested_receipts_keep_route_and_semantic_evidence_separate(self):
        name = "CoreServices/FSEvents"
        self.inventory(name, languages={"c": section(2, 2)})
        self.checks("CoreServices", "checks/CoreServices/checks.json", ("import", "import", "pass", "pass"))
        self.checks(name, "checks/CoreServices/FSEvents/checks.json", ("import", "import", "pass", "pass"))
        self.checks(name, "checks/CoreServices/FSEvents/run.Pq3vT5/checks.json",
                    ("import", "import", "pass", "pass"), ("type", "complete-type", "pass", "pass"),
                    ("enum", "enum-value", "confirmed_gap", "pass"),
                    ("value", "enum-value", "unmeasured", "no_reference_value"),
                    ("layout", "layout", "unmeasured", "pass"))
        (parent, nested), markdown = self.run_counts(name, "CoreServices", checks=True)

        self.assertIsNone(parent["inventory_evidence"])
        self.assertFalse(parent["client_checks"]["has_semantic_evidence"])
        self.assertEqual(parent["client_checks"]["receipt_count"], 1)
        self.assertEqual(nested["inventory_evidence"], "frameworks/CoreServices/FSEvents.json")
        checks = nested["client_checks"]
        self.assertEqual(checks["receipt_count"], 2)
        self.assertEqual(checks["routes"], {"pass": 1, "confirmed_gap": 0, "unmeasured": 0})
        self.assertEqual(checks["operations"], {"pass": 1, "confirmed_gap": 1, "unmeasured": 2})
        self.assertEqual(checks["by_operation"]["enum-value"],
                         {"reference_pass": 1, "composed_pass": 0, "confirmed_gaps": 1,
                          "reference_declined": 0, "reference_unmeasured": 1, "composed_unmeasured": 0})
        self.assertEqual(checks["by_operation"]["layout"]["composed_unmeasured"], 1)
        self.assertTrue(checks["has_semantic_evidence"])
        self.assertIn("no semantic checks", markdown)
        self.assertIn("| CoreServices/FSEvents | enum-value | 0/1 observed", markdown)
        self.assertIn("../checks/CoreServices/FSEvents/run.Pq3vT5/checks.json", markdown)
        self.assertNotIn("run.Pq3vT5", (self.root / "output/counts.json").read_text())

    def test_standalone_routes_use_reference_passes_as_denominators(self):
        candidates = [
            ("Public.h", "header", "pass", "pass", "pass"),
            ("Detail.h", "header", "confirmed_gap", "pass", "fail"),
            ("Unused.h", "header", "unmeasured", "fail", "pass"),
            ("Blocked.h", "header", "unmeasured", "unmeasured", "unmeasured"),
            ("Example.Submodule", "module", "unmeasured", "pass", "unmeasured"),
        ]
        self.write("routes/Example/routes.json", {"framework": "Example", "target": "arm64-apple-macos15.0",
            "sdks": {"reference": {"version": "26.5"}, "composed": {"version": "26.5"}}, "results": [
            {"id": route, "kind": kind, "status": status, "outcomes": {"reference": ref, "composed": comp}}
            for route, kind, status, ref, comp in candidates
        ]})
        (row,), markdown = self.run_counts("Example", routes=True)

        routes = row["public_routes"]
        self.assertEqual(routes["header"], {"reference_pass": 2, "composed_pass": 1, "confirmed_gaps": 1,
                                           "reference_declined": 1, "reference_unmeasured": 1,
                                           "composed_unmeasured": 0})
        self.assertEqual(routes["module"]["composed_unmeasured"], 1)
        self.assertEqual(row["client_checks"]["routes"]["pass"], 0)
        self.assertIn("1/2 observed (1 gaps, 1 reference declined, 1 reference unmeasured)", markdown)
        self.assertIn("../routes/Example/routes.json", markdown)

    def test_rejects_checks_with_a_different_composition_digest(self):
        self.checks("Example", "checks/Example/checks.json", ("import", "import", "pass", "pass"),
                    inputs={"composed": {"version": "26.5", "composition.json_sha256": "different"}})
        result = self.invoke_counts("Example", checks=True)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("composed composition.json_sha256 does not match inventory", result.stderr)
        self.assertFalse((self.root / "output").exists())

    def test_rejects_route_metadata_with_a_different_architecture(self):
        self.write("routes/inputs.json", {"target": "x86_64-apple-macos15.0",
                                         "sdks": {"reference": {"version": "26.5"}}})
        self.write("routes/frameworks/Example/routes.json", {"framework": "Example", "results": []})
        result = self.invoke_counts("Example", routes=True, route_root="routes/frameworks")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("target architecture mismatch (x86_64-apple-macos15.0 versus inventory arm64", result.stderr)

    def test_rejects_loose_route_receipts_without_sdk_identity(self):
        self.write("routes/Example/routes.json", {"framework": "Example", "results": []})
        result = self.invoke_counts("Example", routes=True)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("route evidence needs a target and comparable reference and composed SDK identities", result.stderr)

    def test_rejects_embedded_route_receipt_from_a_different_run(self):
        self.write("routes/inputs.json", {"target": "arm64-apple-macos15.0", "sdks": {
            "reference": {"version": "26.5"}, "composed": {"version": "26.5", "build": "build-A"}}})
        self.write("routes/frameworks/Example/routes.json", {"framework": "Example", "results": [],
            "target": "arm64-apple-macos15.0", "sdks": {
                "reference": {"version": "26.5"}, "composed": {"version": "26.5", "build": "build-B"}}})
        result = self.invoke_counts("Example", routes=True, route_root="routes/frameworks")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("composed build does not match route run metadata", result.stderr)

    def test_rejects_a_duplicate_client_id_with_different_candidate_evidence(self):
        row = {"id": "layout", "operation": "layout", "status": "unmeasured",
               "outcomes": {"reference": "pass", "composed": "tool_failure"}}
        self.write("checks/Example/checks.json", {"framework": "Example", "results": [row]})
        row["outcomes"]["composed"] = "blocked_import"
        self.write("checks/Example/second/checks.json", {"framework": "Example", "results": [row]})
        result = self.invoke_counts("Example", checks=True)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate client check ID 'layout' differs from", result.stderr)

    def test_reuses_a_client_id_across_distinct_labeled_profiles(self):
        result = ("type", "complete-type", "pass", "pass")
        self.checks("Example", "checks/Example/checks.json", result,
                    profile={"language": "c", "target": "arm64-apple-macos15.0"})
        self.checks("Example", "checks/Example/second/checks.json", result,
                    profile={"language": "c", "target": "arm64-apple-macos16.0"},
                    inputs={"reference": {"build": "25F70"}})
        (row,), markdown = self.run_counts("Example", checks=True)

        self.assertEqual(row["client_checks"]["operations"]["pass"], 2)
        self.assertIn("checks 1 (c, arm64-apple-macos15.0)", markdown)
        self.assertIn("checks 2 (c, arm64-apple-macos16.0)", markdown)
        self.assertIn("| Example | complete-type | 2/2 (pooled profiles) |", markdown)

    def test_reports_scope_gaps_and_unsupported_declarations(self):
        self.write("checks/Example/checks.json", {"framework": "Example", "results": [],
            "coverage": {"unsupported_declarations": {"method": 17, "property": 6}}})
        (row,), markdown = self.run_counts("Example", checks=True,
            jobs={"release": {"status": "partial"}, "consumer": {"status": "pending"}})

        output = json.loads((self.root / "output/counts.json").read_text())
        self.assertEqual(output["scope_jobs"], {"release": "partial", "consumer": "pending"})
        self.assertEqual(row["client_checks"]["unsupported_declarations_by_receipt"],
                         [{"profile": {}, "counts": {"method": 17, "property": 6}}])
        self.assertIn("Partial jobs — `release` · Pending jobs — `consumer`", markdown)
        self.assertIn("checks 1 · 23 unsupported", markdown)


if __name__ == "__main__":
    unittest.main()

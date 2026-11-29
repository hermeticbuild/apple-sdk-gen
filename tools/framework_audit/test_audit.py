from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest

from .__main__ import bundle_path, composition_layers, diff_rows, raw_overlay
from .headers import AST, path_owner
from .scope import build


class HeaderInventoryTests(unittest.TestCase):
    def test_macro_expansion_location_still_attributes_enum_and_class_to_the_public_header(self):
        owner = "/sdk/AppKit.framework/"
        ast = AST(lambda path: path[len(owner):] if path.startswith(owner) else None)
        for line in [
            "|-EnumDecl 0x1 </sdk/CF.h:10:1, /sdk/AppKit.framework/NSImage.h:22:1> col:22 Mode 'int'",
            "| |-EnumConstantDecl 0x2 <line:23:5, col:12> col:5 First 'int'",
            "| | `-ConstantExpr 0x3 <col:12> 'int'",
            "| |   `-value: Int 5",
            "| `-EnumConstantDecl 0x4 <line:24:5> col:5 Second 'int'",
            "|-ObjCInterfaceDecl 0x5 <line:40:1, line:43:2> line:40:12 NSImage",
            "| |-AvailabilityAttr 0x6 </sdk/Availability.h:1:1> macos 10.5 0 0",
            "| `-ObjCMethodDecl 0x7 <line:42:1, col:20> col:1 - isTemplate 'BOOL':'bool'",
        ]:
            ast.line(line)
        self.assertEqual([x["value"] for x in ast.rows["EnumDecl Mode"]["cases"]], [5, 6])
        self.assertEqual(ast.rows["class NSImage"]["header"], "NSImage.h")
        self.assertIn("NSImage -isTemplate", ast.rows)

class NestedBundleTests(unittest.TestCase):
    def test_parent_and_nested_raw_overlays_are_isolated(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            parent = bundle_path(root, "Parent")
            child = bundle_path(root, "Parent/Leaf")
            child.mkdir(parents=True)
            with ThreadPoolExecutor(2) as pool:
                parent_overlay = pool.submit(raw_overlay, root, "Parent", parent)
                child_overlay = pool.submit(raw_overlay, root, "Parent/Leaf", child)
                parent_link, child_link = parent_overlay.result(), child_overlay.result()
            self.assertEqual(child_link.resolve(), child)
            self.assertEqual(parent_link.resolve(), parent)
            self.assertEqual(child_link.parent.parent.name, "Parent.framework")
            self.assertFalse(child_link.parent.parent.is_symlink())
            self.assertNotEqual(parent_link.parent, child_link.parent.parent.parent)

    def test_parent_does_not_own_nested_headers_or_composition_layers(self):
        with tempfile.TemporaryDirectory() as directory:
            sdk = Path(directory).resolve()
            parent = bundle_path(sdk, "Parent")
            framework_directory = parent / "Versions/A/Frameworks"
            nested = framework_directory / "Leaf.framework"
            nested_header = nested / "Headers/Leaf.h"
            nested_header.parent.mkdir(parents=True)
            parent_header = parent / "Headers/Parent.h"
            parent_header.parent.mkdir()
            (parent / "Frameworks").symlink_to("Versions/A/Frameworks")
            nested_alias = bundle_path(sdk, "Parent/Leaf")
            self.assertEqual(nested_alias.resolve(), nested)
            self.assertIsNone(path_owner(parent)(str(nested_header)))
            self.assertEqual(path_owner(nested_alias)(str(nested_header)), "Headers/Leaf.h")
            composition = {"files": {parent_header.relative_to(sdk).as_posix(): {"layer": "parent"},
                                     nested_header.relative_to(sdk).as_posix(): {"layer": "child"}}}
            self.assertEqual(composition_layers(sdk, parent, composition), {"parent": 1})
            self.assertEqual(composition_layers(sdk, nested_alias, composition), {"child": 1})


class ScopeTests(unittest.TestCase):
    def test_combines_receipts_without_promoting_private_or_pending_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            first, second = [Path(directory) / name for name in ("first.tsv", "second.tsv")]
            first.write_text("header-input\tpublic\tParent/Leaf\nlink-input\tprivate\tProvider\n")
            second.write_text("header-input\tpublic\tParent\nbinary-load\tpublic\tParent/Leaf\n")
            receipts = [("fixtures", first), ("fixture-compile", first), ("fixtures", second)]
            scope = build(receipts, {"actual-ci"}, {"fixtures"})
            self.assertEqual(scope, build(list(reversed(receipts)), {"actual-ci"}, {"fixtures"}))
            self.assertEqual(scope["jobs"]["actual-ci"], {"status": "pending", "receipt_sha256": []})
            self.assertEqual(scope["jobs"]["fixtures"]["status"], "partial")
            self.assertEqual(scope["frameworks"], [
                {"name": "Parent", "jobs": {"fixtures": ["header-input"]}},
                {"name": "Parent/Leaf", "jobs": {"fixture-compile": ["header-input"],
                                                 "fixtures": ["binary-load", "header-input"]}},
            ])
            self.assertEqual(scope["private_providers"], [
                {"name": "Provider", "jobs": {"fixture-compile": ["link-input"], "fixtures": ["link-input"]}},
            ])

    def test_rejects_traversal_in_receipt_names(self):
        with tempfile.TemporaryDirectory() as directory:
            receipt = Path(directory) / "input.tsv"
            receipt.write_text("header-input\tpublic\tParent/../Nested\n")
            with self.assertRaisesRegex(ValueError, "input.tsv:1"):
                build([("fixtures", receipt)], set(), set())


class FindingTests(unittest.TestCase):
    def test_failed_include_does_not_turn_a_public_declaration_into_a_confirmed_gap(self):
        rows = {"class NSImage": {"kind": "class", "type": None}}
        reference = {"status": "ok", "rows": rows}
        composed = {"status": "blocked", "rows": {}}
        result = diff_rows(reference, composed, reference, set(), set())
        self.assertEqual(result[0]["reason"], "composed coverage incomplete")

    def test_generated_class_text_survives_a_blocked_generated_include(self):
        reference = {"status": "ok", "rows": {"class NSImage": {"kind": "class", "type": None}}}
        result = diff_rows(reference, {"status": "ok", "rows": {}},
                           {"status": "blocked", "rows": {}}, {"class NSImage"}, set())
        self.assertEqual(result[0]["reason"], "generated declaration found in text; compile probe needed")

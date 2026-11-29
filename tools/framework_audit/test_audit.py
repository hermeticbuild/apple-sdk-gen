import unittest

from .__main__ import diff_rows
from .headers import AST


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

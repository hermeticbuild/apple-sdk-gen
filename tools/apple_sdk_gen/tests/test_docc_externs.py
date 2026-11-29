from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from frameworks.generate_docc_externs import project


class DocCExternsTest(TestCase):
    def setUp(self):
        fixtures = Path(self.enterContext(TemporaryDirectory()))
        self.header = fixtures / "Framework.h"
        self.selection = fixtures / "docc-externs.txt"
        self.selection.write_text("Calculate\nDefaultValue\n")

    def test_projects_selected_declarations_with_availability_and_c_linkage(self):
        function = "extern int Calculate(double value) API_AVAILABLE(macos(14.0));"
        variable = "extern const double DefaultValue;"
        self.header.write_text(f"{variable}\nextern int Internal;\n{function}\n")

        generated = project(self.header, self.selection)

        self.assertIn(f'extern "C" {{\n#endif\n\n{function}\n{variable}\n', generated)
        self.assertNotIn("Internal", generated)

    def test_rejects_missing_and_ambiguous_declarations(self):
        self.header.write_text("extern int Calculate(int value);\nextern int Calculate(double value);\n")

        with self.assertRaisesRegex(ValueError, "Calculate: 2, DefaultValue: 0"):
            project(self.header, self.selection)

    def test_emits_the_selected_string_alias_before_its_first_use(self):
        alias = "typedef NSString * Key API_AVAILABLE(macos(10.0));"
        constant = "extern Key const DefaultKey;"
        self.header.write_text(f"{constant}\ntypedef NSString * Other;\n{alias}\n")
        self.selection.write_text("DefaultKey\n")

        generated = project(self.header, self.selection, ["Key"])

        self.assertLess(generated.index(alias), generated.index(constant))
        self.assertNotIn("Other", generated)

    def test_requires_one_matching_string_typedef(self):
        self.selection.write_text("Value\n")
        self.header.write_text("extern int Value;\ntypedef int Key;\n")
        with self.assertRaisesRegex(ValueError, "Key: 0"):
            project(self.header, self.selection, ["Key"])
        self.header.write_text("extern int Value;\n" + "typedef NSString * Key;\n" * 2)
        with self.assertRaisesRegex(ValueError, "Key: 2"):
            project(self.header, self.selection, ["Key"])

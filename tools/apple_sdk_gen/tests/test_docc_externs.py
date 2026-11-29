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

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

    def test_projects_a_scalar_and_an_opaque_pointer_in_dependency_order(self):
        declarations = ["typedef uint32_t Flags;", "typedef const struct Channel * ChannelRef;",
                        "typedef ChannelRef AudioRef API_AVAILABLE(macos(13.0));"]
        self.header.write_text("\n".join([*reversed(declarations), "extern AudioRef Open(Flags flags);",
                                          "typedef int (*Callback)(void);"]))
        self.selection.write_text("Open\n")
        self.assertIn("\n".join(declarations), project(self.header, self.selection,
                      c_aliases=["Flags", "ChannelRef", "AudioRef"]))
        with self.assertRaisesRegex(ValueError, "Callback: 0"):
            project(self.header, self.selection, c_aliases=["Callback"])

    def test_only_marks_reviewed_empty_parameter_lists_as_void(self):
        self.selection.write_text("Calculate\nLegacy\n")
        self.header.write_text("extern int Calculate() API_AVAILABLE(macos(14.0));\nextern int Legacy();\n")

        generated = project(self.header, self.selection, void_prototypes=["Calculate"])

        self.assertIn("extern int Calculate(void) API_AVAILABLE(macos(14.0));", generated)
        self.assertIn("extern int Legacy();", generated)
        with self.assertRaisesRegex(ValueError, "no declaration selected for Missing"):
            project(self.header, self.selection, void_prototypes=["Missing"])

    def test_projects_selected_callback_types_and_guards_block_users(self):
        callback = "typedef int (*Callback)(void *);"
        handler = "typedef int (^Handler)(void *);"
        setter = "extern int SetHandler(Handler handler);"
        self.header.write_text(f"{handler}\n{callback}\n{setter}\nextern int SetCallback(Callback fn);")
        self.selection.write_text("SetCallback\nSetHandler\n")

        output = project(self.header, self.selection, callback_aliases=["Callback", "Handler"])

        self.assertIn(f"{callback}\n#ifdef __BLOCKS__\n{handler}\n#endif", output)
        self.assertIn(f"extern int SetCallback(Callback fn);\n#ifdef __BLOCKS__\n{setter}\n#endif", output)

    def test_rejects_void_prototype_selection_for_a_function_with_parameters(self):
        self.selection.write_text("Calculate\n")
        self.header.write_text("extern int Calculate(int value);\n")
        with self.assertRaisesRegex(ValueError, "expected an empty parameter list for Calculate"):
            project(self.header, self.selection, void_prototypes=["Calculate"])

    def test_only_marks_reviewed_empty_block_parameters_as_void(self):
        self.selection.write_text("Calculate\nLegacy\n")
        self.header.write_text(
            "extern int Calculate(int value, void (^complete)()) API_AVAILABLE(macos(14.0));\n"
            "extern int Legacy(void (^complete)());\n"
        )

        generated = project(self.header, self.selection, void_block_prototypes=["Calculate"])

        self.assertIn("extern int Calculate(int value, void (^complete)(void)) API_AVAILABLE(macos(14.0));", generated)
        self.assertIn("extern int Legacy(void (^complete)());", generated)
        with self.assertRaisesRegex(ValueError, "no declaration selected for Missing"):
            project(self.header, self.selection, void_block_prototypes=["Missing"])

    def test_requires_one_empty_block_parameter_list(self):
        self.selection.write_text("Calculate\n")
        for parameters in ("int value", "void (^first)(), void (^second)()"):
            with self.subTest(parameters=parameters):
                self.header.write_text(f"extern int Calculate({parameters});\n")
                with self.assertRaisesRegex(ValueError, "expected one empty block parameter list for Calculate"):
                    project(self.header, self.selection, void_block_prototypes=["Calculate"])

    def test_guards_only_declarations_that_use_blocks(self):
        declaration = "extern int Calculate(int value, void (^complete)(int result));"
        self.header.write_text(f"{declaration}\nextern int DefaultValue;\n")

        generated = project(self.header, self.selection)

        self.assertIn(f"#ifdef __BLOCKS__\n{declaration}\n#endif\nextern int DefaultValue;", generated)

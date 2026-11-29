from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from frameworks.generate_docc_enums import project


class DocCEnumsTest(TestCase):
    def setUp(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        self.header = directory / "Foundation.h"
        self.selection = directory / "docc-enums.txt"

    def test_projects_verified_values_with_the_documented_underlying_type(self):
        self.header.write_text("""\
enum API_AVAILABLE(macos(10.0)) NSComparisonResult : NSInteger {
    NSOrderedSame = 3,
};
typedef enum NSComparisonResult NSComparisonResult API_AVAILABLE(macos(10.0));
""")
        self.selection.write_text("NSComparisonResult\n")
        generated = project(self.header, self.selection)
        self.assertIn("enum API_AVAILABLE(macos(10.0)) NSComparisonResult : NSInteger", generated)
        self.assertIn("NSOrderedSame = 0,", generated)

    def test_projects_options_as_combinable_masks(self):
        self.header.write_text("""\
enum API_AVAILABLE(macos(10.6)) NSStringCompareOptions : NSUInteger {
    NSCaseInsensitiveSearch = 0,
    NSBackwardsSearch = 1,
};
typedef enum NSStringCompareOptions NSStringCompareOptions API_AVAILABLE(macos(10.6));
""")
        self.selection.write_text("NSStringCompareOptions options\n")

        generated = project(self.header, self.selection)

        self.assertIn("typedef NS_OPTIONS(NSUInteger, NSStringCompareOptions)", generated)
        self.assertIn("NSCaseInsensitiveSearch = 1,", generated)
        self.assertIn("NSBackwardsSearch = 4,", generated)
        self.assertIn("} API_AVAILABLE(macos(10.6));", generated)

    def test_rejects_unverified_case_values(self):
        self.header.write_text("""\
enum NewResult : NSInteger {
    NewResultDefault = 0,
};
typedef enum NewResult NewResult;
""")
        self.selection.write_text("NewResult\n")
        with self.assertRaisesRegex(ValueError, "NewResult has an unverified case"):
            project(self.header, self.selection)

    def test_preserves_a_pinned_case_introduced_after_its_enum(self):
        self.header.write_text("""\
enum NSControlSize : NSUInteger {
    NSControlSizeExtraLarge = 0,
};
typedef enum NSControlSize NSControlSize;
""")
        self.selection.write_text("NSControlSize\n")
        generated = project(self.header, self.selection)
        self.assertIn("NSControlSizeExtraLarge API_AVAILABLE(macos(26.0)) =", generated)

    def test_applies_only_documented_availability_to_verified_options(self):
        self.header.write_text("""\
enum API_AVAILABLE(macos(12.0)) AVDelegatingPlaybackCoordinatorRateChangeOptions : NSUInteger {
    AVDelegatingPlaybackCoordinatorRateChangeOptionPlayImmediately = 0,
    UnverifiedOption = 1,
};
typedef enum AVDelegatingPlaybackCoordinatorRateChangeOptions AVDelegatingPlaybackCoordinatorRateChangeOptions;
""")
        self.selection.write_text("AVDelegatingPlaybackCoordinatorRateChangeOptions options-alias-availability\n")

        generated = project(self.header, self.selection, verified_only=True)

        self.assertIn("typedef NSUInteger AVDelegatingPlaybackCoordinatorRateChangeOptions API_AVAILABLE(macos(12.0));", generated)
        self.assertIn("AVDelegatingPlaybackCoordinatorRateChangeOptionPlayImmediately = 1,", generated)
        self.assertNotIn("UnverifiedOption", generated)

    def test_projects_anonymous_groups_and_objective_c_only_enums(self):
        self.header.write_text("""\
enum NSComparisonResult : NSInteger {
    NSOrderedSame = 3,
};
typedef enum NSComparisonResult NSComparisonResult;
""")
        self.selection.write_text("NSComparisonResult objc\n")
        anonymous = self.header.with_name("anonymous.txt")
        anonymous.write_text("NSOrderedAscending\nNSOrderedDescending\n")

        generated = project(self.header, self.selection, anonymous=anonymous, options_macro="CF_OPTIONS")

        self.assertIn("#include <CoreFoundation/CFAvailability.h>", generated)
        self.assertIn("#ifdef __OBJC__\nenum NSComparisonResult", generated)
        self.assertIn("enum {\n    NSOrderedAscending = -1,\n    NSOrderedDescending = 1,\n};", generated)

    def test_projects_selected_cf_enums_with_documented_bases(self):
        self.header.write_text("""\
enum NSComparisonResult : NSInteger {
    NSOrderedSame = 3,
};
typedef enum NSComparisonResult NSComparisonResult;
""")
        self.selection.write_text("NSComparisonResult cf-enum\n")
        anonymous = self.header.with_name("anonymous.txt")
        anonymous.write_text("type=NSInteger\nNSOrderedAscending\nNSOrderedDescending\n")

        generated = project(self.header, self.selection, anonymous=anonymous)

        self.assertIn("typedef CF_ENUM(NSInteger, NSComparisonResult) {", generated)
        self.assertIn(
            "CF_ENUM(NSInteger) {\n#else\nenum {\n#endif\n    NSOrderedAscending = -1,",
            generated,
        )

    def test_projects_older_layer_masks_as_integer_aliases(self):
        self.header.write_text("""\
enum API_AVAILABLE(macos(10.10)) CAEdgeAntialiasingMask : unsigned int {
    kCALayerTopEdge = 0,
};
typedef enum CAEdgeAntialiasingMask CAEdgeAntialiasingMask API_AVAILABLE(macos(10.10));
""")
        self.selection.write_text("CAEdgeAntialiasingMask integer\n")

        generated = project(self.header, self.selection)

        self.assertIn("typedef unsigned int CAEdgeAntialiasingMask API_AVAILABLE(macos(10.10));", generated)
        self.assertIn("enum API_AVAILABLE(macos(10.10)) {\n    kCALayerTopEdge = 8,", generated)

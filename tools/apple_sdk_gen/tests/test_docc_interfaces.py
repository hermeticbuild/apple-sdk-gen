from unittest import TestCase

from frameworks.generate_docc_interfaces import project


class DocCInterfacesTest(TestCase):
    def test_projects_documented_interfaces_and_reviewed_conformances(self):
        source = """@class Result;
API_AVAILABLE(macos(15.0))
@interface Mapping : NSObject <NSCopying>
@property (readonly) Result *value;
- (void) map:(int) index to:(Result *) result;
+ (instancetype) mapping;
@end
@interface Unselected : NSObject
@end
"""
        output = project(source, "Mapping <NSCoding> <NSCopying> -map:to:\n")
        self.assertIn("@class Result;", output)
        self.assertIn("API_AVAILABLE(macos(15.0))\n@interface Mapping : NSObject <NSCopying, NSCoding>", output)
        self.assertIn("@property (readonly) Result *value;", output)
        self.assertIn("+ (instancetype) mapping;", output)
        self.assertNotIn("map:(int)", output)
        self.assertNotIn("Unselected", output)

    def test_rejects_a_missing_interface_or_omitted_member(self):
        source = "@interface Mapping : NSObject\n@end\n"
        with self.assertRaisesRegex(ValueError, "missing source interfaces: Missing"):
            project(source, "Missing\n")
        with self.assertRaisesRegex(ValueError, "missing source members of Mapping: .missing"):
            project(source, "Mapping .missing\n")

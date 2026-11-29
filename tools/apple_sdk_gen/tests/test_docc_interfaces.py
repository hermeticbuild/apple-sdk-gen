from unittest import TestCase

from frameworks.generate_docc_interfaces import project, project_members, project_protocols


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

    def test_restores_type_parameters_and_root_classes(self):
        source = """@interface Base : NSObject
@property (copy) void (^handler)(void);
@end
@interface Derived : Base
@end
@interface Proxy
@end
"""
        output = project(source, """Base params=+Item .handler
Derived params=Item parent=Item
Proxy root <NSObject>
""")
        self.assertIn("@interface Base<__covariant Item> : NSObject", output)
        self.assertIn("@interface Derived<Item> : Base<Item>", output)
        self.assertIn("__attribute__((objc_root_class))\n@interface Proxy <NSObject>", output)
        self.assertNotIn("handler", output)

    def test_projects_a_protocol_definition_with_optional_methods(self):
        source = """@protocol CALayerDelegate;
@class CALayer;
API_AVAILABLE(macos(10.12))
@protocol CALayerDelegate <NSObject>
- (void) displayLayer:(CALayer *) layer;
@end
"""
        output = project(source, "@CALayerDelegate @optional\n")
        self.assertIn("@protocol CALayerDelegate;\n@class CALayer;", output)
        self.assertIn("@protocol CALayerDelegate <NSObject>\n@optional\n- (void) displayLayer:", output)

    def test_projects_required_and_optional_protocol_members(self):
        source = """API_AVAILABLE(macos(15.0))
@protocol Delegate <NSObject>
- (void)start;
@property (readonly) int value;
@property (class, readonly) int value;
- (void)stop;
@end
"""
        output = project_protocols(source, "Delegate !-start !^value ?.value\n")
        self.assertIn("API_AVAILABLE(macos(15.0))\n@protocol Delegate <NSObject>", output)
        self.assertIn("@required\n- (void)start;", output)
        self.assertIn("@optional\n@property (readonly) int value;", output)
        self.assertIn("@required\n@property (class, readonly) int value;", output)
        self.assertNotIn("- (void)stop;", output)
        with self.assertRaisesRegex(ValueError, "missing source members of Delegate: -unknown"):
            project_protocols(source, "Delegate ?-unknown\n")

    def test_complete_protocols_require_reviewed_members_and_order_parents(self):
        source = """@class Event;
@class Unused;
@protocol Child <Parent>
- (void)notice:(Event *)event;
@end
@protocol Parent <NSObject>
- (void)start;
@end
"""
        output = project_protocols(source, "Child ?-notice:\nParent !-start\n", complete=True)
        self.assertIn("@class Event;", output)
        self.assertNotIn("@class Unused;", output)
        self.assertLess(output.index("@protocol Parent <NSObject>"), output.index("@protocol Child <Parent>"))
        with self.assertRaisesRegex(ValueError, "unreviewed source member of Parent: -start"):
            project_protocols(source, "Parent\n", complete=True)

    def test_projects_members_of_existing_parameterized_classes(self):
        source = """@protocol List <NSObject>
- (void)other;
@end
@interface List : NSObject
@property (readonly) Item firstObject API_AVAILABLE(macos(15.0));
- (void)unselected;
@end
"""
        output = project_members(source, "List params=Item\n    .firstObject\n")
        self.assertIn("@interface List<Item> (SDKGenDocCMembers)", output)
        self.assertIn("@property (readonly) Item firstObject API_AVAILABLE(macos(15.0));", output)
        self.assertNotIn(": NSObject", output)
        self.assertNotIn("unselected", output)
        with self.assertRaisesRegex(ValueError, "missing source members of List: -unknown"):
            project_members(source, "List\n    -unknown\n")

from pathlib import Path
import tempfile
import unittest

from .__main__ import bundle_path
from .routes import Route, discover


class RouteDiscoveryTests(unittest.TestCase):
    def test_discovery_keeps_named_submodules_and_public_headers_with_their_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            sdk = Path(directory)
            parent = bundle_path(sdk, "Parent")
            child = bundle_path(sdk, "Parent/Leaf")
            modulemap = parent / "Modules/module.modulemap"
            modulemap.parent.mkdir(parents=True)
            modulemap.write_text('''
/* framework module CommentedOut { header "Comment.h" } */
framework module Parent [system] {
  header "Plain.h"
  textual header "Template.inc"
  private textual header "Private.h"
  module * { export * }
  explicit module Extension { header "Ext.h" }
  explicit module Hidden {
    module Submodule { }
    requires unavailable
  }
  framework module Leaf {
    umbrella header "Leaf.h"
    private header "LeafPrivate.h"
  }
}
''')
            for bundle, names in ((parent, ["Plain.h", "Ext.h", "Template.inc", "Private.h", "Metadata.apinotes"]),
                                  (child, ["Leaf.h", "LeafPrivate.h"])):
                (bundle / "Headers").mkdir(parents=True)
                for name in names:
                    (bundle / "Headers" / name).touch()
            self.assertEqual(discover(sdk, "Parent"), [
                Route("header", "Parent/Ext.h", header="Ext.h"),
                Route("header", "Parent/Plain.h", header="Plain.h"),
                Route("header", "Parent/Template.inc", header="Template.inc"),
                Route("module", "Parent"),
                Route("module", "Parent.Extension"),
            ])
            self.assertEqual(discover(sdk, "Parent/Leaf"), [
                Route("header", "Leaf/Leaf.h", search=True, header="Leaf.h"),
                Route("module", "Parent.Leaf"),
            ])

    def test_nested_standalone_module_uses_an_explicit_search_path(self):
        with tempfile.TemporaryDirectory() as directory:
            sdk = Path(directory)
            modulemap = bundle_path(sdk, "Parent/Leaf") / "Modules/module.modulemap"
            modulemap.parent.mkdir(parents=True)
            modulemap.write_text("framework module Leaf { export * }\n")
            self.assertEqual(discover(sdk, "Parent/Leaf"), [Route("module", "Leaf", search=True)])

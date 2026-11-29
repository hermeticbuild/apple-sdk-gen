from contextlib import redirect_stderr
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from .__main__ import bundle_path
from .route_probe import observe
from .routes import Route, discover, main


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
                Route("module", "Parent", module_owner="Parent"),
                Route("module", "Parent.Extension", module_owner="Parent"),
            ])
            self.assertEqual(discover(sdk, "Parent/Leaf"), [
                Route("header", "Leaf/Leaf.h", search=True, header="Leaf.h"),
                Route("module", "Parent.Leaf", module_owner="Parent"),
            ])

    def test_nested_standalone_module_uses_an_explicit_search_path(self):
        with tempfile.TemporaryDirectory() as directory:
            sdk = Path(directory)
            modulemap = bundle_path(sdk, "Parent/Leaf") / "Modules/module.modulemap"
            modulemap.parent.mkdir(parents=True)
            modulemap.write_text("framework module Leaf { export * }\n")
            self.assertEqual(discover(sdk, "Parent/Leaf"), [Route("module", "Leaf", search=True,
                                                                 module_owner="Parent/Leaf")])


class RouteReceiptTests(unittest.TestCase):
    def test_individual_receipt_carries_both_sdk_identities_and_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            reference, composed = root / "reference", root / "composed"
            for sdk in (reference, composed):
                bundle_path(sdk, "Parent/Leaf").mkdir(parents=True)
                (sdk / "SDKSettings.json").write_text(json.dumps({"Version": "26.5", "side": sdk.name}))
            scope = root / "scope.json"
            scope.write_text(json.dumps({"frameworks": [{"name": "Parent/Leaf"}]}))
            llvm, output = root / "llvm", root / "output"
            (llvm / "bin").mkdir(parents=True)
            (llvm / "bin/clang").touch()
            argv = ["routes", "--scope", str(scope), "--reference-sdk", str(reference),
                    "--composed-sdk", str(composed), "--llvm", str(llvm), "--output", str(output),
                    "--target", "arm64-apple-macos15.0", "--language", "c++"]
            with patch("sys.argv", argv), redirect_stderr(io.StringIO()):
                with patch("tools.framework_audit.routes.subprocess.check_output", return_value="Clang test\n"):
                    main()

            metadata = json.loads((output / "inputs.json").read_text())
            receipt = json.loads((output / "frameworks/Parent/Leaf/routes.json").read_text())
            for key in ("sdks", "target", "language"):
                self.assertEqual(receipt[key], metadata[key])
            self.assertEqual(receipt["sdks"]["reference"]["path"], str(reference))
            self.assertEqual(receipt["sdks"]["composed"]["path"], str(composed))
            self.assertNotEqual(receipt["sdks"]["reference"]["SDKSettings.json_sha256"],
                                receipt["sdks"]["composed"]["SDKSettings.json_sha256"])

    def test_wrong_top_level_provider_fails_nested_routes_and_replay(self):
        clang = shutil.which("clang")
        if not clang:
            self.skipTest("requires Clang")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            reference, composed = root / "reference", root / "composed"
            for sdk, prefix in ((reference, "Parent/"), (composed, "")):
                sdk.mkdir()
                (sdk / "SDKSettings.json").write_text('{"Version":"26.5"}')
                for name in ("Foo", "Empty"):
                    bundle = bundle_path(sdk, prefix + name)
                    (bundle / "Modules").mkdir(parents=True)
                    header = 'header "Foo.h"' if name == "Foo" else ""
                    (bundle / "Modules/module.modulemap").write_text(f"framework module {name} {{ {header} export * }}\n")
                    if header:
                        (bundle / "Headers").mkdir()
                        (bundle / "Headers/Foo.h").write_text("extern int foo;\n")
            scope = root / "scope.json"
            scope.write_text(json.dumps({"frameworks": [{"name": "Parent/Foo"}, {"name": "Parent/Empty"}]}))
            llvm, output = root / "llvm", root / "output"
            (llvm / "bin").mkdir(parents=True)
            (llvm / "bin/clang").symlink_to(clang)
            argv = ["routes", "--scope", str(scope), "--reference-sdk", str(reference),
                    "--composed-sdk", str(composed), "--llvm", str(llvm), "--output", str(output),
                    "--target", "arm64-apple-macos15.0"]
            with patch("sys.argv", argv), redirect_stderr(io.StringIO()):
                main()

            for name, expected in (("Foo", {"header:Foo/Foo.h", "module:Foo"}), ("Empty", {"module:Empty"})):
                directory = output / "frameworks/Parent" / name
                receipt = json.loads((directory / "routes.json").read_text())
                self.assertEqual({item["id"] for item in receipt["results"]}, expected)
                for item in receipt["results"]:
                    self.assertEqual(item["outcomes"], {"reference": "pass", "composed": "fail"})
                    self.assertEqual(item["status"], "confirmed_gap")
                    for side, returncode in (("reference", 0), ("composed", 1)):
                        result = subprocess.run([sys.executable, str(directory / "replay.py"), side, item["id"]],
                                                capture_output=True, text=True)
                        self.assertEqual(result.returncode, returncode, result.stderr)
                        if returncode:
                            self.assertIn("expected", result.stderr)


class RouteOutcomeTests(unittest.TestCase):
    def test_only_source_errors_count_as_compiler_rejection(self):
        missing = "<stdin>:1:9: fatal error: module 'Foo' not found\n"
        broken_driver = "clang: error: unable to execute frontend\n"
        for code, stderr, expected in ((1, missing, "fail"), (74, broken_driver, "unmeasured"),
                                       (1, broken_driver, "unmeasured"),
                                       (1, missing + broken_driver, "unmeasured")):
            with self.subTest(code=code, stderr=stderr):
                run = subprocess.CompletedProcess(["clang"], code, "", stderr)
                with patch("tools.framework_audit.route_probe.subprocess.run", return_value=run):
                    self.assertEqual(observe(["clang"], "", "module", "Foo", Path(), Path(), {}), (expected, stderr))

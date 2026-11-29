import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

from .client_checks import compile_client, run_batch, setup_replay, source_errors


class DiagnosticTests(unittest.TestCase):
    def test_driver_failure_does_not_count_as_a_source_error(self):
        run = subprocess.CompletedProcess([], 1, "", "clang: error: no such file or directory\n")
        self.assertEqual(source_errors(run), [])

    def test_crash_during_a_compile_error_invalidates_the_result(self):
        run = subprocess.CompletedProcess(
            [], 1, "", "client.c:2:1: error: undeclared name\nclang: error: frontend crashed\n")
        self.assertEqual(source_errors(run), [])


class ClientCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if shutil.which("xcrun"):
            cls.clang = Path(subprocess.check_output(["xcrun", "--find", "clang"], text=True).strip())
        elif shutil.which("clang"):
            cls.clang = Path(shutil.which("clang"))
        else:
            raise unittest.SkipTest("requires Clang with ExtractAPI support")

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="framework checks ")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.frameworks = {}
        for side in ("reference", "composed", "generated"):
            sdk = self.root / f"{side} SDK"
            (sdk / "usr/include").mkdir(parents=True)
            (sdk / "SDKSettings.json").write_text('{"Version": "26.5"}')
            frameworks = sdk / "System/Library/Frameworks"
            self.frameworks[side] = frameworks
            bundle = frameworks / "Audit.framework"
            (bundle / "Headers").mkdir(parents=True)
            (bundle / "Modules").mkdir()
            (frameworks / "Dep.framework/Headers").mkdir(parents=True)
            dep = "#error use composed dependencies\n" if side == "generated" else "typedef int AuditWidth;\n"
            (frameworks / "Dep.framework/Headers/Dep.h").write_text(dep)
            item = "struct Item { AuditWidth width; }"
            item = item + ";" if side == "composed" else f"typedef {item} Item;"
            level = 3 if side == "composed" else 2
            maximum = "-1LL" if side == "composed" else "18446744073709551615ULL"
            (bundle / "Headers/Audit.h").write_text(
                f"#include <Dep/Dep.h>\n{item}\n"
                f"enum AuditLevels {{ AuditLevel = {level} }};\n"
                f"enum {{ AuditMax = {maximum} }};\n"
                "struct TagOnly { int n; };\nextern int AuditVariable;\nint AuditFunction(void);\n"
            )
            if side != "generated":
                (bundle / "Headers/Extra.h").write_text("enum { ExtraValue = 7 };\n")
            object_type = "@class AuditObject;" if side == "composed" else (
                "__attribute__((objc_root_class)) @interface AuditObject @end")
            method = "" if side == "composed" else "- (int)visible;"
            (bundle / "Headers/Objects.h").write_text(
                f"""{object_type}
__attribute__((objc_root_class))
@interface AuditFull
+ (int)classVisible;
{method}
- (int)parameter:(int)value;
@end
__attribute__((objc_root_class))
@interface UnrelatedObject
- (int)visible;
@end
""")
            extra = 'explicit module Extra { header "Extra.h" export * }' if side == "reference" else ""
            (bundle / "Modules/module.modulemap").write_text(
                f'framework module Audit {{ header "Audit.h" export * {extra} }}\n')

    def audit(self, output, *route, language="c", same_sdk=False):
        command = [sys.executable, "-m", "tools.framework_audit.client_checks",
                   "--framework", "Audit", "--target", "arm64-apple-macos15.0",
                   "--language", language, "--llvm", self.clang.parent.parent, "--output", output, *route]
        for side in self.frameworks:
            source = "reference" if same_sdk else side
            command.extend((f"--{side}-sdk", self.root / f"{source} SDK"))
        subprocess.run(command, check=True, capture_output=True)
        report = json.loads((output / "checks.json").read_text())
        if report["coverage"]["inventory"] == "tool_failure":
            log = (output / "evidence/reference-inventory.log").read_text()
            if "unknown argument: '-emit-symbol-graph'" in log:
                self.skipTest("requires Clang with ExtractAPI support")
        return report

    def test_compares_actual_clients_and_replays_from_another_directory(self):
        first = self.root / "first"
        second = self.root / "second"
        report = self.audit(first, "--header", "Audit/Audit.h")
        self.audit(second, "--header", "Audit/Audit.h")
        self.assertEqual((first / "checks.json").read_bytes(), (second / "checks.json").read_bytes())
        rows = {(row["operation"], row["symbol"]): row for row in report["results"]}
        for symbol in ("AuditLevel", "AuditMax"):
            row = rows["enum-value", symbol]
            self.assertEqual(row["status"], "confirmed_gap")
            self.assertEqual(row["outcomes"], {"reference": "pass", "composed": "compile_error", "generated": "pass"})
            self.assertEqual(row["failures"], {"composed": "enum_value_mismatch"})
        self.assertEqual(rows["enum-value", "AuditLevel"]["expected_value"], 2)
        self.assertEqual(rows["enum-value", "AuditMax"]["expected_value"], 2**64 - 1)
        self.assertEqual(rows["complete-type", "Item"]["status"], "pass")
        self.assertEqual(rows["complete-alias", "Item"]["status"], "confirmed_gap")
        self.assertNotIn(("complete-alias", "TagOnly"), rows)
        for name in ("AuditFunction", "AuditVariable"):
            self.assertEqual(rows["addressable-name", name]["status"], "pass")
        row = rows["enum-value", "AuditLevel"]
        for side, expected in {"reference": 0, "composed": 1, "generated": 0}.items():
            shell, script, *args = row["replay"][side]
            replay = subprocess.run([shell, first / script, *args], cwd=self.root, capture_output=True)
            self.assertEqual(replay.returncode, expected, replay.stderr.decode())

    def test_raw_missing_header_cannot_fall_back_to_composition(self):
        output = self.root / "raw-missing"
        report = self.audit(output, "--header", "Audit/Extra.h")
        route, value = report["results"]
        self.assertEqual(route["outcomes"]["generated"], "compile_error")
        self.assertEqual(value["outcomes"]["generated"], "blocked_import")
        self.assertEqual(value["status"], "pass")

    def test_failed_module_import_leaves_members_unmeasured(self):
        output = self.root / "missing-module"
        report = self.audit(output, "--module", "Audit.Extra", language="objective-c")
        route = report["results"][0]
        value = next(row for row in report["results"] if row["symbol"] == "ExtraValue")
        self.assertEqual(route["status"], "confirmed_gap")
        self.assertEqual(value["outcomes"]["composed"], "blocked_import")
        self.assertEqual(value["status"], "unmeasured")

    def test_missing_submodule_diagnostic_does_not_expose_it_to_later_clients(self):
        bundle = self.frameworks["reference"] / "Audit.framework"
        (bundle / "Headers/Extra.h").write_text(
            "int HiddenFirst(void);\nint HiddenSecond(void);\n"
        )
        (bundle / "Headers/Audit.h").write_text("#include <Audit/Extra.h>\n")
        (bundle / "Modules/module.modulemap").write_text(
            'framework module Audit { header "Audit.h" '
            'explicit module Extra { header "Extra.h" export * } }\n'
        )
        out = self.root / "module-recovery"
        for path in (out, out / "work", out / "evidence"):
            path.mkdir()
        args = SimpleNamespace(output=out, framework="Audit", module="Audit",
                               language="objective-c", target="arm64-apple-macos15.0",
                               llvm=self.clang.parent.parent)
        sdk = self.root / "reference SDK"
        setup_replay(args, (sdk, sdk, sdk))

        clients = {
            "first.m": "_Static_assert(sizeof(&HiddenFirst) > 0, \"first\");\n",
            "second.m": "_Static_assert(sizeof(&HiddenSecond) > 0, \"second\");\n",
        }
        result = run_batch(out, "reference", 0, "@import Audit;\n", clients)
        self.assertEqual({name: status for name, (status, _, _) in result.items()},
                         dict.fromkeys(clients, "compile_error"),
                         (out / "evidence/batch-0.reference.log").read_text())

        (out / "named.m").write_text("@import Audit.Extra;\n" + "".join(clients.values()))
        replay = compile_client(out, "reference", "named.m")
        self.assertEqual(replay.returncode, 0, replay.stderr)

    def test_the_same_sdk_has_no_client_differences(self):
        output = self.root / "same SDK"
        report = self.audit(output, "--header", "Audit/Audit.h", same_sdk=True)
        self.assertTrue(all(set(row["outcomes"].values()) == {"pass"} for row in report["results"]))

    def test_objc_checks_use_a_complete_interface_and_typed_message_receiver(self):
        output = self.root / "objc"
        report = self.audit(output, "--header", "Audit/Objects.h", language="objective-c")
        rows = {(row["operation"], row["symbol"]): row for row in report["results"]}
        self.assertEqual(rows["class-definition", "AuditObject"]["status"], "confirmed_gap")
        self.assertEqual(rows["class-definition", "AuditFull"]["status"], "pass")
        self.assertEqual(rows["objc-message", "AuditFull +classVisible"]["status"], "pass")
        self.assertEqual(rows["objc-message", "AuditFull -visible"]["status"], "confirmed_gap")
        self.assertEqual(rows["objc-message", "UnrelatedObject -visible"]["status"], "pass")
        self.assertEqual(report["coverage"]["unsupported_declarations"]["objective-c.method"], 1)


if __name__ == "__main__":
    unittest.main()

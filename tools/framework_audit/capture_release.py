"""Capture SDK framework reads from the release's framework test suites."""

import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

from .__main__ import FRAMEWORKS, input_identity
from .collect_framework_use import collect
from .routes import CLANG_ENV_IGNORED
from .scope import JOB_NAME

# Framework-only make invocations from release/test-composed-sdk.sh.
SUITES = {
    "frameworks": ("test", "test-objc", "test-CoreServices", "test-ApplicationServices",
                   "test-CoreGraphics", "test-CoreVideo", "test-CoreMedia", "test-AVFoundation", "test-QuartzCore"),
    "tests/full_sdk_frameworks": ("test",),
}
NO_LINK = {"-c", "-S", "-E", "-fsyntax-only", "-emit-ast", "-M", "-MM", "-###"}
DEPENDENCY_FLAGS = {"-M", "-MM", "-MD", "-MMD"}
LINKER_DEPENDENCY = "-dependency_info"


def capture_action(argv):
    clang = os.environ["FRAMEWORK_CAPTURE_CLANG"]
    if argv in (["--no-default-config", "-print-resource-dir"], ["--version"]):
        os.execv(clang, [clang, *argv])
    directory = Path(tempfile.mkdtemp(prefix="action-", dir=os.environ["FRAMEWORK_CAPTURE_ACTIONS"]))
    sdk = Path(os.environ["FRAMEWORK_CAPTURE_SDK"])
    link = not (NO_LINK & set(argv))
    sysroots = [value for flag, value in zip(argv, argv[1:]) if flag == "-isysroot"]
    extra = []
    if not DEPENDENCY_FLAGS.intersection(argv) and not any(arg.startswith("-MF") for arg in argv):
        extra += ["-MD", "-MF", str(directory / "inputs.d")]
    if link and "-fuse-ld=lld" in argv and not any(LINKER_DEPENDENCY in arg for arg in argv):
        extra += ["-Xlinker", LINKER_DEPENDENCY, "-Xlinker", str(directory / "link-info")]
    if len(sysroots) == 1 and Path(sysroots[0]).resolve() == sdk:
        code = subprocess.run([clang, *argv, *extra]).returncode
    else:
        print(f"release framework capture expected -isysroot {sdk}", file=sys.stderr)
        code = 2
    (directory / "status.json").write_text(json.dumps({"code": code, "link": link}) + "\n")
    return code


def capture(sdk, clang, output, job, jobs):
    repo = Path(__file__).resolve().parents[2]
    output.mkdir(parents=True, exist_ok=False)
    actions = output / "actions"
    actions.mkdir()
    wrapper = output / "capture-clang"
    wrapper.write_text("#!/bin/sh\nexec " + shlex.quote(sys.executable)
                       + ' -m tools.framework_audit.capture_release --action "$@"\n')
    wrapper.chmod(0o755)
    ignored = CLANG_ENV_IGNORED | {"MAKEFLAGS", "MFLAGS", "MAKEOVERRIDES", "SDKROOT"}
    env = {key: value for key, value in os.environ.items() if key not in ignored}
    env.update(FRAMEWORK_CAPTURE_SDK=str(sdk), FRAMEWORK_CAPTURE_CLANG=str(clang),
               FRAMEWORK_CAPTURE_ACTIONS=str(actions), PYTHONPATH=str(repo))
    suites = {}
    for folder, targets in SUITES.items():
        command = ["make", "-s", "-k", f"-j{jobs}", "-C", folder, *targets,
                   f"CLANG={wrapper}", f"SDK={sdk}", "RUN=0"]
        with (output / (Path(folder).name + ".log")).open("w") as stream:
            result = subprocess.run(command, cwd=repo, env=env, stdout=stream, stderr=subprocess.STDOUT)
        suites[folder] = {"targets": targets, "code": result.returncode}

    rows = set()
    counts = {"actions": 0, "failed": 0, "missing_depfiles": 0, "missing_link_records": 0, "bad_evidence": 0}
    for directory in sorted(actions.iterdir()):
        counts["actions"] += 1
        status = directory / "status.json"
        if not status.is_file():
            counts["failed"] += 1
            continue
        record = json.loads(status.read_text())
        depfile, link_record = directory / "inputs.d", directory / "link-info"
        depfiles = [depfile] if depfile.is_file() and depfile.stat().st_size else []
        link_records = [link_record] if link_record.is_file() and link_record.stat().st_size else []
        counts["failed"] += record["code"] != 0
        counts["missing_depfiles"] += not depfiles
        counts["missing_link_records"] += record["link"] and not link_records
        evidence = argparse.Namespace(sdk_marker=str(sdk), trace=[], loads=[],
                                      depfile=depfiles, link_info=link_records)
        try:
            rows.update(collect(evidence, sdk_root=sdk))
        except (ValueError, OSError) as exc:
            counts["bad_evidence"] += 1
            print(f"{directory.name}: {exc}", file=sys.stderr)
    (output / "frameworks.tsv").write_text("".join("\t".join(row) + "\n" for row in sorted(rows)))
    complete = (bool(rows) and all(suite["code"] == 0 for suite in suites.values())
                and all(value == 0 for key, value in counts.items() if key != "actions"))
    report = {"job": job, "status": "complete" if complete else "partial", "suites": suites, "counts": counts,
              "sdk": input_identity(sdk), "clang": str(clang), "runtime": False,
              "clang_version": subprocess.check_output([str(clang), "--version"], env=env, text=True).splitlines()[0]}
    (output / "job.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"{job}: {report['status']}, {counts['actions']} actions, {len(rows)} framework receipt rows")
    return 0 if complete else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-sdk", type=Path, required=True)
    parser.add_argument("--clang", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--job", default="local-release-frameworks")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    sdk = args.reference_sdk.resolve()
    clang = args.clang.absolute()
    if not (sdk / FRAMEWORKS).is_dir() or not (sdk / "SDKSettings.json").is_file():
        parser.error("--reference-sdk must point to a macOS SDK")
    if not clang.is_file() or not os.access(clang, os.X_OK) or args.jobs < 1:
        parser.error("specify an executable Clang and a positive job count")
    if not JOB_NAME.fullmatch(args.job):
        parser.error("specify a valid job alias")
    return capture(sdk, clang, args.output.resolve(), args.job, args.jobs)


if __name__ == "__main__":
    sys.exit(capture_action(sys.argv[2:]) if sys.argv[1:2] == ["--action"] else main())

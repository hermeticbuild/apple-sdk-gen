"""Merge framework-use receipts from reference-SDK jobs into an audit scope."""

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

from .collect_framework_use import LOAD_COMMANDS

FRAMEWORK_NAME = re.compile(r"[A-Za-z0-9_+.-][A-Za-z0-9_+. -]*")
JOB_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]*")
EVIDENCE = {"header-read", "header-input", "stub-read", "link-input", *LOAD_COMMANDS.values()}


def valid_framework(name):
    return isinstance(name, str) and all(
        FRAMEWORK_NAME.fullmatch(part) and part not in {".", ".."}
        for part in name.split("/"))


def receipt_rows(data, path):
    rows = set()
    for number, line in enumerate(data.decode("utf-8").splitlines(), 1):
        fields = line.split("\t")
        if (len(fields) != 3 or fields[0] not in EVIDENCE or fields[1] not in {"public", "private"}
                or not valid_framework(fields[2])):
            raise ValueError(f"{path}:{number}: expected evidence type, public/private, and framework name")
        rows.add(tuple(fields))
    return rows


def build(receipts, pending, partial):
    receipt_jobs = {job for job, _ in receipts}
    if pending & receipt_jobs:
        raise ValueError("pending jobs cannot also have receipts")
    if partial - receipt_jobs:
        raise ValueError("partial jobs require a receipt; use --pending for uncaptured jobs")
    if any(not JOB_NAME.fullmatch(job) for job in receipt_jobs | pending):
        raise ValueError("specify valid job aliases")

    jobs = defaultdict(set)
    observed = {"public": defaultdict(lambda: defaultdict(set)),
                "private": defaultdict(lambda: defaultdict(set))}
    for job, path in receipts:
        data = path.read_bytes()
        rows = receipt_rows(data, path)
        if not rows and job not in partial:
            raise ValueError(f"{path}: an empty receipt requires --partial {job}")
        jobs[job].add(hashlib.sha256(data).hexdigest())
        for kind, visibility, framework in rows:
            observed[visibility][framework][job].add(kind)

    def entries(visibility):
        return [{"name": name, "jobs": {job: sorted(kinds) for job, kinds in sorted(sources.items())}}
                for name, sources in sorted(observed[visibility].items())]

    return {"frameworks": entries("public"), "private_providers": entries("private"),
            "jobs": {job: {"status": "pending" if job in pending else "partial" if job in partial else "complete",
                           "receipt_sha256": sorted(jobs[job])}
                     for job in sorted(receipt_jobs | pending)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", action="append", default=[], metavar="JOB=TSV",
                        help="normalized reference-SDK receipt; repeat to merge inputs")
    parser.add_argument("--partial", action="append", default=[], metavar="JOB",
                        help="mark a job's positive observations as incomplete")
    parser.add_argument("--pending", action="append", default=[], metavar="JOB",
                        help="record an expected job without evidence")
    parser.add_argument("--output", type=Path, help="write scope JSON instead of stdout")
    args = parser.parse_args()
    receipts = []
    for value in args.receipt:
        job, sep, path = value.partition("=")
        if not sep or not job or not path:
            parser.error("--receipt requires JOB=TSV")
        receipts.append((job, Path(path)))
    if not receipts and not args.pending:
        parser.error("supply at least one --receipt or --pending job")
    try:
        scope = build(receipts, set(args.pending), set(args.partial))
        data = json.dumps(scope, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.write_text(data)
        else:
            sys.stdout.write(data)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

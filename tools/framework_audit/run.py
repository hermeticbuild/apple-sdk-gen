"""Run the scoped inventory, standalone routes, client checks and count report."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shlex
import subprocess
import sys

from .counts import framework_names, read_json, route_metadata
from .headers import LANGUAGES


STAGES = ("inventory", "routes", "clients", "counts")


def command(module, *arguments):
    return [sys.executable, "-m", module, *map(str, arguments)]


def run_command(argv):
    print(shlex.join(argv), file=sys.stderr, flush=True)
    subprocess.run(argv, check=True)


def client_commands(args, names, routes, checks, sdk_args):
    commands = []
    _, metadata = route_metadata(routes)
    for name in names:
        if "/" in name:
            continue  # The client checker requires a top-level framework.
        path = routes / name / "routes.json"
        if not path.is_file():
            continue
        receipt = read_json(path)
        if receipt["framework"] != name:
            raise ValueError(f"framework in {path} does not match {name}")
        language = args.client_language or ("c" if name == "CoreAudioTypes" else "objective-c")
        same_profile = (receipt.get("language", metadata.get("language")) == language
                        and receipt.get("target", metadata.get("target")) == args.target)
        candidates = {(result["kind"], result["route"]) for result in receipt["results"]
                      if not same_profile or result["outcomes"]["reference"] == "pass"}
        if ("header", f"{name}/{name}.h") in candidates:
            route = ("--header", f"{name}/{name}.h")
        elif language.startswith("objective-") and ("module", name) in candidates:
            route = ("--module", name)
        else:
            continue
        commands.append(command("tools.framework_audit.client_checks", *sdk_args,
                                "--generated-sdk", args.generated_sdk, "--language", language,
                                "--framework", name, *route, "--output", checks / name))
    return commands


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scope", "reference-sdk", "composed-sdk", "generated-sdk", "llvm", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--language", action="append", choices=LANGUAGES,
                        help="inventory language, repeat to select profiles")
    parser.add_argument("--route-language", choices=LANGUAGES,
                        help="standalone route profile, default first --language or objective-c")
    parser.add_argument("--client-language", choices=LANGUAGES,
                        help="client profile, default objective-c and c for CoreAudioTypes")
    parser.add_argument("--stage", action="append", choices=STAGES,
                        help="stage to run, repeat to select stages, default all")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")

    stages = set(args.stage or STAGES)
    output = args.output
    inventory, routes, checks, counts = (output / name for name in ("inventory", "routes", "checks", "counts"))
    routes_root = routes / "frameworks"
    sdk_args = ("--reference-sdk", args.reference_sdk, "--composed-sdk", args.composed_sdk,
                "--llvm", args.llvm, "--target", args.target)
    scoped_args = (*sdk_args, "--scope", args.scope, "--jobs", args.jobs)
    route_language = args.route_language or (args.language or ["objective-c"])[0]
    try:
        names = framework_names(read_json(args.scope))
        if "clients" in stages and "routes" not in stages and not routes_root.is_dir():
            raise ValueError("the clients stage needs route receipts in the run directory")
        if "counts" in stages and "inventory" not in stages and not inventory.is_dir():
            raise ValueError("the counts stage needs inventory in the run directory")
        for stage, directory in zip(STAGES, (inventory, routes, checks, counts)):
            if stage in stages and directory.exists():
                raise ValueError(f"stage output already exists: {directory}")
        output.mkdir(parents=True, exist_ok=args.stage is not None)
        if "inventory" in stages:
            languages = [argument for language in args.language or () for argument in ("--language", language)]
            run_command(command("tools.framework_audit", *scoped_args, "--generated-sdk", args.generated_sdk,
                                *languages, "--output", inventory))
        if "routes" in stages:
            run_command(command("tools.framework_audit.routes", *scoped_args,
                                "--language", route_language, "--output", routes))
        if "clients" in stages:
            commands = client_commands(args, names, routes_root, checks, sdk_args)
            checks.mkdir()
            with ThreadPoolExecutor(max_workers=args.jobs) as pool:
                list(pool.map(run_command, commands))
        if "counts" in stages:
            receipt_args = []
            if routes_root.is_dir():
                receipt_args.extend(("--routes", routes_root))
            if checks.is_dir():
                receipt_args.extend(("--checks", checks))
            run_command(command("tools.framework_audit.counts", "--inventory", inventory,
                                "--scope", args.scope, "--output", counts, *receipt_args))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode) from None


if __name__ == "__main__":
    main()

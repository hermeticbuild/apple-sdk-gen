"""Refresh the macOS public framework filename inventory from an installed SDK."""

import argparse
import json
import plistlib
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sdk", type=Path, help="path to MacOSX.sdk")
    sdk = parser.parse_args().sdk
    settings = json.loads((sdk / "SDKSettings.json").read_text())
    version = settings["Version"]
    if settings["CanonicalName"] != f"macosx{version}":
        parser.error(f"{sdk} is not a macOS SDK")
    system = plistlib.loads((sdk / "System/Library/CoreServices/SystemVersion.plist").read_bytes())
    lock = Path(__file__).resolve().parents[1] / "locks" / f"macosx{version}.json"
    if not lock.is_file():
        parser.error(f"no SDK lock at {lock}")
    expected = json.loads(lock.read_text())["sdk"]["reference_build"]
    build = system["ProductBuildVersion"]
    if build != expected:
        parser.error(f"macOS {version} lock expects build {expected}, found {build} in {sdk}")
    frameworks = {}
    for bundle in sorted((sdk / "System/Library/Frameworks").glob("*.framework")):
        # The generator writes direct children of Headers/. Nested header trees
        # and subframeworks have their own install layouts.
        names = sorted(p.name for p in (bundle / "Headers").glob("*.h") if p.is_file())
        if names:
            frameworks[bundle.stem] = names
    if not frameworks:
        parser.error(f"no public framework header filenames found in {sdk}")

    data = Path(__file__).parent / "apple_sdk_gen/supplements/data"
    output = data / f"framework_headers_macos_{version}.json"
    output.write_text(json.dumps({
        "sdk_version": version, "sdk_build": build, "frameworks": frameworks,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()

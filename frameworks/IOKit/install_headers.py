"""Install the public IOKit module and submodules supplied by the pinned sources."""

from pathlib import Path
import re
import shutil
import subprocess
import sys


SUBMODULES = ("audio", "kext", "ps", "pwr_mgt")
AUDIO_FAMILY_HEADERS = {"IOAudioDefines.h", "IOAudioTypes.h"}


def install(sources: Path, xnu_headers: Path, framework: Path) -> None:
    iokit_user = sources / "IOKitUser"
    source_map = (iokit_user / "Modules/IOKit.modulemap").read_text()
    root, separator, _ = source_map.partition("\n  explicit module ")
    if not separator:
        raise ValueError("expected explicit submodules in the upstream IOKit module map")
    sections = [root.rstrip()]
    for name in SUBMODULES:
        block = re.search(rf"^  explicit module {name} \{{\n.*?^  \}}", source_map, re.M | re.S)
        if block is None:
            raise ValueError(f"missing upstream IOKit submodule: {name}")
        sections.append(block[0])
    module_map = "\n\n".join(sections) + "\n}\n"

    for header in map(Path, re.findall(r'^ +header "([\w/.]+\.h)"$', module_map, re.M)):
        destination = framework / "Headers" / header
        destination.parent.mkdir(parents=True, exist_ok=True)
        if (xnu_headers / header).is_file():
            shutil.copyfile(xnu_headers / header, destination)
        elif header.parent == Path("audio") and header.name in AUDIO_FAMILY_HEADERS:
            shutil.copyfile(sources / "IOAudioFamily" / header.name, destination)
        else:
            source = iokit_user / header.name
            if header.parent != Path("."):
                source = iokit_user / f"{header.parent.name}.subproj" / header.name
            result = subprocess.run(["/usr/bin/unifdef", "-UBUILDING_LIBKEXT", "-o", destination, source])
            if result.returncode not in (0, 1):
                result.check_returncode()

    (framework / "Modules").mkdir(parents=True, exist_ok=True)
    (framework / "Modules/module.modulemap").write_text(module_map)


if __name__ == "__main__":
    install(*map(Path, sys.argv[1:]))

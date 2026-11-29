"""Install the public IOKit module and submodules supplied by the pinned sources."""

from pathlib import Path
import re
import shutil
import subprocess
import sys


SUBMODULES = ("audio", "avc", "firewire", "graphics", "hid", "hidsystem", "i2c",
              "kext", "network", "ps", "pwr_mgt", "sbp2", "scsi", "serial", "storage", "usb")
AUDIO_FAMILY_HEADERS = {"IOAudioDefines.h", "IOAudioTypes.h"}
KERNEL_FILTERED_PROJECTS = {"IOBDStorageFamily", "IOCDStorageFamily", "IODVDStorageFamily",
                            "IONetworkingFamily", "IOStorageFamily"}


def hide_legacy_scsi_vtables(header: Path) -> None:
    source = header.read_bytes()
    for record in ("SCSITaskInterface", "MMCDeviceInterface"):
        # Keep the tag used by SCSITaskDeviceInterface's CreateSCSITask method.
        # Apple's published older task and MMC vtables have incompatible sizes.
        source, count = re.subn(rf"^typedef struct {record}\n\{{.*?^\}} {record};$".encode(),
                                f"typedef struct {record} {record};".encode(), source,
                                flags=re.M | re.S)
        if count != 1:
            raise ValueError(f"{header}: expected one legacy vtable for {record}")
    header.write_bytes(source)


def install_header(source: Path, destination: Path, *unifdef_flags: str) -> None:
    if not unifdef_flags:
        shutil.copyfile(source, destination)
        return
    result = subprocess.run(["/usr/bin/unifdef", *unifdef_flags, "-o", destination, source])
    if result.returncode not in (0, 1):
        result.check_returncode()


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
    additional_headers = dict(line.split("\t") for line in
                              Path(__file__).with_name("additional-headers.tsv").read_text().splitlines())

    module_headers = re.findall(r'^ +header "([\w/.]+\.h)"$', module_map, re.M)
    # The USB submodule names an umbrella directory instead of listing its headers.
    module_headers.extend(path for path in additional_headers if path.startswith("usb/"))
    for header in map(Path, module_headers):
        destination = framework / "Headers" / header
        destination.parent.mkdir(parents=True, exist_ok=True)
        if (xnu_headers / header).is_file():
            shutil.copyfile(xnu_headers / header, destination)
        elif header.parent == Path("audio") and header.name in AUDIO_FAMILY_HEADERS:
            shutil.copyfile(sources / "IOAudioFamily" / header.name, destination)
        elif relative := additional_headers.pop(header.as_posix(), None):
            source = Path(relative)
            flags = ("-UKERNEL",) if source.parts[0] in KERNEL_FILTERED_PROJECTS else ()
            install_header(sources / source, destination, *flags)
        else:
            source = iokit_user / header.name
            if header.parent != Path("."):
                source = iokit_user / f"{header.parent.name}.subproj" / header.name
            install_header(source, destination, "-UBUILDING_LIBKEXT")
        if header.as_posix() == "scsi/SCSITaskLib.h":
            hide_legacy_scsi_vtables(destination)

    if additional_headers:
        raise ValueError(f"IOKit public sources missing from module map: {', '.join(additional_headers)}")

    (framework / "Modules").mkdir(parents=True, exist_ok=True)
    (framework / "Modules/module.modulemap").write_text(module_map)


if __name__ == "__main__":
    install(*map(Path, sys.argv[1:]))

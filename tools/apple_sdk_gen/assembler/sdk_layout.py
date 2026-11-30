from __future__ import annotations

import json
import logging
import re
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path
from unicodedata import normalize

from ..config import (
    COMPANION_FRAMEWORKS,
    FRAMEWORK_NAME_MAPPINGS,
    PLATFORM_CONFIGS,
    PLATFORM_EXCLUDED_MODULES,
    REEXPORTS,
    SUPPLEMENTARY_FRAMEWORKS,
    PlatformConfig,
    tbd_targets_for_platform,
)
from ..generators.avfaudio import generate_session_route_header
from ..generators.modulemap import generate_modulemap
from ..generators.objc_header import generate_umbrella_header
from ..generators.sdk_metadata import generate_info_plist, generate_sdk_settings, generate_sdk_settings_plist, generate_system_version_plist, generate_xcode_version_plist
from ..generators.render_tbd import generate_tbd
from ..models.symbol import Symbol
from ..models.types import PlatformName
from ..supplements.cfnetwork import CFNETWORK_LEGACY_HEADER_NAMES, legacy_stream_keys, supplement_legacy_enums
from . import location_essentials
from .cocoa import COCOA_IMPORTS, assemble_cocoa

logger = logging.getLogger(__name__)

# Both paths match macOS 15.2, 15.5, 26.0 and 26.5 SDKs and the deployed
# macOS 26.5.2 dylibs on each architecture.
_MACOS_FRAMEWORK_VERSIONS = {"AppKit": "C", "Foundation": "C"}

# Public include paths used by the pinned WebKit clients.
# https://github.com/WebKit/WebKit/tree/421dbcb42db46be1a79e0a3939708f0347f21a68/Source
# Skia also imports CoreText/CTFontManager.h.
# https://github.com/google/skia/blob/044893652d327bbd814e942a0d765ccc5031f827/src/utils/mac/SkCTFont.cpp
_MACOS_HEADER_ROUTES = {
    "AVFAudio": {"AVSpeechSynthesis": "AVSpeechBoundaryImmediate"},
    "CoreGraphics": {
        "CGBitmapContext": "CGBitmapContextCreate",
        "CGColor": "CGColorCreate",
        "CGContext": "CGContextAddArc",
        "CGDataProvider": "CGDataProviderCopyData",
        "CGDisplayConfiguration": "CGBeginDisplayConfiguration",
        "CGFont": "CGFontCanCreatePostScriptSubset",
        "CGImage": "CGBitmapInfoMake",
        "CGPath": "CGPathAddArc",
        "CGWindow": "CGWindowListCopyWindowInfo",
    },
    "CoreText": {
        "CTFont": "CTFontCopyAttribute",
        "CTFontDescriptor": "CTFontDescriptorCopyAttribute",
        "CTFontManager": "CTFontManagerCompareFontFamilyNames",
    },
}


def _macos_install_name(name: str) -> str:
    version = _MACOS_FRAMEWORK_VERSIONS.get(name)
    prefix = f"/System/Library/Frameworks/{name}.framework"
    if version:
        return f"{prefix}/Versions/{version}/{name}"
    return f"{prefix}/{name}"


@dataclass
class FrameworkOutput:
    name: str
    symbols: list[Symbol]


def assemble_sdk(
    output_dir: Path,
    platform_key: str,
    sdk_version: str,
    frameworks: dict[str, list[Symbol]],
    xcode_version: str = "",
    xcode_build: str = "",
    *,
    include_cocoa: bool = True,
    selected_frameworks: set[str] | None = None,
    excluded_frameworks: Collection[str] = (),
) -> Path:
    """Assemble a complete SDK directory structure.

    Returns the path to the generated SDK root.
    """
    cfg = PLATFORM_CONFIGS.get(platform_key)
    if cfg is None:
        raise ValueError(f"Unknown platform: {platform_key}")

    # Replicate Xcode.app directory hierarchy
    xcode_contents = output_dir / "Xcode.app" / "Contents"
    developer_dir = xcode_contents / "Developer"

    # Xcode version.plist — environment_plist reads DTXcode/DTXcodeBuild
    # from ${DEVELOPER_DIR}/../version.plist.
    version_plist = xcode_contents / "version.plist"
    if not version_plist.exists():
        xcode_contents.mkdir(parents=True, exist_ok=True)
        version_plist.write_bytes(generate_xcode_version_plist(xcode_version, xcode_build))

    # Use the standard Xcode layout for separately supplied tools.
    toolchain_dir = developer_dir / "Toolchains" / "XcodeDefault.xctoolchain"
    toolchain_bin = toolchain_dir / "usr" / "bin"
    toolchain_lib = toolchain_bin.parent / "lib"
    toolchain_bin.mkdir(parents=True, exist_ok=True)
    toolchain_lib.mkdir(parents=True, exist_ok=True)

    # ToolchainInfo.plist — required by xcrun to discover the toolchain
    toolchain_info = toolchain_dir / "ToolchainInfo.plist"
    if not toolchain_info.exists():
        toolchain_info.write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
            '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
            '<plist version="1.0">\n'
            '<dict>\n'
            '\t<key>Identifier</key>\n'
            '\t<string>com.apple.dt.toolchain.XcodeDefault</string>\n'
            '</dict>\n'
            '</plist>\n'
        )

    platforms_dir = developer_dir / "Platforms"
    base_sdk_name = f"{cfg.sdk_prefix}.sdk"
    versioned_sdk_name = f"{cfg.sdk_prefix}{sdk_version}.sdk"
    sdks_dir = platforms_dir / cfg.platform_dir / "Developer" / "SDKs"
    sdk_root = sdks_dir / base_sdk_name

    # Create SDK root and metadata
    sdk_root.mkdir(parents=True, exist_ok=True)

    # Versioned symlink: e.g. iPhoneOS18.0.sdk → iPhoneOS.sdk
    versioned_link = sdks_dir / versioned_sdk_name
    if versioned_link.exists() or versioned_link.is_symlink():
        versioned_link.unlink()
    versioned_link.symlink_to(base_sdk_name)

    # SDKSettings.json and SDKSettings.plist (xcrun needs the plist to discover SDKs)
    (sdk_root / "SDKSettings.json").write_text(generate_sdk_settings(platform_key, sdk_version))
    (sdk_root / "SDKSettings.plist").write_bytes(generate_sdk_settings_plist(platform_key, sdk_version))

    # SystemVersion.plist — needed by the ported sw_vers tool on Linux.
    # sw_vers iterates all SDK targets looking for this file; placing it
    # in every SDK ensures it's found regardless of platform selection.
    core_services = sdk_root / "System" / "Library" / "CoreServices"
    core_services.mkdir(parents=True, exist_ok=True)
    (core_services / "SystemVersion.plist").write_bytes(
        generate_system_version_plist(platform_key, sdk_version, xcode_build)
    )

    # Platform Info.plist
    platform_dir = platforms_dir / cfg.platform_dir
    (platform_dir / "Info.plist").write_bytes(generate_info_plist(platform_key, sdk_version))

    for directory in (
        sdk_root / "System" / "Library" / "Frameworks",
        sdk_root / "usr" / "include",
        sdk_root / "usr" / "lib",
        platform_dir / "Developer" / "Library" / "Frameworks",
        platform_dir / "Developer" / "Library" / "PrivateFrameworks",
        platform_dir / "Developer" / "usr" / "lib",
        platform_dir / "usr" / "lib",
    ):
        directory.mkdir(parents=True, exist_ok=True)

    # TBD targets for this platform
    tbd_targets = tbd_targets_for_platform(platform_key)
    excluded = PLATFORM_EXCLUDED_MODULES.get(platform_key, set()).union(excluded_frameworks)

    frameworks = {
        name: [symbol.for_platform(cfg.name) for symbol in symbols]
        for name, symbols in frameworks.items()
    }
    split_location = (
        platform_key == "macos" and location_essentials.is_available(sdk_version)
        and location_essentials.FRAMEWORK not in excluded
    )

    inventory = Path(__file__).parents[1] / "supplements/data" / f"framework_headers_macos_{sdk_version}.json"
    if inventory.is_file():
        public_headers = json.loads(inventory.read_text())["frameworks"]
    else:
        public_headers = {}
        logger.warning("No public framework filename inventory for macOS %s. "
                       "Only explicitly implemented header paths will be available.", sdk_version)

    # Generate each framework
    for fw_name, symbols in frameworks.items():
        # Apply name mapping (doc API name → real framework name)
        mapped_name = FRAMEWORK_NAME_MAPPINGS.get(fw_name, fw_name)

        _assemble_framework(
            sdk_root=sdk_root,
            framework_name=mapped_name,
            doc_name=fw_name,
            symbols=symbols,
            all_frameworks=frameworks,
            tbd_targets=tbd_targets,
            platform_config=cfg,
            public_headers=public_headers.get(mapped_name, ()),
            split_location=split_location and mapped_name == "CoreLocation",
        )

        # Emit TBD-only stubs for companion frameworks
        for companion in COMPANION_FRAMEWORKS.get(mapped_name, []):
            if companion not in excluded and (
                selected_frameworks is None or companion in selected_frameworks
            ):
                _assemble_tbd_only_framework(sdk_root, companion, tbd_targets)

    if (
        platform_key == "macos"
        and include_cocoa
        and (selected_frameworks is None or "Cocoa" in selected_frameworks)
        and "Cocoa" not in frameworks
        and all(name in frameworks for name in COCOA_IMPORTS)
    ):
        assemble_cocoa(
            sdk_root / "System" / "Library" / "Frameworks",
            tbd_targets,
            [_macos_install_name(name) for name in ("AppKit", "CoreData")],
        )

    # Emit TBD-only stubs for supplementary frameworks (no doc API entry)
    for supp_name in SUPPLEMENTARY_FRAMEWORKS:
        if supp_name not in excluded and (selected_frameworks is None or supp_name in selected_frameworks):
            _assemble_tbd_only_framework(sdk_root, supp_name, tbd_targets)

    logger.info("Assembled SDK at %s (%d frameworks)", sdk_root, len(frameworks))
    return sdk_root


def _assemble_framework(
    sdk_root: Path,
    framework_name: str,
    doc_name: str,
    symbols: list[Symbol],
    all_frameworks: dict[str, list[Symbol]],
    tbd_targets: list[str],
    platform_config: PlatformConfig,
    public_headers: Collection[str],
    split_location: bool = False,
) -> None:
    fw_dir = sdk_root / "System" / "Library" / "Frameworks" / f"{framework_name}.framework"
    macos_cfnetwork = framework_name == "CFNetwork" and platform_config.name is PlatformName.MACOS
    if macos_cfnetwork:
        symbols = [*symbols, *legacy_stream_keys(symbols)]

    # Headers
    headers_dir = fw_dir / "Headers"
    headers_dir.mkdir(parents=True, exist_ok=True)

    # Build a global symbol lookup for cross-referencing, keyed by normalized path
    all_symbols: dict[str, Symbol] = {}
    for fw_syms in all_frameworks.values():
        for sym in fw_syms:
            if sym.identifier and "/documentation/" in sym.identifier:
                path = "/documentation/" + sym.identifier.split("/documentation/", 1)[1]
                all_symbols[path.lower().rstrip("/")] = sym

    forwarding_symbols = symbols
    essentials_header = ""
    if split_location:
        essentials, symbols = location_essentials.partition(symbols)
        if essentials:
            location_essentials.assemble_location_essentials(fw_dir.parent, essentials, all_symbols, tbd_targets)
            essentials_header = f"#import <{location_essentials.FRAMEWORK}/{location_essentials.UMBRELLA}>\n\n"

    header_content = generate_umbrella_header(
        framework_name, symbols, all_symbols=all_symbols
    )
    if macos_cfnetwork:
        header_content = supplement_legacy_enums(header_content)
    (headers_dir / f"{framework_name}.h").write_text(essentials_header + header_content)

    # DocC names are candidate imports. The SDK filename inventory supplies
    # their public spelling, including on case-sensitive cross-build hosts.
    candidates = {
        normalize("NFC", sym.objc_name or sym.title).casefold()
        for sym in forwarding_symbols if not sym.parent_identifier and (sym.objc_name or sym.title)
    }
    forwarding_headers = {
        name for name in public_headers if normalize("NFC", name[:-2]).casefold() in candidates
    }
    authored_routes = ()
    if platform_config.name is PlatformName.MACOS:
        authored_routes = tuple(
            leaf for leaf, anchor in _MACOS_HEADER_ROUTES.get(framework_name, {}).items()
            if re.search(rf"\b{anchor}\s*(?:[=(;,])", header_content)
        )
        forwarding_headers.update(f"{name}.h" for name in authored_routes)
    if framework_name == "CoreText":
        # https://developer.apple.com/library/archive/documentation/StringsTextFonts/Conceptual/TextAndWebiPhoneOS/CustomTextProcessing/CustomTextProcessing.html
        forwarding_headers.add("SFNTLayoutTypes.h")
    umbrella = f"{framework_name}.h".casefold()
    forwarding_headers = {name for name in forwarding_headers if name.casefold() != umbrella}
    stub = (
        f"// Auto-generated stub \u2014 all declarations are in {framework_name}.h\n"
        f"#import <{framework_name}/{framework_name}.h>\n"
    )
    # Rebuilds can reuse output from the old per-symbol generator. Remove
    # only its exact wrappers, including obsolete case spellings on macOS.
    stub_bytes = stub.encode()
    for previous in headers_dir.glob("*.h"):
        if (previous.name not in forwarding_headers and not previous.is_symlink()
                and previous.is_file() and previous.stat().st_size == len(stub_bytes)
                and previous.read_bytes() == stub_bytes):
            previous.unlink()
    for name in sorted(forwarding_headers):
        (headers_dir / name).write_text(stub)
    if macos_cfnetwork:
        for name in CFNETWORK_LEGACY_HEADER_NAMES:
            if f"{name}.h" not in forwarding_headers:
                (headers_dir / f"{name}.h").write_text("#pragma once\n#include <CFNetwork/CFNetwork.h>\n")

    # Modules
    modules_dir = fw_dir / "Modules"
    modules_dir.mkdir(parents=True, exist_ok=True)

    textual_headers = tuple(f"{name}.h" for name in authored_routes)
    if framework_name == "AVFAudio" and platform_config.name is PlatformName.MACOS:
        route_header = generate_session_route_header(symbols)
        if route_header is not None:
            (headers_dir / "AVAudioSessionRoute.h").write_text(route_header)
            textual_headers = (*textual_headers, "AVAudioSessionRoute.h")
    modulemap = generate_modulemap(framework_name, textual_headers)
    (modules_dir / "module.modulemap").write_text(modulemap)

    # TBD stub — use mapped name for install path, doc name for re-export lookup
    reexports = REEXPORTS.get(framework_name) or REEXPORTS.get(doc_name) or []
    version = None
    if platform_config.name is PlatformName.MACOS:
        version = _MACOS_FRAMEWORK_VERSIONS.get(framework_name)
        canonical_paths = {
            f"/System/Library/Frameworks/{name}.framework/{name}": _macos_install_name(name)
            for name in _MACOS_FRAMEWORK_VERSIONS
        }
        reexports = [canonical_paths.get(library, library) for library in reexports]
    if essentials_header:
        version = "A"
        reexports = [*reexports, location_essentials.INSTALL_NAME]

    stub = fw_dir / f"{framework_name}.tbd"
    install_name = None
    if version:
        versioned_stub = fw_dir / "Versions" / version / stub.name
        versioned_stub.parent.mkdir(parents=True, exist_ok=True)
        install_name = (
            location_essentials.CORE_LOCATION_INSTALL_NAME if essentials_header else _macos_install_name(framework_name)
        )

    tbd_content = generate_tbd(
        framework_name,
        symbols,
        targets=tbd_targets,
        install_name=install_name,
        reexports=reexports,
    )
    if version:
        versioned_stub.write_text(tbd_content)
        stub.unlink(missing_ok=True)
        stub.symlink_to(versioned_stub.relative_to(fw_dir))
    else:
        stub.write_text(tbd_content)

    logger.debug("Generated framework %s (%d symbols)", framework_name, len(symbols))


def _assemble_tbd_only_framework(
    sdk_root: Path,
    name: str,
    tbd_targets: list[str],
) -> None:
    """Create a minimal .framework with only a TBD stub (no headers/modulemap).

    Used for private underscore overlay frameworks needed at link time.
    """
    fw_dir = sdk_root / "System" / "Library" / "Frameworks" / f"{name}.framework"
    fw_dir.mkdir(parents=True, exist_ok=True)

    targets_str = ", ".join(tbd_targets)
    install_name = f"/System/Library/Frameworks/{name}.framework/{name}"

    tbd_content = (
        f"--- !tapi-tbd\n"
        f"tbd-version:     4\n"
        f"targets:         [{targets_str}]\n"
        f"install-name:    '{install_name}'\n"
        f"...\n"
    )
    (fw_dir / f"{name}.tbd").write_text(tbd_content)

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from ..generators.modulemap import generate_modulemap
from ..generators.objc_header import generate_umbrella_header
from ..generators.render_tbd import collect_tbd_symbols, tbd_document
from ..models.symbol import Symbol, Token
from ..models.types import SymbolKind, TokenKind

FRAMEWORK = "_LocationEssentials"
# Public usage of the umbrella route is also documented by Lucent.
# https://www.lucent-lang.dev/docs/tutorial/5-platform-code/
UMBRELLA = "LocationEssentials.h"
INSTALL_NAME = f"/System/Library/Frameworks/{FRAMEWORK}.framework/Versions/A/{FRAMEWORK}"
CORE_LOCATION_INSTALL_NAME = "/System/Library/Frameworks/CoreLocation.framework/Versions/A/CoreLocation"

# Public CoreLocation documentation supplies the declarations for this split.
# https://developer.apple.com/documentation/corelocation/cllocation?language=objc
# https://developer.apple.com/documentation/corelocation/cllocationcoordinate2d?language=objc
PUBLIC_NAMES = frozenset({
    "CLFloor", "CLLocation", "CLLocationSourceInformation", "CLLocationAccuracy",
    "CLLocationCoordinate2D", "CLLocationDegrees", "CLLocationDirection", "CLLocationDirectionAccuracy",
    "CLLocationDistance", "CLLocationSpeed", "CLLocationSpeedAccuracy", "CLLocationCoordinate2DIsValid",
    "CLLocationCoordinate2DMake", "CLLocationDistanceMax", "CLTimeIntervalMax", "kCLDistanceFilterNone",
    "kCLLocationAccuracyBest", "kCLLocationAccuracyBestForNavigation", "kCLLocationAccuracyHundredMeters",
    "kCLLocationAccuracyKilometer", "kCLLocationAccuracyNearestTenMeters", "kCLLocationAccuracyReduced",
    "kCLLocationAccuracyThreeKilometers", "kCLLocationCoordinate2DInvalid",
})


def is_available(sdk_version: str) -> bool:
    return int(sdk_version.partition(".")[0]) >= 26


def partition(symbols: list[Symbol]) -> tuple[list[Symbol], list[Symbol]]:
    essentials = []
    core = []
    for symbol in symbols:
        if symbol.for_objc().objc_name in PUBLIC_NAMES:
            essentials.append(symbol)
        else:
            core.append(symbol)
    return essentials, core


def assemble_location_essentials(
    framework_root: Path, symbols: list[Symbol], all_symbols: dict[str, Symbol], targets: list[str],
) -> None:
    bundle = framework_root / f"{FRAMEWORK}.framework"
    headers = bundle / "Headers"
    modules = bundle / "Modules"
    version = bundle / "Versions" / "A"
    for directory in (headers, modules, version):
        directory.mkdir(parents=True, exist_ok=True)

    # These three CoreLocation classes implement both Foundation protocols.
    # https://github.com/dotnet/macios/blob/3009694c636914dfae3893a8bc34f1d88d98532e/src/corelocation.cs
    classes = {"CLFloor", "CLLocation", "CLLocationSourceInformation"}
    interfaces = []
    for symbol in symbols:
        declaration = symbol.objc_declaration
        if symbol.for_objc().kind == SymbolKind.CLASS and symbol.objc_name in classes and declaration:
            if "<" not in declaration.render():
                declaration = replace(declaration, tokens=[
                    *declaration.tokens, Token(TokenKind.TEXT, " <NSCopying, NSSecureCoding>"),
                ])
                symbol = replace(symbol, objc_declaration=declaration)
        interfaces.append(symbol)

    # DocC continues to own these declarations under CoreLocation. Resolve
    # their internal dependencies together without importing CoreLocation.
    header = generate_umbrella_header("CoreLocation", interfaces, all_symbols)
    (headers / UMBRELLA).write_text(header)
    (modules / "module.modulemap").write_text(generate_modulemap(FRAMEWORK, umbrella_header=UMBRELLA))

    exports = collect_tbd_symbols(symbols)
    # Darwin linkers retain CoreLocation as the provider before the split.
    previous = f"$ld$previous${CORE_LOCATION_INSTALL_NAME}$$1$10.6$16.0$$"
    stub = version / f"{FRAMEWORK}.tbd"
    stub.write_text(tbd_document(targets, INSTALL_NAME, exports=[(targets, {
        "symbols": [previous, *exports.symbols], "objc-classes": list(exports.objc_classes),
    })]))
    link = bundle / stub.name
    link.unlink(missing_ok=True)
    link.symlink_to(stub.relative_to(bundle))

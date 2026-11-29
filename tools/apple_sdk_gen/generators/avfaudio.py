from __future__ import annotations

from ..config import AVFAUDIO_SESSION_ROUTE_TYPES
from ..models.symbol import Symbol
from ..models.types import SymbolKind
from .objc_header import _render_symbol_declaration


def generate_session_route_header(symbols: list[Symbol]) -> str | None:
    """Project native AVAudioSession route identifiers from their DocC declarations."""
    typedefs: dict[str, str] = {}
    declarations: dict[str, str] = {}
    for symbol in symbols:
        objc = symbol.for_objc()
        name = objc.objc_name
        if objc.kind is SymbolKind.TYPEALIAS and name in AVFAUDIO_SESSION_ROUTE_TYPES:
            target = typedefs
        elif objc.kind is SymbolKind.VAR and name.startswith(tuple(AVFAUDIO_SESSION_ROUTE_TYPES)):
            target = declarations
        else:
            continue
        # This Objective-C header declares NSString itself. All its constants are
        # string objects, so the umbrella's mixed-language type index is unused.
        declaration = _render_symbol_declaration(objc, set())
        if declaration:
            target[name] = declaration

    if not typedefs:
        return None
    constants = [line for name, line in sorted(declarations.items()) if name.startswith(tuple(typedefs))]
    return "\n".join((
        "/* Generated from the pinned DocC snapshot. */",
        "#pragma once",
        "",
        "#include <os/availability.h>",
        "",
        "@class NSString;",
        "",
        *[line for _, line in sorted(typedefs.items())],
        "",
        "#ifdef __cplusplus",
        'extern "C" {',
        "#endif",
        *constants,
        "#ifdef __cplusplus",
        "}",
        "#endif",
        "",
    ))

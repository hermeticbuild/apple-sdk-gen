from __future__ import annotations

import logging
import re
from collections import defaultdict
from dataclasses import replace

from ..config import FRAMEWORK_NAME_MAPPINGS
from ..models.availability import availability_macro, deprecated_macro
from ..models.symbol import Declaration, Symbol
from ..models.types import SymbolKind, TokenKind
from ..supplements.cloudkit_enum_values import CLOUDKIT_ENUM_VALUES, CLOUDKIT_OPTIONS_ENUMS
from ..supplements.coregraphics_enum_values import CORE_GRAPHICS_OPTIONS_ENUMS
from ..supplements.coretext_font_values import CORE_TEXT_FONT_VALUES
from ..supplements.coreimage_enum_values import CORE_IMAGE_ENUM_VALUES
from ..supplements.enum_values import CORE_GRAPHICS_CONSTANT_INITIALIZERS, get_case_value, guard_shared_enum, is_options_enum
from ..supplements.imageio_enum_values import IMAGE_IO_ENUM_VALUES
from ..supplements.native_framework_enum_values import (
    MEDIA_TOOLBOX_ANONYMOUS_ENUM_VALUES,
    NETWORK_NEWER_ENUM_CASES,
    USER_NOTIFICATIONS_CONSTANT_INITIALIZERS,
    USER_NOTIFICATIONS_OPTIONS_ENUMS,
)
from ..supplements.inline_functions import INLINE_FUNCTIONS
from ..supplements.metal import METAL_CONSTANT_INITIALIZERS, METAL_RECORDS
from ..supplements.metal_enum_values import METAL_ENUM_VALUES, METAL_OPTIONS_ENUMS
from ..supplements.modelio_enum_values import MODEL_IO_ENUM_VALUES
from ..supplements.native_externs import NATIVE_EXTERN_PATHS
from ..supplements.test_backed_enum_values import (
    AVFAUDIO_SESSION_ENUMS,
    TEST_BACKED_ANONYMOUS_ENUMS,
    TEST_BACKED_CF_ENUMS,
    TEST_BACKED_CF_OPTIONS,
    TEST_BACKED_ENUM_VALUES,
)

logger = logging.getLogger(__name__)

# These sources supply values independently of DocC's case ordering.
_VERIFIED_ENUM_VALUES = {
    "CloudKit": CLOUDKIT_ENUM_VALUES,
    "CoreImage": CORE_IMAGE_ENUM_VALUES,
    "ImageIO": IMAGE_IO_ENUM_VALUES,
    "Metal": METAL_ENUM_VALUES,
    "ModelIO": MODEL_IO_ENUM_VALUES,
}
_NATIVE_OPTIONS_ENUMS = {
    "AVFAudio": {
        "AVAudioPlayerNodeBufferOptions",
        "AVAudioSessionCategoryOptions",
        "AVAudioSessionInterruptionOptions",
        "AVAudioSessionSetActiveOptions",
        "AVSpeechSynthesisVoiceTraits",
    },
    "CloudKit": CLOUDKIT_OPTIONS_ENUMS,
    "CoreGraphics": CORE_GRAPHICS_OPTIONS_ENUMS,
    "UserNotifications": USER_NOTIFICATIONS_OPTIONS_ENUMS,
    "Metal": METAL_OPTIONS_ENUMS,
}
_ANONYMOUS_ENUM_VALUES = {
    "CoreText": CORE_TEXT_FONT_VALUES,
    "MediaToolbox": MEDIA_TOOLBOX_ANONYMOUS_ENUM_VALUES,
}

_OS_OBJECT_POINTER = re.compile(r"NSObject\s*<OS_((?:nw|dispatch|sec)_\w+)>\s*\*")
_OBJC_SUPERCLASS = re.compile(r"@interface\s+\w+(?:\s*<[^>]+>)?\s*:\s*(\w+)")

# DocC's parameterized types can carry a class USR without a documentation
# link. A forward declaration alone cannot introduce lightweight generics.
_FOUNDATION_COLLECTION_HEADERS = {
    "NSArray": "Foundation/NSArray.h",
    "NSMutableArray": "Foundation/NSArray.h",
    "NSDictionary": "Foundation/NSDictionary.h",
    "NSMutableDictionary": "Foundation/NSDictionary.h",
    "NSSet": "Foundation/NSSet.h",
    "NSMutableSet": "Foundation/NSSet.h",
}

# DocC can attribute these SIMD types to Kernel even though the SDK declares
# them in <simd/simd.h>.
_KERNEL_SIMD_TYPES = {
    "simd_double2", "simd_double3", "simd_double4", "simd_double4x4",
    "simd_float2", "simd_float3", "simd_float4", "simd_float4x4",
    "simd_int2", "simd_int4", "simd_quatd", "simd_quatf", "simd_uint2", "simd_uint3",
    "matrix_double4x4", "matrix_float4x4",
    "vector_double2", "vector_double3", "vector_double4",
    "vector_float2", "vector_float3", "vector_float4",
    "vector_int2", "vector_int4", "vector_uint2", "vector_uint3",
}


def _c_object_tag(name: str) -> str:
    # Dispatch's DISPATCH_DECL uses a suffix. Network and Security use the
    # object name as the tag, as in the OSS SEC_OBJECT_DECL C fallback.
    return f"{name}_s" if name.startswith("dispatch_") else name


# DocC groups these C declarations under Kernel or DriverKit. Use their public
# headers from CarbonHeaders, XNU and the other pinned C installation sources.
_C_TYPE_HEADERS = {
    "c:@T@au_asid_t": "bsm/audit.h",
    "c:@S@sockaddr": "sys/socket.h",
    "c:@S@in_addr": "netinet/in.h",
    "c:@S@iovec": "sys/uio.h",
    "c:@S@timespec": "time.h",
    "c:@T@HFSUniStr255": "hfs/hfs_unistr.h",
    "c:@T@CFMachPortRef": "CoreFoundation/CFMachPort.h",
    "c:@T@boolean_t": "mach/boolean.h",
    "c:@T@cpu_type_t": "mach/machine.h",
    "c:@T@double_t": "math.h",
    "c:@T@kern_return_t": "mach/kern_return.h",
    "c:@T@mach_error_t": "mach/error.h",
    "c:@T@mach_port_t": "mach/port.h",
    "c:@T@mach_timespec_t": "mach/clock_types.h",
    "c:@T@ptrdiff_t": "stddef.h",
    "c:@T@task_port_t": "mach/mach_types.h",
    "c:@T@task_id_token_t": "mach/mach_types.h",
    "c:@T@size_t": "stddef.h",
    "c:@T@uuid_t": "uuid/uuid.h",
    "c:@T@va_list": "stdarg.h",
    **{f"c:@T@{name}": "MacTypes.h" for name in
       ("AbsoluteTime", "ByteCount", "BytePtr", "Duration", "Fixed", "Float32", "Float64",
        "Fract", "Handle", "ItemCount", "LogicalAddress", "OptionBits", "Ptr", "ResType",
        "SInt8", "SInt16", "SInt32", "SignedByte", "UInt8", "UInt16", "UInt64", "UnsignedWide")},
    **{f"c:@T@{name}": "device/device_types.h" for name in
       ("io_name_t", "io_object_t", "io_string_t", "io_struct_inband_t", "io_user_reference_t")},
    **{f"c:@T@{name}": "mach/message.h" for name in ("audit_token_t", "mach_msg_header_t")},
    **{f"c:@T@{name}": "mach/vm_types.h" for name in
       ("mach_vm_address_t", "mach_vm_size_t", "vm_address_t", "vm_size_t")},
    **{f"c:@T@{name}": "stdint.h" for name in
       ("int8_t", "int16_t", "int32_t", "int64_t", "intptr_t",
        "uint8_t", "uint16_t", "uint32_t", "uint64_t", "uintptr_t")},
    **{f"c:@T@{name}": "sys/socket.h" for name in ("sa_family_t", "socklen_t")},
    **{f"c:@T@{name}": "sys/types.h" for name in
       ("dev_t", "gid_t", "id_t", "mode_t", "off_t", "pid_t", "uid_t")},
    **{f"c:@T@{name}": "CoreFoundation/CFBase.h" for name in
       ("Boolean", "FourCharCode", "OSType", "SInt64", "UInt32", "UniChar")},
}

_OBJC_PREAMBLE_TYPES = {
    "c:@T@BOOL", "c:@T@Class", "c:@T@IMP", "c:@T@SEL", "c:@T@id",
    "c:@T@NSInteger", "c:@T@NSUInteger",
}

# Compatibility macros needed for generated headers
COMPAT_PREAMBLE = """\
#pragma once

/* ── Base types ──────────────────────────────────────────────────────
   Use real ObjC runtime headers when present (the full SDK supplies
   them from apple-oss-distributions/objc4).  Otherwise provide minimal
   inline definitions so the stub headers compile standalone.
   ─────────────────────────────────────────────────────────────────── */
#ifndef _APPLE_SDK_GEN_COMPAT_TYPES_
#define _APPLE_SDK_GEN_COMPAT_TYPES_ 1

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#if __has_include(<objc/objc.h>)
#  import <objc/objc.h>
#else
typedef bool BOOL;
#  define YES ((BOOL)1)
#  define NO  ((BOOL)0)
typedef struct objc_class *Class;
typedef struct objc_object *id;
typedef struct objc_selector *SEL;
typedef void (*IMP)(void);
#  ifndef nil
#    define nil ((id)0)
#  endif
#  ifndef Nil
#    define Nil ((Class)0)
#  endif
#endif

#if __has_include(<objc/NSObjCRuntime.h>)
#  import <objc/NSObjCRuntime.h>
#else
#  if __LP64__
typedef long NSInteger;
typedef unsigned long NSUInteger;
#  else
typedef int NSInteger;
typedef unsigned int NSUInteger;
#  endif
#  define NSIntegerMax    __LONG_MAX__
#  define NSIntegerMin    (-__LONG_MAX__-1L)
#  define NSUIntegerMax   (2UL*__LONG_MAX__+1UL)
#  define NSNotFound      NSIntegerMax
#endif

#endif /* _APPLE_SDK_GEN_COMPAT_TYPES_ */

/* --- Availability --- */
#ifndef API_AVAILABLE
#define API_AVAILABLE(...)
#endif
#ifndef API_DEPRECATED
#define API_DEPRECATED(...)
#endif
#ifndef API_DEPRECATED_WITH_REPLACEMENT
#define API_DEPRECATED_WITH_REPLACEMENT(...)
#endif
#ifndef API_UNAVAILABLE
#define API_UNAVAILABLE(...)
#endif

/* --- Nullability --- */
#ifndef NS_ASSUME_NONNULL_BEGIN
#define NS_ASSUME_NONNULL_BEGIN _Pragma("clang assume_nonnull begin")
#endif
#ifndef NS_ASSUME_NONNULL_END
#define NS_ASSUME_NONNULL_END _Pragma("clang assume_nonnull end")
#endif

/* --- Swift interop --- */
#ifndef NS_SWIFT_NAME
#define NS_SWIFT_NAME(x)
#endif
#ifndef NS_REFINED_FOR_SWIFT
#define NS_REFINED_FOR_SWIFT
#endif
#ifndef NS_SWIFT_UNAVAILABLE
#define NS_SWIFT_UNAVAILABLE(x)
#endif
#ifndef NS_SWIFT_SENDABLE
#define NS_SWIFT_SENDABLE
#endif
#ifndef NS_SWIFT_NONSENDABLE
#define NS_SWIFT_NONSENDABLE
#endif
#ifndef NS_SWIFT_UI_ACTOR
#define NS_SWIFT_UI_ACTOR
#endif
#ifndef NS_SWIFT_ASYNC
#define NS_SWIFT_ASYNC(x)
#endif
#ifndef NS_SWIFT_ASYNC_NAME
#define NS_SWIFT_ASYNC_NAME(x)
#endif
#ifndef NS_SWIFT_ASYNC_THROWS_ON_FALSE
#define NS_SWIFT_ASYNC_THROWS_ON_FALSE(x)
#endif

/* --- Enum / options macros --- */
#ifndef NS_ENUM
#define NS_ENUM(_type, _name) enum _name : _type _name; enum _name : _type
#endif
#ifndef NS_OPTIONS
#define NS_OPTIONS(_type, _name) CF_OPTIONS(_type, _name)
#endif
#ifndef NS_CLOSED_ENUM
#define NS_CLOSED_ENUM(_type, _name) enum _name : _type _name; enum _name : _type
#endif
#ifndef CF_ENUM
#define CF_ENUM(_type, _name) enum _name : _type _name; enum _name : _type
#endif
#ifndef CF_OPTIONS
#if defined(__cplusplus) && __cplusplus >= 201103L && (__has_extension(cxx_strong_enums) || __has_feature(objc_fixed_enum))
#define CF_OPTIONS(_type, _name) _type _name; enum : _type
#elif !defined(__cplusplus) && __has_feature(objc_fixed_enum)
#define CF_OPTIONS(_type, _name) enum _name : _type _name; enum _name : _type
#else
#define CF_OPTIONS(_type, _name) _type _name; enum
#endif
#endif
#ifndef CF_CLOSED_ENUM
#define CF_CLOSED_ENUM(_type, _name) enum _name : _type _name; enum _name : _type
#endif
#ifndef NS_TYPED_ENUM
#define NS_TYPED_ENUM
#endif
#ifndef NS_TYPED_EXTENSIBLE_ENUM
#define NS_TYPED_EXTENSIBLE_ENUM
#endif
#ifndef NS_STRING_ENUM
#define NS_STRING_ENUM
#endif
#ifndef NS_EXTENSIBLE_STRING_ENUM
#define NS_EXTENSIBLE_STRING_ENUM
#endif
#ifndef NS_ERROR_ENUM
#define NS_ERROR_ENUM(_domain) NS_ENUM(NSInteger,
#endif

/* --- Inline / extern --- */
#ifndef NS_INLINE
#define NS_INLINE static inline
#endif
#ifndef CF_INLINE
#define CF_INLINE static inline
#endif
#ifndef CG_INLINE
#define CG_INLINE static inline
#endif
#ifndef CG_EXTERN
#define CG_EXTERN extern
#endif
#ifndef CF_EXPORT
#define CF_EXPORT extern
#endif
#ifndef FOUNDATION_EXPORT
#define FOUNDATION_EXPORT extern
#endif
#ifndef FOUNDATION_EXTERN
#define FOUNDATION_EXTERN extern
#endif
#ifndef UIKIT_EXTERN
#define UIKIT_EXTERN extern
#endif

/* --- Method attributes --- */
#ifndef NS_DESIGNATED_INITIALIZER
#define NS_DESIGNATED_INITIALIZER
#endif
#ifndef NS_UNAVAILABLE
#define NS_UNAVAILABLE __attribute__((unavailable))
#endif
#ifndef NS_REQUIRES_SUPER
#define NS_REQUIRES_SUPER __attribute__((objc_requires_super))
#endif
#ifndef NS_NOESCAPE
#define NS_NOESCAPE __attribute__((noescape))
#endif
#ifndef NS_RETURNS_RETAINED
#define NS_RETURNS_RETAINED __attribute__((ns_returns_retained))
#endif
#ifndef NS_RETURNS_NOT_RETAINED
#define NS_RETURNS_NOT_RETAINED __attribute__((ns_returns_not_retained))
#endif
#ifndef NS_RETURNS_INNER_POINTER
#define NS_RETURNS_INNER_POINTER __attribute__((objc_returns_inner_pointer))
#endif
#ifndef NS_ROOT_CLASS
#define NS_ROOT_CLASS __attribute__((objc_root_class))
#endif
#ifndef NS_REQUIRES_NIL_TERMINATION
#define NS_REQUIRES_NIL_TERMINATION __attribute__((sentinel(0,1)))
#endif

/* --- Deprecation / class availability --- */
#ifndef NS_CLASS_AVAILABLE
#define NS_CLASS_AVAILABLE(...)
#endif
#ifndef NS_CLASS_DEPRECATED
#define NS_CLASS_DEPRECATED(...)
#endif
#ifndef NS_CLASS_AVAILABLE_IOS
#define NS_CLASS_AVAILABLE_IOS(...)
#endif
#ifndef NS_CLASS_DEPRECATED_IOS
#define NS_CLASS_DEPRECATED_IOS(...)
#endif
#ifndef NS_DEPRECATED
#define NS_DEPRECATED(...)
#endif
#ifndef NS_DEPRECATED_IOS
#define NS_DEPRECATED_IOS(...)
#endif
#ifndef NS_AVAILABLE
#define NS_AVAILABLE(...)
#endif
#ifndef NS_AVAILABLE_IOS
#define NS_AVAILABLE_IOS(...)
#endif

/* --- Format functions --- */
#ifndef NS_FORMAT_FUNCTION
#define NS_FORMAT_FUNCTION(F,A) __attribute__((format(__NSString__, F, A)))
#endif
#ifndef NS_FORMAT_ARGUMENT
#define NS_FORMAT_ARGUMENT(A) __attribute__((format_arg(A)))
#endif

/* --- Extern C --- */
#ifndef CF_EXTERN_C_BEGIN
#ifdef __cplusplus
#define CF_EXTERN_C_BEGIN extern "C" {
#else
#define CF_EXTERN_C_BEGIN
#endif
#endif
#ifndef CF_EXTERN_C_END
#ifdef __cplusplus
#define CF_EXTERN_C_END }
#else
#define CF_EXTERN_C_END
#endif
#endif

/* --- Header audit --- */
#ifndef NS_HEADER_AUDIT_BEGIN
#define NS_HEADER_AUDIT_BEGIN(x)
#endif
#ifndef NS_HEADER_AUDIT_END
#define NS_HEADER_AUDIT_END(x)
#endif

/* --- Misc --- */
#ifndef NS_DURING
#define NS_DURING
#endif
#ifndef NS_HANDLER
#define NS_HANDLER
#endif
#ifndef NS_ENDHANDLER
#define NS_ENDHANDLER
#endif
#ifndef NS_VALID_UNTIL_END_OF_SCOPE
#define NS_VALID_UNTIL_END_OF_SCOPE __attribute__((objc_precise_lifetime))
#endif
#ifndef NS_AUTOMATED_REFCOUNT_UNAVAILABLE
#define NS_AUTOMATED_REFCOUNT_UNAVAILABLE
#endif
"""


def generate_umbrella_header(
    framework_name: str,
    symbols: list[Symbol],
    all_symbols: dict[str, Symbol] | None = None,
) -> str:
    """Generate the main umbrella header for a framework."""
    symbols = [symbol.for_objc() for symbol in symbols]
    lines: list[str] = []
    lines.append(f"// {framework_name}.h - Generated by apple-sdk-gen")
    lines.append(f"// This is a stub header for cross-compilation")
    lines.append("")
    lines.append(COMPAT_PREAMBLE)
    lines.append("")

    # Collect dependencies for cross-framework references.
    imports, external_classes = _collect_dependencies(symbols, framework_name)
    for header in sorted(imports):
        if (header == "objc/NSObject.h" or header in _FOUNDATION_COLLECTION_HEADERS.values()
                or (framework_name == "CoreImage" and header in {"Metal/Metal.h", "OpenGL/CGLTypes.h"})):
            lines.extend(("#ifdef __OBJC__", f"#import <{header}>", "#endif"))
        elif header == "xpc/_xpc_object.h":
            # An SDK with libxpc development headers can supply the same type.
            lines.extend(("#if __has_include(<xpc/xpc.h>)", "#import <xpc/xpc.h>",
                          "#else", f"#import <{header}>", "#endif"))
        else:
            lines.append(f"#import <{header}>")
    if imports:
        lines.append("")

    if framework_name == "CoreGraphics":
        # CGFloat's native width is documented in swift-corelibs-foundation:
        # https://github.com/swiftlang/swift-corelibs-foundation/blob/f41070b9399539519cc0432a75972fdcfd74371f/Sources/Foundation/CGFloat.swift
        lines.extend(("#ifndef CGFLOAT_DEFINED", "#define CGFLOAT_DEFINED 1",
                      "#if __LP64__", "typedef double CGFloat;", "#else",
                      "typedef float CGFloat;", "#endif", "#endif", ""))

    declarations = "\n".join(sym.objc_declaration.render() for sym in symbols if sym.objc_declaration)
    os_object_names = sorted(set(_OS_OBJECT_POINTER.findall(declarations)))
    if os_object_names:
        # Keep the Objective-C protocol or use its C opaque record tag.
        lines.extend((
            "#include <os/object.h>",
            "#if OS_OBJECT_USE_OBJC",
            "#define _APPLE_SDK_GEN_OS_OBJECT_PTR(name, tag) NSObject<OS_ ## name> *",
            "#else",
            "#define _APPLE_SDK_GEN_OS_OBJECT_PTR(name, tag) struct tag *",
        ))
        lines.extend(f"struct {_c_object_tag(name)};" for name in os_object_names)
        lines.extend(("#endif", ""))
    forward_structs = sorted(set(re.findall(r"\bstruct\s+([A-Za-z_]\w*)\b", declarations)))
    if forward_structs:
        lines.extend(f"struct {name};" for name in forward_structs)
        lines.append("")

    # Group symbols by kind for proper ordering
    groups = _group_symbols(symbols)
    objc_string_types = {
        sym.usr for sym in groups["typedef"] if sym.usr and sym.objc_declaration and
        re.fullmatch(r"typedef\s+NSString\s*\*\s*\w+\s*;", sym.objc_declaration.render().strip())
    }
    # Clients reference NSErrorDomain by USR. Its NSString * typedef lives in Foundation.
    # https://developer.apple.com/documentation/foundation/nserrordomain?language=objc
    objc_string_types.add("c:@T@NSErrorDomain")

    forward_classes = external_classes | {sym.objc_name for sym in groups.get("class", [])}
    forward_protocols = {sym.objc_name for sym in groups.get("protocol", [])}
    forward_protocols.update(
        name
        for sym in symbols if sym.objc_declaration
        for token in sym.objc_declaration.tokens if token.kind == TokenKind.TYPE_IDENTIFIER
        for name in re.findall(r"objc\(pl\)([A-Za-z_]\w*?)(?=objc\(|\W|$)", token.precise_identifier or "")
    )

    if forward_classes or forward_protocols:
        lines.append("#ifdef __OBJC__")
    if forward_classes:
        for cls in sorted(forward_classes):
            lines.append(f"@class {cls};")
        lines.append("")

    if forward_protocols:
        for proto in sorted(forward_protocols):
            lines.append(f"@protocol {proto};")
    if forward_classes or forward_protocols:
        lines.extend(("#endif", ""))

    if framework_name == "CoreGraphics" and any(sym.objc_name == "CGDisplayIOServicePort" for sym in groups["func"]):
        # io_object_t also comes from XNU's public device types headers.
        # https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/IOKit/IOTypes.h
        lines.extend(("typedef io_object_t io_service_t;", ""))

    anonymous_values = _ANONYMOUS_ENUM_VALUES.get(framework_name, {})
    tested_groups = TEST_BACKED_ANONYMOUS_ENUMS.get(framework_name, ())
    tested_values = TEST_BACKED_ENUM_VALUES.get(framework_name, {})
    anonymous_cases = set()
    if anonymous_values or tested_groups:
        # DocC gives an anonymous enum group in the C USR but no parent
        # declaration for these cases. Preserve each group in C and C++.
        enum_groups = defaultdict(dict)
        for sym in symbols:
            case = re.fullmatch(r"c:@Ea@(\w+)@(\w+)", sym.usr or "")
            if not case or not sym.is_objc:
                continue
            value = anonymous_values.get(case[2])
            if value is None and case[1] in tested_groups:
                value = tested_values.get(case[2])
            if value is not None:
                available = availability_macro(sym) if case[2] in tested_values else None
                suffix = f" {available}" if available else ""
                enum_groups[case[1]][case[2]] = f"{case[2]}{suffix} = {value}"
        for group in sorted(enum_groups):
            lines.append("enum {")
            lines.extend(f"    {entry}," for _, entry in sorted(enum_groups[group].items()))
            lines.extend(("};", ""))
            anonymous_cases.update(enum_groups[group])

    # Emit complete C types before clients that use them by value.
    for sym in _ordered_c_types(groups, symbols, all_symbols):
        if sym.kind == SymbolKind.ENUM:
            decl = _render_enum_definition(sym, symbols, all_symbols)
            if decl:
                decl = guard_shared_enum(sym.objc_name, decl)
            if decl and sym.framework == "CoreImage":
                decl = f"#ifdef __OBJC__\n{decl}\n#endif"
        elif sym.kind in (SymbolKind.STRUCT, SymbolKind.UNION):
            decl = render_struct_definition(sym, symbols, all_symbols)
        else:
            decl = _render_symbol_declaration(sym, objc_string_types)
        if decl:
            lines.append(decl)
            lines.append("")
            constants = _render_typedef_constants(sym, symbols, all_symbols, anonymous_cases)
            if constants:
                lines.append(constants)
                lines.append("")

    if groups["var"] or groups["func"]:
        lines.extend(("CF_EXTERN_C_BEGIN", ""))

    # Emit global variables
    for sym in groups.get("var", []):
        decl = _render_symbol_declaration(sym, objc_string_types)
        if decl:
            lines.append(decl)
            lines.append("")

    # Emit global functions (substituting inline bodies where known)
    for sym in groups.get("func", []):
        func_name = sym.objc_name
        if func_name in INLINE_FUNCTIONS:
            lines.append(INLINE_FUNCTIONS[func_name])
            lines.append("")
        else:
            decl = _render_symbol_declaration(sym, objc_string_types)
            if decl:
                lines.append(decl)
                lines.append("")

    if groups["var"] or groups["func"]:
        lines.extend(("CF_EXTERN_C_END", ""))
    if groups["protocol"] or groups["class"]:
        lines.append("#ifdef __OBJC__")
    # Emit protocols
    for sym in groups.get("protocol", []):
        block = _render_interface_block(sym, symbols, all_symbols)
        if block:
            lines.append(block)
            lines.append("")

    # A forward declaration cannot stand in for a superclass definition.
    for sym in _ordered_objc_classes(groups["class"]):
        block = _render_interface_block(sym, symbols, all_symbols)
        if block:
            lines.append(block)
            lines.append("")
    if groups["protocol"] or groups["class"]:
        lines.extend(("#endif", ""))
    if os_object_names:
        lines.append("#undef _APPLE_SDK_GEN_OS_OBJECT_PTR")

    return "\n".join(lines)


def _ordered_objc_classes(classes: list[Symbol]) -> list[Symbol]:
    by_name = {symbol.objc_name: symbol for symbol in classes}
    seen: set[int] = set()
    ordered: list[Symbol] = []

    def visit(symbol: Symbol) -> None:
        if id(symbol) in seen:
            return
        seen.add(id(symbol))
        heading = symbol.objc_declaration
        superclass = _OBJC_SUPERCLASS.match(heading.render().strip()) if heading else None
        if superclass and superclass[1] in by_name:
            visit(by_name[superclass[1]])
        ordered.append(symbol)

    for symbol in classes:
        visit(symbol)
    return ordered


def _ordered_c_types(
    groups: dict[str, list[Symbol]],
    symbols: list[Symbol],
    all_symbols: dict[str, Symbol] | None,
) -> list[Symbol]:
    types = groups["typedef"] + groups["enum"] + groups["struct"] + groups["union"]
    by_name = {sym.objc_name: sym for sym in types}
    seen: set[int] = set()
    ordered: list[Symbol] = []

    def visit(sym: Symbol) -> None:
        if id(sym) in seen:
            return
        seen.add(id(sym))
        declarations = [sym.objc_declaration]
        if sym.kind in (SymbolKind.STRUCT, SymbolKind.UNION):
            declarations.extend(
                child.objc_declaration for child in _find_children(sym, symbols, all_symbols)
                if child.kind in (SymbolKind.PROPERTY, SymbolKind.VAR)
            )
        for decl in declarations:
            if decl:
                for token in decl.tokens:
                    if token.kind == TokenKind.TYPE_IDENTIFIER:
                        # A DocC callback type may contain several names in one token.
                        for name in re.findall(r"[A-Za-z_]\w*", token.text):
                            if name in by_name:
                                visit(by_name[name])
        ordered.append(sym)

    for sym in types:
        visit(sym)
    return ordered


def _collect_dependencies(
    symbols: list[Symbol], framework_name: str,
) -> tuple[set[str], set[str]]:
    imports: set[str] = set()
    external_classes: set[str] = set()
    unresolved_kernel_types: set[str] = set()
    for sym in symbols:
        if sym.objc_declaration is None:
            continue
        tokens = sym.objc_declaration.tokens
        for index, token in enumerate(tokens):
            if token.kind != TokenKind.TYPE_IDENTIFIER:
                continue
            # DocC indexes NSObject under ObjectiveC, but objc4 installs it here.
            if token.precise_identifier in {"c:objc(cs)NSObject", "c:objc(pl)NSObject"}:
                imports.add("objc/NSObject.h")
                continue
            if framework_name == "CoreImage" and token.precise_identifier in {
                "c:@T@CGLContextObj", "c:@T@CGLPixelFormatObj",
            }:
                imports.add("OpenGL/CGLTypes.h")
                continue
            identifier = token.identifier or ""
            _, _, path = identifier.partition("/documentation/")
            module = path.split("/", 1)[0]
            if module.casefold() == "xpc" and token.precise_identifier == "c:@T@xpc_object_t":
                imports.add("xpc/_xpc_object.h")
                continue
            if module.casefold() == "simd" or (
                module.casefold() == "kernel" and token.text.strip() in _KERNEL_SIMD_TYPES
            ):
                imports.add("simd/simd.h")
                continue
            if framework_name == "CoreGraphics" and token.precise_identifier == "c:@T@io_service_t":
                imports.add("device/device_types.h")
                continue
            header = _C_TYPE_HEADERS.get(token.precise_identifier)
            if header and (module.casefold() in {"kernel", "driverkit"} or
                           token.precise_identifier in {"c:@T@mach_port_t", "c:@T@CFMachPortRef", "c:@S@sockaddr"}):
                if header.partition("/")[0].casefold() != framework_name.casefold():
                    imports.add(header)
                continue
            if module.casefold() == "dispatch":
                imports.add("dispatch/dispatch.h")
                continue
            if module.casefold() == "objectivec" and token.precise_identifier in _OBJC_PREAMBLE_TYPES:
                continue
            framework = FRAMEWORK_NAME_MAPPINGS.get(module, module)
            if framework.casefold() == framework_name.casefold():
                continue

            if not framework and framework_name != "Foundation":
                generic = re.fullmatch(r"c:Q\$objc\(cs\)(\w+)", token.precise_identifier or "")
                if generic and generic[1] in _FOUNDATION_COLLECTION_HEADERS:
                    imports.add(_FOUNDATION_COLLECTION_HEADERS[generic[1]])
                    continue

            # A pointer to an Objective-C class does not require its definition.
            class_usr = re.fullmatch(r"c:objc\(cs\)([A-Za-z_]\w*)", token.precise_identifier or "")
            if class_usr and token.text.strip() == class_usr[1]:
                following = next(
                    (part.text.lstrip() for part in tokens[index + 1:] if part.text.strip()),
                    "",
                )
                if following.startswith("*"):
                    external_classes.add(class_usr[1])
                    continue
            if not framework:
                continue
            if module.casefold() == "kernel":
                unresolved_kernel_types.add(token.precise_identifier or token.text)
                continue
            imports.add(f"{framework}/{framework}.h")
    if unresolved_kernel_types:
        logger.warning("%s: no public header mapped for DocC Kernel types: %s",
                       framework_name, ", ".join(sorted(unresolved_kernel_types)))
    return imports, external_classes


def _group_symbols(symbols: list[Symbol]) -> dict[str, list[Symbol]]:
    groups: dict[str, list[Symbol]] = defaultdict(list)
    seen: set[str] = set()
    for sym in symbols:
        if not sym.is_objc:
            continue
        # A C function can have both a standalone topic and a Swift member page.
        key = sym.usr if sym.kind == SymbolKind.FUNC and sym.usr else sym.identifier or sym.title
        if key in seen:
            continue
        seen.add(key)

        if sym.kind == SymbolKind.CLASS:
            groups["class"].append(sym)
        elif sym.kind == SymbolKind.PROTOCOL:
            groups["protocol"].append(sym)
        elif sym.kind == SymbolKind.ENUM:
            groups["enum"].append(sym)
        elif sym.kind in (SymbolKind.TYPEALIAS, SymbolKind.TYPEDEF):
            groups["typedef"].append(sym)
        elif sym.kind == SymbolKind.FUNC:
            groups["func"].append(sym)
        elif sym.kind == SymbolKind.VAR:
            groups["var"].append(sym)
        elif sym.kind == SymbolKind.STRUCT:
            groups["struct"].append(sym)
        elif (sym.kind == SymbolKind.UNION and sym.framework == "CoreText"
              and sym.objc_name in _CORETEXT_SFNT_UNION_FIELDS):
            groups["union"].append(sym)
    return groups


def _render_symbol_declaration(sym: Symbol, objc_string_types: set[str]) -> str | None:
    if not sym.objc_declaration:
        return None

    if sym.kind == SymbolKind.FUNC:
        decl_text = _render_c_callbacks(sym.objc_declaration, TokenKind.INTERNAL_PARAM).strip()
    else:
        decl_text = sym.objc_declaration.render().strip()
    if not decl_text:
        return None

    decl_text = _OS_OBJECT_POINTER.sub(
        lambda match: f"_APPLE_SDK_GEN_OS_OBJECT_PTR({match[1]}, {_c_object_tag(match[1])}) ",
        decl_text,
    )
    if sym.kind == SymbolKind.TYPEALIAS:
        # DocC can render a callback as an abstract type followed by its name.
        decl_text = re.sub(
            r"^(typedef\s+.*?)\(\s*([*^])\s*\)\s*(\(.*\))\s+([A-Za-z_]\w*)(;?)$",
            r"\1(\2\4)\3\5",
            decl_text,
            flags=re.DOTALL,
        )
        decl_text = re.sub(
            r"^(typedef\s+.+?)\s*((?:\[[^\[\]]*\]\s*)+)([A-Za-z_]\w*)(;?)$",
            lambda match: f"{match[1]} {match[3]}{match[2].rstrip()}{match[4]}",
            decl_text,
        )

    if sym.kind == SymbolKind.FUNC and sym.usr in NATIVE_EXTERN_PATHS.get(sym.framework, {}).values():
        # Reviewed DocC declarations can omit extern and glue a typedef return
        # type to the function name.
        name = sym.objc_name
        decl_text = re.sub(rf"(?<=\w){re.escape(name)}(?=\()", f" {name}", decl_text, count=1)
        if not decl_text.startswith("extern "):
            decl_text = "extern " + decl_text
        decl_text = decl_text.replace(f"{name}()", f"{name}(void)", 1)

    if sym.framework == "CoreGraphics" and sym.objc_name == "CGDisplayReconfigurationCallBack":
        # The callback uses the option typedef, which is an integer in C++.
        decl_text = decl_text.replace("enum CGDisplayChangeSummaryFlags", "CGDisplayChangeSummaryFlags")

    avail = availability_macro(sym)
    dep = deprecated_macro(sym)
    suffix = ""
    if dep:
        suffix = f" {dep}"
    elif avail:
        suffix = f" {avail}"

    initializer = ""
    if sym.kind == SymbolKind.VAR and decl_text.startswith("static const ") and "=" not in decl_text:
        values = {
            "Metal": METAL_CONSTANT_INITIALIZERS,
            "UserNotifications": USER_NOTIFICATIONS_CONSTANT_INITIALIZERS,
        }.get(sym.framework, CORE_GRAPHICS_CONSTANT_INITIALIZERS)
        value = values.get(sym.objc_name)
        if value is not None:
            initializer = f" = {value}"
    declaration = f"{decl_text.removesuffix(';')}{suffix}{initializer};" if not decl_text.endswith("}") else f"{decl_text}{suffix}"
    if (re.search(r"\b(?:id|Class)\s*<", decl_text)
            or re.search(r"\bNSString\s*\*", decl_text)
            or any(token.precise_identifier in objc_string_types for token in sym.objc_declaration.tokens)):
        return f"#ifdef __OBJC__\n{declaration}\n#endif"
    return declaration


_NOTIFICATION_DELEGATE_USR = "c:objc(pl)UNUserNotificationCenterDelegate"
_NOTIFICATION_RESPONSE_USR = (
    _NOTIFICATION_DELEGATE_USR
    + "(im)userNotificationCenter:didReceiveNotificationResponse:withCompletionHandler:"
)
# These complete requirement sets were checked against the native protocols.
_REVIEWED_PROTOCOL_REQUIREMENTS = {
    "c:objc(pl)AVAudioPlayerDelegate",
    "c:objc(pl)AVAudioRecorderDelegate",
    "c:objc(pl)AVSpeechSynthesizerDelegate",
    "c:objc(pl)CIFilter",
    "c:objc(pl)CLLocationManagerDelegate",
    "c:objc(pl)MDLLightProbeIrradianceDataSource",
    "c:objc(pl)MDLTransformComponent",
    _NOTIFICATION_DELEGATE_USR,
}


def _is_optional_protocol_member(protocol: Symbol, member: Symbol) -> bool:
    """The Swift overlay retains optionality for imported Objective-C members."""
    if not protocol.usr or not member.usr or not member.swift_declaration:
        return False
    if not member.usr.startswith((f"{protocol.usr}(im)", f"{protocol.usr}(cm)", f"{protocol.usr}(py)")):
        return False
    tokens = member.swift_declaration.tokens
    return bool(tokens and tokens[0].kind == TokenKind.KEYWORD and tokens[0].text == "optional")


def _render_interface_block(
    sym: Symbol,
    all_framework_symbols: list[Symbol],
    all_symbols: dict[str, Symbol] | None = None,
) -> str | None:
    if sym.objc_declaration is None:
        return None

    heading = sym.objc_declaration.render().strip().removesuffix(";")
    if not heading:
        return None
    avail = availability_macro(sym)
    lines = [avail, heading] if avail else [heading]

    reviewed_requirements = sym.kind == SymbolKind.PROTOCOL and sym.usr in _REVIEWED_PROTOCOL_REQUIREMENTS
    optional = False
    # Find child members
    children = _find_children(sym, all_framework_symbols, all_symbols)
    for child in children:
        if not child.objc_declaration:
            continue
        child_decl = child.objc_declaration.render().strip()
        # DocC topics also link related global types and variables.
        if not child_decl.startswith(("-", "+", "@property")):
            continue
        if reviewed_requirements:
            next_optional = _is_optional_protocol_member(sym, child)
            if next_optional != optional:
                lines.append("@optional" if next_optional else "@required")
                optional = next_optional
        child_avail = availability_macro(child)
        child_suffix = f" {child_avail}" if child_avail else ""
        declaration = child_decl.removesuffix(";")
        if sym.usr == _NOTIFICATION_DELEGATE_USR and child.usr == _NOTIFICATION_RESPONSE_USR:
            # The ObjC DocC parameter description explicitly specifies no arguments.
            declaration = re.sub(
                r"(withCompletionHandler:\s*\(\s*void\s*\(\s*\^\s*\)\s*)\(\s*\)",
                r"\g<1>(void)", declaration,
            )
        # Some DocC properties place the name after an abstract block type.
        declaration = re.sub(
            r"^(@property\b.*?)\(\s*\^\s*\)\s*(\(.*\))\s+([A-Za-z_]\w*)$",
            r"\1(^\3)\2", declaration,
        )
        if declaration == "@property (getter=isTemplate) BOOL template":
            # Keep the public accessors in Objective-C++, where template is reserved.
            lines.extend((
                "#ifdef __cplusplus",
                f"- (BOOL)isTemplate{child_suffix};",
                f"- (void)setTemplate:(BOOL)value{child_suffix};",
                "#else",
                f"{declaration}{child_suffix};",
                "#endif",
            ))
        else:
            lines.append(f"{declaration}{child_suffix};")

    lines.append("@end")
    return "\n".join(lines)


def _render_typedef_constants(
    sym: Symbol, symbols: list[Symbol], all_symbols: dict[str, Symbol] | None,
    anonymous_cases: set[str],
) -> str | None:
    if not sym.children:
        return None
    # DocC lists the cases of some anonymous C enums under a separate typedef.
    # Their USRs distinguish these compile-time constants from exported data.
    constants: dict[str, str] = {}
    for child in _find_children(sym, symbols, all_symbols):
        case = re.fullmatch(r"c:@Ea@\w+@([A-Za-z_]\w*)", child.usr or "")
        if case and case[1] not in anonymous_cases and (value := get_case_value(case[1])) is not None:
            constants[case[1]] = value
    if not constants:
        return None
    return "\n".join(["enum {", *(f"    {name} = {value}," for name, value in constants.items()), "};"])


def _render_enum_definition(
    sym: Symbol,
    all_framework_symbols: list[Symbol],
    all_symbols: dict[str, Symbol] | None = None,
) -> str | None:
    """Render an enum with case values from child symbols and the known-values table."""
    if not sym.is_objc:
        return None

    decl_text = sym.objc_declaration.render().strip() if sym.objc_declaration else ""
    if not decl_text:
        return None

    avail = availability_macro(sym)
    suffix = f" {avail}" if avail else ""

    # DocC can give the typedef name after a placeholder enum body.
    placeholder = re.fullmatch(
        r"(typedef\s+enum(?:\s+[^{}]+)?)\s*\{\s*(?:\.\.\.|…)\s*\}\s*([A-Za-z_]\w*)\s*;?",
        decl_text,
    )
    if "{" in decl_text and not placeholder:
        return decl_text.rstrip(";") + suffix + ";"

    header = placeholder[1].rstrip() if placeholder else decl_text.rstrip(";").rstrip()
    alias = f" {placeholder[2]}" if placeholder else ""
    tag = re.fullmatch(r"enum\s+([A-Za-z_]\w*)(?:\s*:\s*([^{}]+))?", header)
    typedef = f"\ntypedef enum {tag[1]} {tag[1]}{suffix};" if tag else ""
    bitmap_flags = bool(tag and tag[1] == "CGBitmapInfo")
    native_options = bool(tag and tag[1] in _NATIVE_OPTIONS_ENUMS.get(sym.framework, ()))
    verified_values = _VERIFIED_ENUM_VALUES.get(sym.framework)
    if sym.framework == "AVFAudio" and sym.objc_name in AVFAUDIO_SESSION_ENUMS:
        verified_values = TEST_BACKED_ENUM_VALUES["AVFAudio"]
    if bitmap_flags:
        # The public type is a uint32_t bitmask, with separately named flags.
        # In C++, combining flags with | must produce a usable CGBitmapInfo.
        typedef = f"\ntypedef uint32_t CGBitmapInfo{suffix};"
        header = "enum : uint32_t"
        suffix = ""
    elif tag:
        header = f"enum{suffix} {header.removeprefix('enum').lstrip()}"
        suffix = ""

    # Find child enum cases
    children = _find_children(sym, all_framework_symbols, all_symbols)
    cases = [c for c in children if c.kind == SymbolKind.ENUM_CASE]
    if sym.framework == "Network" and sym.usr and sym.usr.startswith("c:@EA@"):
        # DocC can omit topic links for cases identified by this typedef's USR.
        existing = {case.usr for case in cases}
        cases.extend(case for case in all_framework_symbols
                     if case.kind == SymbolKind.ENUM_CASE and case.usr
                     and case.usr.startswith(sym.usr + "@") and case.usr not in existing)
    if sym.framework in TEST_BACKED_ENUM_VALUES and sym.usr and sym.usr.startswith("c:@E@"):
        # Some native cases are documented independently of their parent topic.
        seen_cases = {case.usr for case in cases}
        supported = TEST_BACKED_ENUM_VALUES[sym.framework]
        cases.extend(case for case in all_framework_symbols
                     if case.kind == SymbolKind.ENUM_CASE and case.usr
                     and case.usr.startswith(sym.usr + "@") and case.usr not in seen_cases
                     and case.objc_name in supported)

    if placeholder:
        raw_name = f"{_normalize_path(sym.identifier)}/rawvalue"
        raw_value = (all_symbols or {}).get(raw_name)
        raw_decl = raw_value.swift_declaration if raw_value else None
        raw_type = re.fullmatch(r"var rawValue: (U?Int(?:8|16|32|64))", raw_decl.render()) if raw_decl else None
        if raw_type and header == "typedef enum":
            # DocC supplies the imported C enum's integer representation separately.
            header += f" {placeholder[2]} : {_SWIFT_TO_C_TYPES[raw_type[1]]}"
    elif not cases:
        if bitmap_flags:
            return typedef.lstrip()
        return f"{header}{suffix};{typedef}"

    # Determine if this is an NS_OPTIONS bitmask enum
    enum_name = sym.objc_name
    options = is_options_enum(enum_name) or "NS_OPTIONS" in decl_text or "CF_OPTIONS" in decl_text

    # Build enum body
    # Extract the base type from the declaration, e.g.
    #   "typedef NS_ENUM(NSInteger, NSComparisonResult)"  ->  header is same
    #   "enum NSComparisonResult : NSInteger"              ->  need to open body
    # We re-emit the declaration up to (but not including) the trailing ;, then { cases }
    case_lines = []
    for i, case_sym in enumerate(cases):
        case_name = case_sym.objc_name or case_sym.title
        explicit = re.fullmatch(
            rf"{re.escape(case_name)}\s*=\s*([+-]?(?:0[xX][0-9a-fA-F]+|\d+)[uUlL]*)\s*[,;]?",
            case_sym.objc_declaration.render().strip() if case_sym.objc_declaration else "",
        )
        known_val = explicit[1] if explicit else (
            verified_values.get(case_name) if verified_values is not None else get_case_value(case_name)
        )
        if known_val is not None:
            annotate_case = (
                verified_values is not None or case_name in NETWORK_NEWER_ENUM_CASES
                or case_name in TEST_BACKED_ENUM_VALUES.get(sym.framework, {})
            )
            case_availability = availability_macro(case_sym) if annotate_case else None
            if sym.framework in ("CoreGraphics", "CoreText") and annotate_case:
                case_availability = deprecated_macro(case_sym) or case_availability
            case_suffix = f" {case_availability}" if case_availability and case_availability != avail else ""
            case_lines.append(f"    {case_name}{case_suffix} = {known_val},")
        elif placeholder or verified_values is not None:
            # A documented name and its ordering do not establish its value.
            continue
        elif options:
            # Power-of-two fallback for bitmask enums
            case_lines.append(f"    {case_name} = (1 << {i}),")
        else:
            # Auto-increment: just emit the name and let the compiler assign
            case_lines.append(f"    {case_name} = {i},")

    if not case_lines:
        if verified_values is not None and tag:
            return f"{header}{suffix};{typedef}"
        opaque = re.fullmatch(r"typedef\s+enum\s+([A-Za-z_]\w*)\s*:\s*(.+)", header)
        if opaque:
            return f"enum{suffix} {opaque[1]} : {opaque[2]};\ntypedef enum {opaque[1]}{alias}{suffix};"
        return None
    if sym.framework == "Network" and placeholder and placeholder[1].rstrip() == "typedef enum":
        # The Objective-C declaration uses a plain C enum. The Swift raw type
        # is useful for forward declarations but changes C enumerator types.
        header = "typedef enum"
    if sym.framework == "ColorSync" and sym.objc_name in ("ColorSyncDataDepth", "ColorSyncAlphaInfo"):
        # DocC lists these as named C enums with ordinary C enumerators.
        lines = [f"enum{f' {avail}' if avail else ''} {tag[1]} {{"]
    elif tag and tag[2] and (
            tag[1] in TEST_BACKED_CF_OPTIONS.get(sym.framework, ())
            or tag[1] in TEST_BACKED_CF_ENUMS.get(sym.framework, ())):
        macro = "CF_OPTIONS" if tag[1] in TEST_BACKED_CF_OPTIONS.get(sym.framework, ()) else "CF_ENUM"
        lines = [f"typedef {macro}({tag[2]}, {tag[1]}) {{"]
        typedef = ""
        suffix = f" {avail}" if avail else ""
    elif native_options and tag and tag[2]:
        # Apple's CF_OPTIONS uses an integer typedef in C++ so callers can
        # assign the result of a bitwise operation to the option type.
        # https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/CFAvailability.h
        name = tag[1]
        base = header.split(":", 1)[1].strip()
        enum_availability = f" {avail}" if avail else ""
        typedef_availability = enum_availability if sym.framework == "UserNotifications" else ""
        lines = [
            "#ifdef __cplusplus",
            f"typedef {base} {name}{typedef_availability};",
            f"enum{enum_availability} : {base} {{",
            "#else",
            f"{header} {{",
            "#endif",
        ]
        typedef = f"\n#ifndef __cplusplus{typedef}\n#endif"
    else:
        lines = [f"{header} {{"]
    lines.extend(case_lines)
    lines.append(f"}}{alias}{suffix};{typedef}")
    return "\n".join(lines)


_CORETEXT_SFNT_UNION_FIELDS = {
    # Use the manual's numeric format order. The first member controls positional initialization.
    "BslnFormatUnion": ("fmt0Part", "fmt1Part", "fmt2Part", "fmt3Part"),
    "KernFormatSpecificHeader": ("orderedList", "stateTable", "simpleArray", "indexArray"),
    "KerxFormatSpecificHeader": ("orderedList", "stateTable", "simpleArray", "controlPoint", "indexArray"),
    "SFNTLookupFormatSpecificHeader": ("theArray", "segment", "single", "trimmedArray", "vector"),
    "MortSpecificSubtable": ("rearrangement", "contextual", "ligature", "swash", "insertion"),
    "MorxSpecificSubtable": ("rearrangement", "contextual", "ligature", "swash", "insertion"),
}

_CORETEXT_SFNT_RECORD_FAMILIES = (
    "ALMX", "AnchorPoint", "Ankr", "Bsln", "FontVariation", "Just", "Kern", "Kerx", "Lcar",
    "Ltag", "Mort", "Morx", "Opbd", "Prop", "ROTA", "SFNT", "ST", "Trak", "sfnt",
)


def _with_record_packing(sym: Symbol, declaration: str) -> str:
    if sym.framework == "CoreText" and sym.objc_name.startswith(_CORETEXT_SFNT_RECORD_FAMILIES):
        # These file-format records permit words at two-byte boundaries.
        # https://developer.apple.com/fonts/TrueType-Reference-Manual/RM06/Chap6Tables.html
        return f"#pragma pack(push, 2)\n{declaration}\n#pragma pack(pop)"
    if sym.framework == "CoreMedia" and sym.usr == "c:@SA@CMBlockBufferCustomBlockSource":
        # DocC omits packing. The macios binding specifies four-byte packing.
        # https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/CoreMedia/CMCustomBlockAllocator.cs#L42-L49
        return f"#pragma pack(push, 4)\n{declaration}\n#pragma pack(pop)"
    return declaration


def render_struct_definition(
    sym: Symbol,
    all_framework_symbols: list[Symbol],
    all_symbols: dict[str, Symbol] | None = None,
) -> str | None:
    """Render a C record with field definitions from child symbols."""
    if not sym.is_objc:
        return None

    decl_text = sym.objc_declaration.render().strip() if sym.objc_declaration else ""
    if not decl_text:
        return None

    avail = availability_macro(sym)
    suffix = f" {avail}" if avail else ""

    # DocC uses a placeholder body when it lists the fields separately.
    decl_text = re.sub(r"\s*\{\s*(?:\.\.\.|…)\s*\}", "", decl_text)

    # If the declaration already has a body, pass through
    if "{" in decl_text:
        if not decl_text.endswith(";"):
            decl_text += ";"
        return _with_record_packing(sym, f"{decl_text}{suffix}")

    if sym.framework == "Metal" and sym.usr in METAL_RECORDS:
        return f"{METAL_RECORDS[sym.usr]}{suffix};"

    # Try to build the struct body from child symbols
    children = _find_children(sym, all_framework_symbols, all_symbols)
    fields: dict[str, str] = {}
    for child in children:
        if child.kind not in (SymbolKind.PROPERTY, SymbolKind.VAR):
            continue
        field_line = _normalize_struct_field(child)
        if field_line:
            fields[child.title] = field_line

    if sym.kind == SymbolKind.UNION:
        order = _CORETEXT_SFNT_UNION_FIELDS.get(sym.objc_name, ())
        # Every variant must have a declaration and its own one-member initializer.
        initializers = {member for member in sym.memberwise_initializers if len(member) == 1}
        if not order or set(order) != fields.keys() or initializers != {(name,) for name in order}:
            return None
        body = "\n".join(f"    {fields[name]}" for name in order)
        return _with_record_packing(sym, f"typedef union {sym.objc_name} {{\n{body}\n}} {sym.objc_name}{suffix};")

    orders = [order for order in sym.memberwise_initializers
              if len(order) == len(fields) and set(order) == fields.keys()]
    tag = re.fullmatch(r"(?:typedef\s+)?struct\s+([A-Za-z_]\w*)\s*;?", decl_text)
    if len(orders) != 1:
        if tag:
            return f"typedef struct {tag[1]} {tag[1]}{suffix};"
        return f"{decl_text.removesuffix(';')}{suffix};"

    # Build "struct Name { ... };" from the declaration
    struct_name = sym.objc_name
    # Extract the typedef prefix if present, e.g. "typedef struct CGPoint CGPoint"
    # Common patterns:
    #   "struct CGPoint;"
    #   "typedef struct CGPoint CGPoint;"
    #   "typedef struct CGPoint { ... } CGPoint;"
    lines = [f"typedef struct {struct_name} {{"]
    lines.extend(f"    {fields[name]}" for name in orders[0])
    lines.append(f"}} {struct_name}{suffix};")
    return _with_record_packing(sym, "\n".join(lines))


def _normalize_struct_field(child: Symbol) -> str | None:
    """Convert a child symbol into a C struct field declaration.

    Handles both C-style ("CGFloat x;") and Swift-style ("var x: CGFloat")
    declarations that come from the ObjC or Swift declaration.
    """
    # Prefer ObjC declaration
    if child.objc_declaration:
        decl = _render_c_callbacks(child.objc_declaration, TokenKind.IDENTIFIER).strip()
        if re.match(r"extern\b", decl):
            return None
        if decl:
            # Already C-style: "CGFloat x" or "CGFloat x;"
            if not decl.endswith(";"):
                decl += ";"
            return decl

    # Fall back to Swift declaration and convert
    if child.swift_declaration:
        decl = child.swift_declaration.render().strip()
        if decl:
            return _swift_field_to_c(decl, child.title)

    return None


def _render_c_callbacks(declaration: Declaration, name_kind: TokenKind) -> str:
    # DocC can put the whole abstract callback type in one token and the
    # parameter or field name in the next. Only fill the outer pointer slot.
    tokens = declaration.tokens.copy()
    for index in reversed(range(len(tokens))):
        token = tokens[index]
        if token.kind != TokenKind.TYPE_IDENTIFIER:
            continue
        callback = re.fullmatch(r"([^()]+)\(([*^])\)(\(.*\))", token.text, re.DOTALL)
        if not callback:
            continue
        name_index = index + 1
        while name_index < len(tokens) and not tokens[name_index].text.strip():
            name_index += 1
        if name_index < len(tokens) and tokens[name_index].kind == name_kind:
            return_type, pointer, parameters = callback.groups()
            text = f"{return_type}({pointer}{tokens[name_index].text}){parameters}"
            tokens[index:name_index + 1] = [replace(token, text=text)]
    return replace(declaration, tokens=tokens).render()


# Maps Swift types seen in struct fields to their C equivalents
_SWIFT_TO_C_TYPES: dict[str, str] = {
    "Double": "double",
    "Float": "float",
    "Float64": "Float64",
    "Float32": "Float32",
    "Int": "NSInteger",
    "UInt": "NSUInteger",
    "Int8": "int8_t",
    "Int16": "int16_t",
    "Int32": "int32_t",
    "Int64": "int64_t",
    "UInt8": "uint8_t",
    "UInt16": "uint16_t",
    "UInt32": "uint32_t",
    "UInt64": "uint64_t",
    "Bool": "BOOL",
    "CGFloat": "CGFloat",
    "CGPoint": "CGPoint",
    "CGSize": "CGSize",
    "CGRect": "CGRect",
    "CFIndex": "CFIndex",
    "CFRange": "CFRange",
    "CFTimeInterval": "CFTimeInterval",
    "CMTimeValue": "int64_t",
    "CMTimeScale": "int32_t",
    "CMTimeFlags": "uint32_t",
    "CMTimeEpoch": "int64_t",
}


def _swift_field_to_c(swift_decl: str, field_name: str) -> str | None:
    """Convert 'var x: CGFloat' to 'CGFloat x;'."""
    # Pattern: "var name: Type" or "let name: Type"
    stripped = swift_decl.strip().rstrip(";")
    if stripped.startswith(("var ", "let ")):
        stripped = stripped[4:].strip()
    colon_idx = stripped.find(":")
    if colon_idx < 0:
        return None
    swift_type = stripped[colon_idx + 1:].strip()
    c_type = _SWIFT_TO_C_TYPES.get(swift_type, swift_type)
    return f"{c_type} {field_name};"


def _normalize_path(identifier: str) -> str:
    """Extract and normalize the documentation path for comparison.

    Handles both formats:
    - doc://com.apple.foundation/documentation/Foundation/NSString/length
    - /documentation/foundation/nsstring/length
    """
    if "/documentation/" in identifier:
        path = "/documentation/" + identifier.split("/documentation/", 1)[1]
    else:
        path = identifier
    return path.lower().rstrip("/")


def _find_children(
    parent: Symbol,
    all_framework_symbols: list[Symbol],
    all_symbols: dict[str, Symbol] | None = None,
) -> list[Symbol]:
    child_paths_normalized = {_normalize_path(cp) for cp in parent.children}

    children: list[Symbol] = []
    seen: set[str] = set()

    for sym in all_framework_symbols:
        if not sym.identifier:
            continue
        norm = _normalize_path(sym.identifier)
        if norm in child_paths_normalized and norm not in seen:
            seen.add(norm)
            children.append(sym)

    if all_symbols:
        for cp in parent.children:
            norm = _normalize_path(cp)
            if norm in seen:
                continue
            if norm in all_symbols:
                seen.add(norm)
                children.append(all_symbols[norm].for_objc())

    return children

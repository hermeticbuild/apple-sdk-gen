"""Project the two macOS desktop OpenGL profiles from Khronos gl.xml."""

from pathlib import Path
import sys
from xml.etree import ElementTree


PROFILES = {
    "gl.h": ("compatibility", (2, 1)),
    "gl3.h": ("core", (4, 1)),
}

# These declarations use a signed internalformat in the older published
# Khronos headers used by macOS.
# https://chromium.googlesource.com/chromium/deps/mesa/+/ff34f1e559362fbff2c693ed16effb3046dba8e9/include/GL/glext.h
SIGNED_INTERNAL_FORMAT = {"glTexImage2DMultisample", "glTexImage3DMultisample"}

# These fixed-width and pointer-width types have no separate calling
# convention on the macOS targets supported by this recipe.
PLATFORM_TYPES = {
    "khronos_float_t": "float",
    "khronos_int8_t": "int8_t",
    "khronos_uint8_t": "uint8_t",
    "khronos_int16_t": "int16_t",
    "khronos_uint16_t": "uint16_t",
    "khronos_int64_t": "int64_t",
    "khronos_uint64_t": "uint64_t",
    "khronos_intptr_t": "intptr_t",
    "khronos_ssize_t": "ptrdiff_t",
}

HEADER = """// Generated from the Khronos OpenGL Registry (gl.xml).
// Copyright 2013-2026 The Khronos Group Inc.
// SPDX-License-Identifier: Apache-2.0
#pragma once
"""


def select_profile(registry, profile, maximum):
    features = []
    names = {kind: set() for kind in ("command", "enum", "type")}
    for feature in registry.findall("feature[@api='gl']"):
        version = tuple(int(part) for part in feature.attrib["number"].split("."))
        if version > maximum:
            continue
        features.append(feature.attrib["name"])
        for block in feature:
            if block.tag not in ("require", "remove") or block.get("profile") not in (None, profile):
                continue
            for entry in block:
                if entry.tag in names:
                    update = names[entry.tag].add if block.tag == "require" else names[entry.tag].discard
                    update(entry.attrib["name"])
    return features, names


def render_type(element):
    declaration = "".join(element.itertext())
    if element.get("requires") == "khrplatform":
        prefix, source_type, rest = declaration.split(" ", 2)
        declaration = f"{prefix} {PLATFORM_TYPES[source_type]} {rest}"
    return declaration


def render_profile(profile, features, names, commands, enumerants):
    declarations = []
    pointers = []
    for name in sorted(names["command"]):
        command = commands[name]
        result = "".join(command.find("proto").itertext())
        parameters = ["".join(param.itertext()) for param in command.findall("param")]
        if name in SIGNED_INTERNAL_FORMAT:
            parameters = ["GLint internalformat" if param == "GLenum internalformat" else param for param in parameters]
        arguments = ", ".join(parameters) or "void"
        declarations.append(f"extern {result}({arguments}) _OPENGL_DEPRECATED;")
        if profile == "core":
            return_type = result.removesuffix(name).rstrip()
            pointers.append(f"typedef {return_type} (APIENTRYP PFN{name.upper()}PROC)({arguments});")

    lines = [HEADER, "#include <OpenGL/gltypes.h>", ""]
    if profile == "core":
        lines.extend(("#ifndef APIENTRY", "#define APIENTRY", "#endif",
                      "#ifndef APIENTRYP", "#define APIENTRYP APIENTRY *", "#endif",
                      "#ifndef GLAPI", "#define GLAPI extern", "#endif", ""))
    lines.extend(f"#define {feature} 1" for feature in features)
    lines.append("")
    lines.extend(f"#define {name} {enumerants[name]}" for name in sorted(names["enum"]))
    lines.extend(("", "#ifdef GL_SILENCE_DEPRECATION", "#define _OPENGL_DEPRECATED", "#else",
                  "#define _OPENGL_DEPRECATED __attribute__((availability(macos,deprecated=10.14)))",
                  "#endif", "", "#ifdef __cplusplus", 'extern "C" {', "#endif", ""))
    lines.extend(pointers)
    if pointers:
        lines.append("")
    lines.extend(declarations)
    lines.extend(("", "#ifdef __cplusplus", "}", "#endif", "", "#undef _OPENGL_DEPRECATED", ""))
    return "\n".join(lines)


def main(xml, headers):
    registry = ElementTree.parse(xml)
    commands = {command.findtext("proto/name"): command for command in registry.findall("commands/command")}
    enumerants = {
        item.attrib["name"]: item.attrib["value"] + item.get("type", "")
        for item in registry.findall("enums/enum") if item.get("api") in (None, "gl")
    }
    # Preserve the legacy 20 attribute bits documented in the older GL header.
    # https://chromium.googlesource.com/chromium/deps/mesa/+/457812d99a213dedf1c4cd38018ff48118d0c44f/include/GL/gl.h
    enumerants["GL_ALL_ATTRIB_BITS"] = "0x000fffff"

    types = set()
    for header, (profile, maximum) in PROFILES.items():
        features, names = select_profile(registry, profile, maximum)
        if profile == "core":
            # The older desktop header declares attachments 0 through 15.
            names["enum"].difference_update(f"GL_COLOR_ATTACHMENT{index}" for index in range(16, 32))
            # The 3.3 compatibility specification describes this quad mode.
            names["enum"].discard("GL_QUADS_FOLLOW_PROVOKING_VERTEX_CONVENTION")
        else:
            # The desktop legacy header follows the Mesa GL 1.1 macro boundary.
            features.remove("GL_VERSION_1_0")
        types.update(names["type"])
        for name in names["command"]:
            types.update(typename.text for typename in commands[name].findall(".//ptype"))
        (headers / header).write_text(render_profile(profile, features, names, commands, enumerants))

    lines = [HEADER, "#include <stddef.h>", "#include <stdint.h>", ""]
    for element in registry.findall("types/type"):
        name = element.findtext("name") or element.get("name")
        if name in types:
            lines.append(render_type(element))
            types.remove(name)
    if types:
        raise ValueError(f"OpenGL types missing from the registry: {sorted(types)}")
    (headers / "gltypes.h").write_text("\n".join([*lines, ""]))


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))

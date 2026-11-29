"""Render the macOS CGL interface from the pinned apitrace and Servo projects."""

import re
import sys
from pathlib import Path


def write_header(directory, name, content):
    (directory / name).write_text("#pragma once\n\n" + content + "\n")


def write_enums(source):
    enums = {}
    for name, kind, value in re.findall(
        r"^pub const (kCGL\w+): (CGL\w+) = (\d+);$", source, re.MULTILINE
    ):
        enums.setdefault(kind, {})[name] = int(value)

    # Apple CGL Reference, Renderer Properties and Result Codes.
    enums["CGLRendererProperty"] = {
        "kCGLRPRendererID": 70,
        "kCGLRPAccelerated": 73,
        "kCGLRPDisplayMask": 84,
    }
    return "\n\n".join(
        f"typedef enum _{kind} {{\n"
        + "".join(f"    {name} = {value},\n" for name, value in members.items())
        + f"}} {kind};"
        for kind, members in enums.items()
    )


def declarations(functions):
    return "\n".join(f"extern {function.prototype()} CGL_DEPRECATED;" for function in functions)


def extern_c(content):
    return (
        "#ifdef __cplusplus\nextern \"C\" {\n#endif\n"
        + content
        + "\n#ifdef __cplusplus\n}\n#endif"
    )


def main(source_root, headers):
    sys.path.insert(0, str(source_root / "apitrace"))
    from specs.cglapi import cglapi

    rust = (source_root / "cgl-rs/src/cgl.rs").read_text()
    write_header(headers, "gltypes.h", """typedef unsigned int GLenum;
typedef unsigned int GLbitfield;
typedef unsigned int GLuint;
typedef int GLint;
typedef int GLsizei;""")
    write_header(headers, "CGLTypes.h", """#include <OpenGL/gltypes.h>

typedef struct _CGLContextObject *CGLContextObj;
typedef struct _CGLPixelFormatObject *CGLPixelFormatObj;
typedef struct _CGLRendererInfoObject *CGLRendererInfoObj;
typedef struct _CGLPBufferObject *CGLPBufferObj;

#ifdef GL_SILENCE_DEPRECATION
#define CGL_DEPRECATED
#else
#define CGL_DEPRECATED __attribute__((availability(macos,deprecated=10.14)))
#endif

""" + write_enums(rust))
    parts = {"OpenGL.h": [], "CGLCurrent.h": [], "CGLIOSurface.h": []}
    for function in cglapi.functions:
        if function.internal or function.name in {
            "CGLGetSurface", "CGLSetSurface", "CGLUpdateContext", "CGLGetShareGroup"
        }:
            continue
        header = "OpenGL.h"
        if function.name in {"CGLSetCurrentContext", "CGLGetCurrentContext"}:
            header = "CGLCurrent.h"
        elif function.name == "CGLTexImageIOSurface2D":
            header = "CGLIOSurface.h"
        parts[header].append(function)
    for name, functions in parts.items():
        includes = "#include <OpenGL/CGLTypes.h>\n"
        if name == "OpenGL.h":
            includes += "#include <OpenGL/CGLCurrent.h>\n"
        if name == "CGLIOSurface.h":
            includes += "typedef struct __IOSurface *IOSurfaceRef;\n"
        write_header(headers, name, includes + "\n" + extern_c(declarations(functions)))


if __name__ == "__main__":
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))

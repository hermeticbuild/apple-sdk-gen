# macOS CGL

[apitrace's MIT-licensed CGL API description](https://github.com/apitrace/apitrace/blob/28bb3aba57f3f9df4932867496308f4fc0a2b423/specs/cglapi.py)
supplies the function prototypes and their public header groups.
The emitter skips the private interception routines and all prototypes marked
internal. It also skips CGLUpdateContext, which this source classifies as
undocumented, and CGLGetShareGroup pending an independent declaration of its
opaque result. [apitrace's IOSurface import](https://github.com/apitrace/apitrace/blob/28bb3aba57f3f9df4932867496308f4fc0a2b423/dispatch/glimports.hpp)
establishes the IOSurface tag used by the separate IOSurface header.

[Servo's CGL bindings](https://github.com/servo/cgl-rs/blob/d97cc08f93bfbf5b5f6520cfa0f49ac3fa01e07c/src/cgl.rs)
supply the numeric pixel-format attributes, context parameters, context enables,
global options, and the success code. We use its MIT license.
[Apple's published CGL Reference](https://leopard-adc.pepas.com/documentation/GraphicsImaging/Reference/CGL_OpenGL/Reference/reference.html)
documents the typed opaque pointers, C enums and three renderer property values
used here. The registry and CGL reference describe the GL scalar types.
[Apple's OpenGL Programming Guide](https://developer.apple.com/library/archive/documentation/GraphicsImaging/Conceptual/OpenGL-MacProgGuide/)
documents OpenGL deprecation. Code can silence the warnings with
`GL_SILENCE_DEPRECATION`, as apitrace does in its own macOS build.

InstallAPI derives the linker entries from the staged headers. The install name
and compatibility version were checked by linking a CGL client and inspecting its
Mach-O load command on macOS 26.5. The installed framework's Mach-O header has
the `MH_APP_EXTENSION_SAFE` flag.

## Desktop GL profiles

The generator projects the desktop features, associated types and enumerants
from the [pinned Khronos registry](https://github.com/KhronosGroup/OpenGL-Registry/blob/6af574a14089ccfee87efe230ebcdd8742859813/xml/gl.xml).
Apple's capability tables document the 2.1 legacy profile. Apple's OpenGL
profiles and WWDC presentation establish the 4.1 core boundary. The
`gl3.h` projection applies Khronos core removals before emitting declarations.

| Header | Clang submodule | Commands | Enumerants |
|---|---|---:|---:|
| `gl.h` | `OpenGL.GL` | 551 | 872 |
| `gl3.h` | `OpenGL.GL3` | 478 | 914 |

The headers share one `gltypes.h`. The core header also defines 478 function
pointer types. The older Mesa headers preserve the legacy all-attributes mask,
the signed multisample texture argument, and the original color-attachment
range. The Khronos compatibility specification describes provoking-vertex
behavior for quads. These sources bound the differences from current `gl.xml`.

InstallAPI collects the 828 distinct GL commands and the two CGL current-context
exports in `Versions/A/Libraries/libGL.tbd`. The top-level OpenGL stub
reexports that library, matching the installed framework. The default profiles
include desktop APIs through their stated versions. Extensions, GLU and later
profiles remain separate coverage. Application code still queries the active
renderer for actual feature support.

- [Apple OpenGL Capabilities Tables](https://developer.apple.com/opengl/OpenGL-Capabilities-Tables.pdf)
- [Apple OpenGL profiles](https://developer.apple.com/documentation/appkit/opengl-profiles?language=objc)
- [Apple silicon OpenGL support](https://developer.apple.com/videos/play/wwdc2020/10631/?time=1481)
- [Mesa legacy GL declarations](https://chromium.googlesource.com/chromium/deps/mesa/+/457812d99a213dedf1c4cd38018ff48118d0c44f/include/GL/gl.h)
- [Mesa extension header with OpenGL 3.2 declarations](https://chromium.googlesource.com/chromium/deps/mesa/+/ff34f1e559362fbff2c693ed16effb3046dba8e9/include/GL/glext.h)
- [Khronos OpenGL 3.3 compatibility specification](https://registry.khronos.org/OpenGL/specs/gl/glspec33.compatibility.pdf)

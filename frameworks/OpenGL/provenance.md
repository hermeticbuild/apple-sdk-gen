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
the `MH_APP_EXTENSION_SAFE` flag. This route covers CGL context management.
The GL drawing, extension and GLU APIs are separate surfaces.

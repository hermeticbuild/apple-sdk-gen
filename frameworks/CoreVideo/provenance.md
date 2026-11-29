# CoreVideo pixel buffers

The local public surface covers pixel buffer creation, reference counts,
layout queries, and CPU locks. The declarations are rendered locally from
Apple's public CoreVideo API and use the `OSType` and CF pointer types
already supplied by the Apple OSS CoreFoundation recipe. The pixel formats
are the documented RGB bit depth and BGRA and YUV FourCC values.

- [Pixel buffer API and layout](https://developer.apple.com/documentation/corevideo/cvpixelbuffer?language=objc)
- [Pixel format constants](https://developer.apple.com/documentation/corevideo/pixel-format-identifiers?language=objc)
- [Release callback](https://developer.apple.com/documentation/corevideo/cvpixelbufferreleasebytescallback)

Clang InstallAPI generates the stub from the staged header. Its
versioned name is the installed CoreVideo image's name. The runtime
probe creates a BGRA buffer, checks its dimensions, row size and CPU
address, then unlocks and releases it. It also reads the BGRA format
description through its public header and checks for the bits-per-block key.

The [extern selection](docc-externs.txt) projects 22 functions and 158
`CFStringRef` constants from CoreVideo's generated umbrella in the
[pinned Apple DocC snapshot](../../locks/macosx26.5.json). The declarations
use the existing CoreVideo and CoreFoundation types. The generated header
exposes C linkage from the umbrella and supplies public declarations to
InstallAPI for the existing versioned stub. The DocC declarations omit
Xcode's nullability annotations and the explicit Core Foundation retained
result annotations on `CVPixelBufferCopyCreationAttributes` and
`CVPixelFormatDescriptionCreateWithPixelFormatType`.

The pixel format description functions and keys are also available through
`<CoreVideo/CVPixelFormatDescription.h>`, a public include used by
[MediaPipe](https://github.com/google-ai-edge/mediapipe/blob/2f787dbfe2cb65152d3be409aaff8484a4e8f21b/mediapipe/objc/util.cc#L29).

The next selection adds 46 C functions, 12 data declarations and eight
opaque reference typedefs. No-argument C functions use `(void)` prototypes.
The pool attribute getters return borrowed dictionaries. The FourCC
formatter creates a retained string. The filtered build still uses the
local pixel-buffer profile when the generated CoreVideo bundle is absent.

- [Pixel-buffer pool attributes](https://developer.apple.com/documentation/corevideo/cvpixelbufferpoolgetattributes(_:)?language=objc)
- [Attributes of buffers created by a pool](https://developer.apple.com/documentation/corevideo/cvpixelbufferpoolgetpixelbufferattributes(_:)?language=objc)
- [FourCC formatter](https://developer.apple.com/documentation/corevideo/cvpixelformattypecopyfourcharcodestring(_:)?language=objc)

The [pixel format selection](docc-pixel-formats.txt) projects 99 documented
integer identifiers, including the compressed lossless and lossy formats.
The pinned DocC snapshot supplies their public spellings, availability and
anonymous enum groupings. The public macios binding supplies the values.

- [Apple's pixel format identifiers](https://developer.apple.com/documentation/corevideo/pixel-format-identifiers)
- [Pinned macios pixel format values](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/CoreVideo/CVPixelFormatType.cs)

[docc-enums.txt](docc-enums.txt) selects seven attachment, buffer and
timing enums. [docc-status-codes.txt](docc-status-codes.txt) provides the
verified values for the anonymous `CVReturn` group. The option types
preserve their integral mask semantics in C++ and Objective-C++.

- [Pinned macios Core Video enums](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/CoreVideo/CVEnums.cs)

The [buffer and timing selection](docc-extra-externs.txt) adds attachment
management, display-link timing and callback APIs, planar buffer creation,
pool flushing, and the two timing constants. The [Metal selection](docc-metal-externs.txt)
adds the texture and cache reference typedefs and their functions in Objective-C
and Objective-C++. The block callback and its setter are present when blocks
are enabled. All declarations come from the pinned Objective-C DocC variants.

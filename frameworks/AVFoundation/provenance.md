# AVFoundation capture, reading, and writing

The local declarations follow the C-family DocC data for the public
capture device, session, sample buffer delegate, asset reader and asset
writer interfaces. CoreMedia supplies the by-value timestamps and
CoreVideo supplies the image buffer handles.

- [Capture setup](https://developer.apple.com/documentation/avfoundation/capture-setup)
- [Capture device and frame rates](https://developer.apple.com/documentation/avfoundation/avcapturedevice?language=objc)
- [Sample buffer delegate](https://developer.apple.com/documentation/avfoundation/avcapturevideodataoutputsamplebufferdelegate?language=objc)
- [Asset reading](https://developer.apple.com/documentation/avfoundation/avassetreader?language=objc)
- [Asset writing](https://developer.apple.com/documentation/avfoundation/avassetwriter?language=objc)
- [Pixel buffer adapter](https://developer.apple.com/documentation/avfoundation/avassetwriterinputpixelbufferadaptor?language=objc)

Clang InstallAPI emits the client-facing entries under AVFoundation's
versioned public install name. The installed image resolves those entries
through its AVFCore and AVFCapture reexports. The test creates a capture
session and writer input on arm64 without accessing a camera.

The [extern selection](docc-externs.txt) projects 947 declarations from
AVFoundation's generated umbrella in the [pinned Apple DocC snapshot](../../locks/macosx26.5.json).
The selection includes 294 metadata identifiers and 279 metadata keys, as
well as metadata object types, media characteristics, output settings presets,
capture reactions, and other typed strings. The recipe projects 33 `NSString *`
typedefs and their selected extern declarations with availability annotations
from the same generated umbrella.

- [AVMetadataIdentifier](https://developer.apple.com/documentation/avfoundation/avmetadataidentifier?language=objc)
- [AVMetadataKey](https://developer.apple.com/documentation/avfoundation/avmetadatakey?language=objc)
- [AVMetadataObjectType](https://developer.apple.com/documentation/avfoundation/avmetadataobject/objecttype?language=objc)
- [AVCaptureReactionType](https://developer.apple.com/documentation/avfoundation/avcapturereactiontype?language=objc)
- [AVCaptureReactionSystemImageNameForType](https://developer.apple.com/documentation/avfoundation/avcapturereactiontype/systemimagename?language=objc)

The umbrella exposes these declarations in its Objective-C section with C
linkage. InstallAPI exports their symbols through the versioned stub. The
framework test also reads the QR metadata type and looks up the system image
name for the heart reaction.

Arm64 Objective-C and Objective-C++ header and module clients linked the 196
new names and resolved their addresses on macOS 26.5.2. Their import strengths
match the Apple macOS 26.5 SDK at deployment targets 11.0, 15.0, and 26.5.

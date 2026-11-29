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

The [extern selection](docc-externs.txt) projects 751 declarations from
AVFoundation's generated umbrella in the [pinned Apple DocC snapshot](../../locks/macosx26.5.json).
The selection includes 282 metadata identifiers and 269 metadata keys. Their
public Objective-C pages supply the two `NSString *` typedefs. The recipe
projects those typedefs and the extern declarations with their availability
annotations from the same generated umbrella.

- [AVMetadataIdentifier](https://developer.apple.com/documentation/avfoundation/avmetadataidentifier?language=objc)
- [AVMetadataKey](https://developer.apple.com/documentation/avfoundation/avmetadatakey?language=objc)

The umbrella exposes these declarations in its Objective-C section with C
linkage. InstallAPI adds the 551 metadata constants to the versioned stub,
which retains its 212 existing C exports and 16 Objective-C class entries.

Arm64 Objective-C and Objective-C++ header and module clients linked all 751
names and resolved their addresses on macOS 26.5.2. At deployment target
macOS 11.0, 4 of the new metadata constants import weakly and 547 import
strongly. At targets macOS 15.0 and 26.5, all 551 import strongly. The Apple
macOS 26.5 SDK produces the same import strengths for the new constants.

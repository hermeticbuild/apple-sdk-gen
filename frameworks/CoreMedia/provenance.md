# CoreMedia timing and sample buffers

Apple's public CoreMedia declarations establish the timestamp and range
field order, widths, and function signatures. The sample buffer's image
buffer result uses the local CoreVideo public type.

- [CMTime fields and operations](https://developer.apple.com/documentation/coremedia/cmtime?language=objc)
- [CMTimeRange fields and operations](https://developer.apple.com/documentation/coremedia/cmtimerange?language=objc)
- [CMSampleBuffer](https://developer.apple.com/documentation/coremedia/cmsamplebuffer?language=objc)
- [Video format dimensions](https://developer.apple.com/documentation/coremedia/cmvideoformatdescriptiongetdimensions(_:))

The [record generator](../generate_docc_records.py) uses the pinned DocC
field declarations and memberwise initializer for `CMBlockBufferCustomBlockSource`.
The [Xamarin CoreMedia binding](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/CoreMedia/CMCustomBlockAllocator.cs#L42-L49)
establishes four-byte packing. The framework exposes this record through
`CoreMedia.h` and the `CMBlockBuffer.h` forwarding header. The runtime
probe resolves the installed CoreMedia entry points dynamically and
checks that they invoke both callbacks with the expected arguments.

Clang InstallAPI generates the stub at the installed CoreMedia image's
versioned name. The runtime probe passes a timestamp and a range by
value and checks the returned fields.

The [extern selection](docc-externs.txt) projects 354 declarations from
CoreMedia's generated umbrella in the [pinned Apple DocC snapshot](../../locks/macosx26.5.json).
These declarations use C linkage and are visible from the C, C++,
Objective-C and Objective-C++ umbrella. InstallAPI reads the generated
declaration header as a public input to the existing versioned stub.
Address-taking clients import all 354 names from that stub and load against
the installed macOS image.

The next selection adds 144 functions, 38 data declarations and 36 scalar
and opaque-pointer typedefs from the same snapshot. The umbrella stages the
existing packed `CMBlockBufferCustomBlockSource` before the selected APIs
use it. No-argument C functions use `(void)` prototypes. The ownership
annotations cover the retained queue and attachment results and the
borrowed tagged-buffer accessors.

- [Block-buffer creation](https://developer.apple.com/documentation/coremedia/cmblockbuffercreatewithmemoryblock(allocator:memoryblock:blocklength:blockallocator:customblocksource:offsettodata:datalength:flags:blockbufferout:)?language=objc)
- [Queue ownership transfer](https://developer.apple.com/documentation/coremedia/cmbufferqueuedequeue(_:)?language=objc)
- [Copied attachment dictionary](https://developer.apple.com/documentation/coremedia/cmcopydictionaryofattachments(allocator:target:attachmentmode:)?language=objc)
- [Tagged sample-buffer access](https://developer.apple.com/documentation/coremedia/cmtaggedbuffergroupgetcmsamplebufferatindex?language=objc)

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

The clock, sample-buffer, queue, time-mapping, and tag additions use the
same projection. The device clock uses CoreAudio's `AudioDeviceID`, and
audio format and sample-buffer operations use CoreAudioTypes' records.
The pinned DocC initializer and field pages establish the record layouts
for `CMBufferCallbacks`, `CMSampleTimingInfo`, and `CMTimeMapping`.
The queue and sample iterators invoke their callbacks during the call.
The projection restores the nested callback declarators and marks them
`noescape`. Escaping handler APIs retain their separate block typedefs.

The pinned DocC pages for `CMTimeGetSeconds`, `CMTimeMakeWithSeconds`, and
`CMSampleBufferCreateWithMakeDataReadyHandler` supply the three local
declarations. The raw umbrella expands the first two into inline functions
and leaves the storage class implicit on the third. CoreMedia's composed
stub exports all three.

- [Audio-device clock](https://developer.apple.com/documentation/coremedia/cmaudiodeviceclockgetaudiodevice(_:deviceuidout:deviceidout:trackingdefaultdeviceout:)?language=objc)
- [Buffer callbacks](https://developer.apple.com/documentation/coremedia/cmbuffercallbacks?language=objc)
- [Time mapping](https://developer.apple.com/documentation/coremedia/cmtimemapping?language=objc)
- [Time functions](https://developer.apple.com/documentation/coremedia/cmtime-api?language=objc)
- [Sample-buffer handler creation](https://developer.apple.com/documentation/coremedia/cmsamplebuffercreatewithmakedatareadyhandler(_:_:_:_:_:_:_:_:_:_:_:)?language=objc)

The pinned snapshot has the tag collection landing page but lacks the
individual C declaration pages for the declarations in
[CMTagCollection.h](Headers/CMTagCollection.h). Those declarations use the
public Objective-C DocC pages for macOS availability and signatures. The
Xamarin native bindings independently show the tag record's field order
and use the collection entry points. The recipe stages the local header
and adds it to the InstallAPI inputs with no network fetch. The generated
DocC SDK also supplies the `CMTag.h` spelling for direct imports.

- [Tag collection and operations](https://developer.apple.com/documentation/coremedia/cmtagcollection?language=objc)
- [Tag values](https://developer.apple.com/documentation/coremedia/tag-values?language=objc)
- [Xamarin tag binding](https://github.com/dotnet/macios/blob/3009694c636914dfae3893a8bc34f1d88d98532e/src/CoreMedia/CMTag.cs)
- [Xamarin collection binding](https://github.com/dotnet/macios/blob/3009694c636914dfae3893a8bc34f1d88d98532e/src/CoreMedia/CMTagCollection.cs)

The [nullability patch](docc-externs-nullability.patch) pairs declarations
by C symbol identity in the pinned Objective-C and Swift DocC pages.
It keeps the Objective-C types and ownership and takes optionality from
the Swift pointer type at each level. The fixtures exercise both a required
output slot with a nullable result and an optional output slot with a
nullable result. The local sample creation handler follows the same paired
sources. Other signatures can still differ from the reference where the
snapshot has no matching Swift declaration or the callback shape differs.

# CoreAudioTypes

The local C header carries forward the handwritten macOS audio profile
from the SDK Gen prototype based on `0828b2e9`. Apple documents the
`AudioStreamBasicDescription` fields and their order. The
[ABI probe](test.c) checks its size and field offsets on arm64.
The stub exports no symbols.
[Stream description documentation](https://developer.apple.com/documentation/coreaudiotypes/audiostreambasicdescription)

The [record generator](../generate_docc_records.py) reads the pinned DocC snapshot.
For each selected record it reads the macOS C declaration and the C member
pages linked by that declaration. SDK Gen's struct emitter uses DocC's
memberwise initializer to establish field order. A missing field page or
ambiguous order fails the installation. The framework test checks member
types, offsets, record sizes and alignments. Apple's SDK serves as a test
reference. Pointer nullability and optional C++ convenience members are
outside the declarations recovered from these pages.
[Core Audio types](https://developer.apple.com/documentation/coreaudiotypes)

The enum selection exposes 472 values from 13 complete families. The
pinned Apple DocC pages establish the case spellings and grouping. PyObjC
API tests and the .NET Apple bindings establish the numeric values,
including audio format and channel-layout FourCC values. `AudioChannelBitmap`,
`AudioChannelFlags`, `AudioTimeStampFlags` and `SMPTETimeFlags` support
combinable masks in C++.

The native-endian and canonical masks form a separate anonymous
`AudioFormatFlags` group in DocC. The pinned PyObjC cases establish their
expressions, including the host byte order. Apple documents the two
canonical cases as deprecated.
[Format flags](https://developer.apple.com/documentation/coreaudiotypes/audio-format-flags?language=objc)

- [Pinned PyObjC CoreAudio tests](https://github.com/ronaldoussoren/pyobjc/tree/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-CoreAudio/PyObjCTest)
- [Pinned .NET CoreAudio types](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/AudioToolbox/AudioType.cs)

The pinned C-family pages declare AudioChannelLabel and AudioChannelLayoutTag
as UInt32, introduced in macOS 10.2. The same record generator assembles
AudioChannelDescription, AudioChannelLayout, SMPTETime and AudioTimeStamp
from the component member pages. Their enum-typed members use the
DocCEnums header provided by the complete framework build.
[Channel label](https://developer.apple.com/documentation/coreaudiotypes/audiochannellabel)
· [Layout tag](https://developer.apple.com/documentation/coreaudiotypes/audiochannellayouttag)
· [Time stamp](https://developer.apple.com/documentation/coreaudiotypes/audiotimestamp)

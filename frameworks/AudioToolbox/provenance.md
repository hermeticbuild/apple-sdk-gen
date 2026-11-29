# AudioToolbox

The [C record selection](docc-records.txt) uses the pinned macOS DocC
field declarations and order. It imports the public CoreAudioTypes profile
for shared audio layouts. [Audio Toolbox documentation](https://developer.apple.com/documentation/audiotoolbox?language=objc)

The [post-record function selection](docc-record-functions.txt) takes typed C
declarations from the same snapshot and uses the existing generated exports.
The legacy graph and file APIs use the documented opaque struct tags in their
parameter lists. The local header declares those tags at file scope so that
all prototypes share the same type in C.

The transport state flags and render event cases use the pinned .NET audio
bindings for their values. Both families are exposed in Objective-C modes.
The `AUAudioUnit` transport-state property uses the pinned DocC block
signature, including its nonblocking type attribute.
[Transport flags](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/AudioUnit/AUEnums.cs)
· [Render event cases](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/AudioUnit/AudioUnit.cs)

The local C header carries forward the handwritten macOS audio profile
from the SDK Gen prototype based on `0828b2e9`. The profile records
Apple's documentation for the Audio Component descriptor and functions
as declaration and layout evidence. The whole header differs from its
Xcode 26.5 counterpart. That comparison does not establish the original
source of each line in the local draft.
[Descriptor documentation](https://developer.apple.com/documentation/audiotoolbox/audiocomponentdescription)
· [Component function documentation](https://developer.apple.com/documentation/audiotoolbox/audiocomponentcount(_:))

The five entries in [exports.list](exports.list) come from the local
profile and have typed references in the [ABI probe](test.c).
The `rules_rs` CoreAudio test also exercises enumeration through
`AudioComponentCount`.

When the generated AudioToolbox bundle and the CoreFoundation headers are
available, the umbrella exposes the 178 C functions and two notification
constants in [docc-externs.txt](docc-externs.txt). The pinned macOS DocC
snapshot supplies these declarations and the 41 selected scalar and opaque
pointer typedefs. The two AudioServices completion blocks take no arguments,
as shown by the DocC signatures. The projection spells the empty block
parameter lists `(void)` for C11. Its declarations omit Xcode's nullability
annotations. The existing merged stub supplies all these exports.
[Music sequence creation](https://developer.apple.com/documentation/audiotoolbox/newmusicsequence(_:))
· [Sound completion callback](https://developer.apple.com/documentation/audiotoolbox/audioservicesplaysystemsoundwithcompletion(_:_:))

The initial enum selection exposed 358 numeric values across 54 complete families
from the pinned Apple DocC snapshot. The numeric witnesses are the
independently authored PyObjC API tests and the .NET Apple bindings.
The projection preserves combinable option types in C++ and guards
`AUParameterAutomationEventType` for Objective-C consumers. AudioUnit
exposes the shared C declarations through its AudioToolbox include.

- [Pinned PyObjC AudioToolbox tests](https://github.com/ronaldoussoren/pyobjc/tree/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-AudioToolbox/PyObjCTest)
- [Pinned .NET AudioUnit enum values](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/AudioUnit/AUEnums.cs)

`AudioUnitRenderActionFlags` uses the eight values in the pinned .NET
bindings and the `UInt32` options type documented in DocC. Apple's legacy
Core Audio reference, page 128, corroborates all three offline flag
values. Its Render entry drops the leading `k`, which the pinned DocC
declaration supplies.

- [Apple's render action flags](https://developer.apple.com/documentation/audiotoolbox/audiounitrenderactionflags?language=objc)
- [Apple's Core Audio legacy reference, page 128](https://leopard-adc.pepas.com/documentation/MusicAudio/Reference/CoreAudio/CoreAudio.pdf#page=128)
- [Pinned .NET render action flags](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/AudioUnit/AUEnums.cs#L1146-L1164)

A further 311 anonymous enum cases cover codec, converter, file and stream
properties, graph errors, and Audio Unit properties. The archived Apple
Core Audio reference establishes 248 of these numeric values, with the
same pinned public bindings supplying the rest. The PDF SHA-256 is
`1ac9c930ba19d816d3eef33b659f75d69829214db89a53ba70f67a9d893c0370`.
Each case uses the spelling and group from the pinned macOS DocC snapshot.

- [Apple Core Audio legacy reference](https://leopard-adc.pepas.com/documentation/MusicAudio/Reference/CoreAudio/CoreAudio.pdf)

The additional AudioToolbox projection covers 82 cases in 22 named enum
and options families and 282 anonymous constants. The Objective-C DocC
declarations supply the named types and storage widths. Swift DocC
distinguishes the option sets. The typed property and parameter IDs and
CAF marker, chunk, and timecode constants use the documented 32-bit
unsigned types. The projections preserve Clang integer promotion in C,
Objective-C, and Objective-C++. The pinned .NET bindings supply the
mixer, file, converter, and music sequence values, including the raw
flags passed by the stream parser and returned by the seeker. They also
supply the macOS introductions for the audio mix style and
personalized HRTF values. The public legacy Core Audio
reference supplies audio unit parameter and property values. Apple's
CAF specification supplies file and chunk identifiers, flags, marker
types, and SMPTE timecode constants. The annotated numeric table identifies the source
for each group. The .NET bindings also establish the Audio Unit property
IDs and Audio Queue and Audio File Stream status constants.
The binding values for `kAudioUnitType_RemoteMusicEffect` and
`kAudioFormatProperty_ChannelLayoutSimpleName` disagree with Xcode
26.5 and those constants remain deferred.

- [Pinned .NET AudioUnit enums](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/AudioUnit/AUEnums.cs)
- [Pinned .NET AudioToolbox bindings](https://github.com/dotnet/macios/tree/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/AudioToolbox)
- [Apple CAF specification](https://developer.apple.com/library/archive/documentation/MusicAudio/Reference/CAFSpec/CAF_spec/CAF_spec.html)

The audio unit projection reads the pinned DocC declarations for the two MIDI
output block typedefs, the audio unit and parameter class hierarchy and the members listed by that hierarchy.
Signatures depending on unpublished types in the local audio profile stay
out of that header. The view-configuration category belongs to CoreAudioKit.
The Objective-C class and block signatures enable AVFAudio clients, including
the speech provider subclass. Five protocol conformances and the two bus
direction values use the MIT-licensed .NET bindings at revision
`36c7da52d3f0a7d66adca044040db5eb6231f5bd`. The runtime test checks the
class hierarchy, reads and writes an audio unit preset, and constructs a
parameter tree.
[Native audio unit bindings](https://github.com/dotnet/macios/blob/36c7da52d3f0a7d66adca044040db5eb6231f5bd/src/audiounit.cs)
· [Bus type values](https://github.com/dotnet/macios/blob/36c7da52d3f0a7d66adca044040db5eb6231f5bd/src/AudioUnit/AUEnums.cs)
[AUAudioUnit](https://developer.apple.com/documentation/audiotoolbox/auaudiounit)
· [MIDI event list block](https://developer.apple.com/documentation/audiotoolbox/aumidieventlistblock)
· [Speech provider](https://developer.apple.com/documentation/avfaudio/avspeechsynthesisprovideraudiounit)

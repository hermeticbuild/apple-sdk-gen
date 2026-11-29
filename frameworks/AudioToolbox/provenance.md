# AudioToolbox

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

The enum selection exposes 350 numeric values across 53 complete families
from the pinned Apple DocC snapshot. The numeric witnesses are the
independently authored PyObjC API tests and the .NET Apple bindings.
The projection preserves combinable option types in C++ and guards
`AUParameterAutomationEventType` for Objective-C consumers. AudioUnit
exposes the shared C declarations through its AudioToolbox include.

- [Pinned PyObjC AudioToolbox tests](https://github.com/ronaldoussoren/pyobjc/tree/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-AudioToolbox/PyObjCTest)
- [Pinned .NET AudioUnit enum values](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/AudioUnit/AUEnums.cs)

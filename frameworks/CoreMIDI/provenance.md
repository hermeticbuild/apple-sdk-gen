# CoreMIDI

The local C header carries forward the handwritten macOS audio profile
from the SDK Gen prototype based on `0828b2e9`. It supplies the device
identifier types and two device discovery functions. The whole local
header differs from its Xcode 26.5 counterpart. The
[ABI probe](test.c) checks the identifier size and the
two signatures from [exports.list](exports.list).
[Device count documentation](https://developer.apple.com/documentation/coremidi/midigetnumberofdevices())
· [Device lookup documentation](https://developer.apple.com/documentation/coremidi/midigetdevice(_:))

When the generated CoreMIDI bundle and public CoreFoundation headers are
available, the umbrella exposes the 75 C declarations in
[docc-externs.txt](docc-externs.txt). The recipe projects them from the
pinned Apple DocC snapshot. The local stub combines that selection with
the two device discovery exports. The new declarations use the existing
CoreFoundation C types and retain their DocC availability annotations.
[CoreMIDI C documentation](https://developer.apple.com/documentation/coremidi?language=objc)

The next selection adds 40 C functions and seven public `MIDIObjectRef`
aliases from the same snapshot. No-argument C functions use `(void)`
prototypes. The standalone build still exposes the two device discovery
functions when the generated CoreMIDI bundle is absent.

- [Client identifier](https://developer.apple.com/documentation/coremidi/midiclientref?language=objc)
- [Setup identifier](https://developer.apple.com/documentation/coremidi/midisetupref?language=objc)

The enum selection exposes 182 values from 28 complete families found in
the pinned Apple DocC snapshot. Authored PyObjC API tests and the .NET Apple
bindings establish the numeric values. The projection uses the documented
`UInt8`-backed `MIDIUInteger7` alias and preserves option combinations in C++.
The no-DocC device discovery profile still builds independently.

- [Pinned PyObjC CoreMIDI tests](https://github.com/ronaldoussoren/pyobjc/tree/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-CoreMIDI/PyObjCTest)
- [Pinned .NET CoreMIDI sources](https://github.com/dotnet/macios/tree/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/CoreMidi)

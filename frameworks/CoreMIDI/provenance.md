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

The record projection takes field declarations and order from pinned macOS
DocC. The independently maintained CoreMIDI Rust FFI at `21c2d9ed` specifies
four-byte packing for the legacy byte packets and Universal MIDI Packet
records, including their lists. The recipe scopes that packing to those four
records. `MIDICIDeviceIdentification` is enabled in Objective-C modes.
The post-record declarations and stub share the [function selection](docc-record-functions.txt).
The Xcode packet initialization and send routines carry nonblocking C++
function types. Their public DocC declarations omit that annotation.

- [Pinned CoreMIDI Rust FFI](https://github.com/doom-fish/coremidi-rs/blob/21c2d9ed531ca524efbe3f5832903d3049e69d75/src/ffi/mod.rs)

The network connection policy and Universal MIDI Packet protocol options
retain their Objective-C boundary. Their values follow the pinned PyObjC
CoreMIDI tests. The protocol option mask and `MIDIChannelNumber` use the
documented `MIDIUInteger4` alias. Both scalar aliases are exposed to C clients.

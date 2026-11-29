# CoreAudio

`AudioHardwareIOProcStreamUsage` and `AudioStreamRangedDescription` use
field declarations and order from the pinned macOS DocC snapshot.
[Core Audio documentation](https://developer.apple.com/documentation/coreaudio?language=objc)

The two local C headers carry forward the handwritten macOS audio profile
from the SDK Gen prototype based on `0828b2e9`. The profile uses Apple
documentation for the property types and signatures. It uses the
NullAudio driver's positional initializer and callback definitions to
establish driver vtable order and signatures. Apple's public
`CFPlugInCOM.h` supplies the initial COM slots via `IUNKNOWN_C_GUTS`.
The whole local headers differ from their Xcode 26.5 counterparts.
That comparison does not establish the original source of every line.
[Property address documentation](https://developer.apple.com/documentation/coreaudio/audioobjectpropertyaddress)
· [NullAudio driver sample](https://developer.apple.com/documentation/coreaudio/creating-an-audio-server-driver-plug-in)
· [Apple OSS COM header](https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/CFPlugInCOM.h)

The [ABI probe](test.c) checks all 23 driver slot offsets,
the property structure layout, and the two signatures in
[exports.list](exports.list). CoreAudioTypes and CoreFoundation supply
the types included by these headers.

With `GENERATED_FRAMEWORKS` set, the CoreAudio umbrella also includes the
18 C functions in [docc-externs.txt](docc-externs.txt), projected from the
pinned Apple DocC snapshot. Three projected typedefs support device and stream
property access. The local `AudioDeviceID` alias also supplies the type to
CoreMedia's device-clock declarations. The three host-clock queries and `AudioHardwareUnload`
take no arguments in DocC, so the projection emits C11 `(void)` prototypes.
The existing generated audio stub supplies their exports alongside the local
profile's exports.
[AudioDeviceID](https://developer.apple.com/documentation/coreaudio/audiodeviceid)
· [Host clock](https://developer.apple.com/documentation/coreaudio/audiogetcurrenthosttime())

The enum selection exposes 361 values from 73 complete families. The pinned
Apple DocC pages establish the case spellings and grouping. Authored PyObjC
API tests supply the numeric values, including FourCC property selectors.
The projection retains the newer macOS introductions recorded in DocC.
The same sources establish a further 31 anonymous cases for device
transport types, HAL errors, the system object and wildcard properties.

- [Pinned PyObjC CoreAudio tests](https://github.com/ronaldoussoren/pyobjc/tree/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-CoreAudio/PyObjCTest)

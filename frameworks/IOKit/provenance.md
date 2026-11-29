# IOKit public client headers

The pinned IOKitUser module map selects the 19 root headers and 13 explicit
submodules. The recipe installs the XNU headers
from its public IOKit.framework lists and runs Apple's user-space header
filters. `IOAudioDefines.h` and `IOAudioTypes.h` come from IOAudioFamily.
The emitted map keeps the upstream module names and header paths.
[IOKitUser module map](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/Modules/IOKit.modulemap)
· [XNU public root headers](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/IOKit/Makefile)
· [XNU public power headers](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/IOKit/pwr_mgt/Makefile)
· [IOAudioFamily source and license](https://github.com/apple-oss-distributions/IOAudioFamily/tree/6fdf514055a9868fe20e4dc3845b78dfa5e27110)

The [additional header manifest](additional-headers.tsv) maps public install
destinations for `avc`, `firewire`, `graphics`, `hid`, `hidsystem`, `i2c`,
`network`, `sbp2`, and `storage`. IOKitUser supplies the remaining headers in
these modules. The storage and networking source projects strip `KERNEL`
when installing framework headers. FireWire keeps Apple's unavailable
`deprecated` submodule and the public header that directs clients to
`IOFireWireFamilyCommon.h`.
[IOHIDFamily public install phases](https://github.com/apple-oss-distributions/IOHIDFamily/blob/e31e90a24c27ad6cbe981650d12a1a4124065b03/IOHIDFamily.xcodeproj/project.pbxproj)
· [IOGraphics public install phases](https://github.com/apple-oss-distributions/IOGraphics/blob/76285384ff0ce63965a21b8023bf6d7e447fcc19/IOGraphics.xcodeproj/project.pbxproj)
· [Full SDK source pins](../../locks/macosx26.5.json)

`IOSCSIParallelFamily` does not supply the SCSI client headers named in the
module map. `IOATAFamily` lacks `ATASMARTLib.h` and `IOATAStorageDefines.h`.
The distribution has no corresponding public client source projects for
`serial`, `stream`, `usb`, or `video`. The legacy `ndrvsupport` headers fail
textual compilation in the macOS 26.5 reference SDK with type and enumerator
redefinitions. The composed SDK also carries SDK Gen's separate textual
`IOKit.h`.
[macOS distribution sources](https://github.com/apple-oss-distributions/distribution-macOS/tree/83390100289cedfe669c31a96c94326d31afa1ed)

The recipe merges the existing SDK Gen stub with the two power-assertion
exports and six I²C functions declared in IOGraphics and implemented in
IOKitUser. The [ABI probe](test.c) verifies the audio types. The [client](smoke.c)
checks layouts, HID usage values, I²C linkage, and safe runtime operations
through both textual headers and Clang modules.
[IOPMLib.h](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/pwr_mgt.subproj/IOPMLib.h)
· [IOPMAssertions.c](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/pwr_mgt.subproj/IOPMAssertions.c)
· [IOI2CInterface.h](https://github.com/apple-oss-distributions/IOGraphics/blob/76285384ff0ce63965a21b8023bf6d7e447fcc19/IOGraphicsFamily/IOKit/i2c/IOI2CInterface.h)
· [IOGraphicsLib.c](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/graphics.subproj/IOGraphicsLib.c)

The macOS IOKit stub excludes two declarations that lack bindings in the
arm64 IOKit image. DriverKit supplies `IORPCMessageFromMach`, declared in the
shared XNU RPC interface. IOKitUser sets `HAVE_CFURLACCESS` when building the
macOS framework. That source branch defines
`IOCFURLWriteDataAndPropertiesToResource`, while the shipped header declares
`IOURLWriteDataAndPropertiesToResource`.
[XNU RPC interface](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/IOKit/IORPC.h#L193-L203)
· [IOKitUser macOS build flags](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/IOKitUser.xcodeproj/project.pbxproj#L7692-L7728)
· [IOKitUser CFURLAccess implementation](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/IOCFURLAccess.c#L37-L57)

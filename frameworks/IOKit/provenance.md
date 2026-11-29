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

The Apple OSS projects below supply public CopyFiles phases missing from the
26.5 source distribution. The install destinations match the IOKitUser module
map. Serial contributes two headers, ATA contributes two, and SCSI contributes
nine. ATA's definitions header includes its sibling's public IOTypes prerequisite.
The USB project supplies USBSpec.h. Its latest published USB.h is empty, and the
previous release's USB descriptors have different arm64 sizes and alignments.
The USBSpec projection omits four function-suspend enum constants. The pinned
header assigns positions 0 and 1 to those identifiers. Xcode 26.5 assigns
the corresponding masks 1 and 2. The patch removes the conflicting block.
The public SCSITaskLib.h keeps `SCSITaskDeviceInterface`, whose arm64 vtable
matches Xcode 26.5. The older Apple source provides `SCSITaskInterface` at
192 bytes versus 200 in Xcode and `MMCDeviceInterface` at 168 bytes versus
200. The installer projects these two as incomplete types so a device
client can use typed pointers without the old method tables.
[Serial CopyFiles](https://github.com/apple-oss-distributions/IOSerialFamily/blob/1c12ee3d9ec665bb53d0151644408d25e54fe012/IOSerialFamily.xcodeproj/project.pbxproj#L199-L221)
· [ATA CopyFiles](https://github.com/apple-oss-distributions/IOATABlockStorage/blob/b737516b51b5331d314164576cafe67010b80868/IOATABlockStorage.pbproj/project.pbxproj#L814-L830)
· [SCSI CopyFiles](https://github.com/apple-oss-distributions/IOSCSIArchitectureModelFamily/blob/7bfaab14df58ab758e0e1a30da8c603563ee0aa2/IOSCSIArchitectureModelFamily.pbproj/project.pbxproj#L2115-L2137)
· [USB CopyFiles](https://github.com/apple-oss-distributions/IOUSBFamily/blob/1398331b04a6bb9ea9b9f76248b8b584811ebcd0/IOUSBFamily.xcodeproj/project.pbxproj#L614-L627)

Clang matched all 778 shared enum values from these headers, including
anonymous enum cases. All 30 shared record layouts matched on arm64, including
the ATA SMART interface and the SCSI LUN bitfields. The checks covered C,
C++, Objective-C and Objective-C++ through direct includes and modules.

The 26.5 distribution has no public client sources for `stream` or `video`. The legacy `ndrvsupport` headers fail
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

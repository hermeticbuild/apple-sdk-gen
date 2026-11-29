# IOKit public client headers

The pinned IOKitUser module map selects the 19 root headers and the `audio`,
`kext`, `ps`, and `pwr_mgt` submodules. The recipe installs the XNU headers
from its public IOKit.framework lists and runs Apple's user-space header
filters. `IOAudioDefines.h` and `IOAudioTypes.h` come from IOAudioFamily.
The emitted map keeps the upstream module names and header paths.
[IOKitUser module map](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/Modules/IOKit.modulemap)
· [XNU public root headers](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/IOKit/Makefile)
· [XNU public power headers](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/IOKit/pwr_mgt/Makefile)
· [IOAudioFamily source and license](https://github.com/apple-oss-distributions/IOAudioFamily/tree/6fdf514055a9868fe20e4dc3845b78dfa5e27110)

The upstream module map also describes submodules whose headers are missing
from these source pins. Clients of those submodules need further source
coverage. The composed SDK still carries SDK Gen's `IOKit.h` as a separate
textual header.

The recipe merges the existing SDK Gen stub with the two power-assertion
exports. The [ABI probe](test.c) verifies the audio types. The [client](smoke.c)
exercises header and module imports, service matching, registry access, power
source queries, and linking the power-assertion entry points.
[IOPMLib.h](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/pwr_mgt.subproj/IOPMLib.h)
· [IOPMAssertions.c](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/pwr_mgt.subproj/IOPMAssertions.c)

The macOS IOKit stub excludes two declarations that lack bindings in the
arm64 IOKit image. DriverKit supplies `IORPCMessageFromMach`, declared in the
shared XNU RPC interface. IOKitUser sets `HAVE_CFURLACCESS` when building the
macOS framework. That source branch defines
`IOCFURLWriteDataAndPropertiesToResource`, while the shipped header declares
`IOURLWriteDataAndPropertiesToResource`.
[XNU RPC interface](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/IOKit/IORPC.h#L193-L203)
· [IOKitUser macOS build flags](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/IOKitUser.xcodeproj/project.pbxproj#L7692-L7728)
· [IOKitUser CFURLAccess implementation](https://github.com/apple-oss-distributions/IOKitUser/blob/23a611d9d194b63465f6df2abfdda63d71c87e97/IOCFURLAccess.c#L37-L57)

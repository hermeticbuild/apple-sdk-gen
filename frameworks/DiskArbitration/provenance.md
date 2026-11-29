# DiskArbitration

Apple's macOS 26.5 distribution pins DiskArbitration at
`df2d364d7f30bca46e584a55f860dfda7eb40e3d`. The framework target marks
`DiskArbitration.h`, `DADisk.h`, `DADissenter.h` and `DASession.h` public,
selects `Modules/DiskArbitration.modulemap`, and installs version A under
`/System/Library/Frameworks` on macOS. The recipe installs those files
verbatim and carries the project's APSL notice.
[Apple distribution pin](https://github.com/apple-oss-distributions/distribution-macOS/tree/83390100289cedfe669c31a96c94326d31afa1ed/DiskArbitration) ·
[Xcode target](https://github.com/apple-oss-distributions/DiskArbitration/blob/df2d364d7f30bca46e584a55f860dfda7eb40e3d/DiskArbitration.xcodeproj/project.pbxproj) ·
[Public module](https://github.com/apple-oss-distributions/DiskArbitration/blob/df2d364d7f30bca46e584a55f860dfda7eb40e3d/Modules/DiskArbitration.modulemap)

InstallAPI reads the public headers against the staged CoreFoundation and
IOKit headers. For arm64 it emits the same 85 names as the raw DocC stub.
The framework fixture exercises two type IDs and a public data object on macOS.

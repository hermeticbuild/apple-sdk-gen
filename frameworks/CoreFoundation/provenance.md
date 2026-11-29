# CoreFoundation

When Foundation is staged, add a relative alias at
`Versions/A/CoreFoundation.tbd` for its recorded runtime reexport. The alias
resolves to the same InstallAPI output used by ordinary framework links.

Generate application-extension-safe linker metadata. The loaded macOS 26.5.2
CoreFoundation image reports `MH_APP_EXTENSION_SAFE` on arm64 and x86_64.
The probe links in application-extension mode with linker warnings fatal.

Stage the 40 paths in [headers.list](headers.list) from the pinned
Apple OSS CF Git objects. The list carries forward the qualified mapping
in `a717b3ba89aff56cc5b202cbab4df33bad8a0586:inputs/header-sources.tsv`.
The selected files carry Apple Public Source License notices. Preserve
the notices and use the pinned project's license for the distribution
inventory.
[Pinned CF source](https://github.com/apple-oss-distributions/CF/tree/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3)
· [Project license](https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/APPLE_LICENSE)

Apple’s open-source Swift Corelibs Foundation supplies the public Darwin C
interfaces for attributed strings and notification centers. Stage both headers
unchanged from `swift-5.9-RELEASE`, where its umbrella includes both. Keep
their notices and install the project license in the framework’s resources.
Clang InstallAPI reads these same files when producing the stub. The framework
test creates and reads an attributed string and obtains the local center.
[Upstream umbrella](https://github.com/swiftlang/swift-corelibs-foundation/blob/c078b15534d3463a0368b03ae3eee8504dbd8311/CoreFoundation/Base.subproj/CoreFoundation.h)
· [CFAttributedString.h](https://github.com/swiftlang/swift-corelibs-foundation/blob/c078b15534d3463a0368b03ae3eee8504dbd8311/CoreFoundation/String.subproj/CFAttributedString.h)
· [CFNotificationCenter.h](https://github.com/swiftlang/swift-corelibs-foundation/blob/c078b15534d3463a0368b03ae3eee8504dbd8311/CoreFoundation/AppServices.subproj/CFNotificationCenter.h)

[modern-c-api.patch](modern-c-api.patch) brings in the nullability and C
API used by newer clients from pinned Swift Corelibs Foundation. The patch
adds `CFErrorDomain`, the assume-nonnull macros, and one-argument `CF_ENUM`.
Its source and license are recorded with the patch.

[modern-framework-macros.patch](modern-framework-macros.patch) uses the
same Swift Corelibs Foundation source for public availability and Swift
importer macros required by Apple's Security headers. The macOS branch
accepts underscore-version attributes on Clang versions that support
them, including deprecation messages. It also declares the closed enum
used by Secure Transport with Clang's enum extensibility attribute.

Clang InstallAPI reads the staged public headers and
[installapi.h](installapi.h), which declares the compiler's 64-bit
`CFSTR` reference from Apple's pinned `CFRuntime.c`. The two-architecture
stub includes `CFRetain` and `CFRelease` from the public headers. The
[link probe](test.c) exercises both calls, a constant string, a typed
error domain, and the compatibility macros.

When the generated CoreFoundation bundle is present, the staged umbrella includes the 53 C
declarations in [docc-externs.txt](docc-externs.txt), projected from the
pinned Apple DocC snapshot. The same declarations feed InstallAPI, including
the integer stream error domains and the string-valued URL resource keys.
The versioned stub alias resolves to that InstallAPI output. The umbrella
also exposes the existing declarations from the pinned public `CFMachPort.h`.

LLVM 21.1.6 emits loads from the object pointers `__NSArray0__` and
`__NSDictionary0__` for empty Objective-C collection literals on macOS 10.11
and later. On macOS 26.5, dlsym followed by dladdr identifies the owner of
each pointer as CoreFoundation's Versions/A image. The two declarations feed
InstallAPI. A Foundation client can link array and dictionary literals
through Foundation's existing CoreFoundation reexport.
[Clang emission](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/clang/lib/CodeGen/CGObjC.cpp)
· [Runtime availability](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/clang/include/clang/Basic/ObjCRuntime.h)

For macOS 11 and later, Clang's constant literal support takes the addresses
of the empty collection and CFBoolean backing objects and uses Objective-C
class references for nonempty constant collections. CoreFoundation exports
all four data symbols and the class and metaclass pairs for `NSConstantArray`
and `NSConstantDictionary`. InstallAPI receives the linker symbols without
staging any of their declarations as headers. Xcode 26.5 and the macOS
26.5.2 CoreFoundation image corroborate ownership and symbol kind. The
Foundation literal link probe exercises the CoreFoundation reexport.
[Clang Mach-O code generation](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.0/clang/lib/CodeGen/CGObjCMac.cpp#L1125-L1184)
· [Collection class references](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.0/clang/lib/CodeGen/CGObjCMac.cpp#L2169-L2195)
· [Deployment target gate](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.0/clang/include/clang/Basic/ObjCRuntime.h#L299-L315)

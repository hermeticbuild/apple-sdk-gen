# Foundation

The trial exposes selected Objective-C string, collection, data, error, URL,
number, and date APIs. It uses `NSObject.h` and `objc.h` from the pinned Apple
OSS objc4 installation and `CFBase.h` from the CoreFoundation recipe.

The remaining declarations are local renderings of public declarations and
ABI facts. Apple documents the LP64 integer widths, both `NSRange` fields,
and the Objective-C collection methods. The runtime probe checks range
layout and by-value returns as well as behavior for the supported classes.
Other Foundation features require additional declarations and probes.

The Foundation enum, option, and nullability macros delegate to the
corresponding definitions in the staged Apple OSS CoreFoundation headers.
The composed SDK probe uses an `NS_ENUM` type and a declaration inside a
nonnull region on arm64.
[Apple OSS enum macros](https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/CFAvailability.h#L195-L215)

- [Apple OSS objc4](https://github.com/apple-oss-distributions/objc4)
- [LP64 Foundation scalar types](https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/64bitPorting/HighLevelAPIs/HighLevelAPIs.html)
- [Range fields](https://developer.apple.com/documentation/xcode/reading-an-exception-message)
- [Range construction](https://developer.apple.com/documentation/foundation/nsmakerange(_:_:)?language=objc)
- [Object and collection declarations](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/ProgrammingWithObjectiveC/FoundationTypesandCollections/FoundationTypesandCollections.html)
- [Foundation DocC catalog](https://developer.apple.com/documentation/foundation?language=objc)

The recipe uses the Foundation stub generated during the release build.
The macOS 26.5.2 (25F84) Foundation dylib has the `Versions/C/Foundation`
install name and reexports CoreFoundation. The generator supplies the
versioned install name. The staged patch adds the CoreFoundation
reexport to resolve Clang's Objective-C constant string symbol. Xcode
26.5 was used as a comparison.

```sh
dyld_info -dependents /System/Library/Frameworks/Foundation.framework/Versions/C/Foundation
```

The local voice Foundation layer includes `VoiceFoundation.h` from its
umbrella. Apply [voice-modulemap.patch](voice-modulemap.patch) to that
prepared bundle before composition. The textual entry follows the existing
`NSPathUtilities.h` entry. It gives the voice declarations access to types
defined in the umbrella. The C++20 `test-Foundation-modules` target
reproduces the missing `NSUInteger` diagnostic without the patch and
compiles, links and runs with it.

```sh
patch -s -f -F 0 -V none -p1 -d "$VOICE_FOUNDATION_FRAMEWORK" \
  < frameworks/Foundation/voice-modulemap.patch
patch -s -f -F 0 -V none -p1 -d "$VOICE_FOUNDATION_FRAMEWORK" \
  < frameworks/Foundation/voice-array-generics.patch
```

The second patch gives the voice layer's mutable array an invariant
element parameter and passes that parameter to its `NSArray` superclass.
The composed `test-modelio` probe checks the type of
`mesh.submeshes.firstObject` through both classes.
[Apple's MDLMesh property declaration](https://developer.apple.com/documentation/modelio/mdlmesh/submeshes?language=objc)

The current Foundation recipe carries the same voice declarations and
adds the string, collection, thread, and run loop APIs used by OpenCV.
The LP64 geometry names alias the CoreGraphics records. The Cocoa and
Model I/O tests exercise collections and geometry without opening a window.

- [Apple NSFastEnumerationState](https://developer.apple.com/documentation/foundation/nsfastenumerationstate)
- [Apple NSGeometry types](https://developer.apple.com/documentation/foundation/nsrect)
- [Apple NSRunLoop](https://developer.apple.com/documentation/foundation/runloop?language=objc)
- [Apple NSUserNotification](https://developer.apple.com/documentation/foundation/nsusernotification?language=objc)

GLib's `gosxutils.m` imports the Foundation umbrella for its path lookup.
The staged `NSPathUtilities.h` restores the seven directory values, the
user-domain mask, and the function declaration used by that client. The
existing SDK Gen Foundation stub supplies the function export. The recipe
test calls it for the unexpanded Desktop path.
[Apple directory search documentation](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/LowLevelFileMgmt/Articles/StandardDirectories.html)
· [Pinned Swift Foundation values](https://github.com/swiftlang/swift-foundation/blob/511394753aa873fd390674301594b4bb8460a74b/Sources/FoundationEssentials/FileManager/SwiftFileManager.swift#L170-L215)
## Calendar notifications and reminder support

The Objective-C declarations for `NSDateComponents`, `NSFileHandle`,
and `NSJSONSerialization` come from the pinned DocC snapshot's Foundation
pages. Apple's public `NSSet` declaration specifies a covariant object
parameter. That parameter is required by UserNotifications methods that
use `NSSet<UNNotificationCategory *>`. The existing generated Foundation
stub already provides all four classes.

- [NSDateComponents](https://developer.apple.com/documentation/foundation/datecomponents?language=objc)
- [NSSet](https://developer.apple.com/documentation/foundation/nsset?language=objc)
- [NSFileHandle](https://developer.apple.com/documentation/foundation/filehandle?language=objc)
- [NSJSONSerialization](https://developer.apple.com/documentation/foundation/jsonserialization?language=objc)
- [UNUserNotificationCenter](https://developer.apple.com/documentation/usernotifications/unusernotificationcenter?language=objc)

## Objective-C extern declarations

[docc-externs.txt](docc-externs.txt) selects 504 public functions and variables
from the generated macOS Foundation umbrella. The [SDK lock](../../locks/macosx26.5.json)
pins the public Foundation DocC snapshot at SHA-256
`d0d3b32afe8eaad975fd63b3c6a270f6e224684480aeac5f4a105c7a2ae298d9`.
The selection includes 121 constants declared as `NSURLResourceKey const`
on their Objective-C DocC pages. The recipe projects the documented
`NSString *` typedef before the selected externs and preserves the generated
availability attributes. The umbrella includes the result in its Objective-C
section, with C linkage for the symbols in Objective-C++. The existing
generated Foundation stub supplies all 504 symbols.

The pinned Objective-C typedef is unqualified. Xcode 26.5's comparison
header also applies `NS_TYPED_EXTENSIBLE_ENUM` for Swift import.
The 121 key declarations were checked against their exact pinned pages
and used in Objective-C and Objective-C++ clients. Both the composed SDK
and Xcode 26.5 clients linked and loaded on arm64 macOS 26.5.2.
[Foundation DocC catalog](https://developer.apple.com/documentation/foundation?language=objc)
· [NSURLResourceKey](https://developer.apple.com/documentation/foundation/urlresourcekey?language=objc)
· [NSURLNameKey](https://developer.apple.com/documentation/foundation/urlresourcekey/namekey?language=objc)

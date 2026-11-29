# Foundation

The trial exposes selected Objective-C string, collection, data, error, URL,
number, and date APIs. It uses `NSObject.h` and `objc.h` from the pinned Apple
OSS objc4 installation and `CFBase.h` from the CoreFoundation recipe.

The remaining declarations are local renderings of public declarations and
ABI facts. Apple documents the LP64 integer widths, both `NSRange` fields,
and the Objective-C collection methods. The runtime probe checks range
layout and by-value returns as well as behavior for the supported classes.
Other Foundation features require additional declarations and probes.

Apple’s pinned DocC page for [NSString](https://developer.apple.com/documentation/foundation/nsstring)
lists `NSCopying` under “Conforms To”. The pinned [open-source NSString declaration](https://github.com/swiftlang/swift-corelibs-foundation/blob/c078b15534d3463a0368b03ae3eee8504dbd8311/Sources/Foundation/NSString.swift#L218)
also declares this conformance. Objective-C dictionary literals require keys conforming to `NSCopying`.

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

Clang's constant-number literals refer to the Objective-C classes
`NSConstantDoubleNumber`, `NSConstantFloatNumber`, and
`NSConstantIntegerNumber`. The macOS Foundation stub supplies these
classes in addition to the DocC exports. Apple's macOS 26.5.2 Foundation
image exports all three class and metaclass pairs. The Apple Clang
literal probe links boxed numbers, Booleans, strings, arrays, and
dictionaries with `-framework Foundation` as the only framework flag.
[Clang class references](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.0/clang/lib/CodeGen/CGObjCMac.cpp#L2197-L2238)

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

[docc-externs.txt](docc-externs.txt) selects 762 public functions and variables
from the generated macOS Foundation umbrella. The [SDK lock](../../locks/macosx26.5.json)
pins the public DocC snapshot at SHA-256
`d0d3b32afe8eaad975fd63b3c6a270f6e224684480aeac5f4a105c7a2ae298d9`.
The recipe projects 37 `NSString *` typedefs before the selected externs,
including `NSAttributedStringKey` and `NSExceptionName` used by AppKit.
The selection includes string constants for calendars, file attributes,
exceptions, locales, progress, streams, text transforms, and URL resources.
The umbrella includes the projection in its Objective-C section and gives
the symbols C linkage in Objective-C++. The generated Foundation stub
already exports these symbols.

The pinned Objective-C declarations and their availability attributes
provide the projected surface. Xcode 26.5 applies Swift importer annotations
to some typedefs. The comparison checks the Objective-C and Objective-C++
types and Mach-O imports. The pinned linguistic tag typedefs are available
in the projection. The generated tag and scheme constants carry a future
deprecation version that differs from Xcode 26.5, so the constants remain
outside the selection.
[Foundation DocC catalog](https://developer.apple.com/documentation/foundation?language=objc)
· [NSAttributedStringKey](https://developer.apple.com/documentation/foundation/nsattributedstring/key?language=objc)
· [NSExceptionName](https://developer.apple.com/documentation/foundation/nsexceptionname?language=objc)
· [NSCalendarIdentifier](https://developer.apple.com/documentation/foundation/nscalendar/identifier?language=objc)
· [NSURLResourceKey](https://developer.apple.com/documentation/foundation/urlresourcekey?language=objc)

CloudKit subclasses `NSOperation` and `NSSortDescriptor` and exposes
`NSPersonNameComponents` in a public property. The Foundation recipe stages
those interfaces from pinned DocC alongside the operation-priority and
quality-of-service enums. It checks each enum value against the generator's
known values. The existing generated Foundation stub already exports the
three classes.

- [NSOperation](https://developer.apple.com/documentation/foundation/operation?language=objc)
- [NSSortDescriptor](https://developer.apple.com/documentation/foundation/nssortdescriptor?language=objc)
- [NSPersonNameComponents](https://developer.apple.com/documentation/foundation/personnamecomponents?language=objc)
- [NSQualityOfService](https://developer.apple.com/documentation/foundation/qualityofservice?language=objc)

The [enum selection](docc-enums.txt) exposes 81 C enum and option types.
The pinned DocC declarations provide type and case spellings. The
[numeric table](../../tools/apple_sdk_gen/supplements/foundation_appkit_enum_values.py)
provides verified values for all 492 selected cases using GNUstep and the
.NET Apple bindings. The option types support direct bitwise combinations
in Objective-C++.

- [Pinned GNUstep Foundation headers](https://github.com/gnustep/libs-base/tree/085531c9ea5aa228f0e37ad96ee8fa5c8182004a/Headers/Foundation)
- [Pinned .NET Foundation bindings](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/Foundation/Enums.cs)

The coding, copying and extension protocols and the opaque NSZone typedef come from the Objective-C DocC
protocol declarations. Audio unit presets, parameters and extension factories
refer to these protocols.
[NSCoding](https://developer.apple.com/documentation/foundation/nscoding) ·
[NSSecureCoding](https://developer.apple.com/documentation/foundation/nssecurecoding) ·
[NSExtensionRequestHandling](https://developer.apple.com/documentation/foundation/nsextensionrequesthandling)

## Foundation class definitions

The [class selection](docc-interfaces.txt) projects public Objective-C
interfaces from the pinned Foundation DocC umbrella. It follows the DocC
superclass ordering and uses the selected classes' Objective-C relationship
metadata for conformances to protocols already defined in this profile.
GNUstep headers corroborate the lightweight generic parameters of
`NSEnumerator`, `NSCache`, the set classes, `NSHashTable`, and `NSMapTable`,
as well as the root declaration of `NSProxy` and the range and geometry
pointer typedefs. DocC selector signatures supply the parameter names.
The class and selector selection excludes incompatible or incomplete
declarations, including those that need types outside this profile.
Foundation's existing generated stub provides the class link symbols.

- [Apple Foundation Objective-C documentation](https://developer.apple.com/documentation/foundation?language=objc)
- [Pinned GNUstep Foundation headers](https://github.com/gnustep/libs-base/tree/085531c9ea5aa228f0e37ad96ee8fa5c8182004a/Headers/Foundation)

The [protocol selection](docc-protocols.txt) preserves required and optional
members from pinned DocC protocols. The member pages provide the
Objective-C declarations. Required status comes from the DocC member
metadata, and explicit optional status comes from the documented member
declaration. The selection keeps protocols whose required members and
protocol parents can be represented together. Native protocol metadata
serves as a check of the requirement kinds.

The [complete protocol selection](docc-complete-protocols.txt) pairs the
pinned Objective-C and Swift declarations to recover audited nullability.
The projector checks requirement kinds and preserves return and parameter
types.

The file-manager, keyed-unarchiver, port, stream, URL-session and XML parser
delegate selections include all published members for each selected owner.
The Swift variants of `handlePortMessage:` use two spellings for the same
nonnull argument. The URL session delegate tree retains its protocol
inheritance, and its paired Swift declarations supply the completion blocks'
outer and inner nullability. WebKit's unarchiver delegate corroborates the
consumed argument and retained result for `unarchiver:didDecodeObject:`.
GNUstep documents both XML entity resolution and CDATA callbacks in its
macOS 10.3 API, corroborating their earlier availability than the 10.10
entries in pinned DocC.

- [WebKit unarchiver delegate implementation](https://github.com/WebKit/WebKit/blob/32606b32b2a931b28523140b733c6b82ad309645/Source/WebKit/Shared/Cocoa/ArgumentCodersCocoa.mm)
- [Pinned GNUstep NSXMLParser header](https://github.com/gnustep/libs-base/blob/085531c9ea5aa228f0e37ad96ee8fa5c8182004a/Headers/Foundation/NSXMLParser.h)
- [Apple URLSessionDelegate documentation](https://developer.apple.com/documentation/foundation/urlsessiondelegate)

The [reviewed protocols](Headers/DocCOptionalProtocols.h) cover signatures
that need extra evidence. The FilePresenter pages provide nested callback
nullability and the Swift `URLResourceKey` collection element type. The
Predicate and SpellServer protocols use Objective-C out parameters whose
ARC ownership and pointer levels need explicit declarations. Mach-port and
metadata query declarations use the legacy unannotated header contracts.
The pinned .NET bindings corroborate NSError out parameters, protocol
requirements, and the macOS 11 deprecation for the user notification
delegate methods. Native Clang compares the types, macOS availability,
and requirement kinds.

| Protocols | Public sources |
| --- | --- |
| `NSFilePresenter` | [Apple DocC](https://developer.apple.com/documentation/foundation/nsfilepresenter?language=objc), [GNUstep](https://github.com/gnustep/libs-base/blob/085531c9ea5aa228f0e37ad96ee8fa5c8182004a/Headers/Foundation/NSFilePresenter.h) |
| `NSMachPortDelegate`, `NSMetadataQueryDelegate` | [Mach port DocC](https://developer.apple.com/documentation/foundation/nsmachportdelegate?language=objc), [Metadata query DocC](https://developer.apple.com/documentation/foundation/nsmetadataquerydelegate?language=objc) |
| `NSNetServiceBrowserDelegate`, `NSNetServiceDelegate` | [Browser DocC](https://developer.apple.com/documentation/foundation/netservicebrowserdelegate?language=objc), [Service DocC](https://developer.apple.com/documentation/foundation/netservicedelegate?language=objc), [GNUstep](https://github.com/gnustep/libs-base/blob/085531c9ea5aa228f0e37ad96ee8fa5c8182004a/Headers/Foundation/NSNetServices.h) |
| `NSPredicateValidating`, `NSSpellServerDelegate` | [Predicate validation DocC](https://developer.apple.com/documentation/foundation/nspredicatevalidating?language=objc), [Spell server DocC](https://developer.apple.com/documentation/foundation/nsspellserverdelegate?language=objc), [GNUstep's `NSTextCheckingTypes`](https://github.com/gnustep/libs-base/blob/085531c9ea5aa228f0e37ad96ee8fa5c8182004a/Headers/Foundation/NSTextCheckingResult.h) |
| `NSURLAuthenticationChallengeSender`, `NSURLConnectionDownloadDelegate`, `NSURLDownloadDelegate` | [Challenge sender DocC](https://developer.apple.com/documentation/foundation/urlauthenticationchallengesender?language=objc), [Connection download DocC](https://developer.apple.com/documentation/foundation/nsurlconnectiondownloaddelegate?language=objc), [Download DocC](https://developer.apple.com/documentation/foundation/nsurldownloaddelegate?language=objc) |
| `NSURLSessionDownloadDelegate`, `NSURLSessionWebSocketDelegate` | [Session download DocC](https://developer.apple.com/documentation/foundation/urlsessiondownloaddelegate?language=objc), [WebSocket DocC](https://developer.apple.com/documentation/foundation/urlsessionwebsocketdelegate?language=objc), [GNUstep](https://github.com/gnustep/libs-base/blob/085531c9ea5aa228f0e37ad96ee8fa5c8182004a/Headers/Foundation/NSURLSession.h) |
| `NSUserNotificationCenterDelegate` | [Apple DocC](https://developer.apple.com/documentation/foundation/nsusernotificationcenterdelegate?language=objc) |

- [Pinned .NET Foundation bindings](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/foundation.cs)
- [Public release comparison listing the `NSPredicateValidating.h` route](https://github.com/dotnet/macios/wiki/Foundation-iOS-xcode26.4-b2)

The [member selection](docc-members.txt) adds selectors from the pinned
Objective-C declarations to classes that Foundation already defines.
The generated categories use the existing lightweight generic parameters.
The selection preserves the published signatures and keeps out duplicate
selectors, signatures with unresolved dependencies, and declarations
whose type, ownership, or availability differs from the native
comparison. Each selected method and property accessor resolves in the
macOS Objective-C runtime.

The additional complete enum families use independently verified values
from pinned PyObjC tests, GNUstep, and the .NET bindings. The source table
names the evidence for each family. Published Objective-C DocC pages
supply later case introductions, and the generated option types retain
integer mask semantics in Objective-C++.

- [Additional overlay enum values](../foundation_appkit_enum_values.py)
- [Pinned PyObjC Foundation and AppKit tests](https://github.com/ronaldoussoren/pyobjc/tree/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-Cocoa/PyObjCTest)

The legacy hash-table, map-table, zone, and logging externs come from the
pinned Objective-C DocC declarations. Their types match the native
declarations, and their addresses resolve from the Foundation dylib.
Externs needing unproven callback-record layouts or carrying conflicting
availability remain outside the selection.

The [public header routes](docc-header-routes.txt) use paths present in the
pinned GNUstep Foundation headers. Each selected route exposes an existing
Foundation class member or complete protocol. Typed direct-include probes
compare the generated and native routes.

- [Pinned GNUstep Foundation header paths](https://github.com/gnustep/libs-base/tree/085531c9ea5aa228f0e37ad96ee8fa5c8182004a/Headers/Foundation)

The integer byte-order helpers use the Foundation signatures corroborated
by GNUstep and forward to the Apple open-source CoreFoundation primitives.
The geometry and range helpers use the macOS LP64 types and the behavior
documented in DocC and GNUstep. GNUstep's path and zone declarations
corroborate explicit zero-parameter prototypes for the selected externs.

- [Apple open-source CFByteOrder.h](https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/CFByteOrder.h)

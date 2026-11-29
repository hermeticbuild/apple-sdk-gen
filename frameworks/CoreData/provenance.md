# Core Data

Render the public Objective-C declarations for NSManagedObjectModel and
NSEntityDescription from Apple's documentation. Use the pinned Apple OSS
objc4 superclass through the Foundation package. The recipe runs InstallAPI
over the staged headers to produce the class and extern exports. The Cocoa probe
sets an entity name and round-trips the entity through an in-memory model
using the real system Core Data library. Persistence and the other public
classes are outside the current profile.

- [NSManagedObjectModel](https://developer.apple.com/documentation/coredata/nsmanagedobjectmodel?language=objc)
- [NSEntityDescription](https://developer.apple.com/documentation/coredata/nsentitydescription?language=objc)

The Objective-C umbrella includes the constants and globals selected in
`docc-externs.txt` from the pinned macOS DocC snapshot. [Core Data](https://developer.apple.com/documentation/coredata?language=objc)

The native names and integer representations of the 19 enum families in
`docc-enums.txt` come from their Objective-C DocC pages. Numeric values come
from the corresponding native enumerations in the MIT-licensed .NET bindings.
For the three option sets, Apple's Swift DocC pages also record `OptionSet`
conformance. The headers use `NS_OPTIONS` so Objective-C++ callers can
combine these flags with bitwise operators. [Core Data native bindings](https://github.com/dotnet/macios/blob/36c7da52d3f0a7d66adca044040db5eb6231f5bd/src/CoreData/Enums.cs) · [Snapshot and store transitions](https://github.com/dotnet/macios/blob/36c7da52d3f0a7d66adca044040db5eb6231f5bd/src/coredata.cs) · [Apple snapshot events](https://developer.apple.com/documentation/coredata/nssnapshoteventtype)

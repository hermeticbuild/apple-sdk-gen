# Core Data

When the generated Core Data bundle is present, project its Objective-C class
definitions and their members in superclass order. The pinned DocC snapshot
also supplies the forward declarations. Five classes are deferred. DocC
omits the type parameters on the four generic fetch classes and the expression
subclass requires the complete Foundation NSExpression interface. The fetched
results delegate additionally refers to two unprovided generic collection types.
The two classes using CloudKit types require the CloudKit headers.
The source references to native header names in the .NET bindings support the
additional direct include paths in the package Makefile.

The two small local declarations preserve the model and entity APIs when only
the Cocoa recipe is requested and Core Data DocC input is absent. InstallAPI
reads the staged class and extern declarations. The installed macOS 26.5
CoreData dylib supplies the versioned install name, current and compatibility
versions, and the Mach-O application-extension-safe flag. The package test
sets an attribute type and constructs a real managed object context. The
Cocoa probe round-trips an entity through an in-memory model.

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

The pinned DocC declarations preserve `NSFetchRequestExpressionType` as
a header-local constant of Foundation's `NSExpressionType`. The pinned
PyObjC tests establish its value and all 13 cases of the Foundation enum.
Foundation's Objective-C DocC pages establish the per-case macOS
introductions.

- [Core Data fetch request expression type](https://developer.apple.com/documentation/coredata/nsfetchrequestexpressiontype?language=objc)
- [Foundation expression type](https://developer.apple.com/documentation/foundation/nsexpression/expressiontype-swift.enum?language=objc)
- [PyObjC fetch request expression test](https://github.com/ronaldoussoren/pyobjc/blob/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-CoreData/PyObjCTest/test_nsfetchrequestexpression.py)
- [PyObjC Foundation expression test](https://github.com/ronaldoussoren/pyobjc/blob/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-Cocoa/PyObjCTest/test_nsexpression.py)

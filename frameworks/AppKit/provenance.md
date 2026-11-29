# AppKit

The four pasteboard constants used by Codex are documented `NSString` data
exports and already ship in SDK Gen 0.0.7. Declaring them in the local
umbrella lets InstallAPI preserve them in the versioned AppKit stub.
[Apple pasteboard types](https://developer.apple.com/documentation/appkit/nspasteboard/pasteboardtype?language=objc)
· [Apple pasteboard reading options](https://developer.apple.com/documentation/appkit/nspasteboard/readingoptionkey)

The local profile exposes the documented NSColor sRGB constructor and
component properties, plus the common NSResponder, NSApplication, NSView,
and NSWindow class declarations and the window title property. It gets
NSObject through the Foundation layer's pinned Apple OSS objc4 headers.
The scalar ABI follows Apple's LP64 CGFloat documentation.

Clang InstallAPI emits the arm64 Objective-C class exports from the staged
headers. The installed AppKit image on macOS 26.5.2 (25F84) uses the
`Versions/C/AppKit` install name and reexports versioned Foundation. The recipe
passes the staged Foundation stub to InstallAPI to describe that edge and
provides both flat and versioned lookup paths. The Cocoa probe checks a
color and the responder hierarchy without opening a window.

```sh
dyld_info -dependents /System/Library/Frameworks/AppKit.framework/Versions/C/AppKit
```

- [NSColor class and components](https://developer.apple.com/documentation/appkit/nscolor?language=objc)
- [sRGB constructor](https://developer.apple.com/documentation/appkit/color-creation?language=objc)
- [CGFloat on 64-bit systems](https://developer.apple.com/documentation/corefoundation/cgfloat-swift.struct)
- [AppKit class catalog](https://developer.apple.com/documentation/appkit?language=objc)
## Windowing and controls

The windowing declarations follow the public AppKit Objective-C interfaces.
The GNUstep headers corroborate the window styles, event values,
autoresizing options and line-breaking constants. Foundation supplies the
LP64 geometry aliases. AppKit's status window level uses the corresponding
CoreGraphics key to look up the level at runtime.

- [NSWindow](https://developer.apple.com/documentation/appkit/nswindow?language=objc)
- [NSWindow levels](https://developer.apple.com/documentation/appkit/nswindow/level-swift.struct)
- [NSView](https://developer.apple.com/documentation/appkit/nsview?language=objc)
- [NSBitmapImageRep](https://developer.apple.com/documentation/appkit/nsbitmapimagerep?language=objc)
- [GNUstep AppKit interfaces and values](https://github.com/gnustep/libs-gui/tree/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit)

The Cocoa fixture checks the collection and image APIs by calling them
on macOS. The OpenCV Cocoa backend exercises the rest of the selected
windowing, image and control declarations in Objective-C++.

## Menu bar exports and alerts

The public AppKit DocC declarations provide the types for `NSBeep`,
`NSFontWeightSemibold`, both rectangle fill functions, the workspace
notification, and the four light and dark appearance names. The pinned
snapshot's generated AppKit stub exports all nine names. The arm64
macOS 26.5.2 AppKit image corroborates all nine. Declaring them in this
umbrella lets InstallAPI retain them with the recipe's versioned install
name and reexports. The C link fixture reproduces all nine unresolved
symbols from 0.0.8.

The `NSAlert` declarations cover creating and configuring an alert.
Apple's public interface gives the selectors and types. The pinned
GNUstep interface corroborates the three alert style values.

- [NSBeep](https://developer.apple.com/documentation/appkit/nsbeep())
- [Font weights](https://developer.apple.com/documentation/appkit/nsfont/weight)
- [Rectangle fills](https://developer.apple.com/documentation/appkit/nsrectfill)
- [Workspace accessibility notification](https://developer.apple.com/documentation/appkit/nsworkspace/accessibilitydisplayshoulddifferentiatewithoutcolor?language=objc)
- [System appearance names](https://developer.apple.com/documentation/appkit/nsappearance/name-swift.struct/accessibilityhighcontrastdarkaqua?language=objc)
- [NSAlert](https://developer.apple.com/documentation/appkit/nsalert)
- [GNUstep NSAlert.h](https://github.com/gnustep/libs-gui/blob/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit/NSAlert.h)

## NSImage

The AppKit recipe takes the `NSImage` interface from the umbrella generated
from the pinned macOS DocC snapshot. The AppKit umbrella includes the
generated `DocCImage.h`; the public `NSImage.h` routes through the umbrella.
InstallAPI reads the generated header so the stub retains the `NSImage` class. The local
preamble supplies the pointer and option types needed by the generated
declarations. Foundation supplies the edge inset layout.
The DocC renderer exposes the documented `isTemplate` and `setTemplate:`
accessors in Objective-C++, where `template` is a keyword. Objective-C
also gets the property syntax.

DocC lists cache and TIFF compression case names without their numeric
values. The generated enum fallback assigns values by topic order.
The recipe uses the values corroborated by pinned GNUstep headers.
Apple documents the integer backing types. PyObjC tests corroborate the
architecture-specific resizing values. The runtime fixture
checks a system symbol, property access, and the edge inset layout by value.

- [NSImage declarations](https://developer.apple.com/documentation/appkit/nsimage?language=objc)
- [CGImageRef](https://developer.apple.com/documentation/coregraphics/cgimage?language=objc)
- [NSEdgeInsets](https://developer.apple.com/documentation/foundation/nsedgeinsets?language=objc)
- [NSImageCacheMode](https://developer.apple.com/documentation/appkit/nsimage/cachemode-swift.enum?language=objc)
- [GNUstep cache values](https://github.com/gnustep/libs-gui/blob/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit/NSImage.h#L79-L84)
- [GNUstep TIFF compression values](https://github.com/gnustep/libs-gui/blob/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit/NSBitmapImageRep.h#L56-L65)
- [NSImageResizingMode](https://developer.apple.com/documentation/appkit/nsimage/resizingmode-swift.enum?language=objc)
- [Pinned PyObjC resizing values](https://github.com/ronaldoussoren/pyobjc/blob/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-Cocoa/PyObjCTest/test_nsimage.py)

## DocC extern declarations

`docc-externs.txt` selects public declarations from the pinned AppKit DocC
snapshot. The AppKit umbrella exposes them in Objective-C and Objective-C++.
InstallAPI reads the projected header as public input to add the corresponding
exports to the versioned AppKit stub.

The accessibility and binding batch adds 127 attribute names, 79 binding
names, and `NSAccessibilityRaiseBadArgumentException`. Their macOS
Objective-C declarations, availability, and the two `NSString *` typedefs
come from the public DocC pages in the snapshot pinned by
[`locks/macosx26.5.json`](../../locks/macosx26.5.json). The typedefs retain the
public C-family spelling. Xcode's `NS_TYPED_ENUM` annotation on
`NSAccessibilityAttributeName` and `NS_TYPED_EXTENSIBLE_ENUM` on
`NSBindingName` are Swift importer metadata that the DocC typedef declarations
omit.

- [Accessibility attribute names](https://developer.apple.com/documentation/appkit/nsaccessibility-swift.struct/attribute?language=objc)
- [Binding names](https://developer.apple.com/documentation/appkit/nsbindingname?language=objc)
- [Accessibility argument exception](https://developer.apple.com/documentation/appkit/nsaccessibility-swift.struct/raisebadargumentexception(_:_:_:)?language=objc)

The remaining string typedef families select 859 data declarations and 13
functions. AppKit projects 84 more public `NSString *` typedefs from the same
snapshot. AppKit also uses `NSAttributedStringKey` and `NSExceptionName` from
Foundation. `NSBestDepth` and `NSColorSpaceFromDepth` use the fixed `int32_t`
`NSWindowDepth` enum declaration from DocC. InstallAPI exports the new
declarations from AppKit.

`docc-externs.patch` adds nullable annotations that the public DocC discussion
establishes for the accessibility role's subrole, the notification's user info
dictionary, the pasteboard file-type result, unused bitmap plane pointers and
the best-depth result flag.
The notification page also identifies the dictionary key type. The other
declarations retain the nullability spelling of the public Objective-C DocC
variants. Xcode additionally annotates optionality on the action and role
description results, both file pasteboard type results, the color space
returned for a window depth and the services provider argument.

- [Accessibility role descriptions](https://developer.apple.com/documentation/appkit/nsaccessibility-swift.struct/role/description(with:)?language=objc)
- [Accessibility notifications with user info](https://developer.apple.com/documentation/appkit/nsaccessibility-swift.struct/post(element:notification:userinfo:)?language=objc)
- [Pasteboard file-type result](https://developer.apple.com/documentation/appkit/nspasteboard/pasteboardtype/representedpathextension?language=objc)
- [Bitmap planes](https://developer.apple.com/documentation/appkit/nsdrawbitmap(_:_:_:_:_:_:_:_:_:_:_:)?language=objc)
- [Window depth](https://developer.apple.com/documentation/appkit/nswindow/depth?language=objc)
- [Optional exact-match output](https://developer.apple.com/documentation/appkit/nsbestdepth?language=objc)

The [enum selection](docc-enums.txt) exposes 185 C enum and option types.
The pinned DocC declarations provide type and case spellings. The
[numeric table](../../tools/apple_sdk_gen/supplements/foundation_appkit_enum_values.py)
provides verified values for all 781 selected cases using GNUstep and the
.NET Apple bindings. The option types support direct bitwise combinations
in Objective-C++. The case availability on the two newer bezel styles
and the extra-large control size comes from the pinned Objective-C DocC pages.

- [Pinned GNUstep AppKit headers](https://github.com/gnustep/libs-gui/tree/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit)
- [Pinned .NET AppKit bindings](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/AppKit/Enums.cs)

## AppKit class definitions

The [class selection](docc-interfaces.txt) projects public Objective-C
interfaces from the pinned AppKit DocC umbrella. Objective-C DocC
relationships establish conformances to protocols defined by Foundation.
The selection excludes incomplete or incompatible declarations, including
signatures that need unsupported dependencies. InstallAPI reads the
generated interfaces as public headers so the AppKit stub exports the
selected class symbols on the normal link path.

Apple's CoreGraphics declarations supply the scalar glyph and opaque
pointer types available in the standalone AppKit profile. AppKit's DocC
declarations provide the string aliases, glyph and animation types. The
layout priority uses the scalar type corroborated by GNUstep.

- [Apple AppKit Objective-C documentation](https://developer.apple.com/documentation/appkit?language=objc)
- [Apple CoreGraphics Objective-C documentation](https://developer.apple.com/documentation/coregraphics?language=objc)
- [Pinned GNUstep NSLayoutConstraint header](https://github.com/gnustep/libs-gui/blob/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit/NSLayoutConstraint.h)

The [protocol selection](docc-protocols.txt) uses the pinned DocC member
pages for Objective-C types and required or optional status. Protocols
whose parent protocols or required members cannot be represented stay
outside the projection. Native protocol metadata corroborates the
selected requirement kinds.

The [complete protocol selection](docc-complete-protocols.txt) includes
required siblings and supports typed calls to the selected callbacks. The
Objective-C variants supply C-family declarations, and their paired Swift
variants establish optional requirements, pointer nullability and block
escaping. The projector checks owner-qualified symbol identifiers and
the corresponding Objective-C declarations before applying Swift's
documented import rules. `NSTextLocation`'s `compare:` declaration uses the
Foundation comparison enum. Its remaining DocC entries are inherited from
`NSObject`. The public DocC typedef supplies `NSAccessibilityLoadingToken`.
The PyObjC tests corroborate the `NSDragOperation` option values.

The complete text-layout and CloudKit sharing delegate selections retain
all published callbacks and reuse the existing enum declarations. The
pinned .NET bindings corroborate the cloud-sharing methods' availability
without individual method gates. The text-layout Swift declarations
identify `NSAttributedString.Key` as the temporary-attribute dictionary key.

- [Pinned .NET AppKit bindings](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/appkit.cs#L27969-L28008)
- [Apple NSLayoutManagerDelegate documentation](https://developer.apple.com/documentation/appkit/nslayoutmanagerdelegate)

AppKit preserves the published availability for the scrubber layout
callback (macOS 10.12.2) and `preferredTextAccessoryPlacement` (macOS 14).
The macOS 26.5 reference accepts unguarded calls before those versions.
At macOS 15.0 both are callable, and Writing Tools callbacks remain
available from macOS 15.2.

- [Apple's nullability import rules](https://developer.apple.com/documentation/swift/designating-nullability-in-objective-c-apis)
- [Text location protocol](https://developer.apple.com/documentation/appkit/nstextlocation)
- [Accessibility loading token](https://developer.apple.com/documentation/appkit/nsaccessibilityloadingtoken)
- [Pinned PyObjC NSDragOperation checks](https://github.com/ronaldoussoren/pyobjc/blob/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-Cocoa/PyObjCTest/test_nsdragging.py)
- [Scrubber sizing callback](https://developer.apple.com/documentation/appkit/nsscrubberflowlayoutdelegate/scrubber(_:layout:sizeforitemat:))
- [Preferred text accessory placement](https://developer.apple.com/documentation/appkit/nstextinputclient/preferredtextaccessoryplacement())
- [Pinned GNUstep AppKit header paths](https://github.com/gnustep/libs-gui/tree/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit)
- [Pinned Darling TextKit 2 header imports](https://github.com/darlinghq/darling/blob/f38f92bf585316984f62e44c3dbea5ee49a275b5/src/private-frameworks/UIFoundation/src/NSTextKit2.m#L29-L31)
- [Pinned Writing Tools AppKit client](https://github.com/nodes-app/swift-markdown-engine/blob/9283f30eb5b121b1199e470ce1b83edf01f21e47/Sources/MarkdownEngine/TextView/NativeTextView/NativeTextView+WritingTools.swift#L38-L40)

The [member selection](docc-members.txt) adds pinned Objective-C
declarations to the existing class interfaces through categories. The
selection checks the C-family signatures and the native Objective-C
runtime selectors. The standalone profile gets `CGEventRef` and
`CGDirectDisplayID` from the pinned public CoreGraphics declarations.

The additional complete enum families use independently verified values
from pinned PyObjC tests, GNUstep, and the .NET bindings. The named
replacement cases also supply the values and types of existing event
and compositing aliases. Objective-C DocC case pages supply later macOS
introductions.

- [Additional overlay enum values](../foundation_appkit_enum_values.py)
- [Pinned PyObjC Foundation and AppKit tests](https://github.com/ronaldoussoren/pyobjc/tree/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-Cocoa/PyObjCTest)

The additional AppKit externs use the pinned Objective-C DocC signatures,
the documented `NSFontWidth` scalar, and Khronos's `GLint` scalar.
GNUstep declarations, published
Swift signatures, and PyObjC calls corroborate the zero-parameter APIs,
which get explicit `(void)` C prototypes.

The [public header routes](docc-header-routes.txt) use paths present in the
pinned GNUstep AppKit headers. Each selected route exposes an existing
AppKit class member or complete protocol. Typed direct-include probes
compare the generated and native routes.

- [Pinned GNUstep AppKit header paths](https://github.com/gnustep/libs-gui/tree/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit)

GNUstep corroborates the DocC signature and bit-position semantics for
`NSEventMaskFromType`. The shift uses the full width of `NSEventMask`.

- [GNUstep NSEvent.h](https://github.com/gnustep/libs-gui/blob/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit/NSEvent.h#L290-L300)

The AppKit extension of Foundation's `NSAffineTransform` exposes the
macOS graphics-context methods published in DocC. The GNUstep category
corroborates both signatures and the AppKit header route.

- [Pinned GNUstep NSAffineTransform.h](https://github.com/gnustep/libs-gui/blob/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit/NSAffineTransform.h)
- [Apple's set and concat declarations](https://developer.apple.com/documentation/foundation/nsaffinetransform)

# QuartzCore layer contents

AppKit's `NSView.layer` returns the documented `CALayer`. The local
QuartzCore header exposes its public factory and object-valued
`contents` property for Objective-C and Objective-C++ callers.
Clang InstallAPI generates the class entry with the installed
QuartzCore image's `Versions/A/QuartzCore` install name.

- [AppKit's NSView.layer](https://developer.apple.com/documentation/appkit/nsview/layer)
- [QuartzCore's CALayer](https://developer.apple.com/documentation/quartzcore/calayer?language=objc)
- [CALayer.contents](https://developer.apple.com/documentation/quartzcore/calayer/contents)

The runtime probe creates a layer and calls both content accessors.

The Objective-C umbrella includes 111 string constants selected in
[docc-externs.txt](docc-externs.txt) from the pinned macOS DocC snapshot.
The recipe projects 23 documented `NSString *` typedefs before their constants
and preserves declaration availability. InstallAPI emits those exports into
the same stub. The recipe can also stage `CALayer` on its own when filtered
generation omits the QuartzCore bundle.

- [QuartzCore DocC catalog](https://developer.apple.com/documentation/quartzcore?language=objc)
- [CALayerContentsGravity](https://developer.apple.com/documentation/quartzcore/calayercontentsgravity?language=objc)
- [CADynamicRange](https://developer.apple.com/documentation/quartzcore/cadynamicrange?language=objc)

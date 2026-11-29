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

## C records and timing

The recipe uses the pinned DocC field declarations and initializer labels to
render `CAFrameRateRange` and `CATransform3D`. The macios binding independently
specifies the sequential layout of `CAFrameRateRange`. The 15 declarations in
[docc-c-externs.txt](docc-c-externs.txt) are projected from the same snapshot.
When CoreGraphics is present, QuartzCore includes its definition of
`CGAffineTransform`. During standalone staging, a forward declaration lets
InstallAPI read the two affine conversion function signatures.

`CABase.h` exposes the documented zero-argument `CACurrentMediaTime` function
and uses `CFTimeInterval` from the staged Apple OSS `CFDate.h`. InstallAPI
collects that symbol even when filtered generation omits QuartzCore.

- [CATransform3D](https://developer.apple.com/documentation/quartzcore/catransform3d?language=objc)
- [CAFrameRateRange](https://developer.apple.com/documentation/quartzcore/caframeraterange?language=objc)
- [Pinned macios CAFrameRateRange layout](https://github.com/dotnet/macios/blob/8beb6f846feb340ab68a1ee3684651f3389fdf31/src/CoreAnimation/CAFrameRateRange.cs#L7-L13)
- [Apple Core Animation Function Reference, page 6](https://leopard-adc.pepas.com/documentation/Cocoa/Reference/CoreAnimation_functions/CoreAnimation_functions.pdf#page=6)
- [Pinned Apple OSS CFDate.h](https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/CFDate.h#L36-L37)

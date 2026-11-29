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

## Objective-C interfaces and enums

[docc-interfaces.txt](docc-interfaces.txt) selects the QuartzCore classes and
protocols from the pinned Objective-C DocC snapshot. The protocol conformances
and required methods are reviewed against the public macios bindings. The
projection keeps SceneKit extensions with SceneKit and omits a renderer
factory whose DocC parameter loses the CGL context type.

[docc-enums.txt](docc-enums.txt) selects the four layer and constraint enums.
The same pinned bindings establish the values of the 23 cases and the integer
semantics of the layer masks. Foundation provides the coding and copying
protocols, CoreVideo provides `CVTimeStamp`, and OpenGL provides the CGL types.
When filtered generation omits these companion frameworks, the layer
factory and contents property remain available.

The layout-manager factory comes from the standalone public DocC page
that the pinned snapshot omits. The downloaded JSON has SHA-256
`f3c634b0ea68f509069dae9f6f8d41a49210130fdf4893ce88b7d725ac9fddfa`.

- [Apple's QuartzCore catalog](https://developer.apple.com/documentation/quartzcore?language=objc)
- [Pinned macios Core Animation bindings](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/coreanimation.cs)
- [Pinned macios Core Animation values](https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/CoreAnimation/CAEnums.cs)
- [Apple's standalone layout-manager factory JSON](https://developer.apple.com/tutorials/data/documentation/quartzcore/caconstraintlayoutmanager/layoutmanager.json)

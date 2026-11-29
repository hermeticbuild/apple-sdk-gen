# What the 26.5 framework experiments established

This is the investigation record. The [comparison procedure](procedure.md) describes how to reproduce and extend it. The [consumer instructions](consumer-capture.md) can be sent to a build owner. Use the official SDK only as a local comparison input. Source repairs from public DocC, pinned Apple OSS or another source with identifiable provenance.

## Which frameworks to start with

We replayed the release's framework fixture compiler and linker commands on arm64 with Clang 21.1.6, first against Xcode's macOS 26.5 SDK (build `25F70`), then against the local Full SDK. The composed archive was `0043b67caac5adfd22a7fd6a61de1f89f561522dc27e7604859f7df22b88f808`. We kept the deployment minimum specified by each fixture. Counts below are distinct physical framework paths observed across the fixture jobs. Opened dependencies sometimes pass through several bundles.

| Observed in the fixture runs | Xcode | Composed |
| --- | ---: | ---: |
| Public top-level frameworks | 39 | 24 |
| Nested frameworks under a public framework | 16 | 1 |
| Frameworks under PrivateFrameworks opened by the linker | 5 | 0 |
| Compiler invocations with evidence | 36 | 36 |
| Invocations that returned success | 31 | 35 |
| Linker dependency reports | 25 | 29 |

All 60 reference framework names were observed in successful actions too. One expected deployment failure and several reference-side fixture failures limit the claims for those particular operations. For example, the AppKit fixture checks the wrong enum ordering, and the ModelIO Objective-C++ command lacked a usable libc++ include path in its reference run. The composed and reference commands for `Cocoa/test.m` both succeeded. Their depfiles contained seven and 40 framework paths respectively. This is why capturing only the candidate hides real reference dependencies. [Reference action receipts](../../build/framework-audit.b4qvMN/fixture-usage.HJCX1n/reference/usage.json) · [Composed action receipts](../../build/framework-audit.b4qvMN/fixture-usage.HJCX1n/composed/usage.json) · [Normalized reference names](../../build/framework-scope.HgGlVw/reference-use.tsv)

- **Include now.** Foundation, AppKit, Cocoa, CoreAudioTypes and AVFoundation already have observed consumers. OpenGL appears in reference Cocoa and AVFoundation header dependencies. Keep each observed public route available. A transitive read establishes a compatibility dependency; it does not by itself establish direct use of the dependency's full API.
- **Provisionally defer MetalFX and BackgroundAssets.** The reference Objective-C umbrella import succeeded and the composed import failed for each. Neither appeared in either fixture trace. Keep these out of the first repair queue until the other jobs supply evidence. [MetalFX result](../../build/framework-audit.b4qvMN/all-public/frameworks/MetalFX.md) · [BackgroundAssets result](../../build/framework-audit.b4qvMN/all-public/frameworks/BackgroundAssets.md)
- **Keep private provider evidence.** Apple’s linker read AVFCapture, AVFCore, AudioToolboxCore, CollectionViewCore and UIFoundation. Check public clients' link/reexport behavior where relevant. Their private headers are outside the public API inventory.
- **Keep consumer reports as leads.** AVRouting has local reference-link evidence. MetalKit can enter the present scope when reached by one of our tests. A spurious composed import such as OpenGLES from a macOS header is a defect in its owning header if the reference client works without it.
- **Extend the baseline with our tests.** The counts above cover the release framework fixtures. BCR, LLVM Stage 1, hermetic-llvm e2e, rules_rs and the OpenCV/Codex jobs we exercise still need per-job receipts. A friend's CI is an optional later expansion. No global exclusion follows from the fixture sample. Start with the frameworks that clients import directly; keep header-only dependencies, observed reexports and final load commands distinguishable in the report.

## Where the reference entry points actually are

The official 26.5 public Frameworks directory has 297 top-level bundles. A directory inventory at this location says nothing by itself about which language a client can use.

| Public files in the bundle | Count |
| --- | ---: |
| Module map and conventional `<F/F.h>` | 213 |
| Module map and Headers directory, without `F.h` | 6 |
| Conventional `F.h`, without public module map | 5 |
| Headers directory with neither (`Kernel`) | 1 |
| Module map without Headers directory | 8 |
| Neither public module map nor Headers directory | 64 |

Foundation has `Foundation.h` and an explicit NSDebug submodule. IOKit has no `IOKit.h`; its map lists 19 root headers including `IOKitLib.h`. Network's map declares `Network.FoundationExtension`. An architecture constraint excludes `Accelerate.vecLib.vDSP_translate` for this arm64 profile. Canonical directory spelling, a successful umbrella, public leaf includes, and explicit submodules are independent evidence. Headerless frameworks can still have a linker surface. [Clang's module map specification](https://clang.llvm.org/docs/Modules.html#module-map-language)

## Four concrete tests of the proposed diff

| Client operation | Xcode 26.5 | Composed 26.5 | What this tells us |
| --- | --- | --- | --- |
| Include `<CoreAudioTypes/CoreAudioTypes.h>` in C, then evaluate `sizeof(AudioBufferList)` and `offsetof(AudioBufferList, mBuffers)` | Imports, size 24, offset 8 | Imports, type is undeclared | A passing umbrella conceals a missing public record. [Header diff](../../build/framework-scope.HgGlVw/audio/reference-only-names.tsv) |
| Import `@import Network.FoundationExtension;` | Passes | Clang reports no such submodule | One broken public route. Its member APIs cannot be measured through this route. [Diagnostic](../../build/framework-scope.HgGlVw/network/composed/compiler.log) |
| Assert `NSImageResizingModeTile == 0` and `NSImageResizingModeStretch == 1` | Passes | Fails; the declared values are reversed | Both names already exist. The local regression expects the same incorrect values as the local header. This needs a public source before changing the recipe. [Header](../../frameworks/AppKit/NSImage-preamble.h) · [Existing test](../../frameworks/AppKit/test-image.m) |
| Link the same arm64 object requesting `_OBJC_CLASS_$_AVPlayer` with `-framework AVFoundation` | Links; dyld binding names AVFoundation | LLD reports undefined symbol | This is a proven linker difference independent of whether the header declares the class. [Reference binding](../../build/framework-scope.HgGlVw/reference.bindings) · [Composed diagnostic](../../build/framework-scope.HgGlVw/composed.link.log) |

Same-SDK control for the CoreAudioTypes import produced four empty TSV differences. On the real SDK a separate capture control read CoreAudioTypes during compilation, opened Foundation and CoreFoundation during linkage, and recorded Foundation as the final executable's only framework dependency. These experiments explain why a sorted transitive declaration inventory and a sorted stub export list are each useful and each incomplete. [Capture control](../../build/framework-scope.HgGlVw/sentinel.loads)

### Astra's independent negative controls

Using the pinned compiler and two synthetic SDKs, Astra changed four contracts while retaining the public names. All four inventory diff files were empty. Four clients that worked against the reference then failed on the candidate: a packed record's size/offset, an enum value, a function-like macro calculation and a deployment availability check. Renaming a function parameter produced a spelling diff while the same typed client passed. This establishes the need for reference-derived tests even when the names match.

In a separate link control Astra changed a header's assembler label while leaving both stubs identical. The object built from the reference header linked against both SDKs. The object built from the candidate header imported a different symbol and failed. Run both complete builds before using the same object to isolate the cause. A third control showed that a dylib's own install name appears in `llvm-objdump --dylibs-used`; the consumer collector reads typed Mach-O load commands and excludes that self-ID.

We also compared the synthetic reference SDK with an identical copy under a different directory, explicitly passing C99 as the profile override. Both compiled, the public names were nonempty, and all four differences were empty.

### Replaying a structured finding

Two fresh runs produced byte-identical normalized JSON for all 13 CoreAudioTypes-owned named records found through its C umbrella. Twelve complete-type clients failed against the composed SDK and passed with the raw bundle on the same dependencies. One passed on all three sides. The report's own replay commands reproduced the `AudioBufferList` outcome. The scope of the finding is the ability to use the type in `sizeof`; its size, alignment and field offsets require other checks. [Example JSON](../../build/framework-report.cesxRi/first/report.json) · [Pilot source](../../build/framework-report.cesxRi/demo.py)

## Which findings should an agent investigate

First determine whether an actual client can perform the operation under matching compiler, language, module and deployment flags. Keep a failing route, a proven difference and an untested difference as distinct results. Only the first two can own a repair. Check already matching names for values, layouts, signatures and availability as well.

For one proven difference, try the identical client against the raw generated bundle with its dependencies identified. If it works there, inspect the packaging overlay for the specific file/declaration the client used. If the C-family DocC variant gives the necessary facts but generation misses them, inspect the parser and renderer. If the variant is incomplete, look up the public header, shipping rule, implementation or independent interface evidence at a pinned source revision. Record the specific fact established. An API name found by grep, a Swift spelling or an exported linker name alone cannot establish an Objective-C method signature or struct layout. The comparison data stays local. Fixing a reported discrepancy requires independently sourced inputs.

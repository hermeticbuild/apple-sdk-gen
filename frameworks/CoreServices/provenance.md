# CoreServices

This opt-in macOS profile supplies the LaunchServices APIs used by GLib's
content-type and application-info backends. It uses the existing Apple OSS
CoreFoundation recipe and the generated Apple OSS CarbonHeaders
`MacTypes.h` for its dependency types. The macOS 26.5 Apple OSS
distribution has no LaunchServices or CoreServices source project.
[macOS 26.5 source inventory](https://github.com/apple-oss-distributions/distribution-macOS/tree/83390100289cedfe669c31a96c94326d31afa1ed)
· [Pinned CarbonHeaders](https://github.com/apple-oss-distributions/CarbonHeaders/blob/214a9ae7ab3c0c78ddb50328ca226e6313c4c782/MacTypes.h)

`LaunchServices/UTType.h` derives its function and constant declarations
from Apple's legacy C API references. The machine-readable CoreServices
DocC index lists the functions and omits all six legacy data constants
needed by GLib. The archived UTI guide and its linked constants table
identify the data declarations independently.
[CoreServices DocC index](https://developer.apple.com/tutorials/data/index/coreservices)
· [Apple UTI guide](https://developer.apple.com/library/archive/documentation/FileManagement/Conceptual/understanding_utis/understand_utis.tasks/understand_utis_tasks.html)
· [Apple system-declared UTIs](https://developer.apple.com/library/archive/documentation/Miscellaneous/Reference/UTIRef/Articles/System-DeclaredUniformTypeIdentifiers.html)

`LaunchServices/LaunchServices.h` derives the C functions and
`LSLaunchURLSpec` field order from Apple's API descriptions. The
`core-services` Rust binding corroborates the two-byte record packing and
the launch default value. The adjacent ApplicationServices fixture
compares the layout with Xcode 26.5 on both architectures.
[Launch Services API](https://developer.apple.com/documentation/coreservices/launch_services?language=objc)
· [Documented record initializer](https://developer.apple.com/documentation/coreservices/lslaunchurlspec/1446360-init)
· [Documented roles value](https://developer.apple.com/documentation/coreservices/lsrolesmask/klsrolesall)
· [Rust ABI corroboration](https://docs.rs/core-services/1.0.0/src/core_services/launch_services.rs.html)

Clang InstallAPI emits the LaunchServices child stub from the profile
headers. Runtime symbol lookup on macOS 26.5.2 finds all 17 symbols in
the versioned LaunchServices image in both slices. Apple's runtime
CoreServices umbrella reexports that image. The recipe emits that
observed relationship. Xcode 26.5 is used for comparison only.

For a bulk SDK composition, pass `CORE_SERVICES_TBD` from the pinned SDK
Gen artifact to preserve its generated linker exports in the umbrella,
including FSEvents. The recipe normalizes the generated install name to
the versioned name observed above before merging with LLVM. The prepared
umbrella header exposes the qualified LaunchServices subset. The
unmodified generated stub remains an input with its original coverage
limits.

The `CoreServices.LaunchServices` module and the `UTCoreTypes.h` and `LSOpen.h`
header routes expose the same qualified declarations. The remaining
CoreServices subframeworks and the rest of LaunchServices need additional
source coverage.

## CarbonCore

The pinned Apple OSS CarbonHeaders project supplies `MacErrors.h` and
`Endian.h` for CarbonCore. The recipe exposes them from `<CoreServices/CoreServices.h>`
and `CoreServices.CarbonCore`. The 2,196 initialized error values supplied by
the pinned source all agree with the macOS 26.5 reference headers. InstallAPI
projects the three CoreEndian export declarations under CarbonCore's versioned
install name. The installed CoreServices image reexports these functions.
[MacErrors.h](https://github.com/apple-oss-distributions/CarbonHeaders/blob/214a9ae7ab3c0c78ddb50328ca226e6313c4c782/MacErrors.h)
· [Endian.h](https://github.com/apple-oss-distributions/CarbonHeaders/blob/214a9ae7ab3c0c78ddb50328ca226e6313c4c782/Endian.h)

## File system events

`Headers/FSEvents.h` supplies the public C surface used by Git's Darwin
fsmonitor. Apple's DocC declarations give the function and callback
types, and the individual context member pages give the field names and
types. Git's GCC compatibility header supplies independent evidence for
the record order, event IDs and flag values. The layout and types were
checked against Xcode 26.5. The recipe installs the header in the versioned
FSEvents child and keeps the CoreServices header route. The arm64 fixtures
create, start and stop a stream through the CoreServices reexport, using both
textual inclusion and `CoreServices.FSEvents`.

The DocC C variants give the values of [UseCFTypes](https://developer.apple.com/documentation/coreservices/1455376-fseventstreamcreateflags/kfseventstreamcreateflagusecftypes?language=objc)
and [UseExtendedData](https://developer.apple.com/documentation/coreservices/1455376-fseventstreamcreateflags/kfseventstreamcreateflaguseextendeddata?language=objc),
and the signatures and availability of [ScheduleWithRunLoop](https://developer.apple.com/documentation/coreservices/1447824-fseventstreamschedulewithrunloop?language=objc)
and [FlushSync](https://developer.apple.com/documentation/coreservices/1445629-fseventstreamflushsync?language=objc).
DocC identifies the macOS 10.13 [path](https://developer.apple.com/documentation/coreservices/kfseventstreameventextendeddatapathkey?language=objc)
and [file ID](https://developer.apple.com/documentation/coreservices/kfseventstreameventextendedfileidkey?language=objc)
keys as macros but omits their expansions. The [macios binding](https://github.com/dotnet/macios/blob/0ce48694987fcd2d21d3f4562c42b0fe988b29cd/src/CoreServices/FSEvents.cs#L443-L447)
uses the string keys `path` and `fileID`. Only the two functions require exports.

- [Apple File System Events API](https://developer.apple.com/documentation/coreservices/file_system_events)
- [C context and member declarations](https://developer.apple.com/documentation/coreservices/fseventstreamcontext?language=objc)
- [Git Darwin fallback declarations and flag values](https://github.com/git/git/blob/a018953688f1b10bddf91bff8747068f5f4746a4/compat/fsmonitor/fsm-darwin-gcc.h)
- [Git Darwin fsmonitor](https://github.com/git/git/blob/a018953688f1b10bddf91bff8747068f5f4746a4/compat/fsmonitor/fsm-listen-darwin.c)

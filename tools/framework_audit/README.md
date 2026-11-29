# Audit macOS frameworks

To get **x/y per framework**, follow the [audit skill](../../.agents/skills/audit-macos-frameworks/SKILL.md). The [count definitions and commands](counts.md) explain each denominator. The [investigation](investigation.md) records the original experiments. Its links under `build/` refer to local pilot output.

Use the [two-SDK comparison procedure](procedure.md) to dig into one import or [capture instructions](consumer-capture.md) to extend the scope. The command below runs the inventory stage on its own.

Run the audit after generating and composing an SDK. It reads the three
SDK trees locally and writes reports to a new directory. The official
SDK serves as the comparison reference. The build consumes its public
DocC and OSS inputs separately.

```sh
generated="$PWD/build/generated/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk"
build/inputs/python/bin/python -m tools.framework_audit \
  --reference-sdk "$(xcrun --show-sdk-path)" \
  --generated-sdk "$generated" \
  --composed-sdk "$PWD/build/sdk/MacOSX.sdk" \
  --llvm "$PWD/build/inputs/llvm" \
  --target arm64-apple-macos15.0 \
  --output "$PWD/build/framework-audit"
```

Repeat `--framework` to select a subset. The default audits every
top-level bundle under the reference's `System/Library/Frameworks`,
including header-only bundles. Use `--framework CoreServices/FSEvents`
to select a nested bundle. Repeat `--language` to select C, Objective-C,
Objective-C++, or plain C++ (`--language c++`). The default runs the
first three. Add a differential
link probe with `--link-probe 'AVFoundation=objc_class AVPlayer'` or
`--link-probe 'AppKit=global _NSBeep'`.

## Select frameworks from reference build receipts

Capture a normalized `frameworks.tsv` for each observed job with
[the collector](consumer-capture.md). Pass `--partial JOB` if a build
stopped early or some actions lacked evidence. Use `--pending JOB`
for expected jobs whose receipts have not arrived.

```sh
python3 -m tools.framework_audit.scope \
  --receipt local-fixtures=reference-use.tsv --partial local-fixtures \
  --pending external-ci --output scope.json
```

Repeat `--receipt JOB=TSV` to merge more files. Scope JSON records the
evidence types and job aliases behind each observed framework. Private
providers and pending jobs carry through to the report as context.
Add `--scope scope.json` to the inventory command to select the public
bundles in that scope. Scope from partial or pending jobs leaves audit
coverage incomplete.

Read `summary.md` first, then the Markdown report for each framework.
Its JSON has the full declaration and provider differences, paths,
module-import diagnostics, and supplemental headers the compiler could
not measure. `inputs.json` records SDK identities. These output files
are local audit artifacts.

Nested bundles have reports under paths such as
`frameworks/CoreServices/FSEvents.json`. Their textual inventory adds
the SDK's nested framework search directory so Clang can probe the
bundle in isolation. The Objective-C module check uses the standard
SDK search path with `@import CoreServices.FSEvents`. An explicit nested
link probe passes that bundle's stub directly to the linker.

## Compiler clients for one route

```sh
python3 -m tools.framework_audit.client_checks \
  --framework CoreAudioTypes --header CoreAudioTypes/CoreAudioTypes.h \
  --reference-sdk "$REF" --composed-sdk "$SDK" --generated-sdk "$GENERATED" \
  --llvm "$LLVM" --target arm64-apple-macos15.0 --language c \
  --output "$WORK/CoreAudioTypes"
```

Use `--module Network.FoundationExtension --language objective-c` to
check a module route for `--framework Network`. The command takes a
new output directory and one top-level public framework at a time.
Pass `--composed-archive` to include the corresponding package SHA-256.

Read `checks.json` for the compiler profile, reference-owned declarations
observed by Clang, and outcomes for each client. A passing import is one
operation. The declaration checks exercise named record tags
(`complete-type`), same-name C typedefs for records (`complete-alias`),
ordinary typedef names (`type-name`), integer enum values with sign preserved
(`enum-value`), and compile-time addressability of functions or variables
(`addressable-name`). Objective-C also checks complete class interfaces
(`class-definition`) and typed zero-argument class and instance messages
(`objc-message`).
The report gives explicit coverage counts for declarations outside these
checks. A failed import leaves its member checks unmeasured.

Module client checks and their replays disable Clang's automatic module
imports during error recovery. Each witness can use the declarations visible
through its recorded import. A declaration requiring a named submodule needs
its own route. Textual checks already disable modules.

Generated trials substitute the raw bundle in the composed SDK's explicit
framework search directory. The import dependencies must show that Clang
read the raw bundle. Each generated client has a replay command for each
provider in the report. Run its argv from the output directory, or call
the replay script by absolute path from any working directory.

```sh
bash "$WORK/CoreAudioTypes/replay.sh" composed clients/struct-AudioBufferList.c
```

## Check individual import routes

Run an independent compiler invocation per public header and named
module in the reference SDK. The checker follows named submodules in
public module maps and leaves explicitly private headers out of the
header checks. It considers a route confirmed missing or broken when
the reference compile passes and the composed compile fails.

```sh
python3 -m tools.framework_audit.routes \
  --scope scope.json --reference-sdk "$(xcrun --show-sdk-path)" \
  --composed-sdk "$PWD/build/sdk/MacOSX.sdk" --llvm "$PWD/build/inputs/llvm" \
  --target arm64-apple-macos15.0 --language objective-c --jobs 6 \
  --output "$PWD/build/framework-routes"
```

Each framework has a `routes.json`, `diagnostics.json`, and a replay
script. For example, replay the reference `Network.FoundationExtension`
import with `python3 build/framework-routes/frameworks/Network/replay.py
reference module:Network.FoundationExtension`. The checker and replay
use fresh module caches. Nested header checks supply the framework's
parent search directory explicitly. Nested module routes keep the
search behavior of the module map that defines them.

## Reading the results

- Declaration inventory follows the framework umbrella and attempts its
  remaining public headers together. Forwarding headers count as include
  paths. A failed supplemental route retains the umbrella observations
  and lists the unmeasured headers. A failed umbrella makes absence
  ambiguous for that language. The inventory attributes declarations to
  the bundle that supplies them. Imported declarations in other bundles
  are audited under their own framework. C and Objective-C record rows
  include Clang layout measurements where available. Macro differences
  compare preprocessed definitions. C++ template and Swift API coverage
  are outside this audit.
- DocC headers are probed with the generated bundle in front of the
  composed SDK's dependencies. If it fails to parse, an explicit class
  or selector in the generated text is still a candidate. A name match
  alone can also be a reference to a type or a forward declaration.
  Compile a candidate with its dependencies and verify its public
  provenance before installing it.
- Linker differences follow embedded stubs and explicit reexports,
  recording providers and routes. Explicit Swift-mangled exports are
  outside the C-family audit. The report exposes unresolved providers
  and which slice was read. A reference arm64e slice can model an arm64
  client link. Use a differential link probe to check that behavior for
  a specific symbol. Dependency and deployment claims are scoped to the
  compiler and target in the report.

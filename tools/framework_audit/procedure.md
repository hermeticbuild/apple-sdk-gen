# Compare the frameworks used by our macOS builds

**Contract.** For arm64 macOS 26.5, can a client use the same public C, C++, Objective-C or Objective-C++ framework API through the same include, module or link entry point? The initial scope is every public framework reached by our tests against the official SDK, including transitive dependencies. For each selected framework inspect its public interface, including APIs beyond those already used by a test. Record an underlying C header failure as a blocking dependency.

## 1. Freeze the two SDKs and build the framework list

1. Record the candidate archive SHA-256, reference Xcode SDK version/build, Clang version/archive, architecture, deployment minimum, language flags, and consumer jobs/configurations. Use the same compiler on both sides. The initial profile is Clang 21.1.6, arm64, macOS minimum 15.0, SDK 26.5. Add profiles for observed deployments, non-ARC, feature switches and explicit module modes. Keep each result associated with its profile.
2. Obtain [usage receipts](consumer-capture.md) for our framework fixtures, BCR, Stage 1, LLVM e2e, rules_rs and the OpenCV/Codex jobs we exercise. Start with jobs already observed and list the others as pending or partial. A friend's CI receipts may expand a later audit. Proceed independently of those receipts. Preserve negative tests and early failures as observations with their expected outcome. A fetch list or packager's copy of a framework contributes no evidence of client use.
3. Put a verified per-job TSV under `receipts/JOB/reference/frameworks.tsv`. Keep the corresponding job completion and evidence coverage alongside it. From that directory layout, run:

```bash
mkdir -p scope
LC_ALL=C sort -u receipts/*/reference/frameworks.tsv > scope/observed.tsv
awk -F '\t' '$2 == "public" {print $3}' scope/observed.tsv |
  LC_ALL=C sort -u > scope/public-paths.txt
cut -d/ -f1 scope/public-paths.txt | LC_ALL=C sort -u > scope/frameworks.txt
awk -F '\t' '$2 == "private" {print $3}' scope/observed.tsv |
  LC_ALL=C sort -u > scope/private-providers.txt
```

4. Associate each observed framework with the test and evidence that selected it. Preserve which observations are direct client requests, transitive header reads, linker inputs or final binary dependencies. Log earlier consumer reports as investigation leads until one of our tests exercises the framework or the scope expands. A file read establishes that the dependency was reached under that test configuration.
5. Skip auditing other public frameworks for this corpus. Say *deferred, current receipts* while any jobs have incomplete evidence. Keep private runtime providers and driver-only SDKs outside the public API census. Check every required reexport or by-value type from them that affects an in-scope client. If only the **composed** umbrella introduces a broken dependency, inspect its generated import before expanding scope. Recompute this set when CI targets, SDK version or build features change.

## 2. Choose entry points in the reference SDK

For every name in `scope/frameworks.txt`, read the **public** module map, following referenced maps, umbrella headers/directories, named headers, public submodules, exports, language/architecture requirements and excluded/private/textual headers. Keep the exact include spellings actually used in the jobs. A conventional umbrella is a candidate when present; verify the import with Clang. A module can have many ordinary headers and no umbrella. Some headerless frameworks have a linker surface. The following command prints inputs for inspection; a grep match alone does not establish a valid entry point. [Clang module map grammar](https://clang.llvm.org/docs/Modules.html#module-map-language)

```bash
REF=$(xcrun --sdk macosx --show-sdk-path)  # verify this is the agreed 26.5 build
while IFS= read -r f; do
  bundle="$REF/System/Library/Frameworks/$f.framework"
  printf '\n[%s]\n' "$f"
  if test -f "$bundle/Modules/module.modulemap"; then
    cat "$bundle/Modules/module.modulemap"
  fi
  if test -d "$bundle/Headers"; then
    find -L "$bundle/Headers" -type f | LC_ALL=C sort
  fi
done < scope/frameworks.txt > scope/entrypoint-evidence.txt
```

Construct a small local `routes.tsv` with one public import per row. Record the framework, language, text/module mode, exact import, prerequisite if present, and evidence (module map, consumer or successful official direct import). Include the actual umbrella, explicitly exported submodules and known client leaf headers first. For full coverage of a selected framework enumerate the rest of its eligible public standalone headers and nested public routes too. Retain logical spellings even when symlinks share a file. Compile each import on the reference. If a standalone file requires an umbrella or documented prerequisite, test that supported route explicitly. Test the prerequisite alone as a control. Exclude reference-inapplicable platform/language combinations from the comparable denominator. Keep reference failures with unknown cause visible.

For the batch implementation, generate the initial rows deterministically from the selected roots: enumerate public module-map declarations and public logical header paths in sorted order, add observed includes, deduplicate on framework/import/language/mode/profile, then ask the reference compiler to accept or reject each route. Preserve explicit submodule names even when their headers appear through a different route. Record map-declared restrictions and header prerequisites as evidence. A parseable file that the map explicitly marks private remains outside the public module contract. A header excluded from a module can still be a supported textual import. A failed reference import with no proven public prerequisite stays unmeasured. Run `python3 -m tools.framework_audit.routes` to compile the selected standalone header and named module imports and write a receipt per framework. Use the single-entry-point command below to investigate an observed prerequisite or profile outside the batch.

| Framework | Example client file contents | Mode |
| --- | --- | --- |
| Foundation | `#import <Foundation/Foundation.h>` | Objective-C, text |
| IOKit | `#include <IOKit/IOKitLib.h>` | C, text |
| Network | `@import Network.FoundationExtension;` | Objective-C, module |
| CoreAudioTypes | `#include <CoreAudioTypes/CoreAudioTypes.h>` | C, text |

## 3. Produce one diff per route and profile

Use the [comparison script](compare_entrypoint.sh). Its eight required arguments are the reference SDK, composed SDK, LLVM directory, target triple, language, text/module, import-only client source, and **new** output directory. An optional ninth argument is a file with one additional compiler argument per line. This lets the same invocation replay C++17, non-ARC, or feature macros from a CI action. Keep machine paths, module-cache paths, targets and SDK selection in the script's arguments so that the two sides stay isolated. For explicit prebuilt modules, replay the actual module producer actions against each SDK separately before the client. Requires Bash, jq and the pinned Clang. On a fresh checkout assign `REF`, `SDK` and `LLVM` to the two unpacked SDK roots and pinned LLVM directory. The following assignments reuse the local audit receipt:

```bash
inputs=build/framework-audit.b4qvMN/all-public/inputs.json
REF=$(jq -r '.reference.path' "$inputs")
SDK=$(jq -r '.composed.path' "$inputs")
LLVM="$PWD/build/inputs/llvm"
WORK=$(mktemp -d)
printf '#include <CoreAudioTypes/CoreAudioTypes.h>\n' > "$WORK/audio.c"
bash tools/framework_audit/compare_entrypoint.sh "$REF" "$SDK" "$LLVM" \
  arm64-apple-macos15.0 c text "$WORK/audio.c" "$WORK/audio"

cat "$WORK/audio/reference/status" "$WORK/audio/composed/status"
grep '^c.struct' "$WORK/audio/reference-only-names.tsv" | head

printf '@import Network.FoundationExtension;\n' > "$WORK/network.m"
bash tools/framework_audit/compare_entrypoint.sh "$REF" "$SDK" "$LLVM" \
  arm64-apple-macos15.0 objective-c module "$WORK/network.m" "$WORK/network"
cat "$WORK/network/composed/compiler.log"
```

The script saves a replayable `syntax.sh` for each SDK. It first compiles the client in isolation with explicit sysroot, resource headers, target and language. For a working route it runs the same translation with `-Xclang -emit-symbol-graph -Xclang --symbol-graph-dir=...`. It filters symbol candidates by public framework source location, flattens them to TSV, sorts under `LC_ALL=C`, and runs `comm -23` and `comm -13`. The files are:

| File | Meaning |
| --- | --- |
| `SIDE/status`, `compiler.log`, `input.d` | Route outcome, compiler diagnostics, and dependencies when available. If Xcode succeeds and composed fails, record a missing path/module or broken include. Members behind a failed import are unmeasured through that route. Inspect crashes, bad arguments and missing tool inputs as measurement failures. |
| `SIDE/names.tsv` | Distinct `kind<TAB>qualified-path` candidates visible to the extractor. Both SDKs' outputs use the same projection. |
| `SIDE/contracts.tsv` | Same identity plus rendered declaration spelling. Multiple signatures can share a name. The raw graph under `SIDE/graph/` retains source locations and Clang identifiers for investigation. |
| `reference-only-names.tsv`, `composed-only-names.tsv` | Directions of set difference. In the audio example two reference-only rows are `c.struct  AudioBuffer` and `c.struct  AudioBufferList`. |
| `reference-only-contracts.tsv`, `composed-only-contracts.tsv` | Candidate signature, spelling and overload differences. A missing diff file indicates a route/extractor failure. An empty diff means only that this projection matched. |

This runnable first pass covers symbol-graph candidates physically located in public frameworks. Supporting APIs can live in `usr/include`, private providers or through type aliases. Some graph entries are inaccessible via a particular module. It omits anonymous or unlocated entries, macro bodies and other facets; spellings and ownership can change without breaking a client. Keep the dependency trace and test required names through the route regardless of the origin filter. For large scans keep compact TSVs; retain full graphs only for selected investigations. Scope reduction applies to the **audit**, never implicitly to what the release ships.

For the batch report retain two columns independently: **where the client imported it** and **where the declaration was defined**. If a Foundation type is visible through AppKit and Cocoa, list those routes on the Foundation item. If it still works through Foundation but disappears through Cocoa, the repair is about Cocoa visibility. Generate operation IDs from the named C entity or C++ scope/overload signature, or from Objective-C class/protocol, class-vs-instance and selector. Collapse repeated transitive sightings and property/accessor duplicates only when they represent the same failed operation. Never join on absolute source path, source line, parameter name or header traversal order.

## 4. Confirm each candidate before counting a defect

Take the smallest client operation that should work. Use the two saved compiler commands. The following confirmation does not depend on a linker stub:

```bash
cat > "$WORK/layout.c" <<'EOF'
#include <CoreAudioTypes/CoreAudioTypes.h>
_Static_assert(sizeof(AudioBufferList) == 24, "size");
_Static_assert(__builtin_offsetof(AudioBufferList, mBuffers) == 8, "offset");
EOF
bash "$WORK/audio/reference/syntax.sh" "$WORK/layout.c"
bash "$WORK/audio/composed/syntax.sh" "$WORK/layout.c"
```

Reference passes; the composed SDK diagnoses `AudioBufferList` as undeclared. For functions take a typed address. For C++ overloads require an exact function-pointer or member-pointer type. For ObjC use a typed receiver and treat missing-selector diagnostics as errors. For a record or enum check sizes, alignment, field offsets or constant values. For public macros compare a useful expression, type or boundary behavior. Record availability-sensitive uses under the same target minimum and warning policy. Store `route, profile, operation, reference result, composed result, diagnostics` in a generated local report. Count one defect with all affected include/module routes. A header guard, relocated typedef, or equivalent constant spelling alone receives no defect count.

Apply the same checks to **matching names**, even when all four TSV differences are empty. For every complete public record compare size, alignment and accessible field offsets. For enums evaluate the named values. For functions and Objective-C methods compare canonical types, receiver/selector and availability. For public expression macros use a typed invocation with valid arguments when one is known. Save how many reference items of each kind could be tested and why any were skipped. A spelling change such as a renamed function parameter can disappear from the repair queue once the identical typed client passes. The batch currently checks record-tag and typedef completeness, enum values, type names, function or data addressability, Objective-C class definitions and zero-argument messages. Size/offset equality, full function or method signatures, properties, behavioral macros and availability boundaries need additional clients. See the [implemented checks](counts.md).

For a binding, use this independent object from the AVPlayer experiment. It forces exactly one Mach-O undefined name. Both link invocations consume the identical object and framework list:

```bash
cat > "$WORK/bind.c" <<'EOF'
extern char avplayer_class __asm("_OBJC_CLASS_$_AVPlayer");
void *volatile used = &avplayer_class;
int main(void) { return used == 0; }
EOF
"$LLVM/bin/clang" --no-default-config -target arm64-apple-macos15.0 \
  -c "$WORK/bind.c" -o "$WORK/probe.o"
"$LLVM/bin/llvm-nm" -uj "$WORK/probe.o"
for side in reference composed; do
  case "$side" in reference) root=$REF ;; composed) root=$SDK ;; esac
  if "$LLVM/bin/clang" --no-default-config -target arm64-apple-macos15.0 \
    -isysroot "$root" -fuse-ld="$LLVM/bin/ld64.lld" "$WORK/probe.o" \
    -framework AVFoundation -o "$WORK/$side.exe" 2>"$WORK/$side.link.log"; then
    "$LLVM/bin/llvm-objdump" --macho --dyld-info "$WORK/$side.exe" > "$WORK/$side.bindings"
    "$LLVM/bin/llvm-objdump" --macho --arch=arm64 --private-headers "$WORK/$side.exe" > "$WORK/$side.loads"
  fi
done
```

Keep raw .tbd export and reexport differences as separate ABI evidence. Hand-authored externs can isolate a linker failure but say nothing about whether the public header works. An Objective-C message send can link even when the selected selector is wrong. Use a runtime check for such claims and record the macOS build on which it ran.

For a real typed link witness also compile the **same source twice**, first including the reference header, then including the composed header. Link each object against its own SDK. Compare the undefined names of the two objects (`llvm-nm -uj`) as well as the outcomes. If those differ, feed the reference object to the composed linker invocation as above. Example interpretation: both linkers accept the reference object but the candidate's own object fails; investigate the header's alias or code generation. If the same reference object fails to link only on the candidate side, investigate the candidate stub, its dependencies and reexports.

## 5. Generate a report an agent can act on

The broad inventory already writes JSON per framework. Its declaration differences are candidates. For client checks, write sorted JSON records with a format version, SDK identities, compiler/target profile, public import, declaring framework, operation and symbol. Use a stable logical ID that includes the route and profile. Put the client and replay commands beside the report and use relative paths for them. Keep temporary directories, timings and raw diagnostics out of the normalized comparison. A separate coverage section should list the observed tests, pending tests, accepted imports, blocked imports and untested operations. Count distinct failing operations separately from affected routes.

| Status | Evidence | Agent action |
| --- | --- | --- |
| `confirmed_gap` | Same operation passes with Xcode and fails with the composed SDK, with an attributable compiler/linker result | Replay the checked client. If it passes with the raw generated bundle on the same dependencies, inspect the composition recipe first. If it fails there too, examine the generator and its public inputs. |
| `candidate` | Inventory differs; no client has established an observable failure | Construct a client that demonstrates the difference. |
| `unmeasured` | Reference route fails, a tool fails, or the checker cannot exercise the operation | Investigate the measurement. Retain the reason and logs. |
| `pass` | The reference and composed SDKs both support the particular operation | Include in the coverage count for that operation. |

Run twice in different output directories and compare the normalized JSON with `cmp`. Replay at least one reported failure using the supplied command. The reports are generated locally. The [record-completeness pilot](investigation.md#replaying-a-structured-finding) tests this format for one C umbrella. The [batch runner](counts.md) now writes checks with replay commands alongside the inventory and independent import results for the supported operations.

## 6. Give an agent a bounded investigation

To investigate a finding from the [audit skill](../../.agents/skills/audit-macos-frameworks/SKILL.md), use exact artifact IDs, one confirmed difference, failing client, original route/profile, both outputs, and the composition receipt naming the layer. First replay the failure. Then try the same client on the raw generated framework with its dependency environment identified. Inspect the cached DocC C-family variant, defining and member pages, public install/export rules at the Apple OSS pin, then other independently licensed sources. Swift project sources or Swift DocC can corroborate a fact where they actually specify the C-family contract. A Swift declaration alone does not establish C layout, exported linkage or a macOS availability boundary.

Output: the replay command, independently attributable source URL/revision/path, exact fact proved, owner of the fix (generator, composition, or source-backed local package), and remaining evidence needed. Reuse a corrected DocC rule before crafting a header. When a necessary fact remains unknown, leave it open. If a fix is authorized, run the identical client on the newly packaged artifact. Keep the scripts, profile and regression clients in Git. Keep observed gap inventories and raw SDK-derived comparison data as generated output. This is the specification for the agentic step; the two-SDK diff itself runs without an agent.

**Baseline gate.** Compare one SDK with itself and repeat from a second absolute path. Confirm zero client defects and stable logical identities. Keep a positive and negative control for overloads, public submodule visibility, macros, availability, record layout and actual link binding. Publish four counts per selected framework: accepted reference routes, composed route failures, unique confirmed client defects, and unmeasured/candidate differences. Revisit deferred frameworks when new consumer evidence arrives.

Report corpus compatibility independently: name the successful reference jobs, count the relevant compile/module/link actions with evidence, and replay the same jobs on the candidate. A claim of complete observed framework use requires evidence for every relevant action for the stated jobs and configurations. Report runtime-only discovery and opaque prebuilts separately.

# Framework audit implementation and acceptance

## What an x/y counts

Use the arm64 macOS SDKs of the same version, the pinned compiler and an explicit deployment minimum. Select public frameworks and nested public frameworks from reference-side test receipts. Keep jobs with incomplete evidence visible. A private provider discovered while linking is a dependency of the client. Its private header surface is outside this audit.

Each count has a unit. Show how many public reference header paths exist in the candidate. Count declaration identities seen on both sides per language and label the compiler's reference and candidate import status. Count effective binding names in the two parsed stubs separately. A common name alone proves neither a working call nor identical fields, values or availability. For compiler checks, count client operations that pass against the candidate out of those accepted by the reference. A failed or unsupported measurement keeps its own status. A zero denominator has no fraction. Never combine paths, names, and compiler checks into one number.

## Implementation order

1. Build a stable scope from job-labelled framework evidence. Keep the full path of each nested framework and the jobs still awaiting a trace. The archived official SDK is a comparison input only.
2. Run the inventory on each selected framework. Keep an explicit status for blocked imports, incomplete provider graphs and headerless bundles. Generate a small Markdown table from the same normalized JSON used by downstream agents.
3. Generate small public clients from Clang's reference declarations. Start with record and enum operations where the compiler can establish a clear result. Save one client operation, its diagnostic and replay command for each confirmed discrepancy. Use the raw generated framework on the composed dependencies as a third measurement when available.
4. Rerun controls with the same SDK as both inputs, then run twice with fresh output paths. Check artifact bytes for the normalized results; treat absolute paths and raw compiler logs as local evidence. Replay at least one previously failing client directly from its report.
5. Describe the actual commands and result boundaries in the repository's audit skill. Keep reports in the build directory. Expand the scope when further reference-side tests supply evidence. Source investigation and SDK repairs are separate work.

## Initial acceptance cases

- The original extended fixture receipts contain 39 top-level frameworks, 16 nested frameworks, and five private providers. Preserve them in their respective categories. Capture the release Make targets separately so that changes in the fixture set remain visible.
- A missing public bundle with a usable reference can contribute missing paths. A blocked reference import yields an unknown API denominator. Unobserved declarations behind a blocked candidate import do not become individual confirmed failures.
- CoreAudioTypes provides a positive and negative control through one C umbrella. Xcode accepted 13 named CoreAudioTypes records in the completeness check. The tested candidate passed one, and its raw generated bundle passed all 13. CoreFoundation records contributed transitively must not inflate CoreAudioTypes.
- A deployment profile, module route or language change creates a distinct measurement. Passing one record check establishes the specific operation tested.
- If a top-level bundle shares a nested bundle's name, verify which header or module map Clang actually loaded. Replaying the same route must reproduce the ownership result. A compiler driver failure leaves that route unmeasured.
- Ambient Clang include-path variables must have no effect. As a local control, set `CPATH` to a directory containing a `stdint.h` with a deliberate `#error`, run the reference CoreAudioTypes inventory and compare the counts with a clean shell.
- Test-scope rows, inventory counters and compiler-backed client outcomes remain separable. A missing consumer trace can be added later without changing the identity of existing results.

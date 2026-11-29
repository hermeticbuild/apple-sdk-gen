# Capture framework use in your macOS build

Run this on the machine or CI worker that normally launches your build. Linux cross-compilation is fine. Start with one job, check its output, then repeat for every macOS job and configuration you want covered. Each run gets its own directory. Keep full build logs in your private workspace. The collector needs only Python 3.9+ and its [single file](collect_framework_use.py).

## What to send back

For each job send `frameworks.tsv`, a short job alias, SDK archive SHA-256 (or Xcode SDK version and build), arm64 deployment minimum, success/failure, and a note on which action types you traced or missed. A successful run with your working Xcode SDK gives us the baseline. A run with our archive shows what changed and what stopped early. If you can run only one, send the successful reference run first. Include framework names and public include spellings from any failed candidate lookups you recognize. A diagnostic alias for the job is sufficient.

## First pass with Bazel

These commands use Bash. Insert the following flags into **your existing macOS CI invocation**, preserving its Bazel startup flags, subcommand, targets, execution platform, SDK selection, compilation mode and transitions. Put build flags before any `--` that introduces program arguments. Use a fresh output directory per SDK and job.

```bash
capture=$(mktemp -d)
trace_flags=(--copt=-H --copt=-Rmodule-import --linkopt=-Wl,-t
            '--output_filter=.*' --color=no --curses=no
            "--execution_log_json_file=$capture/spawns.json")
# Example shape. Substitute the same configuration and target array your CI uses.
set +e
bazel build "${trace_flags[@]}" "${ci_flags[@]}" "${ci_targets[@]}" \
  2>&1 | tee "$capture/console.log"
build_status=${PIPESTATUS[0]}
printf '%s\n' "$build_status" > "$capture/exit-status.txt"
# A diagnostic CI job can exit "$build_status" after uploading its evidence.
```

This trace assumes Clang receives the compile flags and a Clang link driver forwards `-t` to the Mach-O linker. Inspect one executed target compile and one link first. If your link action calls `ld64.lld` directly, its flag is `-t`. Rules wrapping Cargo build scripts, bindgen, CMake or a nested Bazel workspace may require passing the flags inside that build. A Bazel action query with the same configuration and `--include_param_files --output=jsonproto` can show the actual commands. A framework named in a command or included in a declared SDK directory is a lead. It becomes observed when the tool reads its headers/stub or the binary records its load. [Bazel action queries](https://bazel.build/query/aquery)

Locate a header or `.tbd` pathname in the trace. Select a distinctive substring of the target SDK root **as printed by the executing action**. Bazel's external repository path often differs from the path where you downloaded the archive. Run this in the same job:

```bash
python3 collect_framework_use.py --sdk-marker "$target_sdk_marker" \
  --trace "$capture/console.log" > "$capture/frameworks.tsv"
```

Output is three tab-separated columns: evidence type, public/private SDK directory, and framework name. Nested frameworks retain the parent, for example `public  CoreServices/LaunchServices`. The collector extracts framework names only. It ignores compiler command echoes, bare module names, search directories and missing-file diagnostics. Check missing-file diagnostics locally and report the public framework/header that failed separately.

## Stronger evidence for a complete build matrix

Console output can be truncated, cached or hidden. For jobs you mark fully covered, retain the evidence of **each relevant action**, including inside nested builds. Use the native depfile if available. Configure the rule or diagnostic compiler wrapper to retain per-action outputs on remote workers. A Bazel action sandbox may discard undeclared outputs. A shared global `-MF file` also clobbers other actions or Bazel's own dependency tracking.

| Action | Evidence to retain |
| --- | --- |
| Preprocess/compile/PCH/PCM | Clang `-MD -MF action.d` includes system headers. `-MMD` can omit the SDK. For a reused PCM/PCH, capture its producer's inputs as well. Match `-Rmodule-import` remarks to the actual PCM/module map; a filename or module search directory alone proves little. |
| Darwin link | Mach-O LLD accepts `-dependency_info action.linkdep` (through Clang, `-Wl,-dependency_info,action.linkdep`). Retain positive input records. Missing-path probes and output files have different record types. This observes opened reexports even when the final binary records a different framework. |
| Prebuilt and final executable, bundle, Python extension or dylib | Inspect **each arm64 Mach-O** in the unpacked wheel/app or build outputs with `llvm-objdump --macho --arch=arm64 --private-headers "$binary"`. Save its output. The collector recognizes load, weak-load, reexport, upward and lazy-load commands and ignores the dylib's own install name. Header-only use leaves no load command. For `@rpath` or custom-loaded plug-ins, identify the resolved provider separately. |
| Rust, Swift, libclang/bindgen or foreign builds | Inspect the real child invocations. Use producer dependency files, a module-dependency trace, or a scoped worker file-access trace for the affected compiler/linker processes. Pure Rust import names, the list of all files in the SDK, and archive extraction logs cannot establish actual framework reads. |
| Runtime-discovered plug-ins or `dlopen` | Report separately from build use, using representative executions if runtime compatibility is part of the job. |

[Clang command-line options](https://clang.llvm.org/docs/ClangCommandLineReference.html) · [Mach-O LLD option definitions](https://github.com/llvm/llvm-project/blob/a832a5222e489298337fbb5876f8dcaf072c5cca/lld/MachO/Options.td) · [Bazel build flags](https://bazel.build/reference/command-line-reference)

For example, when the worker has returned `*.d`, `*.linkdep` and Mach-O load listings, merge them into the same TSV. Pass only options for which you have files. If SDK paths use several worker prefixes, run once per verified marker and merge the results with `LC_ALL=C sort -u`.

```bash
python3 collect_framework_use.py --sdk-marker "$target_sdk_marker" \
  --trace "$capture/console.log" --depfile "$capture"/deps/*.d \
  --link-info "$capture"/deps/*.linkdep --loads "$capture"/loads/*.txt \
  > "$capture/frameworks.tsv"
```

**Completeness check.** For each job report how many target compile/module/link actions had evidence, how many were cached with evidence available, how many were opaque or lacked evidence, and whether you scanned the final binaries. Execution logs help account for spawns. A remote cache hit with retained depfiles is usable. If a job silently bypasses instrumentation, produces empty logs, or stops early, mark that job *partial*. Repeat the affected actions in a diagnostic configuration or send the partial evidence. Cached prebuilt objects can prove binary dependencies, while their original source-level header use can remain unknown. We can start from a lower bound immediately.

A quick check of the capture path is a client that includes `<CoreAudioTypes/CoreAudioTypes.h>` and links a retained Foundation class via `-framework Foundation`. The local 26.5 reference run showed CoreAudioTypes in the compile evidence, Foundation and its CoreFoundation reexport in linker inputs, and Foundation as the executable's direct framework load. A run that only returns Foundation is missing compile evidence for this control.

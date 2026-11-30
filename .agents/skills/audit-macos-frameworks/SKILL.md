---
name: audit-macos-frameworks
description: Measure framework coverage in a composed arm64 macOS SDK against the same official SDK version, or investigate a framework coverage report from our tests.
---

# Compare macOS frameworks

Run from the apple-sdk-gen repository root with Python 3.12, the pinned LLVM tools, an official reference SDK, the composed SDK and the raw generated SDK. Keep each output directory local. Use fresh report directories.

1. Run the [release fixture capture](../../../tools/framework_audit/release-capture.md) on the reference SDK. For other test jobs use [consumer-capture.md](../../../tools/framework_audit/consumer-capture.md). Record each available receipt with a job alias and identify partially captured and pending jobs. Include nested public bundles. Keep private providers in their own list. A later consumer report can extend the scope.
2. Run the scope and comparison commands below. Read `counts/counts.md` and its companion JSON. Quote each count with its unit, language/profile and reference coverage. An unavailable denominator is unknown. A missing public header and a declaration found missing behind an uncompilable umbrella are different observations.
3. Follow the evidence link in a framework row. For a recorded client operation run its exact reference and composed replay commands from the check directory. If it passes with the raw framework on the composed dependencies, inspect packaging first. If it fails there too, investigate DocC and the pinned public sources. An import blocked by a dependency leaves its member checks unmeasured.
4. Report confirmed gaps separately from inventory candidates, unsupported operations and pending jobs. Use the matching official SDK for the [public framework filename list](../../../README.md#update-public-framework-header-filenames). For declarations and implementations, keep the SDK comparison as evidence and record the independent source of each repair.

```sh
python3 -m tools.framework_audit.scope \
  --receipt "release-fixtures=$FIXTURE_TSV" --partial release-fixtures \
  --output "$WORK/scope.json"

python3 -m tools.framework_audit.run \
  --scope "$WORK/scope.json" --reference-sdk "$REFERENCE_SDK" \
  --composed-sdk "$COMPOSED_SDK" --generated-sdk "$GENERATED_SDK" \
  --llvm "$LLVM" --target arm64-apple-macos15.0 --jobs 4 \
  --language c --language c++ --language objective-c --language objective-c++ \
  --route-language objective-c \
  --output "$WORK/audit"
```

Add one `--receipt JOB=FILE` per observation and `--pending JOB` for uncaptured jobs. Inventory identities, file paths, effective stub names, compilable imports and demonstrated client operations have separate denominators. For the exact semantics use [counts.md](../../../tools/framework_audit/counts.md). Use the [procedure](../../../tools/framework_audit/procedure.md) for a deployment profile or a client operation outside the default scan.

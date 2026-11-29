# Capture the release framework tests

Run from the repository root with Xcode's SDK and the Clang prepared
for the release. Use a new output directory.

```sh
python3 -m tools.framework_audit.capture_release \
  --reference-sdk "$(xcrun --show-sdk-path)" \
  --clang "$PWD/build/inputs/llvm/bin/clang" \
  --output "$PWD/build/release-framework-receipt"
```

This runs the `frameworks` and `tests/full_sdk_frameworks` Make targets
from `release/test-composed-sdk.sh` with `RUN=0`. Each compiler action
gets a system-inclusive Clang depfile. Mach-O LLD link actions also get
their own linker dependency record. The output includes those records,
suite logs, SDK and compiler identity, and the normalized `frameworks.tsv`.

Read `job.json` before adding the receipt to a scope. Exit status 1
means a partial capture. Its TSV still contains the observed inputs.
For that case, use `--partial local-release-frameworks` with the receipt.

```sh
python3 -m tools.framework_audit.scope \
  --receipt local-release-frameworks=build/release-framework-receipt/frameworks.tsv \
  --partial local-release-frameworks --output scope.json
```

This receipt covers compile and link inputs from the two framework
suites. Use separate job receipts for other release suites, extended
fixtures, and external CI jobs.

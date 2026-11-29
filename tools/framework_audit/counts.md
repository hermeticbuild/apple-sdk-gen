# Generate scoped framework counts

Pass the directory produced by `python3 -m tools.framework_audit` as the
inventory and the JSON list of scoped frameworks as the scope.

```sh
python3 -m tools.framework_audit.counts \
  --inventory "$inventory" --scope "$scope" --output "$new_counts_dir"
```

Add `--checks "$checks_dir"` to summarize client checks in the same report.
Put a single receipt at `$checks_dir/<framework>/checks.json`, or collect
multiple route/profile receipts at `$checks_dir/<framework>/<run>/checks.json`.
Add `--routes "$routes_dir"` to summarize standalone route receipts at
`$routes_dir/<framework>/routes.json`.
Use `CoreServices/FSEvents` for a nested framework. The inventory stores its
comparison under `frameworks/CoreServices/FSEvents.json`.

`counts.md` links the scoped rows to their broad inventory comparisons and
individual client receipts. `counts.json` keeps the same coverage measures,
scanner statuses, SDK identities and inventory-relative keys. Receipt paths
appear in the Markdown links.

Receipts must agree with the inventory on shared SDK identity fields and
the target architecture when recorded. The report labels receipt profiles.
Identical client results from repeated receipts count once per profile.
Conflicting results with the same client ID and profile stop the report.
Standalone route receipts need both SDK identities and a target. Legacy
receipts can use this metadata from their original route run directory.
The report carries the scope's job statuses and identifies partial and pending jobs.

- **Declarations** count extracted identities present on both SDKs over
  identities observed on the reference SDK, per language. Same details
  additionally requires the extracted rows to match. For example, a changed
  enum value can preserve the identity while changing its details.
- **Header paths** count matching relative names under public `Headers`,
  including forwarding headers. **Binding names** count matching effective
  exports and reexports in the selected stub slice. Their presence can be
  checked further with import, typed-client and link probes.
- **Coverage status** describes the inventory only. `measured` reports the
  exact overlap of the extracted entries, `lower bound` reports observations
  from an incomplete comparison, and `unmeasured` leaves the unavailable
  count null. The reference denominator is itself a lower bound when the
  reference extraction is incomplete. The Markdown displays it as observed.
- **Header and module routes** count composed passes over candidates that
  passed on the reference SDK. Reference-declined candidates and unmeasured
  probes appear separately from confirmed gaps.
- **Client imports** summarize import results. **Semantic checks** summarize
  client operations separately, with composed passes over reference passes
  for each operation. Unknown reference outcomes appear outside the denominator.
  Claims apply to the operations and profiles exercised. Receipt links show
  unsupported declaration counts when available. Those can overlap across routes.

## Run all stages

```sh
python3 -m tools.framework_audit.run \
  --scope "$scope" --reference-sdk "$reference" --composed-sdk "$composed" \
  --generated-sdk "$generated" --llvm "$llvm" --target arm64-apple-macos15.0 \
  --jobs 4 --output "$new_run_dir"
```

The run directory holds `inventory/`, `routes/`, `checks/` and `counts/`.
Repeat `--stage` to run only selected stages in that order. For example,
`--stage inventory --stage routes` leaves the inventory and route receipts
ready for `--stage clients --stage counts` with the same arguments.
Each stage writes to a new directory. The runner prints the underlying
commands for individual replays with different output paths.

Repeat `--language` to select inventory languages. The standalone route
scan uses the first selected language or Objective-C, overridable with
`--route-language`. Client checks use one conventional umbrella header or
top-level module for each top-level framework. When the client profile differs
from the standalone route profile, the client replays the listed route on
the reference SDK. Client checks default to Objective-C, with C for
CoreAudioTypes. Use `--client-language` to choose one language. Frameworks
without a suitable route and nested frameworks have no automatic semantic receipt.

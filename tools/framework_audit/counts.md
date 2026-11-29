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
  Claims apply to the operations and profiles exercised.

# City Card Ledger

What counts as one purchase? See how grouping repeated lines changes purchasing card totals in Austin, Denver and Washington, DC.

[Read the ledger](https://loopfunder.github.io/city-card-ledger/) · [Choose a task on LoopFunder](https://loopfunder.com/help-build/city-card-ledger) · [Recheck the public data](REPRODUCE.md)

These totals depend on how published rows are grouped. They cannot establish a duplicate charge or a loss. The 15 cases are a selected sample. Frequency in this set cannot estimate prevalence.

## Contribute a comparison

1. Claim a case through the Desk. Read the corresponding [task](tasks/) and [evidence extract](evidence/). Follow its source locators and the reproduction notes.
2. Compute the fields independently. Use signed integers for money in the specified unit. Missing data stays unknown. Stop and report any contradiction with the saved snapshot through a repository issue. Include the source locator and calculation without personal details.
3. Write one compact UTF-8 JSON object and one trailing LF at the assigned path. Sort the keys at both levels. The example below uses a fictitious task.

```json
{"attested_original":true,"item":"d000","licence":"CC0-1.0","values":{"rows":42,"total_cents":-1200}}
```

4. With Node 22, run `node tools/desk-check/local.mjs data/d001/data.json` using your own case ID. Submit the exact bytes through the Desk. Keep the single-file submission free of commentary.

## What gets published

A trusted base checkout restricts each contribution to its slot. The verifier checks the content, units, licence and SHA-256 digests in [the reference manifest](desk/checks.json). The digests bind each task, evidence extract and comparison to a version. They cannot establish that the government data or our interpretation is correct. Creator review checks source identity, arithmetic, field definitions and limits. Silence leaves work on hold. Unsupported allegations, private details and unresolved source disagreements block publication. Correct errors by documenting a new source version and reviewing the affected comparisons.

The launch team runs the **lf-records-pilot** account for initial trials. Its submissions use the same gate and are separate from community participation. The reader displays only merged comparisons. Run `npm test` and `npm run build` locally to check the manifest and rebuild the reader without installing dependencies.

## Reuse

The original comparison records and original artwork use [CC0-1.0](LICENSE-ASSETS). The code uses [Apache-2.0](LICENSE). External publications retain their own terms. The evidence extracts contain selected factual fields for verification. Consult the linked publishers before redistributing source files.

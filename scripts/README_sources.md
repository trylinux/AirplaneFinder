# Sources, citations and the November 2026 description rewrite

## The feature

`migrate_sources.sql` adds three tables (nothing existing is altered):

- `sources`: the registry. One row per publication or database
  (`russianplanes`, `aerial-visuals`, `faa-registry`, `museum-<id>` for a
  holding museum's own site, `web-<domain>`, `ref-<name>` for named non-web
  sources).
- `aircraft_citations` / `museum_citations`: one row per record per source,
  with an optional page `url`, a `title` (what was consulted), a partial-ISO
  `source_date`, and `basis`. `record` means consulted for this record;
  `batch` means the record came from a research batch that used the source.

Pages print record citations as a numbered **Sources** list and batch ones as
one "Compiled from…" line. See `citations.py` for validation and the API
docs (`/api/v1/docs`) for the endpoints.

## The November 2026 pass

Plan: `data/sources_nov2026/plan/` (gzipped JSONL; `stats.json` has the
counts). Built from a live snapshot taken 29 Nov 2026.

- **Descriptions.** 19,808 aircraft descriptions were note-style or cited a
  source inline. Each was rewritten as plain English that keeps every fact.
  Pure-citation phrases moved into citations; their dates went into
  `source_date`. 18,817 changed. Rules: `data/sources_nov2026/tools/REWRITE_GUIDE.md`.
  Every row passed `tools/check.py`, which requires every identifier and
  number in the original to survive in the new text or a citation. An
  independent audit of 300 random rows found 0 high-severity problems.
- **Record citations** were extracted from the same rows (11,342 aircraft).
- **Batch citations** come from each research batch's NOTES.md
  (`tools/batch_sources.json`). Only registry-level sources are used. Batches
  spanning many countries keep only worldwide sources, so a UK register never
  lands on a Japanese airframe.
- **Museums** cite their own website (record) plus their batch sources.
- `flagged.jsonl` lists 928 rows where the rewriter saw something a human
  should check: serial conflicts, likely duplicate records, garbled originals.
  Their text was kept as written.

## Applying

    # after migrate_sources.sql is applied on production
    AIRPLANE_KEY=amt_... python3 scripts/apply_sources.py sources cite --dry-run
    AIRPLANE_KEY=amt_... python3 scripts/apply_sources.py sources cite descriptions

Every step is resumable. Progress is logged under `data/sources_nov2026/applied/`.
`descriptions` only PATCHes a record whose live text still equals the snapshot.
Records edited since then are skipped and listed in
`applied/descriptions_drifted.jsonl`. `rollback` reverses the descriptions
wherever the live text is still the rewritten one.

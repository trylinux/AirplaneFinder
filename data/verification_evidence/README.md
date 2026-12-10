# Verification evidence, batches 2–20 (Sep–Dec 2026)

Raw per-museum research output from the website-verification batches, kept so
the evidence behind every correction outlives the working session.

- `bN/facts_<museum_id>.json`: one entry per DB aircraft at that museum:
  status found, confidence (high/medium/low), museum URL, serial and variant
  as the museum gives them, and issues (incl. "unverified: ..." and
  "stored copy" markers).
- `bN/missing_<museum_id>.json`: aircraft the museum lists that the DB lacked.
- `bN/BUILD_NOTES.txt`, `PROMPT.md`: curation decisions and the research rules.
- `rr/`: the re-run batch.

These files are agent output, not user-reviewed fact. The confidence backfill
(`data/cleanup_dec2026/presence_confidence_backfill_dec2026.json`) is derived
from them by `scripts/build_presence_backfill.py`.

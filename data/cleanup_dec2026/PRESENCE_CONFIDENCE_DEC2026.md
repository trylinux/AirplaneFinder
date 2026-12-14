# Presence confidence backfill — December 2026

This loads the evidence from website-verification batches 2–20 (researched 7–9 December 2026) into the new `aircraft_museum.presence_confidence` field (PR #33). The evidence is archived in `data/verification_evidence/`. The rules are in `scripts/build_presence_backfill.py`, with tests in `tests/test_presence_backfill.py`.

## Result (against the 2026-12-10 dump, 31,599 links)

| Level | Links | Meaning |
|---|---|---|
| confirmed | 8,115 | The museum's own page names this airframe; dated, with the URL |
| listed | 2,838 | The museum's page lists the type only, or the match came from a stored (undated) copy |
| reported | 6,696 | The museum was checked but its site was unreadable or had no list, or the match was weak; the link rests on the secondary sources it was seeded from |
| unverified | 13,950 | 2,559 omitted from the museum's own complete list, plus ~11,400 at museums no batch has reached yet |

219 evidence rows were dropped because the link has since been deleted or moved. Every row carries `expect: "unverified"`, so the server skips any link a curator has set by hand, and a second run does nothing.

## Rules

- **Omitted:** the museum's complete list omits the aircraft (`not_on_site` / `elsewhere`) → **unverified**.
- **Unreadable or no list:** the site could not be read, or has no list → **reported**.
- **Stored copy only:** a high or medium match → **listed**, undated. Anything weaker → **reported**. A stored copy never gives **confirmed**.
- **Otherwise:**
  - high → **confirmed**
  - medium → **listed**
  - low → **reported**
- **URL required:** confirmed and listed need a museum URL. Without one, the row drops to reported.
- **Later batches win:** when a museum was checked more than once, the later batch's evidence is used.

The museum the URL came from was reviewed during the batches. About 7% of URLs (780) are on another domain than the museum's listed website. These are its other domains, official collection portals (DigitaltMuseum, museum-digital) or the resident operators at the same site (for example The Fighter Collection and ARCo at Duxford).

## Apply (after PR #33 is deployed and migrate_presence_confidence.sql has run)

```
python3 scripts/apply_presence_confidence.py --data data/cleanup_dec2026/presence_confidence_backfill_dec2026.json
python3 scripts/apply_presence_confidence.py --data data/cleanup_dec2026/presence_confidence_backfill_dec2026.json --apply
```

The run takes 36 requests of 500 rows each. The dry run asks the server to check the same guards and roll back, so its counts are exactly what `--apply` will do.

## Going forward

Future batches should set the level on every link they check, including `verified_at` and `verified_url`, through the same endpoint. A confirmation reads as "listed" once it is two years old, so museums verified in this pass will start showing as stale in December 2028.

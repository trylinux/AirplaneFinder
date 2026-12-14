# Pima Air & Space Museum — website verification, Dec 2026

Source: all 366 entries of pimaair.org's `museum_aircraft` WordPress feed
(`/wp-json/wp/v2/museum_aircraft`), read 3 Dec 2026. Database: the 366 aircraft
linked to museum 23, from `/api/v1/exhibits` the same day.

## Roster

| | Count |
|---|---|
| Site entries matched to a DB record | 362 (359 automatic, 3 by hand: X-15A, X-15A-2, Hurricane) |
| Site entries missing from the DB | 2 |
| Site entries held at another museum (correctly) | 1 |
| Site entry matched only to a seed record (C-130A, see below) | 1 |
| DB records with no site entry | 3 (plus 1 duplicate, below) |

Matching used serial/registration/construction number first, then designation.
One automatic match was wrong (the Drover page paired with F-16A 80-0509 on a
weak tie-break) and was corrected by hand; every match was then re-checked for
serial agreement.

**Missing from the DB** — `pima_topup_dec2026_aircraft.csv`, import once:
- PGM-11 Redstone (on loan from the US Army)
- NASA Mini-Sniffer II

**Not missing:** MiG-21PF "507" is on Pima's site but Pima lent it to the CAF
Arizona Wing in Mesa in 2003. It is already recorded there (id 4415). Correct
as is — location wins.

**DB records Pima doesn't hold** — `fix_pima_dec2026.py --apply --delete`:
- 47 P-38L, no serial — seed record (Pima's Lightning is P-38G 42-12847, id 4505)
- 51 F-16C 84-1301 — seed record
- 4476 Hurricane Mk.IIB — duplicate of 5198 (one replica Hurricane, "BG974")

**Open, needs the NMUSAF pass:** 37 C-130E 62-1787 is a seed record at Pima.
Pima's real C-130A is 57-0457 — stored as id 36, linked to NMUSAF. Expected
fix: relink 36 to Pima, delete 37, once NMUSAF's roster confirms 36 isn't theirs.

## Identity — `fix_pima_dec2026.py --apply`

- 5298 is a **Westland Gazelle AH.1** XX384, stored as a Lynx AH.1 (with Lynx
  aliases). Model, variant, name and aliases corrected.
- 4525 HUM-1: tail 133817 added.
- 3978 DHA-3 Drover: c/n 5009 added.

Left alone, flagged:
- 5253 "Scheibe Bergfalke IIIB" N111MG — Pima titles it a *Zugvogel IIIB*
  (single-seater; Bergfalke is a two-seater). Needs a photo check.
- 5202 AGM-28A — Pima gives two serials (59-2866 and 60-2092); left blank.
- 5283 BC-12D — Pima's fields read Serial 7243 / Registration "BC-12D" (garbled).

## Display status

357 of 360 agree. The 3 the DB marks under restoration: RB-1 ("awaiting
restoration") and SB2A Bermuda ("offsite for restoration") are correct;
MiG-23MLD 23709 — Pima says nothing either way; left as is.

## Descriptions

`pima_descriptions_dec2026.json`: 358 new descriptions (351 blank + 7 stubs),
each written from that aircraft's Pima page — markings, service history,
arrival and loan — not the type text, which the type library covers. Applied
with the generic `apply_museum_descriptions.py`, which also adds a page-level
citation per aircraft. Dry run against live data: 358 to write, 0 skipped.

## Errors on Pima's own site (theirs, not ours — worth telling them)

- PGM-11 Redstone page carries the Shackleton's markings ("RAF No. 8 Squadron,
  Lossiemouth, 1991").
- Sopwith Camel page has a hidden registration block copied from the
  Shackleton (N790WL / WL790).
- Gazelle AH.1 page is fine; the confusion was ours.

## Run order

```
.venv/bin/python scripts/fix_pima_dec2026.py                      # dry run
.venv/bin/python scripts/fix_pima_dec2026.py --apply              # patches
.venv/bin/python scripts/fix_pima_dec2026.py --apply --delete     # + deletions (admin)
.venv/bin/python scripts/import_topup.py --csv data/arizona/pima_topup_dec2026_aircraft.csv           # dry run
.venv/bin/python scripts/import_topup.py --csv data/arizona/pima_topup_dec2026_aircraft.csv --apply   # ONCE (admin)
.venv/bin/python scripts/apply_museum_descriptions.py --data data/arizona/pima_descriptions_dec2026.json
.venv/bin/python scripts/apply_museum_descriptions.py --data data/arizona/pima_descriptions_dec2026.json --apply
```
Run the fixes before the descriptions. The Gazelle's description entry expects
model "Gazelle", so until the PATCH has run the descriptions dry run shows
357 to write and 5298 skipped — expected.

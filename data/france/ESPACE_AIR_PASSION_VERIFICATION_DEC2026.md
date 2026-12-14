# Espace Air Passion, Angers-Marcé — website verification, Dec 2026

Source: musee-aviation-angers.fr (Wix) — the main collection page, its nine
category pages (pionniers, planeurs antiques/mythiques, premiers/nouveaux
amateurs, prototypes, raids et records, avions école, restaurations) and the
Adoptez-un-avion pages, read 3 Dec 2026. Database: 164 aircraft at museum 2260.

## What the site can and can't verify

The museum says it holds "plus de 180" aircraft but its site names only about
40, with no serials. So this pass can confirm those 40 and find gaps among
them; it cannot confirm or refute the other ~125 DB records, which came from a
third-party inventory (their shared description says so).

## Roster

- 30 site aircraft matched to DB records.
- **10 missing from the DB** — `espace_air_passion_topup_dec2026_aircraft.csv`:
  Aermacchi MB-308, Rigault RPH-01, Le Bris Albatros (reproduction), Nieuport 17
  (7/8 ULM reproduction), SECAT LD-45-4, Albert A-61 (under restoration),
  Alouette III (under restoration), Avia 152 (replica), Colomban MC-15 Cri-Cri,
  Microturbo Microjet 200B.

## Identity — `apply_corrections.py`

- 18851 "Sablier S-18" is a **Spalinger S.18 III** (Swiss gull-wing glider, 1951).
- 18749 Caudron "C.431" F-PJHB is the museum's **C.430 Rafale reproduction**
  (F-P = amateur-built), in Hélène Boucher's 1934 colours.

## Display status — `apply_corrections.py`

- 18826 NC-858S: "non exposé actuellement" → in_storage.
- 18761 UC-78 Bobcat: under restoration (c/n 5253).

Left alone, flagged — the site names one airframe, the DB has two:
- Gardan GY-20 Minicab (18778, 18810): the museum's Minicab is "non exposé".
- Nord 3400 (18832, 18833): the museum's n° 78 is under restoration.

## Descriptions

159 of the 164 records share one boilerplate provenance note. 22 now get a real
description from the museum's own text (`espace_air_passion_descriptions_dec2026.json`).
Types the DB holds several of (C.800 ×4, HM.8 ×4, HM.14 ×3, SG 38 ×3, GY-20 ×2,
Nord 3400 ×2) are left alone until the museum names the individual airframe.

## Run order (from the repo root or a worktree)

```
$PY scripts/apply_corrections.py --data data/france/espace_air_passion_corrections_dec2026.json
$PY scripts/apply_corrections.py --data data/france/espace_air_passion_corrections_dec2026.json --apply
$PY scripts/import_topup.py --csv data/france/espace_air_passion_topup_dec2026_aircraft.csv
$PY scripts/import_topup.py --csv data/france/espace_air_passion_topup_dec2026_aircraft.csv --apply      # ONCE
$PY scripts/apply_museum_descriptions.py --data data/france/espace_air_passion_descriptions_dec2026.json
$PY scripts/apply_museum_descriptions.py --data data/france/espace_air_passion_descriptions_dec2026.json --apply
```
Corrections first: the Rafale's description expects model C.430.

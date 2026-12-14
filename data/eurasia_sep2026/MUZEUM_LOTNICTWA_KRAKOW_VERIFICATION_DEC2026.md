# Polish Aviation Museum, Kraków — website verification, Dec 2026

Source: muzeumlotnictwa.pl WordPress `eksponaty` feed — 248 English entries
in the airplanes / helicopters / gliders / other / unique-exhibits categories,
read 3 Dec 2026. DB: 192 aircraft at museum 4611.

## Roster

- **190 of 192 DB records matched** to a museum page. 55 of the 70 matches the
  page could confirm by serial do so; the other 15 are the museum's single page
  for that type, which doesn't print the serial.
- Matching caught its own errors and they were fixed by hand: short serials
  ("304", "012") had paired a Su-22UM3K with a Caterpillar Club badge and a
  TS-11 with the SM-1 page; designation-only matching had swapped SM-1/SM-2
  and TS-11 bis B/bis D. Every final match was re-checked for model + variant.
- **2 DB records with no museum page** (left, flagged):
  - 38500 PZL-Mielec M26 — the record says it was assembled by the museum from
    parts bought in 2010-11; probably real, just not on the site yet.
  - 30017 TS-11 bis B "012" — the museum's third Iskra bis B page is a cutaway
    of 1H-0615, which doesn't match. Needs a look.
- **8 missing from the DB** — `muzeum_lotnictwa_krakow_topup_dec2026_aircraft.csv`:
  Lilienthal 1894 glider (1969 replica), Tański Lotnia III (replica), Airwave
  Magic IV 166 hang glider, Surmanowicz human-powered rotorcraft, SpaceForest
  Perun rocket demonstrator, S-75M Volkhov, S-75 (SA-75) Dvina, S-125 Neva.
  Not added: two winches, an 85 mm gun, a radar station, a car (DKW-SAM), a
  radio-controlled model ("Latacz") and the badges/documents in Unique Exhibits.

## Identity — `apply_corrections.py`

47 records get a serial, registration and/or construction number that the
museum states for **its own exhibited aircraft** ("The exhibited example,
serial number …"). Blank fields only; nothing overwritten. Highlights: Harrier
GR.3 XW919, Sea Venom XG613, F-4E 67-0260, F-105D 59-1822, F-104S MM6876,
Jaguar XX730, Halberstadt CL.II 15459/17, Aviatik C.III C12250/17, Roland D.VIb
2225/18, Bf 109G-6 Werknummer 163306, Curtiss Hawk II H-81.

A guarded PATCH that hits HTTP 409 means the serial is already on another
record — a duplicate to adjudicate, not a failure.

## Display status

The museum's pages don't distinguish displayed from stored aircraft, so no
status changes.

## Descriptions

103 records had a one-line stub (<100 chars). 73 now get the airframe's own
history from the museum's page; the 30 whose page carries only type history
were left. 35 of the 73 expect the serial the corrections file adds, so run
corrections first.

## Errors on the museum's own site

- "PZL-105L Flaming" page carries the text of the Wrona glider (SP-127).
- "PZL-101 Gawron" page carries the text of the SZD-27 Kormoran (SP-2463).

## Run order

```
$PY scripts/apply_corrections.py --data data/eurasia_sep2026/muzeum_lotnictwa_krakow_corrections_dec2026.json
$PY scripts/apply_corrections.py --data data/eurasia_sep2026/muzeum_lotnictwa_krakow_corrections_dec2026.json --apply
$PY scripts/import_topup.py --csv data/eurasia_sep2026/muzeum_lotnictwa_krakow_topup_dec2026_aircraft.csv
$PY scripts/import_topup.py --csv data/eurasia_sep2026/muzeum_lotnictwa_krakow_topup_dec2026_aircraft.csv --apply   # ONCE
$PY scripts/apply_museum_descriptions.py --data data/eurasia_sep2026/muzeum_lotnictwa_krakow_descriptions_dec2026.json
$PY scripts/apply_museum_descriptions.py --data data/eurasia_sep2026/muzeum_lotnictwa_krakow_descriptions_dec2026.json --apply
```

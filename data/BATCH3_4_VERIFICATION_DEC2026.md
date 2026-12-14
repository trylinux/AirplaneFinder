# Website verification, batches 3–4 — Dec 2026

Ten museums. Per museum: `<dir>/<slug>_corrections_dec2026.json`, `_descriptions_dec2026.json`,
and `_topup_dec2026_aircraft.csv` where any. Order: corrections (with `--delete` where there are
relinks), then import, then descriptions.

Policy as before: only what the museum's own pages state (status: high confidence; WAAAM's
explicit restoration-project list at medium). Records a museum doesn't list are left unchanged.

| Museum | id | DB | Matched | Patches | Status | Relinks | Desc | Top-ups |
|---|---|---|---|---|---|---|---|---|
| WAAAM, Hood River | 768 | 160 | 154 | 0 | 14 | 0 | 81 | 0 |
| Udvar-Hazy Center | 22 | 148 | 140 | 11 | 4 | 6 → Mall (21) | 123 | 9 |
| MHM Berlin-Gatow | 2107 | 147 | 11 (type only) | 1 | 0 | 0 | 7 | 0 |
| Planes of Fame, Chino | 64 | 145 | 140 | 38 | 37 | 0 | 94 | 2 |
| Reynolds-Alberta | 2712 | 144 | 131 (type only) | 2 | 0 | 0 | 0 | 0 |
| Canada Aviation & Space | 32 | 140 | 124 | 14 | 1 | 0 | 117 | 1 |
| SAAF Museum Swartkop | 691 | 140 | 29 | 0 | 3 | 0 | 8 | 0 |
| Yanks Air Museum | 65 | 138 | 125 | 9 | 1 | 0 | 96 | 2 |
| Mid-Atlantic Air Museum | 3169 | 133 | 133 | 5 | 0 | 0 | 84 | 2 |
| Museum of Aviation, Robins | 41 | 129 | 83 | 3 | 9 | 0 | 41 | 1 |

## Open items — decisions needed (nothing deleted)

### Likely duplicates
- **SAAF Swartkop:** about 24 same-airframe pairs, consistent with two seed imports:
  38208/38393, 38209/38394, 38210/38425, 38238/38426, 38219/38415, 38221/38419, 38218/38414,
  38217/38416, 38222/38420, 38227/38412, 38215/38413, 38229/38402, 38202/38431, 38204/38390,
  38213/38396, 38214/38397, 38216/38417, 38224/38436, 38230/38408, 38239/38423, 38240/38424,
  38241/38438, 38249/38398, 38250/38399.
  Weaker: 38207/38409, 38203/38404, 38246/38247 vs 38427/38428.
- **Gatow:** the NVA number and the later Luftwaffe code of the same aircraft are stored as two records.
  - L-39V 17078 (170) / 17146 (28+48)
  - MiG-21U 17120 (256) / 17181 (23+77)
  - Mi-8T 17128 (927) / 17187 (93+14)
- **Reynolds-Alberta:** the museum lists one of each of these; the extra records mostly came from a secondary source.
  - T-33 21279
  - CF-104 21283
  - Lodestar 21298
  - Dakota 21301
  - Bolingbroke 21303/21304
  - Expeditor 21306
  - Anson II 21308
- **Yanks:**
  - Harrier GR3 556 duplicates 520.
  - SGS 2-12 557 duplicates TG-3A 492.
  - Possible: Aeronca C-3 551/433, Robin 560/439, JNS 561/427, F6F-5 563/480, F-4C 562/528.
- **Canada:**
  - Lancaster nose 21100 (KB848) has no museum page.
  - Avro 504K 21054 vs 21055.
  - Tiger Moth 21074 vs 21075.
  - Harvard 21079 vs 21078.
- **Robins:**
  - C-45G 24977 has no serial and the museum lists one C-45G. It may actually be the NMUSAF C-45H 52-10893 (8564), which isn't on the museum's site.
  - B-29A 24921: the museum's only B-29 is 44-84053 (24920).

### Probably bad seed records
- **Udvar-Hazy:** no NASM object page for C-17A 59, L-39C 5738, FB-5 5763, CASA 352L 5769, Cessna 152 5772, Cessna 206 5774. Baldwin Red Devil 5746 and Farman Sport 5797 need a re-check.
- **Reynolds-Alberta:** the Link Trainer 21328 and Jaycopters 21329/21330 are ground trainers, not aircraft.
- **Gatow:** Cessna D-ECJB (Rust) 17135 is believed to be at the Deutsches Technikmuseum. This is unverified.

### Identity / serial conflicts not applied
- **Robins:**
  - PT-22: museum 41-21039, DB 41-1987.
  - PT-19A: museum 42-83633, DB 42-2802.
  - C-45G: museum 52-11653, DB 51-11653.
  - L-16B "1079" is stored as an Aeronca 7AC.
- **Gatow:**
  - Mi-2 17189 is described as a Mi-24D.
  - F-104F 17174 has no serial.
  - Tornado 43+00 vs 43+61.
- **Reynolds-Alberta:**
  - Fleet 21M 21229 duplicates the Fleet 16R's c/n and registration.
  - CF-104 21282's alternate serial 18759 belongs to the CF-100.
  - H-34 21323 has a Navy BuNo on an Army H-34C.
- **Udvar-Hazy:**
  - 5757 UH-1H "Smokey III" may be at the Mall.
  - F8F-2 "Conquest I": the page gives N1111L (BuNo 121646 kept).
  - M-2 5794 was built as an M-4.
- **Canada:** Liberator 21098, museum 11130 vs DB KN820.
- **MAAM:** Stearman N26M is billed as an N2S-1, but the aliases say PT-17.

### Location
- **Planes of Fame:** Bf 109G-10 646 and Martin 4-0-4 652 are at the Valle, AZ site. There is no Valle museum record yet.
- **SAAF branches:** 13 aircraft are at Ysterplaat and Port Elizabeth, and belong on branch records.
- **Gatow:** the A340 16+01 forward fuselage and the Euro Hawk are not yet in the DB.

### Further top-up candidates (not added: little identifying data)
- **WAAAM:** 28, including Bird CK, Lincoln-Page LP-3, float J-3 and PA-18, and gliders.
- **Udvar-Hazy:** the list is incomplete because the on-display index is bot-protected.
- **Planes of Fame:** GZ-20A gondola and Bristol F.2b replicas.
- **Robins:** E-8C, L-2M, HH-60G, AC-130U fuselage.
- **Yanks:** Ephrata PBY, N3N fleet.
- **Reynolds-Alberta:** B-25J (RCAF 5237, secondary source).

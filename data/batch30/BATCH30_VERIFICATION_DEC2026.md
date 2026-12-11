# Batch 30 verification: December 2026

Batch 30 covers 45 museums with a website, all with 2 aircraft each. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11b`). The rules are the same as batch 29. Alias patches in this batch are filtered through `alias_exclusions.tsv`, so applying them never re-adds a name the alias clean-up removes.

## Outcome

**Changes from first-party pages:**
- Museo Carabineros 1185
- Hyderabad Public School 1568
- VITM Bengaluru 1750
- University of Sheffield LVV 1916
- Lashenden 1993
- St George's RAF Chapel, Biggin Hill 2007
- Tank Museum 2065
- Zeppelin Museum 2116
- Peenemünde 2165
- Rolls-Royce Deutschland Museum Oberursel 2244
- Lufthansa Hangar One 2245
- Mémorial Pegasus 2322
- Le Surplus 2345

**DB-internal fix only:** Mémorial de Caen 2321.

**Unverified, retry (unreachable or blocked):** Pushpa Gujral Science City 1672, RIMC Dehradun 1684, Wight Aviation Museum 2002, DGA Techniques Aéronautiques 2283 (JS/cookie wall; Chrome candidate).

**Unverified, site never names the aircraft:** III Brigada Reconquista 1056, Liceo Funes 1071, BAM Mar del Plata 1072, Carver Aviation 1518, IARE 1588, DIAT 1590, NIMS 1641, Sainik School Kunjpura 1703, Museum of Industrial Culture 1330, EETAA 722 2311.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 14 aircraft patches, 1 status, 3 websites |
| `*_descriptions_dec2026.json` | 24 descriptions (10 dropped: photo-read, stored copy or secondary serial) |
| `batch30_dbinternal_dec2026.json` | 1 replica flag (Caen Typhoon) |
| `batch30_presence_dec2026.json` | 90 rows: 18 confirmed, 18 listed, 54 reported |
| `batch30_deletes_dec2026.json` | Empty |
| `batch30_missing_candidates_dec2026.csv` | 7 candidates |

## Main changes

**Replica:** Biggin Hill chapel Spitfire and Hurricane (full-size replicas since 2010); Zeppelin Museum Hindenburg (33 m partial reconstruction); Peenemünde A4 and Fi 103 (Nachbauten); Mémorial Pegasus Horsa (2004 replica).

**Identity:**
- Carabineros Hughes 269 variant B → C (museum catalogue VC4).
- Sheffield Hawk XX184 variant T.1 → T.1A.
- Oberursel UH-1D 72+68 c/n 8388; G.91 31+99 gets alias 99+08 (later Condor Flugdienst identity).
- Hangar One Ju 52 gets D-CDLH (current registration); Super Star gets D-ALAN (as presented; tail stays N7316C).
- Le Surplus Mirage 5BR BR07 c/n 307.

**Completeness:** Tank Museum Hamilcar TK718 → section (recovered farm-shed remains).

**Status:** Lashenden Fa 330 → under_restoration (at the volunteers' Maidstone workshop).

**Websites:**
- Hyderabad Public School: hps.edu.in redirects to a different school (Hamdard Public School); now hpsbegumpet.org.in.
- VITM: vitm.gov.in does not connect; now vismuseum.gov.in.
- Lashenden: the www host fails TLS; now the bare domain the museum redirects to.

**Global:** `alias_exclusions.tsv` gains G.91 "Yankee" (G.91Y only).

## Decisions for the user

**1. Held**
- Museum of Industrial Culture 1330: its Moscow site was demolished in 2020; the museum moved to Pokrovskoye, Zaoksky district, Tula oblast, and reopened on 16 Aug 2026 with a railway exhibit only. Relocating the record needs coordinates, and the MiG-21PF 12036 and Mi-2 12037 are not mentioned.
- Mémorial Pegasus 19021 "original Horsa fuselage wreckage": not on the site; the museum says no original Horsa survives in Normandy. Probably a bad seed record or a duplicate of 19022.
- D-Day Experience C-47 18706: tail 224319 vs 292717 / KN673 (secondary, stored copy).
- Point Alpha: secondary source says D-HIBE and 47586 are fake markings on ex-Army 75+49 and 72+07.
- Vulcan to the Sky: WK163 restoration to flight under way (Dec 2025 update); under_restoration is a candidate once a live page confirms it.

**2. Closures and site problems**
- The Tank Museum has been closed since 1 Dec 2026 until further notice (roof water reached electrics).
- GCTC museum tours suspended since 16 Jun 2025 (Cosmonauts' House renovation).
- Peenemünde's exhibitions page carries injected pharmacy spam.

**3. Flags**
- Reconquista Pucará 11447 aliases carry A-505 and A-573 besides A-514 (possible merged duplicate).
- Mar del Plata Meteor 11335: tail I-073 vs description I-071 vs alias C-073.
- Shelter Albrecht MiG-21 17856: variant SPS-K per info board; photos show it outdoors in Soviet markings, unlike the description.
- HPS Begumpet Jaguar 13666: school says IAF service; DB description says ex-French spares airframe.
- IISc Hunter and HT-2: acquisition dates disagree with the descriptions.
- Kaliningrad P-15 11921: description mentions two rounds, DB has one.
- Udai Bilas Mi-8 13975, Shelter Albrecht Mi-2 17857, DIAT Gnat 13756, NIMS Navion 13860, Carver Bell 47 13565: no first-party trace; possible bad seed records.

## Checks

- **Dry run against https://airplane.museum:** 19 corrections PATCH lines (including 3 museum websites), 1 DB-internal; no errors.
- **Presence:** 90 rows checked offline; all match `exhibits_dec11b`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b30/`.

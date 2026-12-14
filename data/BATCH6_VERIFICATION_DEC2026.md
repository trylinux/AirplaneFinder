# Website verification, batch 6 (25 museums) — Dec 2026

Files for 23 museums are in `<dir>/<slug>_corrections_dec2026.json` and `_descriptions_dec2026.json`.
No files were written for RAF Cosford DCTT (1974; no public airframe list) or the RMAF Museum (6275; the site is blocked by a firewall).
Apply corrections first, then descriptions. Use `--delete` because of the Aeroscopia and Sinsheim relinks; it drops only the old links.

Policy: only changes the museum's own pages state at high confidence, plus a few clear alias and name fixes.
Records a museum doesn't list are left unchanged. A serial fill is refused when another record of the same type already holds that serial.

## Open items

### Import bug: truncated type codes (confirmed at three museums)
- An-22 and An-26 were stored as "An-2".
- Mi-24 was stored as "Mi-2".
- Seen at Gatow, Hermeskeil and Speyer. Speyer's An-22 is fixed in this batch.

Recommend a database-wide sweep: compare every An-2 and Mi-2 record against its own description and serial.

### Speyer: serials attached to the wrong record (left as flags)
| Serial | Seen on (museum photo) | Stored on |
|---|---|---|
| D-ANAF | Viscount 17984 | SP-91 17981 |
| 75+35 | Alouette 17979 | Draken 17976 |
| 58-0265 | F-101B 17955 | F-4 17954 |
| 153072 | F-4 17954 | "F-104" 17952 |
| 22+02 | MiG-23BN 17961 | an alias on Me 262 17959 |

The evidence is photo reads only. Fix these together with the import-bug sweep, not one at a time.

### Duplicates and probable bad seed records
- **RMAF Museum:**
  - 38445–38462 are 18 exact copies of earlier rows (verified).
  - 38041–38070 repeat 8860–8896.
  - 9 serial clashes, e.g. FM-1051 appears on both a Bulldog and a Dove.
- **RAF Museum:**
  - Bf 109G 4413 (London) duplicates Cosford 15834 (G-2 RN228, "Black 6").
  - Chipmunk WP962 15747: the museum holds only WP912 (15784).
- **Air Zoo:** SR-71A 106 is 61-7956, which is the SR-71B 26314.
- **Speyer:** pairs for the L-29, Ju 52, Alpha Jet and MiG-23.
- **Military Aviation Museum:**
  - Storch 20294/20295 describe one aircraft.
  - A second Blériot (20242).
  - Buchon 20285 was parted out into the Bf 109G-4.
  - A fourth Dr.I (20235), though the museum says it has three.
- **Old Rhinebeck:** Dr.I 24636 is probably the same aircraft as 24635.
- **NEAM:**
  - Four TH-43E records (25092–25095) carry HOK-1-range BuNos.
  - Two F-102As.
- **Krumovo:** two pairs of MiG-15s with no identifiers.
- **Midland:** Gnat XK724 (the museum has only XK741).
- **UMMC:** bort numbers 43, 04 and 45 each sit on two or three different aircraft.
- **National Soaring Museum:** LNS-1 N53275 may be the same aircraft as SGS 2-8 N10VV.

### Serial and identity conflicts not applied (medium or low confidence)
- **RAF Museum London:**
  - Sycamore HR14 XJ918 vs WV783.
  - Anson W2068 vs LT773.
  - Jet Provost T5, Jaguar GR.1A.
  - Bristol F.2b is a replica.
  - DG202 is not in current listings at either RAF Museum site.
- **Air Zoo:** F-84F 52-6468, F-80A 44-85152, B-25J, H-23B 51-16255, HUP-3 Army 51-16607, SNV-1 41-1676.
- **Hill:** A-1E 52-0247 vs A-1H 135247; T-33A shown as F-80A 44-84999; the L-17 is probably a civil Navion.
- **Flygvapenmuseum:** Tummelisa 3656; S 6B 386; Ju 86 B 3C-2. The Hart only wears Finnish markings.
- **Kyiv:** bort numbers read from photos (MiG-25RB 09, Tu-22M3 57, Mi-1M 35, An-24B UR-46801); Tu-104 c/n 0101.
- **Vigna di Valle:** MC.200 Series VII MM7707; the T-6 is a Harvard 4; the SM.79's markings.
- **Krumovo:** Il-2 bort 4, Tu-2 bort 27 (photo reads).
- **Military Aviation Museum:** Strutter N19145, C-46F registration, FG-1D BuNo; the Fiat G.46 is offered for sale.
- **South Yorkshire:** "Dominie RL962" is the civil Dragon Rapide G-AHED, a stored fuselage.
- **Zruč:** HC-102 OK-RVJ; Tu-154M 1003 (photo); Tu-134 OK-DFI is no longer nose-only.
- **AAT:**
  - The Djinn record describes an aircraft that returned to the Musée de l'Air in 2010.
  - The Topaze is at the Space Command.
  - Pairs: F-84F, H-19, Noratlas.

### Not checkable
- **RAF Cosford DCTT:** only ZH590 (DA4) is confirmed. None of its airframes duplicates an RAF Museum Midlands record.
- **RMAF Museum:** the site is blocked by a firewall.
- **UMMC, RAAF Museum, Speyer, South Wales:** partial coverage only (type names or gallery photos).

### Top-up candidates
- **Flygvapenmuseum:** 223, mostly stored or on loan. Decide on scope before importing.
- **SYAM:** 34.
- **AAT:** 31; most are at Aeroscopia and belong to 2257.
- **Zruč:** 24, including a complete Tu-134A and three MiG-21s.
- **NEAM:** 21, including F-15C 85-0101.
- **AFFTM:** 8 (X-29 at NASA Armstrong; the Blackbird Airpark items belong to museum 51).
- **NMM:** 12, including F-86K Q-305, F-104G D-8245 and PBY-5A 16-212. C-130H G-781 arrives 8 Dec.
- **Vigna di Valle:** Re.2000 wreck, AB.212, HH-3F, EF2000 DA7, Tornado MM7071.
- **Others:** Air Zoo 6, Military Aviation Museum 4, Dęblin 4, South Wales 4, Krumovo 3, RAAF Museum 2, Kyiv 2, UMMC 2, RAF Museum London 1, National Soaring Museum 1, Old Rhinebeck 1.

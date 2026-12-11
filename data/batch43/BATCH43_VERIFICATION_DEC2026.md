# Batch 43 verification: December 2026

Batch 43 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 42. Most sites are in Central Europe, Italy, Iberia, Japan, Korea, Taiwan, Hong Kong and the Balkans.

Late in this batch, WebFetch approval requests went unanswered and the shared WebSearch budget for the turn ran out. Museums whose sites needed either went to the retry list.

## Outcome

**Confirmed from first-party pages:**
- HK Science Museum 4014
- Metoděj Vlach museum 4038
- Stará Boleslav 4041 (low; may have been removed)
- Raná 4050
- Múzeum SNP 4068
- Restaurace Lietadlo 4075 (low, 2014 photo)
- Polimi Bovisa 4138
- Bansei Tokko 4460
- Tsukuba Space Center 4462
- Yokaren 4464
- Tsukuba Naval Air Group 4465
- Yeouido Park 4470
- Gimpo Hamsang Park 4477 (type only, see decisions)
- NCKU 4522
- Shanlin 4540
- Rosnowo 4555
- Sochaczew 4631
- Warsaw Rising Museum 4635
- Politechnika Poznańska 4638 (low)
- Wrocław University of Science and Technology 4640 (low)
- Santa Marta de Tormes 4655
- Museo del Ejército 4663
- Gornja Stubica 4739
- MORH Zagreb 4740 (see decisions)

**Unverified, retry (blocked, unreachable, or WebFetch approval/search budget):**
- Fidenza 4135
- Museo Baracca 4206
- GSI Tsukuba 4333
- ROKAF museum 4471
- Goseong 4478
- NSTM Kaohsiung 4520
- NCKU Guiren 4521
- Arsenał Zamość 4625
- Muzeum Zamojskie 4626
- Museu de les Ciències 4669
- Museu de Marinha 4702

**Unverified, site never names the aircraft:**
- Vyšný Komárnik 4067 (the Li-2 is at Svidník, see decisions)
- Gardaland 4185
- National Aviation Museum of Korea 4468
- JBNU 4482
- WZL-2 4551
- Muzeum Wojsk Lądowych 4621
- Politechnika Rzeszowska 4639
- Vojni muzej 4728
- TVZ 4738
- Rijeka Airport 4746

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 4 aircraft patches |
| `*_descriptions_dec2026.json` | 11 descriptions |
| `batch43_dbinternal_dec2026.json` | 2 replica flags |
| `batch43_presence_dec2026.json` | 42 rows: 6 confirmed, 10 listed, 26 reported (3 already unverified, so not written) |
| `batch43_deletes_dec2026.json` | Empty |
| `batch43_missing_candidates_dec2026.csv` | 29 candidates (see below) |

## Main changes

**Identity:**
- Yokaren Zero 29636: is_replica. The museum's blog calls it a full-scale model.
- Warsaw Rising Museum B-24J 30133: is_replica. The museum calls it a 1:1-scale replica.
- NCKU UH-1H 30988: tail NA-506. The university gives NA506 as its Airborne Service Corps number.
- MORH Perešin MiG-21 31279: tail 26112. Every ministry article gives the code as "26 112".

**DB-internal (replica flags from each record's own description):**
- Vlach monoplane 28046
- Seohaeho 30539

**Descriptions (forced replacement of wrong or out-of-date text):**
- HK Science Museum DC-3 27782: the old text was about how it was sourced, not the aircraft.
- Múzeum SNP Li-2 30476: the boarding price was wrong.
- Yeouido C-47 30573: the city says it is a genuine C-47. The 23 Nov 1945 Kim Ku flight landed at Gimpo, not Yeouido.

**Missing candidates:**
- Metoděj Vlach museum: 23 airframes from its exhibit index. Most are airworthy replicas, and the notes for each say which. Originals include Po-2 0076, Bü 131 (new-build), M-17 OK-4900 and W-01 Brouček.
- Tsukuba Naval Air Group: A6M2 rear fuselage and tail section (partial).
- Politechnika Poznańska: TS-11 Iskra (2025, Kąkolewo campus).
- Wrocław: MiG-29, Su-22M4, Mi-2 and TS-11 Iskra lab airframes, from a 2011 press release. They may already be in the DB under another museum.

## Decisions for the user

1. **MORH Zagreb 4740 / MiG-21 31279:**
   - It stood outside the ministry only from 12 May to 25 Jun 2019.
   - Since 2022 the ministry says the 91st Wing keeps it at Pleso, awaiting a future military museum.
   - It needs a relink or a status change. Neither is applied.
2. **Vyšný Komárnik 4067 / Li-2 30486:**
   - VHÚ's own pages put the Li-2 at Svidník, moved in Feb 2024, and list no aircraft at Dukla.
   - It is either a relink or a duplicate of a Svidník record.
3. **Gimpo Hamsang Park 30502 "Unidentified":** the city magazine (2023, 2025) calls it an S-2 maritime patrol aircraft. Identity change to Grumman S-2 Tracker.
4. **Possible bad seed records:**
   - Muzeum Wojsk Lądowych TS-11 30228 (its outdoor list has no aircraft)
   - Vojni muzej MiG-21 31901
   - JBNU and Goseong "Unidentified" (OSM-only)
5. **Politechnika Poznańska Su-22M4 30253:**
   - The university puts it at the Kąkolewo campus, not Piotrowo.
   - Its photo shows nose number 9616, while the DB has 4604.

## Flags

- **Bansei Tokko E13A 28759:** model_name "Zuiun" and the alias Zuiun are wrong (Zuiun is the E16A). Secondary sources give manufacture number 4116, not 41116.
- **Tsukuba H-II 29622:** JAXA calls it a real vehicle, not a "test vehicle". It is outdoors at Rocket Square.
- **Museo del Ejército Bo 105 30681:** the museum calls it HR/A-15 on one page and ATH/GSM on another. ET-163 was read from a photo.
- **Raná Ae-45 28128:** the information board (photo) gives OK-DHG, c/n 49018. The DB's "may be a sculpture" is wrong.
- **Shanlin F-5 31052:** the fin shows 70329 (read from a photo).
- **NSTM F-104J 30994:** painted 4303 / real 4522, cross-check with Chenggongling.
- **NCKU UH-1H:** it is on the Tzu-Chiang campus, not "Main Campus".
- **Arsenał Zamość 29886:** the museum was renamed Muzeum Fortyfikacji i Broni "Arsenał". Its own site is muzeumarsenal.pl.
- **Stará Boleslav MiG-21PFM 28087:** a 2022 comment says it was removed. Reinstatement is not confirmed.

## Checks

- **Dry run against https://airplane.museum:** 6 PATCH lines, 0 SKIP.
- **Descriptions:** 10 to write. One is held until the corrections are applied: NCKU's expect string includes NA-506.
- **Descriptions withheld:** 28128, 30247 and 30619 (photo-read serials), plus 30486 and 30253 (pending decisions).
- **Presence:** 42 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b43/`.

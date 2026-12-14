# Duplicate review and import-bug sweep — December 2026

Covers the duplicates flagged in website-verification batches 1–7 plus a
database-wide sweep of the live exhibit list (31,329 links, 7 Dec 2026).

## Files

| File | What it does | Default run? |
|---|---|---|
| `duplicate_review_dec2026.json` | 163 guarded aircraft deletes, 52 survivor patches | Yes, after sign-off |
| `../import_bug/an2_mi2_truncation_fixes_dec2026.json` | 3 type fixes for the An-2/Mi-2 import bug | Opt-in (secondary evidence) |

```
python3 scripts/apply_corrections.py --data data/duplicates/duplicate_review_dec2026.json            # dry run
python3 scripts/apply_corrections.py --data data/duplicates/duplicate_review_dec2026.json --apply --delete
```

Every delete is guarded: the record must still be linked to the named museum
and still match the expected model and tail. Survivor patches carry
`requires_delete`; they run only after their duplicate is gone, so a held or
skipped delete never leaves a serial on two records (unique key). Without
`--delete` all 52 patches hold. Dry run 7 Dec: 163/163 deletes and 52/52
patches pass their guards.

Survivor patches only fill gaps: a serial or construction number the survivor
lacks, the loser's serial as an alias when they differ, and removal of stale
"tail number left blank because … also claimed by …" sentences once the
conflict is resolved.

## What is deleted (163)

| Code | Count | Meaning |
|---|---|---|
| P | 73 | Same museum, same airframe stored twice by two seed imports (SAAF Swartkop 24, RMAF 18 exact copies, North/West Africa second-layer rows, Pratt, Barksdale, Sampson, Zimbabwe, Egypt Tu-16, Hanoi F-5s, DR P-51) |
| X | 31 | One site held under two museum records (Abidjan, Bouaké, Blida, Cairo West, Ismailia, Kom Awshim, N'Djili, Kumasi, Accra, Edenvale, Stellenbosch, Mang'u, Hanoi, Hong Kong, Wrocław, Pratt Museum / Air Park) |
| G | 30 | Copy filed under the wrong same-named site (see below) |
| S | 15 | Record's own description says it is a duplicate created by the September 2026 top-up/reconcile pass (Wurtsmith, Wyoming, Riverton, Casper, Sawyer, Illinois) |
| V | 14 | Verified against the museum's own pages in batches 1–7 (Air Zoo SR-71, RAF Bf 109G, Schleissheim Bf 109/Ka 6/Ar 66, Kbely S-100, Gatow ×3, Yanks ×2, Evergreen 500C, Bückeburg ×2) |

Survivor choice: the record already checked against the museum's pages wins;
otherwise the one with the serial and the fuller text; otherwise the lower id.
Where two records disagree on a sub-variant (SAAF SA 330H/L 175, Harvard III/IIA,
Ventura GR.V/Mk V, Vampire FB.52/FB.9 241) the survivor keeps its variant.

### The generic-name misattribution bug (G)

A September top-up matched sites by name, so aircraft from different
"Veterans Memorial Park" and "American Legion Post N" sites were filed under
one record, and the correct small site got a copy with its tail blanked
(unique-key collision). Resolved by location, from each record's own text
and, for Dixon, Gladstone and Richmond, the Living History Registry and the
Wikipedia F-105 survivor list:

- **D'Iberville MS** held Collegedale, Dunlap, Jeffersontown and Meridian aircraft.
- **Dixon IL / Oglesby IL** both held the same set: F-105D 60-0455 and AH-1F 67-15475 stay at Dixon; TA-4J 158479 goes to Gladstone MI; A-6E 152603 and its neighbour node to Richmond IN.
- **Ryan IA** held Sleepy Eye and Chamberlain SD aircraft.
- **Breckenridge MN** held Long Prairie and McLeod County aircraft.
- **Burlington Township NJ** held Weirton WV's A-7D and AH-1F.
- **Halls TN** held USS Kidd's A-7E and P-40 replica.
- **Sea Girt NJ** held the Lawrenceville annex's AH-1S.
- **Dover DE, Mount Clemens MI, Charlotte MI, Hillsboro ND, Townsend DE**: one copy each.

## Museum records left empty (11) — remove separately

3549 Pratt Air Park, 4723/4724/4725 Wyoming "-- Cheyenne" duplicates, 6040
Cairo West, 6047 Kom Awshim, 6199 Kumasi, 6206 Bouaké, 6207 Abidjan, 6220
N'Djili, 6268 Hong Kong Science Museum. Each is a second record for a site
already held under another id. Not deleted here; museum deletes are a
separate decision.

## Flags — not changed (needs a museum page or a decision)

- **Misfiled, no home yet:** Breckenridge MN holds AH-1F 68-15000 (Fosston), AH-1F 70-16032 (Shakopee) and F-104C 56-0926 (Valley City ND). No museum record exists for those parks; create them, then relink.
- **Oglesby IL:** AH-1F 26712 and AH-1G 26714 both carry Dixon's 67-15736 alias; whether Oglesby has its own Cobra is unresolved. AH-1G 67-15736 ("Holiday Hills") location unknown.
- **Same serial at two sites:** A-26 ZS-CVD (6140 private / Swartkop), Impala 519 (Hoedspruit gate / Swartkop store), Mirage F1CZ 211 (Waterkloof / Swartkop), DH.82C 4947 (CWH / Vintage Wings), TS-11 812 (Zehdenick / Zabrze), An-2 RA-33353 (UMMC / Perm), T-33A 51-6680 (Heritage in Flight / Legion 263 Lincoln), F-86 53-1411 (Martin / Warfield), Sabre 1606 (IAF Palam since 2021 / BAF Zahurul Haque), Sabre FAH-3006 (Chile 1180 / Honduras), MB-339 MM54439 (Intrepid / Loreto), A-20G 42-86786 (Amberley / PNG), Wadi Seidna 710 (Northrop F-5E vs Shenyang F-5).
- **Possible same-museum pairs, evidence too thin:** Le Bourget Jaguar 18938/5439; Monino MiG-23BM/MiG-27 "01"; NNAM 6112/6113, 6048/6049, 6103/6104, 6004/6005; US Army Aviation YAH-56A 9757/9824 and RAH-66 9766/9817; Yanks 551/433, 560/439, 561/427, 563/480, 562/528; CASM 504K, Tiger Moth and Harvard pairs; Robins C-45G 24977; Kbely A-12 replicas 27926/27925; Evergreen UH-12E, F-89, H-3 pairs; Wasserkuppe Kranich II and Minimoa pairs; MAM Storch 20294/20295; Old Rhinebeck Dr.I 24636/24635; RMAF CL-41 8862/8863/38047; SAAF weaker pairs 38207/38409, 38203/38404, 38246–47/38427–28; Eden NY Cobra (Legion 880 / VFW 8265).
- **Exact-copy groups that are real multiples:** 167 other identical unserialled pairs (Rinas J-6s, OSM-only monuments in Ukraine, Kyrgyzstan and Russia). Left alone; a museum holding several unidentified airframes of one type is normal.

## An-2/Mi-2 import bug

Swept every An-2 and Mi-2 record in the database against its own text,
aliases and Bundeswehr code ranges (52+ An-26, 96+/98+ Mi-24), and every
record for a model name that is a prefix of a type named in its own
description. Outside the records already fixed in batches 3–7, three remain,
all ex-NVA in Germany:

| Id | Museum | Stored as | Is |
|---|---|---|---|
| 17922 | Speyer | An-2 52+04 | An-26 52+04, ex NVA 375, c/n 10409 |
| 17966 | Speyer | Mi-2 (no serial) | Mi-24P 98+34, ex 96+47 / NVA 442, c/n 340337 |
| 17189 | Gatow | Mi-2 "5211" | Mi-24D 521 (wears 5211), c/n 110171 |

Plus Bückeburg's phantom Mi-24 16657, deleted in the main file. The fixes are
in the opt-in file because the identities come from photo databases and
Wikipedia, not the museums' pages; the type itself is already stated in each
record's own description.

**Related, flagged only:**
- Speyer serial shifts (batch 6 table, photo reads): D-ANAF, 75+35, 58-0265, 153072, 22+02; also Mi-8T 17964 carries the Mi-24P's 98+34 and MiG-23BN 17962 an Aeroflot registration.
- Mi-24P 96+43 / c/n 340333 is recorded at Rechlin (17587) but photographed at Gatow through 2018.
- Gatow Mi-2 17125 is stored as 348 / 94+57; Wikipedia gives Gatow's Mi-2 as 94+63, ex 393.
- Pflumm An-2T "2613" (17398): no evidence either way.
- Tosor An-2 monument 32163/32926: two identical OSM-derived rows.

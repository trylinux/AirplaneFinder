# Batch 26 verification: December 2026

Batch 26 covers the next 45 museums with a website: the last 10 museums with 4 aircraft, then 35 with 3. Data comes from the exhibits dump of 2026-12-10 (`exhibits_dec10h`).

The rules are the same as in batch 25, with one change. Pages from the owner or operator now count as first-party for every museum, not only where a site was named. That covers the base, air force, university or city that runs a museum. The prompt now also keeps the facts `url` field a bare URL; a few agents had added notes to it, and that blocked presence scoring until the facts were cleaned.

Oregon Aviation Historical Society (770) is not in this batch. Its agent was held up waiting for fetch approval, so it moves to the next batch.

## Outcome

- **Changes from first-party pages:** Tamkang 4531, Stockton Field 96, Tuskegee NHS 660, Aviation Heritage Center of Wisconsin 717, Fort McCoy 726, B-52 Victory Museum 638, Fremont County park 316 (city), CAF Jayhawk Wing 285 (website), Singapore Discovery Centre 527 (website) and Freedom Park 351 (website).
- **Opt-in deletes only:** National Vietnam War Museum 180, KPI Kyiv 5099.
- **DB-internal fixes only:** Port San Antonio 6312, Korea Aerospace University 4473, Pucioasa 4902, HCMC Museum 648.
- **Unverified (site blocked, unreachable, stored copies only, or no aircraft list):** the rest.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 8 aircraft patches, 3 websites, 1 museum city |
| `*_descriptions_dec2026.json` | 27 descriptions. Three Tamkang descriptions skip until their serial patches are applied. |
| `batch26_dbinternal_dec2026.json` | 6 fixes from the records' own data (wrong-type aliases on 7343, 3084, 30535, 9548 and 9549; An-24 variant "Coke" moved to an alias) |
| `batch26_presence_dec2026.json` | 141 rows: 20 confirmed, 36 listed, 85 reported |
| `batch26_deletes_dec2026.json` | 3 opt-in deletes |
| `batch26_missing_candidates_dec2026.csv` | Missing candidates |

## Main changes

**Identity and names:**
- Tamkang: F-100A 0214, PL-1 5845, and U206F B-11101.
- Stockton A-26C named "Hell's Belle".
- Tuskegee replica P-51D named "Duchess Arlene".
- Oshkosh DC-3 named "City of Clintonville".
- Fort McCoy: AH-1S and UH-1H variants set.

**Completeness:** the Hanoi "B-52" is wreckage from several aircraft.

**Museums:**
- Fremont County park moves from Canon City to Penrose.
- CAF Jayhawk Wing's website changes to the CAF HQ unit page; the old site is now a placeholder.
- Singapore Discovery Centre's website follows its redirect to Defence Collective SG.
- Freedom Park's website follows its redirect to parks.omaha.gov.

## Decisions for the user

**1. Opt-in deletes**
- Tamkang C-45 31069: the museum says it was scrapped in July 2015.
- National Vietnam War Museum UH-1 7163: the second "Huey" is a rotor-blade memorial.
- KPI An-2 32435: a second map pin on the same plinth.

**2. Held**
- AAU A-4E TT-0411 (8694) is probably a duplicate of TA-4H 8695.
- Woodring UH-1B 7644 probably belongs to the Enid mall museum (257).
- Offutt/Zorinsky: the B-17 is on the south side of the base, the B-52 is at Kenney Gate and the EC-135 is at the STRATCOM gate. Check whether these are museum links at all.
- Butts AAF Huey may be the one at Founders Field.
- Lackland "OTS Parade Ground": the name may be stale (OTS moved in 1993).
- Indlela website is probably the wrong organisation.

**3. Flags**
- Fort McCoy C-130A 57-0464: the aircraft came from Little Rock in 2015, which makes the A model doubtful.
- Stellenbosch Mirage F1: an image caption says AZ, but serial 207 is in the CZ range.
- Witoszów Iryda M-93K stencil.
- Muzeum 303 Iskra is now airworthy.
- Wendover C-123K and F-86L.
- Tinker air park: 9 aircraft in 2010; the DB has none of them.

**4. Retry later:** Chełm 4637, Tunis 841, Palais de la Rose 6076 (TLS), Freedom Park 351 (403), and the CDN-blocked `.af.mil` sites (Vance, Tinker, Offutt, Kingsley, Portland, Rickenbacker, Lackland).

## Checks

- Dry run against https://airplane.museum: 21 PATCH/DELETE lines. 27 descriptions, of which 3 skip until the patches are applied (expected).
- Presence: 141 rows checked offline; all match `exhibits_dec10h`.
- Tests: 90,006 passed.
- Evidence: `data/verification_evidence/b26/`.

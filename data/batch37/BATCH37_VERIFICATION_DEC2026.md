# Batch 37 verification: December 2026

Batch 37 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 36. Most sites are in the UK, Germany and India.

## Outcome

**Confirmed from first-party pages:**
- IWM North 1818
- Boxted 1849
- Vulcan Restoration Trust 1850
- Sim2do 1869
- RAF Sculthorpe 1870
- Kelvingrove 1874
- RAF Lossiemouth 1876
- Brighouse Bay 1877
- Crumlin Road Gaol 1880
- Oaty and Joey's 1882
- Metheringham 1929
- RR Heritage Trust Derby 1945
- Vulcan XM655 1957
- Potteries Museum 1967 (stored copies)
- Defford 1983
- Shoreham 1994
- Royal Engineers Museum 1995
- Battersea Park Zoo 2009
- Blackberry Wood 2044
- MAPS 2050
- Battle of Britain Bunker 2051
- Stölln 2132
- Dresden 152 2135
- AlliiertenMuseum 2157

**Unverified, retry (TLS failure or unreachable):**
- Bishop's School Pune 1733 (domain does not resolve)
- VNIT 1751
- Emirates Auto Museum 1787 (certificate expired)
- Bottisham 1822
- Hangar 11 1851
- Holmbush 2043
- Da Capo Leipzig 2158

**Unverified, site never names the aircraft:**
- Doon 1734
- Sanawar 1735
- UPES 1744
- PAAET 1760
- Kinshasa 1792
- NMRN Portsmouth 1813
- Halesworth 1845
- Hack Green 1896
- Fort Perch Rock 1912
- Historic Dockyard Chatham 1996
- Amberley 2004
- Grenzlandmuseum 2131
- Raumfahrtausstellung 2143
- Benneckenstein 2162

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 4 aircraft patches, 1 status, 1 website |
| `*_descriptions_dec2026.json` | 16 descriptions |
| `batch37_dbinternal_dec2026.json` | 1 replica flag |
| `batch37_presence_dec2026.json` | 45 rows: 10 confirmed, 7 listed, 28 reported |
| `batch37_deletes_dec2026.json` | Empty |
| `batch37_missing_candidates_dec2026.csv` | 6 candidates (see below) |

## Main changes

**Identity:**
- Boxted B-26C 14426: name "Mr Shorty".
- Dresden 152 16609: completeness → fuselage, c/n 011. The museum calls it "der Rumpf mit der Baunummer 011".
- Vulcan XM655 16480: alias N655AV added (from its history page).

**Aliases removed:**
- Sim2do Lynx AH.7 16060: "Super Lynx" removed; it is a different variant.
- MAPS Hurricane BH238 15328: "Canadian Car and Foundry Hurricane" and "Hurricat" removed. The society says it was Gloster-built at Brockworth in 1942.

**Status:** RAF Sculthorpe F-5 15704 → under_restoration. The centre "will be" its new home, is crowdfunding the move and restoration, and is closed for 2026.

**DB-internal:** Battle of Britain Bunker Spitfire 14276 gets is_replica, because its own description says it is a full-size replica.

**Website:** Defford 1983 → the National Trust's RAF Defford Museum page. The group's own domain no longer resolves, and the Trust runs the museum with the group.

**Descriptions (forced replacements of wrong claims):**
- Vulcan XL426 (1850): not "taxiable"; taxi runs stopped in 2005.
- Vulcan XM655 (1957): fast taxi runs stopped after 2022.
- Kelvingrove Spitfire LA198 (1874): presented to Glasgow in 1996, not an RAF Museum loan.
- Guernsey Trislander G-JOEY (1882): suspended overhead; visitors cannot board.
- Shoreham Ju 88 cockpit (1994): bought part-restored in 2008, not a crash-site recovery.

**Missing candidates:**
- MAPS: Short Scion II G-AEZF and Hurricane Z5053, both under restoration. Its 19 past projects were dropped.
- Metheringham: Lancaster replica nose section.
- Sculthorpe: B-29 44-62141 and RB-66 54-0433 wreckage; add only if partial airframes are catalogued.
- Benneckenstein: MiG-21, from an undated flyer (low confidence).

## Decisions for the user

1. **Possible bad seed records:**
   - Amberley Museum Taylorcraft Plus D G-AHWJ 14230. It is an industrial museum whose 200-URL site has no aircraft at all.
   - Benneckenstein Mi-2 17712, seeded from the Wikipedia list only.
2. **Plain-http rule** (open since earlier): Emirates National Auto Museum 1787 serves its site over http while https has an expired certificate.

## Flags

- Doon School 13965 and Sanawar 13966: the records say Ajeet / Gnat F.1, but the serial prefixes (IE / E) and the Wikipedia list disagree on which.
- Holmbush Puma 15137: the variant is HC.1, but its own description says it is an ex-Chilean SA.330L.
- AlliiertenMuseum Hastings TG503: the DB says C.2, while secondary search titles say T.5.
- Lossiemouth Tornado: the RAF page text says ZA463 and its caption says ZA465. A secondary source says it is a composite with the fin of ZA554.
- IWM North Harrier: BuNo 159233 is secondary (stored copy).
- Royal Engineers Museum: a secondary source lists Sioux AH.1 XT133 there.
- Defford: a secondary source lists Meteor NF.11 WD686/WD868 there.
- Blackberry Wood: the city is Streat/Hassocks, not Ditchling.
- Sculthorpe F-5: the DB claims "glass-fibre replica, removed 1 Apr 2026" are unsupported.

## Checks

- **Dry run against https://airplane.museum:** 8 PATCH lines, 0 SKIP. Descriptions: 16 to write, 0 skipped.
- **Presence:** 45 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b37/`.

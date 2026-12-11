# Batch 36 verification: December 2026

Batch 36 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 35. Most sites are in India, Brazil, Argentina and Russia; many are schools and universities with a single gate guardian.

## Outcome

**Confirmed from first-party pages:**
- Cascavel 737 993
- Sítio do Carroção 867
- Museu Catavento 860
- Samara Space Museum 1339
- Kazan KAI Tu-144 1348
- Arctic & Antarctic Museum 1362
- Barnes School 1504
- Heritage Transport Museum 1564
- NIT Tiruchirappalli 1646
- Nicco Park 1657
- RSC Guwahati 1686
- Loyola School Thiruvananthapuram 1627
- TN Police Museum 1730

**Unverified, retry (site blocked, TLS failure or unreachable):**
- Museu do Expedicionário 862
- Museo Malvinas 1034
- Nizhny Novgorod Kremlin 1343
- Artillery Museum St Petersburg 1365
- AFMC Pune 1490
- APS Dhaula Kuan 1493
- Kerala State S&T Museum 1617
- Sanskriti University 1708
- Shrikrishna Science Centre 1718

**Unverified, site never names the aircraft:**
- Museu de Cabangu 865
- IUA Córdoba 1070
- BAM Merlo 1073
- Guyaspace 1315
- Kronstadt 1363
- AMU 1484
- Bishop Cotton Shimla 1513
- Chitkara 1521
- Daly College 1531
- GNDU 1549
- IIT Kanpur 1570
- IAF Museum Akkulam 1578
- Jamia Millia Islamia 1598
- Junagarh Fort 1607 (site parked)
- La Martiniere 1622
- Mayo College 1638
- Modern School 1640
- RV University 1673
- Raman Science Centre 1682
- Rashtrapati Bhavan 1683
- Sainik School Balachadi 1693
- Sainik School Satara 1706
- Sherwood College 1716

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 1 aircraft patch, 4 websites (1 cleared) |
| `*_descriptions_dec2026.json` | 7 descriptions |
| `batch36_dbinternal_dec2026.json` | Empty |
| `batch36_presence_dec2026.json` | 45 rows: 3 confirmed, 6 listed, 36 reported |
| `batch36_deletes_dec2026.json` | Empty |
| `batch36_missing_candidates_dec2026.csv` | Empty (Catavento's 2023 temporary-exhibition replicas and F-5 left out deliberately) |

## Main changes

**Identity:** Loyola School MiG-27ML 13794 → tail TS575. The school's LENS Feb–Mar 2023 newsletter gives "TS 575". The TS-509/TS509 aliases are dropped, because the record's own description places TS-509 elsewhere.

**Websites:**
- Loyola School 1627 → loyolaschooltrivandrum.com. loyolaschool.org is Loyola Elementary in Los Altos, CA.
- IUA Córdoba 1070 → the Fuerza Aérea museum page (the old argentina.gob.ar address redirects there).
- Raman Science Centre 1682 → rscnagpur.gov.in. The old domain does not resolve, and NCSM lists the new one.
- Junagarh Fort 1607 → **cleared**: it is a Namecheap parked domain.

**Descriptions (forced replacements):**
- Kazan Tu-144 11953: the old text said it was built in Kazan and moved in 2020. The museum says it was built at Voronezh in 1975 and has been at KAI since 1985; it moved buildings in 2016–17 and the new museum opened on 29 Aug 2026.
- Arctic & Antarctic Sh-2 12388: the old text claimed free entry; the museum charges an entry ticket.

## Decisions for the user

1. **Rashtrapati Bhavan MiG-21M 13895:** nothing supports it, not the museum's site or brochure and not government press or news. Possible bad seed record.
2. **Alias-table additions** (together with the batch 35 F-86 and T-28 items):
   - Bishop Cotton Gnat F.1 13558 carries "Ajeet".
   - Nizhny Novgorod La-7 12108 carries "Fin" as model_name and alias.

## Flags

- Sítio do Carroção C-47 11274: the DB says variant B, but a secondary source says C-47A-30-DK, and c/n 13821/25266 is in the A-DK range.
- Mayo College Ajeet 13806: E1059 may clash with Gnat IE-1059 at Palam (the record's own description says so).
- Kerala S&T Gnat 13784: an E261 paint scheme is also reported at HQ Maintenance Command Nagpur.
- RSC Guwahati MiG-21 13900: the photos suggest a later M/MF/bis, not an FL (read from photos only).
- Nizhny Novgorod La-7 12108: the description says "very likely a reproduction" (hedged; not flagged as a replica).
- Kazan Tu-144: the museum's own page gives both c/n 05-1 and 05-2; left blank.
- Samara Soyuz 12326: the building has been closed since 2024 for planetarium construction and the temporary exhibition is at a mall. The outdoor rocket is kept on display.
- Catavento DC-3 11154: the museum gives C-47B-45, bought 1980 and moved 2010 (the DB said FAB 1979 and 2011); the new description follows the museum.
- Barnes School MiG-21 13549, TN Police HPT-32 13961, Heritage Transport Cub 13633: serials read from photos only.

## Checks

- **Dry run against https://airplane.museum:** 5 PATCH lines (4 websites, 1 aircraft), 0 SKIP. Descriptions: 7 to write, 0 skipped.
- **Presence:** 45 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b36/`.

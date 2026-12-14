# Batch 35 verification: December 2026

Batch 35 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 34.

## Outcome

**Confirmed from first-party pages:**
- Wright Brothers NM (Carillon) 398
- Harrod VMP 417
- Titan Missile Museum 432
- Muzium Negara 517
- Sijan Plaza 721
- Deke Slayton Museum 724
- Bong Veterans Museum 719
- Union Township VMP 411
- Brooklyn OH 420
- Wood County Airport 422
- Arizona Military Museum 433
- Sky Harbor 444
- Unsurya 452
- UNS Surakarta 459
- ITE College Central 531
- UP Sci-Enza 697
- Wisconsin Veterans Museum 722
- Don Q Inn 727
- Kimberley memorial 681 (stored copy)
- Williams Park 423 (details secondary)

**Unverified, retry:**
- DSC Columbus 408
- Edwin Andrews AB 558
- Adwa Victory Memorial 792 (TLS failure)

**Unverified, site never names the aircraft:**
- Rickenbacker AASF 403
- NOSC Columbus 404
- Post 283 Pickerington 412
- Sidney 414
- Cambridge 416
- Union Local HS 419
- VFW 5137 428
- VVA 55 Newark 430
- Border Air Museum 443
- Villa Escudero 550
- Siam Amazing Park 610
- Alabama Aviation College 662
- Pretoria Zoo 683
- B-52 Memorial Park Orlando 702
- Front Royal 713
- NASA Wallops 715
- Camp Williams 786
- UTNG HQ Draper 784
- Livingstone Museum 849
- KNUST 855
- Museo Pambata 537 (site parked)
- Canby 782 (site repurposed)

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 1 aircraft patch, 1 status, 4 websites (2 cleared) |
| `*_descriptions_dec2026.json` | 6 descriptions; Titan N-10 waits for its tail patch (apply corrections first) |
| `batch35_dbinternal_dec2026.json` | 1 replica flag |
| `batch35_presence_dec2026.json` | 45 rows: 7 confirmed, 5 listed, 33 reported |
| `batch35_deletes_dec2026.json` | Empty |
| `batch35_missing_candidates_dec2026.csv` | 7 candidates (see below) |

## Main changes

**Identity:** Titan Missile Museum 8692 tail_number → N-10 (museum About page). Its description is replaced: the old text claimed no serial was published and called the missile a "training round", which the museum does not say.

**Status:** Arizona Military Museum UH-1M 8655 → in_storage. The museum's own pages say the Adjutant General has temporarily closed it to the public, with no open hours and no private tours. This follows the closed-museum rule; revert if a temporary closure should stay on_display.

**DB-internal:** Kimberley Compton Paterson 9970 gets is_replica, because its own description begins "REPLICA".

**Websites:**
- Orlando B-52 Memorial Park 702 → flymco.com (orlandoairports.net redirects there).
- Bong 719 → bongmuseum.org (bongcenter.org redirects there; the museum has been renamed).
- Museo Pambata 537 → **cleared**: the domain is a Sedo "for sale" parking page.
- Canby Vietnam Era Veterans Memorial 782 → **cleared**: the domain now serves an unrelated spam blog.

**Descriptions:** Sky Harbor SPAD XIII 8689 is replaced with a location fix. It hangs at the 44th Street Sky Train Station, not Terminal 3 (2022 history guide).

**Missing candidates:**
- Unsurya: C-212 and Falcon 20, both instructional.
- ITE College Central: UH-1H, S.211 and Learjet 24B, all instructional.
- Deke Slayton Museum: Slayton's Formula One racer "Stinger", and a hang glider.

## Decisions for the user

1. **Arizona Military Museum status:** keep in_storage under the closed-museum rule, or treat a temporary closure as on_display?
2. **Alias table gap (F-86 family):** UTNG Draper F-86F 10662 carries FJ-3 Fury/FJ3 (a different type), Avon Sabre and Canadair Sabre (licence builds), and FU-769/12769 (another airframe). `alias_exclusions` excludes none of them, so this is the same family-union bug. Add rules for F-86: keep Avon/Canadair only if the variant or manufacturer matches; never FJ-3.

## Flags

- Villa Escudero T-28A 9001: the aliases Fennec and Nomair (French conversion) look like padding. They are another alias-table candidate.
- VVA 55 Newark Huey 8651: the 2004 photo shows a short-cabin Huey (B/C/M), but the DB says UH-1H. This is read from a photo only.
- Union Local HS F-16C 8642: the alias 87-0329 has no source anywhere.
- Muzium Negara Eagle 150B 8858: "assembled at Subang" is not supported by the museum.
- Sky Harbor SPAD 8689: "1 of 4 surviving" is the museum's own claim.
- UP Sci-Enza Mirage 10122: the serial 210/212 conflict is unresolved.
- Unsurya SF.260 8847: LK-2605 is not on the museum page.
- Wood County T-33 8654: the serial is read from a photo (buzz TR-932). No description is written.
- Museo Pambata Huey 8964: the aliases 16328 and 8522 are unresolved.
- NOSC Columbus 404 and Orlando 702: the website fields point to the operator's general site.

## Checks

- **Dry run against https://airplane.museum:** 7 PATCH lines (4 websites, 1 tail, 1 status, 1 replica), 0 SKIP. Descriptions: 5 to write, plus 1 (Titan) that skips until its tail patch is applied (expected).
- **Presence:** 45 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b35/`.

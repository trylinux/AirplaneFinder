# Completeness pass — December 2026

PR #32 added `completeness`, and every existing record defaulted to `complete`. This pass sets it from each record's **own description** for records that are only part of an airframe.

## Method

- Source: a fresh `/api/v1/exhibits` dump, 2026-12-09 (31,581 records).
- Candidates: the 1,141 records set to `complete` whose description contains wording such as wreck, nose section, cockpit section, forward fuselage, fuselage only, remains of, tail section, fin only, cutaway, wingless or without wings.
- Each candidate was classified from its description alone. No web or outside sources were used.
- Any non-complete answer had to carry an exact quote from the description. The quote is machine-checked and written into the patch's `why`.
- Rules: an airframe wrecked in the past and later rebuilt stays `complete`. So does an incomplete whole airframe, such as one missing its engine. Anything ambiguous is marked `unsure` and left unchanged.

## Result

| Outcome | Records |
|---|---|
| cockpit (cockpit / nose / forward fuselage) | 556 |
| wreckage | 114 |
| fuselage (no wings) | 94 |
| section (tail, fin, wing, rear fuselage, cutaway half) | 54 |
| stays complete (crash history only, rebuilt, or wording about another aircraft) | 261 |
| unsure, not changed | 62 |

File: `completeness_pass_dec2026.json` has 818 guarded patches, each guarded by model, tail and museum link. The dry run against the live site showed 818 PATCH lines and no skips.

The run makes roughly 1,600 requests and the API allows 120 a minute. `scripts/airplane_api.py` now backs off on 429 (it honours Retry-After, with up to 6 retries), so `--apply` takes about 15 minutes but runs unattended.

## Judgement calls worth knowing

- **Cutaway trainers left as complete:** 13355 HJT-16, 13356 HPT-32 and 13512 MiG-21 are whole airframes. 13517 Gnat (de-skinned fuselage, wings separate) is `section`.
- **Tail and gear cut off, kept complete:** Yak-40s 32744 and 33368.
- **Undisturbed crash site:** 20952 C-46 is `wreckage`, although the airframe is largely intact.
- **Nose and tail kept, middle missing:** 17176 F-4 is `section`.
- **Steel-tube fuselage frames from wrecks:** 23640 and 23641 are `wreckage`.

## Delete candidate

- 25228 C-47: its own description says the record is wrong and should be deleted. It is not in any file and needs your decision.

## Unsure — not changed (62)

| ID | Museum | Model | Tail | Note |
|---|---|---|---|---|
| 4138 | 20 | A-26 |  | Whole A-26B under restoration; only cockpit section displayed |
| 6605 | 125 | RF-4 | 69-0350 | sources disagree complete vs nose section |
| 6871 | 157 | V-2 |  | unclear if record is the cutaway |
| 7223 | 169 | F-89 | 49-2434 | seen in pieces; extent of current exhibit unclear |
| 7951 | 31 | B5N | 302 | Partially rebuilt wreckage; unclear how complete |
| 9211 | 561 | F-86 | Kh17-42/06 | Unclear if still forward fuselage only after restoration |
| 9522 | 629 | Musketeer | HS-ATA | called wreck but pedestal-mounted; extent unclear |
| 10008 | 691 | Mirage III | 809 | Sources conflict: fuselage only vs complete airframe |
| 12640 | 1415 | Tu-154 | RA-85287 | may be only the nose section |
| 12910 | 1180 | T-34 | 113 | Cutaway airframe; unclear whether whole or partial |
| 13381 | 1434 | MiG-21 | C1155 | Unclear whether record is cockpit section or whole airframe |
| 13395 | 1439 | Spitfire | MV459 | Reassembled wreck; unclear if whole or partial |
| 13436 | 1452 | TS-11 | W1748 | Conflicting reports; may be cutaway airframe |
| 14154 | 2070 | Viking | ZE681 | Says fuselage/nose; unclear if nose only or whole fuselage |
| 14319 | 2006 | Spitfire | P7913 | Wreckage under restoration; current extent unclear |
| 14881 | 1807 | Barracuda | DP872 | reconstruction from wreckage in progress; current extent unclear |
| 15041 | 272 | C.30 | G-ACWM | unrestored remains; unclear if whole airframe or wreckage |
| 15068 | 272 | H-21 | FR41 | whole airframe held in two halves; forward half restored |
| 15217 | 1924 | Hampden | AE436 | partial restoration; extent of airframe not stated |
| 15328 | 2050 | Hurricane | BH238 | wreck under restoration; current extent unclear |
| 15991 | 1816 | Fi 103 | 442795 | V-1 held as body plus separate wing; catalogued incomplete |
| 18314 | 2312 | 2501 | 189 | Unclear if whole Noratlas or forward fuselage only |
| 19408 | 2437 | F-4 | 323 | whole airframe with transparent panels or cut-away section unclear |
| 20285 | 704 | HA-1112 | N109FF | Possibly parts-consumed Buchon; display state unconfirmed |
| 20436 | 2709 | PA-18 | C-FPGD | Part-restored wreck; extent unclear |
| 20471 | 2706 | 206 |  | Wreck donated; display state unclear |
| 21153 | 32 | 50 | CF-BXP | Wreck recovered; unclear if displayed as remains or rebuilt. |
| 21368 | 2708 | CP-107 | 10715 | Only 'reported' as forward fuselage/cockpit; explicitly needs confirmation |
| 21383 | 2718 | Bolingbroke |  | Remains of four aircraft awaiting rebuild; current state unclear |
| 22434 | 2952 | 727 | NZ7272 | Parts of airframe: main gear shown, nose stored |
| 22723 | 2954 | A-29 | NZ2049 | Crash diorama; unclear if whole airframe or wreck parts |
| 22909 | 2989 | Tp 84 | 841 | forward fuselage planned; present state unconfirmed |
| 22990 | 2997 | J 35 | 35551 | staged crash scene; airframe completeness not stated |
| 23100 | 3023 | J 33 | 33015 | wrecked then fire practice; current state not stated |
| 23687 | 3092 | Bf 109 |  | recovered as wreck; current state unclear |
| 23718 | 3123 | L-90 | RG-5 | instructional airframe called wreck; extent unclear |
| 23795 | 3163 | MD-82 | N570SH | airframe split into forward and rear fuselage units |
| 24292 | 3219 | F-14 | 160899 | Directories say cockpit section; completeness unconfirmed. |
| 24439 | 3223 | C-97 |  | inferred partial from hangar size; not confirmed |
| 25131 | 3341 | S-60 |  | Long-term rebuild from wreckage; current exhibit extent unclear. |
| 25228 | 3350 | C-47 |  | Record erroneous; only a Bandeirante nose section exists |
| 27259 | 3860 | P-40 | 40-0598 | Wreck vs restoration in progress; extent unclear |
| 27686 | 4000 | RB-57 |  | Description explicitly says completeness not established. |
| 27843 | 4035 | Il-10 | 5542 | Wreck under restoration; extent unclear |
| 27870 | 4035 | Tu-134 | OK-DFI | Nose being joined to another fuselage |
| 28234 | 3910 | Il-2 |  | Recovered wreck; current state not stated |
| 28443 | 4202 | S.M.79 |  | Unclear if record is the remains or the reconstruction |
| 28898 | 4346 | T-1 | 85-5803 | composite fuselage and fin; wings not mentioned |
| 28944 | 37 | F-1 | 90-8225 | whole airframe sectioned vs partial cutaway unclear |
| 29342 | 4448 | F-86 | 02-7970 | fuselage displayed, wings stored separately |
| 29348 | 4448 | G4M | 12017 | rebuilt fuselage; wings not mentioned |
| 29633 | 4355 | T-6 | 52-0084 | whole airframe with cutaway cockpit, or cockpit only |
| 29661 | 3952 | 100 | PH-OFE | inferred from location, not confirmed |
| 29683 | 3942 | DH.104 | PH-MAD | unclear which Dove this record is |
| 29797 | 3957 | 737 |  | fuselage or cockpit, not determined |
| 30017 | 4611 | TS-11 | 012 | Sectioned airframe; extent of airframe unclear |
| 32106 | 4982 | Buccaneer | XX897 | Description says complete vs cockpit not established |
| 32209 | 4968 | Yak-28 | 22 | May be nose section only; unconfirmed |
| 37788 | 6085 | 727 | TS-JHV | fire-damaged wreck; extent of remaining airframe unclear |
| 37914 | 6271 | Hurricane | Z3055 | sea recovery; restored or displayed as wreck not stated |
| 38107 | 6272 | 5-AT | A45-1 | Recovered from lake, unrestored; extent of airframe unclear |
| 38180 | 6223 | L-1049 | CF-NAL | Imagery shows fuselage shapes without wings; completeness unverified |

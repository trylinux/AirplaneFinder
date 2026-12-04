# NMUSAF (museum 20) — website verification, Dec 2026

Source: nationalmuseum.af.mil fact sheets (per record) and the museum's
"Alpha List - AEROSPACE VEHICLES" PDF (undated, roughly pre-2015, partly out of date).
347 DB records. 227 checked against a fact sheet; 120 only against the alpha list
or not at all (WebSearch budget ran out) — those are queued for a second pass.

## Applied by `nmusaf_corrections_dec2026.json`

Run: `python3 scripts/apply_corrections.py --data data/ohio/nmusaf_corrections_dec2026.json`
(dry run), then `--apply --delete`. Without `--delete` the relinked aircraft stay
linked to both museums until rerun.

- **Relinks (location wins):**
  - 36 C-130A 57-0457 → Pima (pimaair.org lists 57-0457); 37 C-130E 62-1787 → NMUSAF. The two had been swapped.
  - 8564 C-45H 52-10893 and 8566 P-63E 43-11728 → Museum of Aviation, Robins AFB (on loan since Sept 2021).
- **Delete:** 24922, the blank-serial P-63E at Robins, which duplicates 8566 (c/n 33-16, ex FAH 401 / N41964).
- **Identity:**
  - 8581 Ju 52 → CASA 352L T.2B-244.
  - 4194 OA-12 → J2F-6 BuNo 33587 (painted as OA-12).
  - 5162 PT-16Y → Ryan STA NC18922.
  - 5105 BT-14 → NA-64 Yale.
  - 5085 B-10 → Martin 139W.
  - 8571 X-19 → X-19A 62-12198.
  - 4235 VC-118A → VC-118.
  - 4119 Scout D → Scout D-1.
  - 4129 OA-10 → OA-10A.
  - 4137 A-24 → A-24B.
- **Name fields:** 5073 Bullpup, 8594 Goblin, 8595 Little Henry.
- **Serial fixes and fills:** 85 records. Short USAF serials written yy-0nnn (DB convention).
  - Fills skipped: reproduction marking serials (4108, 5086), unclear formats (4225, 4103, 5075, 5092), low confidence (5174 PA908, 5180), the two Standard J-1s (5181, 8598) because it isn't clear which is which, and bare numbers (5171, 4223).

## Not applied — needs the second pass or a decision

- **Not at NMUSAF, destination unknown:**
  - 57 U-2C 56-6680. The museum's U-2 is U-2A 56-6722 and isn't in the DB; 56-6680 is likely NASM's.
  - 38571 XC-99. Not on the alpha list; confirm it is held.
- **Variant conflicts (alpha list only):**
  - 54 F-117A → YF-117A?
  - 4171 MQ-9A → YMQ-9A?
  - 5117 RQ-4A → YRQ-4A?
  - 4156 A-37A → YA-37A?
  - 5103 B-25B → B-25D (painted as B-25B)?
  - 4167 HH-43B → HH-43F?
  - 5185 XAQM-81A → AQM-81A?
  - 4126 Beaufighter Mk.VIf → Mk.I(c)?
  - 5131 AGM-28B vs list AGM-28A 62-0072.
  - 4204 VZ-9AV 58-7055 vs list VZ-9V AV-7055.
- **Serial conflicts:**
  - 5143 XF-84H 51-17060 vs list 51-17059.
  - 5179 SPAD XIII 16594 vs N2030A.
  - 4161 A-1H 52-139738 isn't on the list (only A-1H is BuNo 134600, in storage).
  - 4160 A-1E 52-132649 is a hybrid format.
- **Status (alpha list only — undated, so not applied):**
  - 5146 XF-91, 5142 YRF-84F, 5193 CH-21B, 5187 AQM-34Q, 4173 C-21A, 4130 PQ-14B: on display?
  - 5188 AQM-34L, 5184 S.4C, 5164 CH-3E, 4202 MC-12W: in storage?
  - 4138 A-26B: restoration finished?
- **Possibly missing records:** a second XP-81 (44-91000/91001), a second F-82B (44-65162), a second Standard J-1, and the U-2A 56-6722.
- **Manufacturer:** 4178 B-1B lists Boeing, but the museum and the other 10 DB B-1Bs use Rockwell.
- **Description-only notes (go in the descriptions file):**
  - Reproductions: P-26A, Fokker D.VII, Kettering Bug, MB-2, Curtiss Model D, Nieuport 28, Avro 504K (DH-4 unverified).
  - Genie is an ATR-2N training round; ASM-135A is a CASM-135A captive round.
  - P-38L is painted as a P-38J.
  - Tornado is now in 617 Sqn markings.
  - MiG-25RB is on temporary display without wings.
  - Loans from NASM and NRO.

Working data: per-record facts (url, serial, status, gallery, issues, confidence) were
kept outside the repo; 120 record ids still need a fact-sheet check.

## Pass 2 (125 records re-checked against fact sheets)

The undated alpha list turned out to be wrong on nearly every display-status point;
status changes from it were rightly withheld. Fact sheets confirmed the DB status for
XF-91, YRF-84F, CH-21B, PQ-14B (storage since 25 Jun 2024), AQM-34L, AQM-34Q, C-21A,
CH-3E, S.4C, and A-26B (still under restoration).

### `nmusaf_corrections_2_dec2026.json` (13 patches, 1 delete)

- **Variants:**
  - 4171 → YMQ-9A.
  - 5117 → YRQ-4A.
  - 4156 → YA-37A.
  - 4102 → DH-4B.
  - 5103 → B-25D (an RB-25D rebuilt to look like Doolittle's B-25B).
  - 5101 → F-82B 44-65162, marked as Moran and Larkins' F-82G.
- **Serials:**
  - 4161 A-1H → BuNo 134600; 52-139738 is the Proud American paint and is kept as an alias.
  - 4199 U-2A → 56-6722.
  - 25307 (NASM U-2C) → 56-6680.
- **Delete:** 57, a seed U-2C 56-6680 linked to NMUSAF. That airframe is NASM's 25307.
- **Names:** 5188 M.R. Ling, 4179 Zeppelinheim, 4128 Strawberry Bitch; 5182's name is cleared because it only repeated the type name.

### `nmusaf_descriptions_dec2026.json` (280 records)

Apply after corrections 2, because some expected serials are post-correction.

### Still open

- **8572 B-23 39-0037:** declared excess and offered for exchange (Solicitation 24-001). It may have left the collection.
- **8575 XB-42A:** the museum said display was planned for September 2026; the DB still has it in storage.
- **8570 XP-81:** the alpha list shows both 44-91000 and 44-91001 in storage, but which is which is unknown, so there is no import and no serial.
- **Standard J-1s 5181 / 8598:** both records exist; which one is serial 1141 is unknown.
- **5143 XF-84H:** the museum calls it the first prototype, which suggests 51-17059, not the DB's 51-17060. Not stated outright.
- **54 F-117A:** the museum calls it an F-117A, the second one built. Kept as is.
- **5131 AGM-28B:** the alpha list's AGM-28A 62-0072 is unconfirmed.
- **4202 MC-12W:** status unconfirmed.
- **8571 X-19:** the fact sheet writes 62-12198A; corrections 1 stored X-19A 62-12198, which describes the same aircraft.

# Designation and alias clean-up — December 2026

`designation_alias_cleanup_dec2026.json` holds 125 guarded patches, all taken from the records themselves. Dry run against the live site: 125 PATCH lines, no skips.

## 1. Mission-prefixed designations stored as variants (49)

Model `F-104` with variant `TF-104G` renders as `F-104TF-104G`. The catalogue already stores these types under their own model (TF-104 ×35, RF-4 ×54, TA-4 ×28, TB-25 ×12, RF-101 ×17), so each record is split the same way:
- **Model and variant:** `F-104` + `TF-104G` becomes `TF-104` + `G`.
- **Aliases:** the old variant string is kept as an alias, so it stays searchable. The broken concatenated alias, for example `F104TF104G`, is dropped.
- **Other prefixes:** the same split gives VC-47D, YC-7A, AT-38B, TB-29, YF-86H, HH-46D, RF-84F, YF-102A, TF-102A, EB-57B, UP-3A, UH-34D/G, MV-22B, WC-130E, SP-2H, RB-66C, AS-61A-4, AT-6, AT-6B and YT-35.
- **Ground-instructional prefixes** (`GF-4C`, `GD-21B`): these are an airframe's status, not a type. The model stays, the variant becomes the plain suffix, and the G-designation is kept as an alias.
- **Serial clash check:** every change was checked against records already holding the same serial under the new model. None clashed.

**Not touched, because they need a convention decision:**
- Beech `17`/`B17L` and `18`/`D18S`: Beech's own model-plus-variant style.
- Saab `35`/`F-35`, `RF-35` and `SK35XD`, and Saab `37`/`JA 37`: Danish and Swedish designations.
- Cessna `337`/`FTB337G`.
- `Mi-8`/`T(Mi-8TV)`.
- `CH-47`/`HH-47`, `S-55`/`H-19` and `H-34`/`HSS-1`: swapped designation systems.

## 2. Seeding-note aliases (76 records)

These were removed because they are notes left over from seeding, not names anyone searches for:
- "first of two examples", "second of two", "third of three examples", "second example"
- "Narlıdere example" and the other Turkish place-name "… example" notes
- "c/n unknown" and "serial unknown"
- "MiG25 second Bareilly", "Hasimara second MiG-27" and "MiG21 Nal third"

## Left alone on purpose

About 690 UH-1 records carry Cobra, Huey Cobra, SeaCobra, SuperCobra and Twin Huey. That was the September name-consistency pass, which deliberately adds sibling-family names so that a search for one name finds the whole family. Removing them would reverse that design, so it is your call. Narrowing the AH-1 names to AH-1 records only, and Twin Huey to UH-1N/212, would be a separate pass.

```
python3 scripts/apply_corrections.py --data data/cleanup_dec2026/designation_alias_cleanup_dec2026.json --apply
```

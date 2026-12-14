# Type batch: December 2026 top-ups

`batch_topups_dec2026.json`: 164 type records, all **drafts**
(`is_published: false`). They cover the aircraft from the website-verification
top-ups that had no matching type in the catalogue. Most are one-offs or small
production runs: gliders, hang gliders and microlights, pioneer aircraft,
missiles and target drones, balloons, Czechoslovak and Nordic types.

```
python3 scripts/import_aircraft_types.py --file data/aircraft_types/batch_topups_dec2026.json --dry-run
AIRPLANE_BASE_URL=https://airplane.museum AIRPLANE_API_KEY=amt_... \
    python3 scripts/import_aircraft_types.py --file data/aircraft_types/batch_topups_dec2026.json
python3 scripts/plan_type_aliases.py && python3 scripts/apply_type_aliases.py
```

The live dry run on 7 Dec showed **164 CREATE, 0 UPDATE**. Read some back,
then publish with `--publish` or per record.

## Blast radius

| Reach | Count |
|---|---|
| Top-up rows (`data/topups_dec2026`) that inherit a record | 172 of 512 |
| Aircraft already in the catalogue that gain a write-up | 70, across 23 records |

The largest existing gains are Soyuz (17), Jindivik (14) and SZD-9 Bocian (9).
`tests/test_type_batch_topups_dec2026.py` posts the batch through the real API
and checks two things: every top-up row whose builder a record admits resolves
to it, and every record reaches at least one row.

## How the list was built

- **Starting point:** 245 top-up rows whose designation matched nothing in the catalogue.
- **Classified by hand first** (`classify.py`, kept with the working data):
  - **42 alias families.** The same aircraft under another name, mostly Swedish service designations and spelling variants. Examples: Tp 45 = Beech 18, Hkp 9A = Bo 105, Tp 81 = Goose, S 31 = Spitfire PR XIX, Sk 9 = DH.60, Se 104 = Weihe, Tp 91 = Safir, XL-29 = L-29. These take metadata from the existing type; no new record.
  - **19 exclusions.** Not aircraft, or placeholders. The Copperhead is an artillery shell, the WE.177 a bomb, plus a hovercraft. Planetary probes, rovers, satellite test models and mock-ups are out, as are "various gliders" and "additional helicopters".
- **Research:** the remaining 179 went to 20 parallel research passes of about 9 each. They came back as 167 new types, 8 existing and 4 excluded.

### Agent "existing" calls (no new record)
Standard J-1 (the Udvar-Hazy "Lincoln-Standard Tourabout"), Grunau Baby V, Basten B4 V1 (Pilatus B4 prototype), Mignet HM.14 (Swedish "Flygande Loppan"), Radioplane KD2R-5 (Swedish Robot 03), Van Berkel W-A (licence Hansa-Brandenburg W.12), Avia CB-33 (licence Il-10 trainer), Dassault MD 311 (Zruč fuselage, mis-recorded as Mráz/Orličan).

### Agent exclusions
- **Thaddeus Kerns "Glider" (Hiller):** a 1998 sculpture.
- **RTV-2 "Boomer II" (USAAMM):** cannot be identified.
- **Zorn Tragschrauber (Wernigerode):** cannot be identified.
- **Zephyr ZAL (NEAM):** cannot be identified.

## Scope decisions

Scoped automatically where the designation string is already used by an
unrelated builder in the catalogue:
- Hughes H-1 vs the Bell helicopter and Albatros.
- Quickie Q2 vs the Ryan Q-2 Firebee.
- BAe Sea Eagle vs the Rogers amphibian.
- McCandless M-4 vs Magni/Myasishchev/PZL.
- Beagle A.109 vs Agusta.
- Auster B.4 vs the Pilatus B4 and Hawker.
- Saab 210 vs Cessna.
- Rans S-9, Rans S-7 and Lazor-Rautenstrauch LR-1 vs SAI/Hawker/Mitsubishi.
- VZLÚ L-21 vs Piper.
- Mercury Air Shoestring.

The agents also scoped generic names on their own: Special, Sport, Helicopter,
Tragschrauber, Experimental, Monoplane, Raven, Typhoon, Dragonfly, Mosquito,
Golden Eagle, Whippet, Skyhawk, Sea Dart, Sea Wolf, Lancet and others.

**Deliberately left unscoped** because the other spellings are the same family:
- Soyuz: Energia/Korolev/NPO Energia.
- Motorraab: Pützer built them.
- Jindivik: GAF.
- 2G: Hogslund.
- SZD-9: PZL-Bielsko.
- Čavka: the "20. maj" and SVC licence builders.

## Held back
- **Catto CP-16 and Jatho Motordrachen:** both rows went to review because no wing layout is recorded. The Jatho flew as both a triplane and a biplane, and nobody has confirmed which the Wernigerode replica shows. The records are kept with the working data and should ship with their rows.

## Aliases added (`scripts/type_alias_map.py`)
- `Tp 45` → C-45 (Swedish designation for the Beech 18).
- `S 31` (scoped Supermarine) → Spitfire (Swedish PR Mk XIX).

## Figures rejected or blank on purpose

- **Production counts left blank:** where sources only give kit sales or bands. Examples: Quickie Q2 (2,000+ kits sold), Platzer Kiebitz (~300), Solar Wings Typhoon (334 sales), Chetverikov Che-2 (17–50), Nord CT20 ("about 1,500").
- **Spec blocks omitted where sources disagree:**
  - Saab 210 dimensions: the museum and Wikipedia disagree.
  - Yak-32 top speed: 767 vs 660 km/h.
  - Shahed-136 range: 970–2,500 km.
  - Hummel Bird span and Mercury Shoestring.
  - Hughes H-1 wingspan: the long-wing and short-wing configurations were mixed in the source.
  - Any infobox that does not name the variant it describes: Merlin, Jindivik, RIM-67C, AJ.168 Martel, HERTI, Fiat CR.32 and others.
- **Retired year left null:** where use continues somewhere or dates conflict. Examples: ALARM, Sea Eagle, Sea Wolf, Pogo-Hi, Inflatoplane.

## Data defects found (for a data pass, not a write-up)

- **Builder corrections:**
  - Raytheon "RIM-66/67" at White Sands is a RIM-67C.
  - MQM-42 was built by North American, not Northrop/Radioplane.
  - SSM-A-23 Dart was built by Aerophysics; "Utica" has no source.
  - The "Mráz/Orličan MD-311" is a Dassault Flamant.
  - The "Vyškov" VSO-10 is Orličan's.
  - The Phoebus is by Bölkow, not Schempp-Hirth.
  - The "Lemke" LSD Ornith is Rolladen-Schneider's.
  - The Hummel Bird is Hummel's design, Stevnhoved-built.
- **Other identifications:**
  - The Hermeskeil "Horten XVc" is the FMA I.Ae. 41 Urubú.
  - "SHARK TD" is Saab SHARC.
  - KDD-1 is the 1946 rename of the TD2D-1 Katydid.
- **Same airframe, two catalogue spellings:**
  - The Hiller Flying Platform is VZ-1 at Hiller and "1031 A-1" at Udvar-Hazy. Unify these.
- **Doubtful identities, to confirm with the museum:**
  - Aquiline Mk II "Batwing" (USAAMM).
  - McCandless gyroplane (Ulster).
  - Piccard AX-1 and Raven S-40 balloons (NEAM).
  - HOPE/ALFLEX vehicle (Gifu).
  - Farman III "Glenten": possibly at Danmarks Tekniske Museum, not Danmarks Flymuseum.
  - Šoštarić Čavka SX-113: reported decayed outdoors at the HAF museum.
- **Agent-sourced claims to re-check:**
  - The Beagle Airedale's swept fin is stated in its description without a fetched source.

# Batch 40 verification: December 2026

Batch 40 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 39. Most sites are in Scandinavia, Finland, Iceland, Central America and the US.

## Outcome

**Confirmed from first-party pages:**
- Tekniska museet 3019 (museum catalogue)
- Polismuseet 3034
- Herdla 3046
- Norwegian Starfighter Group 3054 (identity only)
- Springeren Aalborg 3070
- Stevnsfort 3077
- Bornholm 3076 (serial read from a photo)
- Caravelle Turku 3097
- Verkkokauppa.com 3106
- Halli 3115
- Pudasjärvi 3118
- VL Viima Tampere 3128
- Keilir 3140
- Eyvindarholt 3143
- Tin Marín 3153
- Museo de los Niños Guatemala 3158
- Lemon Tree Hostel 3162 (registration read from a photo)
- El Avión 3164
- 171st ARW 3181 (stored copy)

**Unverified, retry (TLS failure, 403 or unreachable):**
- Hjallerup 3080 (domain now casino spam)
- Lapin Lennosto 3111
- Ilmasotakoulu 3112
- Rovaniemi Gnat 3119
- Pelastusopisto 3125

**Unverified, site never names the aircraft:**
- Saab Car Museum 3011 (building closed for roof work until 20 Feb 2027)
- Forsvarsmuseet 3045
- Grenselandmuseet 3047
- Vapriikki 3100
- Lusto 3101
- Kittilä 3116
- Turku Draken 3117
- Koskue 3120
- REDU 3127
- K-Citymarket 3129
- Crazyland 3130
- Jämi 3131
- ABC Pirkkala 3132
- Hyrynsalmi 3133
- Revonlahti 3134
- ABC Rantinhovi 3135
- Tuusula 3136
- Kurikka kindergarten 3137
- Stóragerði 3141
- Museo Aeronáutico CR 3166
- Cabela's Hamburg 3209

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 2 aircraft patches, 2 websites |
| `*_descriptions_dec2026.json` | 7 descriptions |
| `batch40_dbinternal_dec2026.json` | Empty |
| `batch40_presence_dec2026.json` | 45 rows: 3 confirmed, 11 listed, 31 reported |
| `batch40_deletes_dec2026.json` | Empty |
| `batch40_missing_candidates_dec2026.csv` | 10 candidates (see below) |

## Main changes

**Identity:**
- Tekniska museet Blériot "Nyrop nr 3" 23095: variant XI 2-bis. This comes from the museum's own catalogue record (TEKS0014137), which its Samlingar page links to.
- Caravelle Turku 23474: c/n 112, from the Caravelle project's SE-DAF history page.

**Websites:**
- Stevnsfort 3077 → oesm.dk/koldkrigsmuseum-stevnsfort/. The old domain belongs to Stevnsfortet, a youth institution. Østsjællands Museer runs the Cold War museum.
- Hjallerup 3080 → cleared. The domain now serves casino pages.

**Missing list:** Turku Draken 3117 lists the Caravelle SE-DAF. That aircraft is the batch's own Caravelle Turku record (3097), so it is left off.

**Missing candidates:**
- Tekniska museet: JAS 39 Gripen prototype 39-2, hanging in Drömlandet.
- Norwegian Starfighter Group: CF-104D 104637, the group's own airworthy project. CF-104 104870 is in a shelter at Bodø, but who looks after it is unclear.
- Bornholm: KZ III "Krølle Bølle" (registration read from a photo).
- 171st ARW: P-47, P-51, F-84, F-86, F-102 "4015" and a KC-135 fin. They come from a 2012 caption that exists only as a stored copy; verify before import.

## Decisions for the user

1. **Norwegian Starfighter Group CF-104 "800" 23307:**
   - The group's site says 800 went to Asphaugen school as an instructional airframe and was later stored at Bodø.
   - The DB's hardened-shelter description belongs to 104870.
   - Its status and description need a decision; the agent suggested in_storage at low confidence.
2. **Possible bad seed records:**
   - Kurikka kindergarten Flea 23545
   - Crazyland 23475: the park's 2015 aircraft was "too big for the yard", so it may not be an AA-5.
3. **Lusto Seabee OH-EGA 23711:** a 2025 secondary photo shows it at the Karelia Aviation Museum, Lappeenranta. It may have moved, or it may be recorded at two museums.
4. **Saab Car Museum Viggen 23046:** the museum building is closed until 20 Feb 2027. The status is kept as on_display.

## Flags

- **Herdla Fw 190 23235:** tail 5425 vs Werknummer 125425 (secondary).
- **Grenselandmuseet Il-2 23234:**
  - Serial 3035560 vs 303560 (flyvrak.info).
  - "White 2" is the painted marking, not the original one.
- **Lemon Tree Aztec 23796:**
  - The engines and outer wings are gone, so "complete" is doubtful.
  - It was on site by Feb 2022, earlier than the DB says.
- **Eyvindarholt DC-3 23732:** the museum's photo captions call it an "assembled" nose and wing, so completeness is doubtful.
- **Keilir F-4E 23773:**
  - Painted 66-0300; secondary sources give its identity as 72-1407.
  - The Kurnass aliases are wrong.
  - The museum name is out of date: Keilir no longer offers aviation programmes.
- **Pelastusopisto MiG-21 23480:** the aliases J-7/F-7, Mongol and Fishbed-C/D are wrong for a MiG-21bis.
- **Stóragerði Cherokee 23777:** the DB says a storm overturned it in Feb 2025. The status needs a check.
- **Museo Aeronáutico CR 3166:** the site hosts a slot-spam page and has probably been compromised.
- **ABC Rantinhovi 3135:** the station no longer appears in ABC's list.
- **Website fields that point to municipal homepages:** Revonlahti, Tuusula and Hyrynsalmi.
- **Halli 23476:** the site's last-flight year (2001) is likely a typo.
- **Bornholm 23334:** the DB's QRA claim is not supported by the museum.

## Checks

- **Dry run against https://airplane.museum:** 4 PATCH lines, 0 SKIP. Descriptions: 7 to write, 0 skipped.
- **Descriptions withheld:**
  - 23334 (photo-read serial)
  - 23457 and 23462 (secondary, stored copy)
  - 23864 (stored copy)
- **Presence:** 45 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b40/`.

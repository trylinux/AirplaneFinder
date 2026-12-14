# X sightings check — 1 Dec 2026

16 X/Twitter posts naming a museum, an aircraft and a serial were checked
against the live catalogue. Fixes: `scripts/fix_x_posts_dec2026.py`
(dry run by default; `--apply` with AIRPLANE_API_KEY).

## Already correct (12 posts, 10 records)

| Post | Record | Note |
|---|---|---|
| Hickory A-4L BuNo 148538 | 25743 | |
| Pima HH-60 "6227" | 5267 HH-60G 90-26227 | partial matches; model_name fixed to Pave Hawk (was Black Hawk; the other two HH-60G rows already say Pave Hawk) |
| Wings of Eagles F-14A 161605 | 24719 | |
| USS Midway E-2C 166506 | 2299 | Nov 2026 swap for 161227 already recorded |
| Udvar-Hazy SR-71 61-7972 ("972") | 116 | two posts, both agree |
| Hill SR-71C 61-7981 | 6534 | two posts, both agree |
| de Havilland Museum Mosquito W4050 | 14689 | |
| Intrepid Concorde G-BOAD | 24443 | |
| Aichi SpaceJet JA26MJ | 38503 | post doesn't name the museum; DB has Aichi Museum of Flight |
| AFFTM F-16XL "849" | 823 75-0749 | 849 is its NASA number, not a serial; NASA 849 / N849NA added as aliases |

## Fixed (4 posts; 5 records incl. the Niihau Zero)

**Pearl Harbor Aviation Museum A6M2 (4412).** The post's "E11-102" is the
painted code EII-102 (airhistory photo Dec 2013 shows the same). Our row
stored the Mitsubishi manufacture number 5356 as the *tail*, held an
unsourced c/n 4461, and said the aircraft was painted BII-120 of Hiryu.
BII-120 is the Niihau Zero's code; that wreck is row 7950. The post's
"Zero 2266" is the Niihau Zero's manufacture number (Pacific Wrecks), so
the poster mixed the two exhibits. Fix: c/n 5356, tail blank (painted codes
are not identities), EII-102/EII-142 as aliases, description rewritten.
Row 7950 gets c/n 2266 and BII-120 as an alias.

**National WWII Museum C-47A (26012).** Our description said the museum
publishes no serial. It does: nationalww2museum.org/node/662 gives
42-93096. That fits Aerial Visuals' c/n 12970 (OKC C-47A-20-DK block). No
other row holds 42-93096.

**Museum of Flight 737-130 (6397).** Had no tail, c/n or description. It
is N515NA, c/n 19437 / l/n 1, NASA 515 (museum page, Wikipedia).

**Museum of Aviation P-40N (24867).** Serial already right. Added the
TP-40N two-seat conversion and the Robert L. Scott P-40E markings
(warbirdregistry, airhistory). Variant left as N, which is what the
museum and the NMUSAF loan register use.

## Not acted on

The A6M2's old c/n 4461 is dropped, not moved. No source found for it.

---

# Second batch — 92-post CSV (Jan–Dec 2026), checked 1 Dec 2026

The 16 posts above are in this file too. Of the other ~76, most either
matched or named no airframe precisely enough to check.

## Already correct

Udvar-Hazy: 307 NC19903, B-29 44-86292, Dash 80 N70700, F-117A 85-0818,
XV-15 N703NA, L-39C American Spirit N139BJ. SDASM A-12 60-6933 and Gee Bee
R-1 replica. Palm Springs F6F-5K 94473, F9F-5P 125316, F-117A 85-0833
"Black Devil", Gulfstream I N234MM (Disney's "The Mouse"; the N193PA
donor in one post is a parts airframe, not an exhibit), F/A-18E 165536.
NNAM A-1H 135300. Civil Aviation Museum of China A310 B-2301. Museum of
Flight M-21 60-6940, 747 N7470, 247D N13347. Tillamook Mini Guppy N422AU.
Brooklands One-Eleven G-ASYD. HARS 707 VH-EBM. Pima SOFIA N747NA, C-2A
162166, 787 N787EX (no B-52H "Damage Inc. II", which left in 2022).
Army Flying Museum Islander ZG993. VAC C-2A 162157 and C-47 Tico Belle.
March Field VH-3A 150617. Estrella F-86F 52-4608. Aerospace Bristol
Concorde G-BOAF. NMUSAF KC-135R 60-0329 (the "Young Tigers" post).
Greenwood Argus/Arcturus/Neptune. SAAF Museum C-160Z. Hickory P-3C.
South Yorkshire Bolingbroke. Combat Air Museum CH-47D 85-24346.
Hagerstown A-10C 79-0087. Bomber Command Museum B-25 5237 and Cornell
CF-CVO. Intrepid Enterprise. Dakota Territory P-51D 45-11586.

## Fixed (scripts/fix_x_posts_dec2026.py)

| Record | Change | Evidence |
|---|---|---|
| 7560 Tulsa A-10 | tail 78-0591 (was "not published") | museum's own fundraiser page |
| 6006 NNAM TH-57C | tail 162688 -> 162668 (162688 is outside every TH-57C block) | Seapower, DVIDS, scramble.nl |
| 4240 NMUSAF NC-131H TIFS | tail 53-7793, alias N793VS | airhistory, NMUSAF |
| 25330 NASM XP-59A | tail 42-108784, c/n 27-1 | NASM collection page |
| 27020 Dakota Territory P-51D | name "Little Horse" | museum site, mustangsmustangs |
| 21309 Nanton B-25 | c/n 108-37520 -> 108-47480 (37520 belongs to the 44-31xxx block) | airhistory |
| 25992 B-24J 44-48781 | Barksdale link on_display -> under_restoration; description rewritten | Mighty Eighth project page (Jul 2026) |

## New records

| Airframe | Museum | Status |
|---|---|---|
| Convair XC-99 43-52436 | NMUSAF | in_storage (dismantled since 2004) |
| BelugaST F-GSTD, c/n 776 | Aeroscopia | on_display from 25 Jun 2026 |
| C-2A 162159 "Rawhide 40" | NNAM | under_restoration, display from 2027 |
| World Cruiser replica "Seattle II" N511WC | EAA | on loan, on_display |
| Epps 1912 Monoplane replica | EAA | on_display |

## Open — needs a decision or more evidence

- **TAM Constellation "PP-PDD"** (c/n 049-2071, ex N86533; the registration
  is fictitious). Not in the catalogue. Our Museu Asas de um Sonho record
  (863) is now at Itu with 4 aircraft. I couldn't confirm whether the
  Constellation moved there or is still at São Carlos.
- **Palm Springs "F-8 Crusader, VA-92, 303".** No Crusader in our Palm
  Springs roster and nothing found online. VA-92 was an attack squadron,
  so this may be their A-7 (row with tail blank). Needs a photo check.
- **EAA's other four October additions** (Icarus II, P-40, FM-2 on loan
  from Frasca, PBY-5A from the American Heritage Museum). No serials given;
  the loaned warbirds may already be in the catalogue at their owners.
- **B-24J 44-48781**: relink from Barksdale to Mighty Eighth (3288) when it
  arrives (expected early spring 2027).
- Not catalogue material: IBCC film replica, Manston replica Spitfire,
  Flying Leatherneck C-130 cockpit trainer, Museum of Flight USAir 737
  cutaway (no ID), KF-5F 0594 and the Alabama F-14Ds (planned only),
  history posts (Spirit of St. Louis, Discovery/NASA 905).

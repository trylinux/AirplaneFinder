#!/usr/bin/env python3
"""The curated alias map: alternate designations -> an existing type.

Every entry here asserts one thing — *these are the same aeroplane, written
down under a different name* — and that assertion is the entire safety
argument for the feature. An alias is cheap to add and invisible when
wrong: the reader sees a confident write-up on a page it does not belong
to, with nothing marking it as a guess. So the bar for this file is not
"plausibly related" but "the same airframe, redesignated".

What that bar excludes, deliberately, is listed in JUDGEMENT below. Those
are real relationships — derivative, navalised, licence-built-with-changes
— that are close enough to tempt and different enough to be wrong. They
want their own write-up, not someone else's.

Target is given as (designation, manufacturer_scope) because the target
must be identified the same way uq_type_match identifies it.
"""

# (alias designation, alias manufacturer_scope, target designation, target scope, why)
CONFIRMED = [
    # ── Pre-1962 US designations. The 1962 Tri-Service system renamed
    # aircraft already in service; the airframes did not change. ──
    ("AT-6",   "", "T-6",   "North American", "USAAF advanced trainer designation for the Texan"),
    ("SNJ",    "", "T-6",   "North American", "US Navy designation for the Texan"),
    ("BC-1",   "", "T-6",   "North American", "the Texan's first USAAC designation"),
    ("A4D",    "", "A-4",   "", "the Skyhawk's pre-1962 Navy designation"),
    ("S2F",    "", "S-2",   "Grumman", "the Tracker's pre-1962 Navy designation"),
    ("L-19",   "", "O-1",   "", "the Bird Dog was L-19 until the 1962 renaming"),
    ("PBJ",    "", "B-25",  "", "US Marine Corps designation for the Mitchell"),
    ("L-4",    "Piper", "J-3", "", "the militarised Piper Cub. Scoped because L-4 is a generic\n     # enough string that a future import could mean something else"),
    ("RT-33",  "", "T-33",  "", "reconnaissance Shooting Star"),
    ("AT-33",  "", "T-33",  "", "armed-trainer Shooting Star"),

    # ── Reconnaissance and drone conversions of a type already written. ──
    ("RF-4",   "", "F-4",   "", "the unarmed reconnaissance Phantom"),
    ("QF-4",   "", "F-4",   "", "Phantoms converted to target drones"),
    ("RF-84",  "", "F-84",  "", "the Thunderflash, the recon F-84F airframe"),
    ("RF-104", "", "F-104", "", "reconnaissance Starfighter"),
    ("RF-5",   "", "F-5",   "", "reconnaissance F-5"),

    # ── Licence production and export designations of one airframe. ──
    ("CF-104", "", "F-104", "", "Canadair-built F-104G"),
    ("TF-104", "", "F-104", "", "the two-seat Starfighter"),
    ("CL-13",  "", "F-86",  "", "Canadair's own number for the Sabre it built"),
    ("CA-27",  "", "F-86",  "", "Commonwealth Aircraft's Avon Sabre"),
    ("CF-5",   "", "F-5",   "", "Canadair-built F-5"),
    ("NF-5",   "", "F-5",   "", "Dutch F-5 designation"),
    ("SF-5",   "", "F-5",   "", "CASA-built F-5 for Spain"),
    # The Czechoslovak S-10x numbers are scoped to Aero for the same reason
    # the Bell numbers are: "S-104" is a short, generic-looking string, and a
    # wrong match here would be silent.
    ("Lim-1",  "", "MiG-15", "", "PZL Mielec licence-built MiG-15"),
    ("Lim-2",  "", "MiG-15", "", "PZL Mielec licence-built MiG-15bis"),
    ("SB Lim-1", "", "MiG-15", "", "Polish two-seat MiG-15UTI"),
    ("SB Lim-2", "", "MiG-15", "", "Polish two-seat MiG-15UTI"),
    ("S-102",  "Aero", "MiG-15", "", "Czechoslovak licence-built MiG-15"),
    ("S-103",  "Aero", "MiG-15", "", "Czechoslovak licence-built MiG-15bis"),
    ("Lim-5",  "", "MiG-17", "", "PZL Mielec licence-built MiG-17F"),
    ("Lim-6",  "", "MiG-17", "", "Polish ground-attack development of the Lim-5"),
    ("S-104",  "Aero", "MiG-17", "", "Czechoslovak licence-built MiG-17"),
    ("J-5",    "Shenyang", "MiG-17", "", "Shenyang licence-built MiG-17"),
    ("S-105",  "Aero", "MiG-19", "", "Czechoslovak licence-built MiG-19"),
    ("S-106",  "Aero", "MiG-21", "", "Czechoslovak licence-built MiG-21F-13"),
    ("J-6",    "Shenyang", "MiG-19", "", "Shenyang licence-built MiG-19"),
    ("J-7",    "Chengdu",  "MiG-21", "", "Chengdu licence-built MiG-21F-13"),
    ("F-7",    "Chengdu",  "MiG-21", "", "the J-7's export designation"),
    ("Z-5",    "Harbin",   "Mi-4",   "", "Harbin licence-built Mi-4"),
    ("Ajeet",  "", "Gnat",  "", "HAL's developed Gnat for India"),
    ("Impala", "", "MB-326", "", "Atlas-built MB-326 for South Africa"),
    ("Dakota", "Douglas", "C-47", "", "the RAF's name for the C-47. Scoped: Piper also sells a\n     # PA-28 Dakota, and nothing in a bare model string separates them"),
    ("R4D",    "", "C-47",  "", "US Navy designation for the C-47"),

    # ── Export designations: same helicopter, different customer. ──
    ("Mi-17",  "", "Mi-8",  "", "export designation of the Mi-8MT"),
    ("Mi-171", "", "Mi-8",  "", "Ulan-Ude built Mi-8/17"),
    ("Mi-25",  "", "Mi-24", "", "export Mi-24D"),
    ("Mi-35",  "", "Mi-24", "", "export Mi-24V"),
    ("Su-17",  "", "Su-22", "", "Soviet-service designation of the swing-wing Fitter"),
    ("Su-20",  "", "Su-22", "", "export designation of the Su-17"),

    # ── One aeroplane, two marketing names. ──
    ("DH.100", "", "Vampire", "", "de Havilland's own number for the Vampire"),
    ("DH.115", "", "Vampire", "", "the Vampire Trainer"),
    ("Me 109", "", "Bf 109",  "", "the wartime-Allied spelling of the Bf 109"),
    ("Kittyhawk", "Curtiss", "P-40", "", "Commonwealth name for the P-40D and later"),
    ("Tomahawk",  "Curtiss", "P-40", "", "Commonwealth name for the early P-40. Scoped: the\n     # Piper PA-38 Tomahawk is a trainer, and would otherwise inherit this"),
    ("L-100",  "Lockheed", "C-130", "", "the civil Hercules"),

    # ── Bell's commercial numbers for the Huey. Bare numbers, so every one
    # of these is scoped: unscoped "204" would land the UH-1 write-up on
    # anything in the collection spelled 204. ──
    ("204", "Bell", "UH-1", "", "Bell's commercial number for the UH-1A/B"),
    ("205", "Bell", "UH-1", "", "Bell's commercial number for the UH-1D/H"),
    ("214", "Bell", "UH-1", "", "Bell's enlarged single-engine Huey"),
    ("HU-1", "", "UH-1", "", "the Huey's original designation, and where the nickname came from"),

    # ── Batch families 01 (Sept 2026). Each of these designations was near
    # the top of the coverage worklist in its own right, and each is another
    # name for the aeroplane written alongside it. See
    # data/aircraft_types/BATCH_FAMILIES_01_NOTES.md. ──

    # Beech Model 18. The AT-11's glazed bombardier nose and bomb bay make it
    # look unlike a C-45, but it is the same airframe and the write-up says so.
    ("AT-11",     "", "C-45", "", "the Kansan bombing and navigation trainer"),
    ("Expeditor", "", "C-45", "", "the C-45's name, recorded as the model"),
    ("SNB",       "", "C-45", "", "US Navy designation for the Model 18"),
    # Scoped because "Model 18" is also the Lockheed Lodestar, and there are
    # 6 of those in the collection to 5 Beeches. "Beech" prefix-matches both
    # "Beechcraft" and "Beech Aircraft".
    ("Model 18",  "Beech", "C-45", "", "the civil designation of the C-45"),

    # Stearman Kaydet. One aeroplane, Army and Navy designations, differing
    # mainly in engine. Left unscoped on purpose: Boeing, Boeing-Stearman and
    # Stearman all appear in the data for the same aircraft.
    ("N2S",   "", "PT-17", "", "US Navy designation for the Kaydet"),
    ("PT-13", "", "PT-17", "", "the Lycoming-engined Kaydet"),

    ("Chipmunk", "", "DHC-1", "", "the DHC-1's name, recorded as the model"),

    # Sikorsky S-55. The Westland Whirlwind is the largest group of the six
    # and is the British licence-built S-55, re-engined to a turbine in the
    # later marks -- the write-up covers that explicitly.
    ("Whirlwind", "", "H-19", "", "Westland's licence-built S-55"),
    ("S-55",  "Sikorsky", "H-19", "", "Sikorsky's own number for the H-19"),
    ("UH-19", "", "H-19", "", "the 1962 redesignation"),
    ("HO4S",  "", "H-19", "", "US Navy designation for the S-55"),
    ("WS-55", "", "H-19", "", "Westland's own number for the Whirlwind"),
    ("HRS",   "", "H-19", "", "US Marine Corps designation for the S-55"),

    # Bell 206. Two scoped rows for one designation: the unique key is
    # (match_key, scope), so Bell and Agusta-Bell can each have their own,
    # and "Agusta-Bell" does not prefix-match "Bell". Unscoped "206" would
    # take in 5 Cessna 206s and 2 Beagle 206s.
    ("206", "Bell",        "OH-58", "", "the civil JetRanger"),
    ("206", "Agusta-Bell", "OH-58", "", "Agusta's licence-built JetRanger"),

    # Sea King. Sikorsky designed it, Westland built most of the ones in
    # this collection.
    ("SH-3", "", "Sea King", "", "the US Navy Sea King"),
    ("S-61", "", "Sea King", "", "Sikorsky's own number for the Sea King"),
    # ── Famous types 01 (Nov 2026). ──
    ("FG-1",   "", "F4U",     "", "Goodyear-built Corsair, same airframe"),
    ("AV-8A",  "", "Harrier", "", "US Marine Corps first-generation Harrier, bought from Hawker Siddeley"),
    ("AV-8C",  "", "Harrier", "", "upgraded AV-8A"),
    ("AV-8S",  "", "Harrier", "", "Spanish Navy Matador, an AV-8A export"),
    ("CF-188", "", "F/A-18",  "", "Canada's Hornet, with the naval features kept"),
    ("Chinook","", "CH-47",   "", "the CH-47's name, recorded as the model (RAF HC.1/HC.4)"),
    ("T-41A",  "", "172",     "Cessna", "the T-41A Mescalero is an off-the-shelf 172"),
    ("NB-52",  "", "B-52",    "", "B-52 test carrier, same airframe"),

    # ── Alias gaps (Nov 2026): names recorded as the model for types that
    # were already written. No new text; each row only widens what an
    # existing write-up answers to. See BATCH_02_NOTES.md. ──
    ("Tiger Moth", "", "DH.82",    "", "the DH.82's name, recorded as the model"),
    ("Sabre",      "", "F-86",     "", "Canadair and Commonwealth Sabres recorded by name"),
    # Scoped: one "Phantom" row is a Phantom Aeronautics ultralight.
    ("Phantom",    "McDonnell", "F-4", "", "the F-4's name, recorded as the model"),
    ("DH.98",      "", "Mosquito", "", "de Havilland's own number for the Mosquito"),
    # Same precedent as TF-104 and AT-33: the two-seat trainer of a written type.
    ("TA-4",       "", "A-4",      "", "the two-seat Skyhawk trainer"),
    ("UC-45",      "", "C-45",     "", "the utility-transport designation of the Model 18"),
    ("TB-25",      "", "B-25",     "", "Mitchells converted to pilot trainers"),

    # ── Batch 02 (Nov 2026): other names of the types written in that batch. ──
    ("CF-101",   "", "F-101",  "", "Canada's F-101B/F Voodoo"),
    ("RF-101",   "", "F-101",  "", "the reconnaissance Voodoo"),
    ("TF-102",   "", "F-102",  "", "the two-seat Delta Dagger trainer"),
    ("F8U",      "", "F-8",    "Vought|LTV", "the Crusader's pre-1962 Navy designation"),
    # LTV-built Crusaders are reached by the type's own scope, "Vought|LTV".
    # An alias cannot do it: it must also satisfy the target's scope.
    # The Invader was the B-26 from 1948 to 1966. Scoped to Douglas: the
    # Martin B-26 Marauder is a different aircraft (6 rows).
    ("B-26",     "Douglas", "A-26", "", "the Invader's 1948-1966 designation"),
    ("Saab 35",  "", "J 35",   "", "the Draken recorded by its company number"),
    # Scoped: unscoped "35" is also the Beech Bonanza and a Porterfield.
    ("35",       "Saab", "J 35", "", "the Draken recorded as a bare number"),
    ("Draken",   "", "J 35",   "", "the J 35's name, recorded as the model"),
    ("CL-41",    "", "CT-114", "", "Canadair's own number for the Tutor"),
    ("AAC.1",    "", "Ju 52",  "", "Amiot-built Ju 52/3m for France"),
    ("Canso",    "", "PBY",    "", "Canadian Vickers-built Catalina"),
    ("OA-10",    "", "PBY",    "", "USAAF designation for the Catalina"),
    ("A-24",     "", "SBD",    "", "USAAF designation for the Dauntless"),
    # Same precedent as PT-13 -> PT-17: one airframe, a different engine.
    ("FM-2",     "", "F4F",    "", "General Motors-built Wildcat"),
    ("DH.106",   "", "Comet",  "", "de Havilland's own number for the Comet"),
    ("DC-4",     "", "C-54",   "", "the civil Skymaster"),
    ("R5D",      "", "C-54",   "", "US Navy designation for the C-54"),
    ("C-135",    "", "KC-135", "", "the transport C-135, same airframe"),
    # Scoped: one EC-135 row is a Eurocopter helicopter.
    ("EC-135",   "Boeing", "KC-135", "", "airborne command post conversion"),
    ("FB-111",   "", "F-111",  "", "Strategic Air Command's F-111"),
    ("EF-111",   "", "F-111",  "", "the Raven, converted from F-111As"),

    # ── Swedish Air Force designations of imported types (Dec 2026 top-ups). ──
    ("Tp 45",    "", "C-45",   "", "Swedish Air Force designation for the Beech 18"),
    # Scoped: "S 31" is a short string, and only a Supermarine should match.
    ("S 31",     "Supermarine", "Spitfire", "", "Swedish Air Force designation for the Spitfire PR Mk XIX"),
]

# Real relationships that are NOT the same aeroplane. Each of these would
# buy coverage and each would put a subtly wrong write-up on a real page,
# so they stay out until someone writes them a record of their own. Listed
# rather than deleted so the next person does not have to re-derive why.
JUDGEMENT = [
    ("212",       "UH-1",     "twin-engine (UH-1N). Same lineage, different powerplant and "
                              "performance — the spec block would be wrong on every page"),
    ("MiG-27",    "MiG-23",   "dedicated ground-attack derivative: different nose, engine "
                              "intakes and undercarriage. 56 airframes, and all of them "
                              "deserve their own text"),
    ("B-57",      "Canberra", "Martin rebuilt the Canberra around a new fuselage and cockpit"),
    ("Mirage 5",  "Mirage III", "simplified ground-attack model — same airframe, different "
                              "aircraft to describe. 39 airframes, worth its own record"),
    ("Li-2",      "C-47",     "Soviet licence-built DC-3 with different engines, and enough "
                              "changes that Lisunov is credited as the designer"),
    ("Seafire",   "Spitfire", "navalised: folding wings, arrestor hook, strengthened airframe"),
    ("Strikemaster", "Jet Provost", "armed development, different engine and role"),
    ("HA-1112",   "Bf 109",   "the Spanish Buchón — Merlin-engined, and visibly a different "
                              "aeroplane"),
    ("Avia S-199","Bf 109",   "Jumo bomber engine and paddle prop; a notoriously different "
                              "machine to fly"),
    ("CS2F",      "S-2",      "de Havilland Canada built; the Grumman S-2 record is scoped "
                              "to Grumman, so this needs its own record rather than an alias"),
    ("F-6",       "P-51",     "the recon Mustang — but F-6 is also the export Shenyang J-6, "
                              "and nothing in the data separates them"),
    ("Fennec",    "T-28",     "the Sud Aviation T-28 — but 'Fennec' is also the Eurocopter "
                              "AS550, which is a helicopter"),
    ("AV-8B",     "Harrier",  "the McDonnell Douglas/BAe Harrier II: new wing, fuselage and "
                              "cockpit. Wants its own record, as do Harrier GR.5/7/9"),
    ("T-41B/C/D", "172",      "R172 airframe with a 210 hp engine and constant-speed prop, so "
                              "the 172 spec block does not describe it"),
    ("PB4Y",      "B-24",     "PB4Y-1 was a Liberator but PB4Y-2 is the single-fin Privateer, "
                              "and the string covers both"),
    ("A-12/YF-12","SR-71",    "Lockheed's predecessors, different crew and role"),
    ("P.1127",    "Harrier",  "the prototype; the Kestrel and the Harrier came after"),
    ("TR-1",      "U-2",      "safe as a U-2 alias, but 'Trident' rows share the string"),
    ("Fury",      "Sea Fury", "the 1930s Hawker Fury biplane, a different aircraft"),
    ("Martlet",   "F4F",      "the only row is a 'Southern Martlet', a 1930s British light "
                              "aircraft, not the Fleet Air Arm Wildcat"),
    ("Mystère IV", "Mystere IV", "not an alias question: 14 rows each under the accented "
                              "and plain spelling, a data pass should pick one"),
]

import csv
H = "manufacturer,model,variant,tail_number,construction_number,operator_country,model_name,aircraft_name,aircraft_type,wing_type,military_civilian,role_type,year_built,description,aliases,museum_name,display_status,completeness,is_replica".split(',')
R = []


def a(mus, mf, mo, va='', tail='', cn='', oc='', mn='', an='', at='fixed_wing', wt='monoplane', mc='military',
      rt='fighter', year_built='', desc='', al='', st='on_display', comp='complete', rep='false'):
    if at != 'fixed_wing':
        wt = ''
    R.append(dict(zip(H, [mf, mo, va, tail, cn, oc, mn, an, at, wt, mc, rt, year_built, desc, al, mus, st, comp, rep])))


K = 'Kent Battle of Britain Museum'
for n in (1, 2, 3):
    a(K, 'Hawker', 'Hurricane', 'Mk I', mn='Hurricane', desc=f"Full-size replica Hurricane in No. 32 Squadron markings, one of three gate guardians on the museum grounds ({n} of 3).", rep='true')
a(K, 'Supermarine', 'Spitfire', 'Mk IX', mn='Spitfire', desc="Full-size replica Spitfire IX in D-Day colours, marked MK356, on a Queen Mary trailer in the car park.", al='MK356', rep='true')
a(K, 'Supermarine', 'Spitfire', 'Mk Ia', mn='Spitfire', desc="Full-size static replica Spitfire Ia marked R6595, coded DW-O.", al='R6595; DW-O', rep='true')
a(K, 'Supermarine', 'Type 300', mn='Spitfire prototype', desc="Wooden full-size replica of the Spitfire prototype K5054, in the Stuart Buttle hangar.", al='K5054; Spitfire', rep='true')
a(K, 'Boulton Paul', 'Defiant', mn='Defiant', desc="Full-size replica Defiant in the Stuart Buttle hangar.", rep='true')
a(K, 'Miles', 'Magister', mn='Magister', rt='trainer', desc="An original Miles Magister trainer in the Stuart Buttle hangar; the museum gives no serial.")
a(K, 'Westland', 'Whirlwind', mn='Whirlwind', st='under_restoration', desc="The museum's ongoing reconstruction of a Westland Whirlwind twin-engined fighter, in the Stuart Buttle hangar; how much is original is not stated.")
for n in (1, 2, 3):
    a(K, 'Messerschmitt', 'Bf 109', 'E', mn='Emil', desc=f"Full-size Bf 109E replica rebuilt from the cockpit forward to true shape with original parts, in the Dowding hangar ({n} of 3).", al='Bf109E; Me 109', rep='true')
a(K, 'Schneider', 'Grunau Baby', mc='civilian', rt='private', desc="A Grunau Baby glider in the Dowding hangar.")
a(K, 'Fokker', 'Dr.I', wt='triplane', mn='Dreidecker', desc="Film replica Fokker triplane from the film Flyboys, in the Dowding hangar.", al='Dr.1; Triplane', rep='true')
a(K, 'Gotha', 'G.V', rt='bomber', wt='biplane', desc="Replica Gotha bomber fuselage built as a film prop; fuselage only.", comp='fuselage', rep='true')
a(K, 'Junkers', 'Ju 87', 'B', mn='Stuka', rt='ground_attack', desc="A large rear-fuselage section of a Ju 87B Stuka recovered as wreckage, with a wheel spat from a second aircraft.", comp='section')
a('Aviation Heritage Park', 'Republic', 'F-105', 'F', mn='Thunderchief', st='under_restoration', desc="A two-seat F-105F Thunderchief allocated to the park and under restoration (the 'F-105 Alive' project).", al='F105F; Thud')
a('Minnesota Military and Veterans Museum', 'Schweizer', 'TG-3', 'A', rt='trainer', desc="A WWII two-seat training glider recovered from a hangar in Henning, Minnesota, donated in 2021, restored by volunteers and hung above the WWII gallery.", al='TG3A; SGS 2-12')
a('Musee Spitfire -- Florennes', 'Supermarine', 'Spitfire', 'Mk XIV', tail='RM921', oc='BE', mn='Spitfire', desc="Centrepiece of the Spitfire memorial at Florennes. It flew with the Belgian 2nd Wing, stood outside Wing headquarters for years, and was restored by volunteers over about 12,000 hours.", al='Spitfire XIV')
a('Musee Spitfire -- Florennes', 'Supermarine', 'Spitfire', 'Mk XIV', tail='RM747', oc='BE', mn='Spitfire', st='under_restoration', desc="A second Spitfire XIV, the subject of the museum's restoration project.", al='Spitfire XIV')
a('Muzeum im. Orła Białego -- Skarżysko-Kamienna', 'WSK PZL-Mielec', 'Lim-2', 'R', oc='PL', rt='recon', desc="A reconnaissance Lim-2R, the Polish licence-built MiG-15bis variant, in the museum's outdoor display.", al='Lim2R; MiG-15bis')
a('Armstrong Flight Research Center', 'Northrop', 'HL-10', rt='test', mc='civilian', desc="The HL-10 wingless lifting body, flown by NASA from 1966 to 1970, displayed at NASA Armstrong.", al='NASA 804; HL10')
a('Warbirds Museum at Driggs-Reed Memorial Airport', 'North American', 'T-28', mn='Trojan', rt='trainer', desc="A T-28 Trojan named in the museum's collection list; variant and serial not given.", al='T28')
a('Imperial War Museum London', 'Yokosuka', 'MXY7', va='Model 11', cn='1100', oc='JP', mn='Ohka', rt='ground_attack', desc="A Model 11 Ohka rocket-powered suicide aircraft suspended above the IWM London atrium; its identity, c/n 1100, was found during conservation.", al='Ohka; Baka')
a('Sywell Aviation Museum', 'North American', 'Harvard', mn='Harvard', rt='trainer', desc="A Harvard cockpit section in the RAF hall; the museum gives no serial.", comp='cockpit')
a('Ballarat Aviation Museum', 'Government Aircraft Factories', 'Turana', oc='AU', rt='drone', desc="A GAF Turana target drone, listed among the museum's highlights.")
B = 'Museum of Berkshire Aviation'
a(B, 'Handley Page', 'HPR.7 Herald', '100', tail='G-APWA', oc='GB', mc='civilian', rt='commercial_transport', mn='Dart Herald', desc="The first production Herald, moved from Southend in 1993 and restored over some 14,000 man-hours.")
a(B, 'Miles', 'M.60 Marathon', tail='G-AMGW', oc='GB', mc='civilian', rt='commercial_transport', desc="Fuselage of Marathon G-AMGW, scrapped at Burnaston in February 1965, restored as a Derby Airways cabin interior.", al='HPR.1', comp='fuselage')
a(B, 'Broburn', 'Wanderlust', tail='BAPC.233', oc='GB', mc='civilian', rt='private', desc="A 1946-47 single-seat sailplane designed by two Miles employees at Woodley; it returned to Woodley in 1993.")
a(B, 'EON', 'Primary', 'Mk.1', tail='BGA 589', oc='GB', mc='civilian', rt='trainer', desc="An EON Primary glider, last flown in May 1950 and stored at Farnborough before being donated.", al='G-ALMN; BG 589')
a(B, 'Slingsby', 'Olympia 465', oc='GB', mc='civilian', rt='private', desc="One of two Olympia 465 gliders built for the 1965 World Championships, suspended from the roof of the Bob Brown Hall.")
a(B, 'M.L. Aviation', 'Utility', tail='XK781', oc='GB', st='under_restoration', rt='utility', desc="An ML Utility inflatable-wing aircraft, acquired in 2026 as a long-term restoration project.")
a(B, 'M.L. Aviation', 'Sprite', oc='GB', at='rotary_wing', rt='drone', desc="A Sprite coaxial-rotor surveillance UAV.")
a('Gotlands Försvarsmuseum', 'Antonov', 'An-2', oc='SU', mn='Colt', rt='transport', wt='biplane', desc="The An-2 in which Soviet pilot Roman Svistonov defected to Gotland in 1987, shown in its own hangar (building 7).", al='CCCP-70501')
a('Gotlands Försvarsmuseum', 'Saab', 'Sk 60', oc='SE', rt='trainer', desc="A Saab 105 (Sk 60) trainer, named in the museum's 2025 guide.", al='Saab 105; Sk60')
a('New York Hall of Science Rocket Park -- Queens', 'McDonnell', 'Mercury', at='spacecraft', mc='civilian', rt='space', desc="Mercury spacecraft No. 1, used for the 1960 beach-abort test, shown indoors at the Hall of Science.", al='Spacecraft No. 1; Beach Abort')
a('Westfield Aviation Museum', 'Piper', 'PA-12', mn='Super Cruiser', mc='civilian', rt='private', st='under_restoration', desc="The museum's own PA-12 Super Cruiser, in maintenance ahead of the 2027 flying season.", al='PA12')
W = 'Wings of the North Air Museum'
a(W, 'Boeing-Stearman', 'N2S', '1', tail='3347', cn='75-1124', mn='Kaydet', rt='trainer', wt='biplane', desc="The N2S-1 in which George H. W. Bush trained at NAS Minneapolis in 1943; restored by AirCorps Aviation in 2015 and on loan to the museum.", al='N50061; BuNo 3347; N2S-1')
a(W, 'Warner Bros.', 'Ryan NYP', mn='Spirit of St. Louis', mc='civilian', rt='other', desc="A non-flying 1956 sound-stage mock-up from the film The Spirit of St. Louis, formerly hung in the MSP Lindbergh Terminal and donated by the Metropolitan Airports Commission.", rep='true')
a('Mid America Museum of Aviation and Transportation', 'Boeing', '727', '100', mc='civilian', rt='commercial_transport', st='under_restoration', desc="A 727-100 forward fuselage and cockpit with a first-class seating display, privately owned and under restoration.", comp='cockpit')
M = 'Museo Nazionale della Scienza e della Tecnologia Leonardo da Vinci -- Milano'
a(M, 'Blériot', 'XI', mc='civilian', rt='private', desc="A pre-1966 Blériot XI replica with a 50 hp Gnome engine (inv. IGB-7555), in the aeronaval pavilion.", rep='true')
a(M, 'Cierva', 'C.30A', tail='I-CIER', oc='IT', at='rotary_wing', mc='civilian', rt='private', year_built='1936', desc="A 1936 Cierva C.30A autogiro (inv. IGB-7561), in the aeronaval pavilion.")
a(M, 'de Havilland', 'DH.80A', tail='I-FOGL', oc='IT', mn='Puss Moth', mc='civilian', rt='private', year_built='1931', desc="A 1931 Puss Moth once owned by Antonio Foglia (inv. IGB-7557), in the aeronaval pavilion.")
a(M, 'Ambrosini', 'Super S.7', tail='I-PAIN', oc='IT', mc='civilian', rt='private', year_built='1951', desc="The 1951 Super S.7 in which A. G. Ferrari set a 1953 world speed record (inv. IGB-8359), in the aeronaval pavilion.")
a(M, 'Fiat', 'G.91', 'R/1B', tail='MM6624', cn='224', oc='IT', rt='recon', desc="An ex-2° Stormo (Treviso) G.91R/1B, code 2-20 (inv. IGB-9140), in the museum's outdoor area.", al='2-20; G91R')
a(M, 'Magni', 'PM.3/4', mn='Vale', oc='IT', mc='civilian', rt='private', year_built='1937', desc="A 1937 Magni Vale (inv. IGB-6828), in the aeronaval pavilion.")
a(M, 'Agusta', 'A109', tail='MM81203', oc='IT', at='rotary_wing', rt='utility', year_built='1985', desc="A 1985 Guardia di Finanza A109, 'Volpe 126' (inv. D-979), in the aeronaval pavilion.", al='Volpe 126')
a(M, 'Ricci', 'R.6', oc='IT', wt='triplane', mc='civilian', rt='experimental', desc="A full-size reconstruction of the 1918 Ricci R.6 triplane, built by the museum in 1967 with some original parts (inv. IGB-9808).", rep='true')
a(M, 'Műegyetemi Sportrepülő Egyesület', 'M.24', tail='I-TITI', oc='HU', mc='civilian', rt='private', st='in_storage', desc="A 1930s Hungarian M.24 (inv. IGB-7556), held in the museum's store.")
a(M, 'Pasotti', 'F.9', mn='Sparviero', oc='IT', mc='civilian', rt='private', year_built='1956', st='in_storage', desc="A 1956 Pasotti F.9 Sparviero (inv. IGB-8123), held in store.")
a(M, 'Nardi', 'FN.333', oc='IT', mc='civilian', rt='private', year_built='1952', st='in_storage', desc="A 1952 Nardi FN.333 amphibian (inv. IGB-6968), held in store.", al='Riviera')
a(M, 'SAIMAN', '202M', tail='I-CUPI', oc='IT', mc='civilian', rt='private', year_built='1943', st='in_storage', desc="A 1943 SAIMAN 202M (inv. IGB-8348), held in store.")
a(M, 'SIAI-Marchetti', 'SM.102', tail='I-GION', oc='IT', mc='civilian', rt='transport', year_built='1949', st='in_storage', desc="A 1949 SM.102 light twin (inv. IGB-8103), held in store.")
a(M, 'Zögling', 'primary glider', mc='civilian', rt='private', st='in_storage', desc="A postwar homebuilt twin-boom derivative of the Zögling primary glider, never registered (inv. IGB-8415), held in store.")
a(M, 'Morelli', 'M-100', 'S', tail='I-FCPV', oc='IT', mc='civilian', rt='private', st='in_storage', desc="An M-100S glider (inv. IGB-8716), held in store.")
a('Boron Aerospace Museum', 'Saab', '35', mn='Draken', desc="A real J 35 Draken nose section converted to a flight simulator, ex the Mojave Danish pilot school.", comp='cockpit', al='J 35; Draken simulator')
a('Air and Military Museum of the Ozarks', 'Radioplane', 'OQ-2', 'A', rt='drone', desc="A 1942 OQ-2A target drone (RP-5A; Navy TDD-1), with its own page on the museum's site.", al='RP-5A; TDD-1')
S = 'US Space and Rocket Center'
a(S, 'Northrop', 'T-38', mn='Talon', rt='trainer', desc="A T-38 Talon near Space Shuttle Park, labelled on the museum's 2026 campus map.")
a(S, 'Grumman', 'Gulfstream II', mn='Shuttle Training Aircraft', mc='civilian', rt='trainer', desc="NASA 946, a Gulfstream II modified as a Shuttle Training Aircraft, beside Shuttle Park (2026 campus map).", al='NASA 946; N946NA; STA')
a(S, 'Boeing', 'CH-47', mn='Chinook', at='rotary_wing', rt='transport', desc="A CH-47 Chinook in the Military Park area, labelled on the 2026 campus map.")
a(S, 'McDonnell Douglas', 'Skylab', mn='Orbital Workshop trainer', at='spacecraft', mc='civilian', rt='space', desc="The Skylab Orbital Workshop trainer, one of the museum's notable artifacts, in the Davidson Center.")
a(S, 'Grumman', 'Lunar Module', at='spacecraft', mc='civilian', rt='space', desc="A Lunar Module in the Davidson Center (2026 campus map); whether it is a test article or a mock-up is not stated.", al='LM; LEM')
a(S, 'Boeing', 'Saturn V', mn='Saturn V replica', at='missile_rocket', mc='civilian', rt='space', desc="The full-size vertical Saturn V replica outside the Davidson Center.", rep='true')
a(S, 'Chrysler', 'Mercury-Redstone', at='missile_rocket', mc='civilian', rt='space', desc="A Mercury-Redstone launch vehicle in Rocket Park.")
a(S, 'Army Ballistic Missile Agency', 'Jupiter-C', at='missile_rocket', mc='military', rt='space', desc="A Jupiter-C launch vehicle in Rocket Park.")
a(S, 'Army Ballistic Missile Agency', 'Juno II', at='missile_rocket', mc='military', rt='space', desc="A Juno II launch vehicle in Rocket Park.")
a(S, 'Boeing', 'SLS Core Stage', mn='Pathfinder', at='missile_rocket', mc='civilian', rt='space', desc="A section of the SLS Core Stage Pathfinder test article in Rocket Park.", comp='section')
a('Grand Forks Air Force Base Air Park', 'Rockwell', 'B-1', 'B', mn='Lancer', rt='bomber', desc="A B-1B Lancer in Grand Forks AFB's Heritage Park (base page, 2023).", al='B1B')
a('Vance AFB Air Park', 'Fairchild Republic', 'A-10', mn='Thunderbolt II', rt='ground_attack', desc="An A-10 Thunderbolt II displayed at Vance AFB, by the softball fields.", al='Warthog')
with open('/home/claude/airplanefinder/data/missing_import_dec2026/missing_import_dec2026_aircraft.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=H)
    w.writeheader()
    w.writerows(R)
print(len(R))

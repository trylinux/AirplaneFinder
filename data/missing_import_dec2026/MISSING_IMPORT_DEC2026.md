# Missing-aircraft import — 2026-12-10

69 aircraft that museums list on their own live pages but the database lacked, drawn from the batch 20–22 and Chrome-pass candidate lists (129 candidates). Built by `build_missing_import.py` (one CSV per museum, `*_missing_dec2026_aircraft.csv`; already applied 2026-12-10); every row passes the app's `_validate_aircraft_row`, every `museum_name` matches a live record exactly, and no tail number clashes with an existing record.

**Import once only:** rows without a tail number are not de-duplicated by bulk_import.

## By museum

Kent Battle of Britain 17 (13 replicas, incl. Hurricanes, Spitfires, Defiant, three Bf 109Es; Magister; Whirlwind project; Grunau Baby; Ju 87B rear-fuselage section) · Milan Museo della Scienza 15 (catalogue items, 7 in store) · US Space & Rocket Center 10 (T-38, STA NASA 946, CH-47, Skylab trainer, LM, Saturn V replica, Mercury-Redstone, Jupiter-C, Juno II, SLS core-stage section) · Berkshire 7 · Spitfire Museum Florennes 2 (RM921, RM747) · Wings of the North 2 (N2S-1 BuNo 3347, film Spirit of St. Louis) · Gotland 2 (An-2 CCCP-70501, Sk 60) · Sywell Harvard cockpit · Aviation Heritage Park F-105F · Minnesota Military TG-3A · Skarżysko Lim-2R · NASA Armstrong HL-10 · Driggs T-28 · IWM London Ohka c/n 1100 · Ballarat Turana · NYSCI Mercury No. 1 · Westfield PA-12 · Mid America 727-100 cockpit · Boron Draken nose simulator · AMMO OQ-2A · Grand Forks B-1B · Vance A-10.

## Left out

- **Stored copies only:** Midland (12), Liberty Harvard IV, Vermont/Malmstrom AIR-2, Warluis V-1, Hickam half-scale P-40.
- **Already in the DB elsewhere (location wins):** Sywell Canberra WH887 is confirmed at South Yorkshire Aircraft Museum (1884).
- **Ilopango (7):** four of the page's serials are already at "Plaza de la Aviación -- Ilopango" (3145), so the page describes the plaza. 3144/3145 look like a split record → decision.
- **Scope held:** Cité de l'espace mock-ups (rovers, JWST mirror, Orion, LM cockpit, Astérix), Vulcain engine, Malkara missile, Link trainer, NJ glider (type unknown), Vintage Aero D.VIII (low confidence), PA-100 project, Musée Delta Caravelle (inside Orly), AMMO F-84F (off-site), TG Fursty G.91 cockpit and Do 27 (location held), Westfield's five privately owned tenants, fragments and dioramas (Kent Bf 109E wings and von Werra diorama, Milan Albatros parts), unidentified items, Kent's uncounted film replicas, WACO CG-4A (tour-stop title only), Lakehurst F/A-18 and Eastern Carolina TAV-8B (no first-party page read).

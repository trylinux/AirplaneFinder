# Belgrade Aeronautical Museum — website verification, Dec 2026

DB: museum 4727 "Muzej vazduhoplovstva -- Beograd", 210 aircraft
(63 on display, 142 in storage, 5 under restoration).

## The museum's website moved

`http://www.muzejvazduhoplovstva.org.rs/` (the URL on record) returns
"Could not connect: Access denied for user 'muzejvaz_db'" on every path, over
HTTP and HTTPS. The museum now publishes at
`https://www.muzejvazduhoplovstva.mod.gov.rs/eng` (Serbian Ministry of Defence).

## What the new site gives

No per-aircraft list — only collection totals:
- Airplanes and helicopters: 165. Highlights named: Saric No. 1 replica (1910),
  Nieuport 11 replica, Fizir FN, Fiat G.50 bis (only survivor).
- Gliders and light aircraft: 42 items — 28 gliders (8 on permanent display),
  5 light aircraft (all in the depot), 4 balloons, 5 drones (2 on display).
- Visits: "scheduled on weekdays from 8.00 to 15.00".

So individual airframes can't be confirmed from the museum's own site. The
DB's totals are consistent with the museum's: ~26 of the 210 records are the
glider collection (stored as fixed_wing/trainer, the project-wide convention),
4 are missiles, and the remaining ~180 airplanes/helicopters/drones against
the museum's 165 + 5 + 5.

## Status

The museum has been closed to general visitors for several years and
reconstruction was about to start in February 2026 (b92, 19 Feb 2026, via
Ex-Yu Aviation News). The Ministry of Defence plans to move some exhibits —
parts of the missile system, helicopters, and the Il-76, ATR 72 and 727 tail
sections — to the Bubanj Potok barracks. Not acted on yet: when those moves
are confirmed, the affected aircraft should be relinked, not just re-statused.

## Correction — `apply_corrections.py`

`muzej_vazduhoplovstva_beograd_corrections_dec2026.json`: museum record only —
website to the new MoD URL, access_type public -> appointment.

## Next look

The MoD site's photo gallery and the museum's Facebook page post individual
aircraft; a later pass could use them for identities. Wikipedia's Belgrade
article carries a full registration/serial table, but it is a third-party
list, which is what the DB was already built from.

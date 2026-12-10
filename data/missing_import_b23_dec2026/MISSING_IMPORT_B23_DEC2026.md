# Batch 23 missing-aircraft import — 2026-12-10

11 aircraft that museums name in their own live page text, from the 24 batch 23 candidates. One CSV per museum (`*_b23missing_dec2026_aircraft.csv`), built by `build_b23_missing_import.py`. Every museum name matches a live record exactly, no tail number clashes, and the full test suite passes (90,006).

**Import once only:** rows without a tail number are not de-duplicated.

| Museum | Aircraft |
|---|---|
| Greybull | P2V-7 Neptune |
| Stow Maries | Albatros D.Va continuation build G-WAHT; Sopwith Tabloid reproduction '168' |
| Thorpe Camp | Fairchild Argus (under restoration); Bloodhound missile |
| MHM Dresden | Alouette (audio-guide stop 147) |
| Pütnitz | SZD-30 Pirat glider |
| Laarbruch-Weeze | MQM-143 target drone |
| FNQ Mareeba | Robinson R22 (Rex Budd display) |
| WinNova Pori | Valmet L-70 Vinka VN-16 |
| Hindustan | Piper PA-34 Seneca training airframe |

**Left out (13):** photo-only (Pütnitz Ka-26, An-2 fuselage and unknown glider; Rügen Bo 105; Suffolk G-BAXX fuselage; Hindustan Alouette and airliner nose), stored copy only (Scotland Terrier G-ARSL, Tomahawk G-BGXB, Bulldog G-AXIG), and not catalogue airframes (Thorpe Camp Tornado simulator, FNQ unnamed cropduster, NASA Goddard Delta shroud).

import csv
H = "manufacturer,model,variant,tail_number,construction_number,operator_country,model_name,aircraft_name,aircraft_type,wing_type,military_civilian,role_type,year_built,description,aliases,museum_name,display_status,completeness,is_replica".split(',')
R = []


def a(mus, mf, mo, va='', tail='', cn='', oc='', mn='', an='', at='fixed_wing', wt='monoplane', mc='military',
      rt='fighter', year_built='', desc='', al='', st='on_display', comp='complete', rep='false'):
    if at != 'fixed_wing':
        wt = ''
    R.append(dict(zip(H, [mf, mo, va, tail, cn, oc, mn, an, at, wt, mc, rt, year_built, desc, al, mus, st, comp, rep])))


a('Museum of Flight and Aerial Firefighting -- Greybull', 'Lockheed', 'P2V', '7', mn='Neptune', rt='recon', desc="A P2V-7 Neptune maritime patrol aircraft later used as an air tanker, donated by Richard Camp of Lewes, Delaware and the Save a Neptune organization.", al='P2V7; P-2H; P2H; Neptune')
S = 'Stow Maries Great War Aerodrome'
a(S, 'Albatros', 'D.V', 'a', tail='G-WAHT', oc='GB', wt='biplane', desc="A flying Albatros D.Va continuation build of the WW1 Aviation Heritage Trust, shown in the hangar tours.", al='D.Va; DVa; Albatros D.Va')
a(S, 'Sopwith', 'Tabloid', wt='biplane', mc='civilian', rt='other', desc="A Sopwith Tabloid reproduction marked '168', shown in the hangar tours.", al='168', rep='true')
T = 'Thorpe Camp Visitor Centre'
a(T, 'Fairchild', 'Argus', mn='Argus', rt='utility', st='under_restoration', desc="A Fairchild Argus under construction in the workshop.", al='UC-61; UC61; Model 24')
a(T, 'Bristol', 'Bloodhound', at='missile_rocket', rt='surface_to_air', desc="A Bloodhound surface-to-air missile near the ticket office.")
a('Militärhistorisches Museum der Bundeswehr Dresden', 'Sud Aviation', 'Alouette', at='rotary_wing', rt='utility', desc="An Alouette light helicopter on the Dresden thematic route (audio-guide stop 147); variant not stated.")
a('Technik-Museum Pütnitz', 'SZD', 'SZD-30', mn='Pirat', mc='civilian', rt='private', desc="An SZD-30 Pirat glider hung from the roof of Halle 2.", al='SZD30; Pirat')
a('Royal Air Force Museum Laarbruch-Weeze', 'Continental', 'MQM-143', rt='drone', desc="A Continental MQM-143 target drone; the museum gives it its own page.", al='MQM143')
a('Far North Queensland Aviation Museum', 'Robinson', 'R22', at='rotary_wing', mc='civilian', rt='utility', desc="An R22 helicopter in the display on mustering pioneer Rex Budd.")
a('WinNova Aviation Training Airframes -- Pori', 'Valmet', 'L-70', tail='VN-16', oc='FI', mn='Vinka', rt='trainer', desc="A Valmet Vinka, VN-16, in WinNova's aircraft-maintenance training fleet.", al='L70; Vinka')
a('Hindustan Institute of Technology and Science Padur', 'Piper', 'PA-34', mn='Seneca', mc='civilian', rt='trainer', desc="A Piper Seneca training airframe in the Bay Range Hangar, named in the university's 2024-25 and 2026-27 handbooks.", al='PA34; Seneca')
import collections, re
g = collections.defaultdict(list)
for r in R: g[r['museum_name']].append(r)
import os
O = '/home/claude/airplanefinder/data/missing_import_b23_dec2026/'
os.makedirs(O, exist_ok=True)
slug = lambda s: re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:50]
for m, rs in g.items():
    with open(O + f"{slug(m)}_b23missing_dec2026_aircraft.csv", 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=H); w.writeheader(); w.writerows(rs)
print(len(R), len(g))

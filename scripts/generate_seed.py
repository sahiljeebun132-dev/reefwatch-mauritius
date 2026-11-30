#!/usr/bin/env python3
"""
Generates sql/03_seed_data.sql for ReefWatch Mauritius.

The data is synthetic but realistic: real Mauritian sites, local fish names,
seasonal patterns (summer bleaching in the south-east, sargassum on the east
coast, dumping near busy beaches and river mouths). All dates are written
relative to SYSTIMESTAMP so the dashboard always looks "live" whenever the
script is loaded.

Usage:  python3 scripts/generate_seed.py > sql/03_seed_data.sql
"""
import random

random.seed(2026)

# ---------------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------------
REPORT_TYPES = [
    # code, name, description, colour, icon, is_threat, order
    ("CORAL_BLEACHING", "Coral bleaching", "Pale or white coral, often after marine heatwaves.", "#F4A261", "fa-sun-o", "Y", 10),
    ("ILLEGAL_DUMPING", "Illegal dumping", "Waste, plastics or debris dumped on beaches, rivers or in the lagoon.", "#E63946", "fa-trash", "Y", 20),
    ("SARGASSUM", "Sargassum", "Seaweed (sargassum) washing up or rafting in the lagoon.", "#8AB17D", "fa-leaf", "Y", 30),
    ("POLLUTION", "Oil / water pollution", "Oil sheen, sewage, discoloured or foul-smelling water.", "#6D597A", "fa-tint", "Y", 40),
    ("FISH_CATCH", "Fish catch log", "Artisanal catch records, used to track fish stocks.", "#0077B6", "fa-ship", "N", 50),
]

# name, district, type, lat, lon, reef_ha, protected, notes
SITES = [
    ("Blue Bay Marine Park", "Grand Port", "MARINE_PARK", -20.4440, 57.7160, 353.0, "Y",
     "Ramsar site and marine park known for its shallow coral garden."),
    ("Pointe d'Esny", "Grand Port", "LAGOON", -20.4300, 57.7300, 210.0, "Y",
     "Wetland and lagoon near where the MV Wakashio ran aground in 2020."),
    ("Mahebourg Waterfront", "Grand Port", "LAGOON", -20.4060, 57.7050, 120.0, "N",
     "Busy fishing village lagoon, many artisanal fishers."),
    ("Ile aux Aigrettes", "Grand Port", "ISLET", -20.4200, 57.7320, 90.0, "Y",
     "Nature reserve islet inside the south-east lagoon."),
    ("Le Morne Lagoon", "Black River", "LAGOON", -20.4550, 57.3200, 280.0, "N",
     "UNESCO-listed peninsula with a wide lagoon, popular with kitesurfers."),
    ("Tamarin Bay", "Black River", "BEACH", -20.3250, 57.3720, 60.0, "N",
     "Bay with river mouth and dolphin-watching boats."),
    ("Flic en Flac", "Black River", "BEACH", -20.2750, 57.3660, 150.0, "N",
     "Long public beach with heavy weekend use."),
    ("Albion", "Black River", "REEF", -20.2120, 57.4010, 80.0, "N",
     "Near the Albion Fisheries Research Centre."),
    ("Balaclava Marine Park", "Pamplemousses", "MARINE_PARK", -20.0830, 57.5170, 485.0, "Y",
     "Marine park at Baie aux Tortues with river inflows."),
    ("Trou aux Biches", "Pamplemousses", "LAGOON", -20.0350, 57.5420, 140.0, "N",
     "Calm lagoon, snorkelling and diving hub."),
    ("Grand Baie", "Riviere du Rempart", "LAGOON", -20.0100, 57.5800, 190.0, "N",
     "Busiest tourist bay in the north with many boats."),
    ("Pereybere", "Riviere du Rempart", "BEACH", -19.9960, 57.5920, 40.0, "N",
     "Small public beach, heavy use."),
    ("Coin de Mire", "Riviere du Rempart", "ISLET", -19.9450, 57.6150, 220.0, "Y",
     "Offshore islet and dive site (Gunner's Quoin)."),
    ("Poste Lafayette", "Flacq", "BEACH", -20.1280, 57.7500, 70.0, "N",
     "Windy east coast beach where sargassum often lands."),
    ("Belle Mare", "Flacq", "LAGOON", -20.1900, 57.7720, 260.0, "N",
     "Long east coast lagoon with hotels and public beach."),
    ("Ile aux Cerfs", "Flacq", "ISLET", -20.2720, 57.8040, 300.0, "N",
     "Island in the Trou d'Eau Douce lagoon, very heavy boat traffic."),
    ("Trou d'Eau Douce", "Flacq", "LAGOON", -20.2400, 57.7850, 170.0, "N",
     "Fishing village and departure point for Ile aux Cerfs boats."),
]

FIRST_NAMES = ["Ravi", "Anjali", "Jean-Marc", "Priya", "Kevin", "Nadia", "Yash", "Marie-Claire",
               "Ashwin", "Shabnam", "Didier", "Kavita", "Ludovic", "Sanjana", "Bruno", "Aisha",
               "Vikash", "Elodie", "Imran", "Stephanie", "Rajesh", "Melanie", "Fabrice", "Pooja",
               "Ahmad", "Christelle", "Nitin", "Sarah", "Gilbert", "Divya"]
ROLES = ["FISHER", "DIVER", "BEACHGOER", "BEACHGOER", "DIVER", "FISHER", "NGO"]
VILLAGES = ["Mahebourg", "Blue Bay", "Le Morne", "Tamarin", "Flic en Flac", "Grand Baie",
            "Trou aux Biches", "Belle Mare", "Trou d'Eau Douce", "Curepipe", "Port Louis",
            "Quatre Bornes", "Rose Hill", "Albion", "Poste de Flacq"]

FISH = [("Cordonnier (rabbitfish)", 3, 18), ("Capitaine (spangled emperor)", 2, 12),
        ("Vieille rouge (grouper)", 1, 8), ("Ourite (octopus)", 1, 10),
        ("Babonne (snapper)", 2, 9), ("Dorade (mahi-mahi)", 4, 25),
        ("Mulet (mullet)", 2, 14), ("Sacrechien (job fish)", 2, 11)]

WASTE = ["Plastic bottles and bags", "Construction rubble", "Household rubbish bags",
         "Abandoned fishing nets", "Tyres", "Polystyrene food boxes", "Glass bottles", "Old boat parts"]

AGENCIES = {
    "ILLEGAL_DUMPING": ["Beach Authority", "District Council cleanup team", "Eco-Sud volunteers",
                        "Reef Conservation volunteers"],
    "SARGASSUM": ["Beach Authority", "District Council cleanup team"],
    "CORAL_BLEACHING": ["Albion Fisheries Research Centre", "Mauritius Marine Conservation Society",
                        "Reef Conservation"],
    "POLLUTION": ["National Coast Guard", "Ministry of Environment inspectors"],
}
ACTION_FOR = {"ILLEGAL_DUMPING": "CLEANUP", "SARGASSUM": "CLEANUP",
              "CORAL_BLEACHING": "SURVEY", "POLLUTION": "ENFORCEMENT"}

# Where each threat tends to happen (site index weights)
SITE_IDX = {s[0]: i + 1 for i, s in enumerate(SITES)}
HOT = {
    "CORAL_BLEACHING": {"Blue Bay Marine Park": 9, "Pointe d'Esny": 6, "Ile aux Aigrettes": 4,
                        "Le Morne Lagoon": 3, "Trou aux Biches": 3, "Coin de Mire": 2,
                        "Balaclava Marine Park": 2, "Belle Mare": 1, "Albion": 1},
    "ILLEGAL_DUMPING": {"Grand Baie": 6, "Flic en Flac": 6, "Pereybere": 4, "Tamarin Bay": 3,
                        "Mahebourg Waterfront": 4, "Albion": 3, "Trou d'Eau Douce": 2,
                        "Belle Mare": 2, "Balaclava Marine Park": 2},
    "SARGASSUM": {"Poste Lafayette": 7, "Belle Mare": 6, "Blue Bay Marine Park": 3,
                  "Pointe d'Esny": 3, "Ile aux Cerfs": 3, "Trou d'Eau Douce": 2},
    "POLLUTION": {"Grand Baie": 3, "Mahebourg Waterfront": 2, "Tamarin Bay": 2,
                  "Balaclava Marine Park": 2, "Ile aux Cerfs": 1},
    "FISH_CATCH": {"Mahebourg Waterfront": 6, "Trou d'Eau Douce": 5, "Le Morne Lagoon": 4,
                   "Tamarin Bay": 3, "Grand Baie": 2, "Albion": 2, "Pointe d'Esny": 2},
}
TYPE_WEIGHTS = {"CORAL_BLEACHING": 26, "ILLEGAL_DUMPING": 30, "SARGASSUM": 16,
                "POLLUTION": 6, "FISH_CATCH": 34}

DAYS = 120          # history window
N_REPORTS = 240


def q(s):
    """SQL string literal (or NULL)."""
    if s is None:
        return "NULL"
    return "'" + str(s).replace("'", "''") + "'"


def n(x):
    return "NULL" if x is None else repr(x)


def ago(hours):
    return f"SYSTIMESTAMP - NUMTODSINTERVAL({hours:.2f}, 'HOUR')"


def pick(weights):
    keys = list(weights)
    return random.choices(keys, weights=[weights[k] for k in keys])[0]


out = []
w = out.append

w("--------------------------------------------------------------------------------")
w("-- ReefWatch Mauritius : seed data (generated by scripts/generate_seed.py)")
w("-- Synthetic demo data at real Mauritian sites. Dates are relative to now,")
w("-- so the dashboard always shows the last 120 days. Run after 02_views.sql.")
w("--------------------------------------------------------------------------------")
w("SET DEFINE OFF")
w("")
w("DELETE FROM rw_actions;\nDELETE FROM rw_reports;\nDELETE FROM rw_reporters;\nDELETE FROM rw_sites;\nDELETE FROM rw_report_types;")
w("")
w("-- Report categories")
for t in REPORT_TYPES:
    w("INSERT INTO rw_report_types (type_code, type_name, description, map_colour, icon_css, is_threat, display_order) "
      f"VALUES ({q(t[0])}, {q(t[1])}, {q(t[2])}, {q(t[3])}, {q(t[4])}, {q(t[5])}, {t[6]});")
w("")
w("-- Monitored sites (approximate lagoon coordinates; reef areas are demo estimates)")
for i, s in enumerate(SITES, 1):
    w("INSERT INTO rw_sites (site_id, site_name, district, site_type, latitude, longitude, reef_area_ha, is_protected, notes) "
      f"VALUES ({i}, {q(s[0])}, {q(s[1])}, {q(s[2])}, {s[3]}, {s[4]}, {s[5]}, {q(s[6])}, {q(s[7])});")
w("")

# Reporters
w("-- Citizen reporters (fictional display names)")
reporters = []
used = set()
for i in range(1, 31):
    while True:
        name = f"{random.choice(FIRST_NAMES)} {random.choice('ABCDEFGHJKLMNPRSTV')}."
        if name not in used:
            used.add(name)
            break
    role = random.choice(ROLES)
    village = random.choice(VILLAGES)
    joined = random.randint(DAYS, DAYS + 200)
    reporters.append((i, role))
    w("INSERT INTO rw_reporters (reporter_id, display_name, reporter_role, home_village, joined_on) "
      f"VALUES ({i}, {q(name)}, {q(role)}, {q(village)}, TRUNC(SYSDATE) - {joined});")
# demo login account rows (match APEX users created in the deployment guide)
w("INSERT INTO rw_reporters (reporter_id, display_name, reporter_role, home_village, apex_username, joined_on) "
  "VALUES (31, 'Demo Citizen', 'BEACHGOER', 'Port Louis', 'DEMO_CITIZEN', TRUNC(SYSDATE) - 10);")
w("INSERT INTO rw_reporters (reporter_id, display_name, reporter_role, home_village, apex_username, joined_on) "
  "VALUES (32, 'Ministry Officer', 'OFFICER', 'Port Louis', 'DEMO_OFFICER', TRUNC(SYSDATE) - 10);")
w("")

by_role = {}
for rid, role in reporters:
    by_role.setdefault(role, []).append(rid)


def reporter_for(type_code):
    if type_code == "FISH_CATCH":
        return random.choice(by_role.get("FISHER", [1]))
    if type_code == "CORAL_BLEACHING":
        return random.choice(by_role.get("DIVER", []) + by_role.get("NGO", []) or [1])
    return random.choice([r for r, _ in reporters])


TITLES = {
    "CORAL_BLEACHING": ["Pale branching coral on the reef flat", "White patches on table corals",
                        "Bleached staghorn coral", "Coral garden losing colour", "Bleaching after hot week"],
    "ILLEGAL_DUMPING": ["Rubbish dumped near the car park", "Bags of waste behind the beach",
                        "Debris washed down the river mouth", "Rubble tipped by the road", "Nets left on the sand"],
    "SARGASSUM": ["Sargassum piling up on the beach", "Thick seaweed mat in the lagoon",
                  "Seaweed rotting at high tide line", "Sargassum rafts drifting in"],
    "POLLUTION": ["Oily sheen near the jetty", "Brown discoloured water", "Smell of sewage near outflow",
                  "Fuel leak from a moored boat"],
    "FISH_CATCH": ["Morning catch", "Evening catch", "Lagoon line fishing", "Basket trap haul", "Outer reef catch"],
}

DESC = {
    "CORAL_BLEACHING": "Snorkelled about {d} m out. Roughly {p}% of the corals I saw were pale or white. Water felt very warm ({t} C on my dive computer).",
    "ILLEGAL_DUMPING": "{wk} left at the top of the beach. About {b} bags worth. Some of it is already blowing into the water.",
    "SARGASSUM": "Sargassum cover is {c} along roughly {m} m of shoreline. Strong smell, swimmers avoiding the area.",
    "POLLUTION": "Noticed this around {h}. Spread over an area roughly {m} m wide. Fish seem to be avoiding it.",
    "FISH_CATCH": "{kg} kg of {sp}. Fished inside the lagoon with line and basket traps.",
}

reports = []
actions = []
for rid in range(1, N_REPORTS + 1):
    tc = pick(TYPE_WEIGHTS)
    site_name = pick(HOT[tc])
    sidx = SITE_IDX[site_name]
    s = SITES[sidx - 1]
    # bleaching ramps up in the most recent 6 weeks (start of the hot season)
    if tc == "CORAL_BLEACHING":
        hours = random.triangular(0, DAYS * 24, 10 * 24)
    else:
        hours = random.uniform(1, DAYS * 24)
    lat = round(s[3] + random.uniform(-0.006, 0.006), 6)
    lon = round(s[4] + random.uniform(-0.006, 0.006), 6)
    reporter = reporter_for(tc)
    title = random.choice(TITLES[tc])
    bleach = temp = sarg = waste = species = catch = None
    if tc == "CORAL_BLEACHING":
        bleach = int(min(95, max(5, random.gauss(55 if hours < 30 * 24 else 30, 18))))
        temp = round(random.uniform(29.0, 31.4) if hours < 40 * 24 else random.uniform(27.2, 29.2), 1)
        severity = 5 if bleach > 70 else 4 if bleach > 50 else 3 if bleach > 30 else 2
        desc = DESC[tc].format(d=random.randint(20, 150), p=bleach, t=temp)
    elif tc == "ILLEGAL_DUMPING":
        waste = random.choice(WASTE)
        severity = random.choices([2, 3, 4, 5], [2, 4, 3, 1])[0]
        desc = DESC[tc].format(wk=waste, b=random.randint(2, 30))
    elif tc == "SARGASSUM":
        sarg = random.choices(["LOW", "MEDIUM", "HIGH"], [3, 4, 3])[0]
        severity = {"LOW": 2, "MEDIUM": 3, "HIGH": 4}[sarg]
        desc = DESC[tc].format(c=sarg.lower(), m=random.choice([50, 100, 200, 400]))
    elif tc == "POLLUTION":
        severity = random.choices([3, 4, 5], [3, 3, 2])[0]
        desc = DESC[tc].format(h=random.choice(["6am", "8am", "noon", "4pm", "sunset"]), m=random.choice([5, 10, 30, 80]))
    else:
        sp, lo, hi = random.choice(FISH)
        species = sp
        catch = round(random.uniform(lo, hi), 1)
        severity = 1
        desc = DESC[tc].format(kg=catch, sp=sp)

    # workflow status; older threats are more likely to be resolved
    status = "NEW"
    verified_h = resolved_h = None
    if tc == "FISH_CATCH":
        status = "VERIFIED" if random.random() < 0.7 else "NEW"
        if status == "VERIFIED":
            verified_h = max(0.5, hours - random.uniform(1, 24))
    else:
        age_days = hours / 24
        p_res = 0.85 if age_days > 21 else 0.55 if age_days > 7 else 0.2 if age_days > 2 else 0.0
        r = random.random()
        if random.random() < 0.03:
            status = "REJECTED"
        elif r < p_res:
            status = "RESOLVED"
        elif r < p_res + 0.2:
            status = "ACTION_ASSIGNED"
        elif r < p_res + 0.35:
            status = "VERIFIED"
        if status in ("VERIFIED", "ACTION_ASSIGNED", "RESOLVED"):
            verified_h = max(0.2, hours - random.uniform(0.5, 6))
        if status in ("ACTION_ASSIGNED", "RESOLVED") and tc in AGENCIES:
            # response time improves over time: older reports took longer
            base = 60 if age_days > 60 else 30 if age_days > 30 else 14
            resp = min(hours - 0.1, max(1.0, random.gauss(base, base * 0.35)))
            assigned_h = hours - resp
            done_h = None
            if status == "RESOLVED":
                work = random.uniform(4, 48) if tc != "CORAL_BLEACHING" else random.uniform(24, 120)
                done_h = max(0.1, assigned_h - work)
                resolved_h = done_h
            vol = random.randint(4, 40) if ACTION_FOR[tc] == "CLEANUP" else random.randint(2, 6)
            kg = None
            if tc == "ILLEGAL_DUMPING":
                kg = round(random.uniform(20, 600), 1)
            elif tc == "SARGASSUM":
                kg = round(random.uniform(200, 3000), 1)
            actions.append((rid, random.choice(AGENCIES[tc]), ACTION_FOR[tc], assigned_h, done_h, vol, kg))
        elif status == "RESOLVED":
            resolved_h = max(0.1, hours - random.uniform(6, 72))

    reports.append((rid, tc, sidx, reporter, hours, lat, lon, severity, title, desc,
                    bleach, temp, sarg, waste, species, catch, status, verified_h, resolved_h))

w(f"-- {len(reports)} citizen reports")
for r in reports:
    (rid, tc, sidx, rep, hours, lat, lon, sev, title, desc, bleach, temp, sarg, waste,
     species, catch, status, vh, rh) = r
    w("INSERT INTO rw_reports (report_id, type_code, site_id, reporter_id, reported_at, latitude, longitude, severity, "
      "title, description, bleaching_pct, water_temp_c, sargassum_cover, waste_kind, species, catch_kg, status, "
      "verified_by, verified_at, resolved_at, created_by) VALUES ("
      f"{rid}, {q(tc)}, {sidx}, {rep}, {ago(hours)}, {lat}, {lon}, {sev}, {q(title)}, {q(desc)}, "
      f"{n(bleach)}, {n(temp)}, {q(sarg)}, {q(waste)}, {q(species)}, {n(catch)}, {q(status)}, "
      f"{q('DEMO_OFFICER') if vh else 'NULL'}, {ago(vh) if vh else 'NULL'}, {ago(rh) if rh else 'NULL'}, 'SEED');")
w("")
w(f"-- {len(actions)} response actions by NGOs and agencies")
for i, a in enumerate(actions, 1):
    rid, agency, atype, ah, dh, vol, kg = a
    w("INSERT INTO rw_actions (action_id, report_id, agency, action_type, assigned_at, completed_at, volunteers, waste_removed_kg, notes) "
      f"VALUES ({i}, {rid}, {q(agency)}, {q(atype)}, {ago(ah)}, {ago(dh) if dh is not None else 'NULL'}, {vol}, {n(kg)}, "
      f"{q('Completed, site checked afterwards.' if dh is not None else 'Team scheduled.')});")
w("")
w("COMMIT;")
w("")
w("-- Move identity counters past the seeded ids so new rows from the app do not clash")
for tbl, col in [("rw_sites", "site_id"), ("rw_reporters", "reporter_id"),
                 ("rw_reports", "report_id"), ("rw_actions", "action_id")]:
    w(f"ALTER TABLE {tbl} MODIFY {col} GENERATED BY DEFAULT ON NULL AS IDENTITY (START WITH LIMIT VALUE);")
w("")
w("-- Recompile objects invalidated by the identity changes")
w("BEGIN DBMS_UTILITY.COMPILE_SCHEMA(schema => USER, compile_all => FALSE); END;\n/")
w("")
w("-- Quick check")
w("SELECT * FROM rw_kpi_v;")

print("\n".join(out))

# ---- summary of the expected dashboard numbers (stderr) -------------------
import sys
from collections import defaultdict
r90 = [r for r in reports if r[4] <= 90 * 24]
sites90 = {r[2] for r in r90}
area = sum(SITES[i - 1][5] for i in sites90)
score = defaultdict(int)
for r in reports:
    if r[1] != "FISH_CATCH" and r[4] <= 30 * 24 and r[16] != "REJECTED":
        score[r[2]] += r[7]
hot = sorted(((v, SITES[k - 1][0]) for k, v in score.items() if v >= 12), reverse=True)
resp = [r_[4] - a[3] for a in actions for r_ in reports if r_[0] == a[0]]
dump_res = [r[4] - r[18] for r in reports if r[1] == "ILLEGAL_DUMPING" and r[18]]
print(f"reports={len(reports)} last30={sum(1 for r in reports if r[4] <= 720)} sites90={len(sites90)} "
      f"area_ha={area} hotspots={len(hot)} {hot} avg_response_h={sum(resp)/len(resp):.1f} "
      f"avg_cleanup_h={sum(dump_res)/len(dump_res):.1f} waste_kg={sum(a[6] or 0 for a in actions):.0f} "
      f"volunteers={sum(a[5] for a in actions)}", file=sys.stderr)

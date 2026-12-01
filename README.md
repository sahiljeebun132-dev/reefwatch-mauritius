# ReefWatch Mauritius 🐠

**Citizen science for Mauritius's lagoons, built on Oracle APEX and Autonomous Database.**

Fishers, divers and beachgoers report coral bleaching, illegal dumping, sargassum, pollution and fish
catches from their phone, with a photo and GPS location. Every report lands on a live map, clusters into
hotspots, and feeds a dashboard that NGOs and the Ministry use to send cleanup and survey teams and to
measure how fast the island responds.

> Middlesex University Mauritius x Oracle **Island Innovation Challenge 2026**
> Tracks: Sustainability · Island Impact · Technology
> Team: **Backprop Pirates**

| | |
|---|---|
| **Live prototype** | [Open ReefWatch on OCI](https://g2d1f8394daf93d-reefwatch.adb.eu-frankfurt-1.oraclecloudapps.com/ords/r/reefwatch/reefwatch-mauritius/home) |
| **Demo officer login** | `DEMO_OFFICER` / password in submission notes |
| **Stack** | Oracle APEX 26.2 · Oracle Autonomous Database (Always Free) · OCI · optional OCI Vision |

---

## Short description (200 words)

See [docs/SUBMISSION.md](docs/SUBMISSION.md) for the submission-ready text.

## Problem

Mauritius is ringed by about 150 km of fringing reef that protects its coast, feeds its fishers and
draws its tourists. That reef is under pressure from marine heatwaves that bleach coral, rubbish dumped on
beaches and in rivers, sargassum strandings and pollution, as the 2020 MV Wakashio oil spill at Pointe
d'Esny showed. The people who see these problems first are fishers, divers and beachgoers, but their
observations end up in phone calls, Facebook posts and WhatsApp groups. Nothing is mapped, nothing is
tracked, and nobody can say where the worst hotspots are or how long a cleanup takes.

## Solution

ReefWatch turns those eyes on the water into structured, mapped data:

1. **Report in 30 seconds.** A mobile-friendly APEX form (installable as a phone app) captures category,
   GPS position, a photo, severity and a few category-specific measurements, such as the percentage of
   bleached coral, sargassum cover or catch weight.
2. **See it on a map.** Every report is linked automatically to the nearest of 17 monitored sites
   (Blue Bay, Pointe d'Esny, Le Morne, Trou aux Biches, Grand Baie, Belle Mare and more) and shown on a
   map with a heat map and hotspot layer.
3. **Flag hotspots.** A hotspot score (sum of severities of threat reports in the last 30 days) raises
   sites to WATCH, HIGH or CRITICAL.
4. **Act and measure.** NGO and Ministry officers verify reports and log response actions (cleanup,
   survey, patrol, enforcement). The database tracks response and cleanup times automatically.
5. **Prove impact.** A public dashboard shows reef area monitored, hotspots flagged, average response
   time, threats resolved, waste removed and volunteers mobilised.

## Innovation

- **Fishers' catch logs and threat reports in one place.** Linking catch data with bleaching and
  pollution reports by site gives an early picture of how reef health affects fish stocks, something no
  existing channel captures.
- **Automatic geo-linking and hotspot scoring inside the database.** No GIS expertise needed: a haversine
  function and trigger in Autonomous Database place each report and score each site.
- **Closed loop.** Citizens see their report move from New to Verified to Resolved, which keeps people
  reporting.
- **Optional AI.** OCI Vision can auto-tag photos (for example "coral reef", "plastic", "seaweed") to speed up triage.
- **Low cost, fast to scale.** Runs on Oracle Cloud Always Free. Any coastal village, school or hotel can
  start using it with just a link.

## Measurable sustainability impact

ReefWatch measures its own impact. These KPIs are computed live in `rw_kpi_v`:

| KPI | How it is measured | Demo data value* | 6-month pilot target |
|---|---|---|---|
| Reef and lagoon area monitored | Sum of site areas with a report in 90 days | ~3,200 ha | 3,000+ ha, 3 districts |
| Hotspots flagged | Sites with hotspot score ≥ 12 in 30 days | 4 | Every hotspot gets a response within a week |
| Average response time | Report to first assigned action | ~34 h overall; ~58 h in the first months, ~15 h in the last 30 days | Under 24 h |
| Threat reports resolved | Resolved ÷ all threat reports | ~70% | 80% |
| Waste and sargassum removed | Sum logged by cleanup teams | ~57 t | Tracked per site |
| Citizen reporters | Distinct reporters in 90 days | 28 | 300 |

*Synthetic demo data at real sites, see `sql/03_seed_data.sql`. Pilot targets are the team's goals.

Aligned with **SDG 14 Life Below Water**, SDG 11 Sustainable Cities and Communities, and SDG 13 Climate Action.

---

## Screenshots

| Impact dashboard | Report form (phone) |
|---|---|
| ![Dashboard](docs/screenshots/01_dashboard.png) | ![Report](docs/screenshots/02_report_mobile.png) |
| **Hotspot watchlist** | **Officer console** |
| ![Hotspots](docs/screenshots/04_hotspots.png) | ![Officer](docs/screenshots/05_officer.png) |

## Architecture

```
 Phone / laptop browser (PWA)
        │  HTTPS
        ▼
 Oracle APEX app  ──────────────► OCI Vision (optional photo tagging)
  · Report form (GPS + camera)
  · Reef map + heat map
  · Faceted report search
  · Impact dashboard
  · Officer triage
        │  SQL / PL/SQL
        ▼
 Oracle Autonomous Database (Always Free, OCI)
  · Tables: rw_sites, rw_reports, rw_reporters, rw_actions, rw_report_types
  · Logic: rw_distance_km, rw_nearest_site, workflow triggers
  · Views: rw_reports_v, rw_hotspots_v, rw_kpi_v, rw_monthly_trend_v, rw_heatmap_v
```

## Data model

| Table | Purpose |
|---|---|
| `rw_report_types` | Categories: coral bleaching, illegal dumping, sargassum, pollution, fish catch |
| `rw_sites` | 17 real Mauritian lagoon, reef, beach and islet sites with coordinates and reef area |
| `rw_reporters` | Citizens and officers (display names only) |
| `rw_reports` | Each report: category, GPS, photo (BLOB), severity, measurements, workflow status |
| `rw_actions` | Response actions by NGOs and agencies, with volunteers and waste removed |

Triggers link each report to its nearest site and move it through the workflow
(NEW → VERIFIED → ACTION_ASSIGNED → RESOLVED) as officers act.

## Repository layout

```
sql/
  01_schema.sql              tables, functions, triggers
  02_views.sql               hotspot, KPI, trend and map views
  03_seed_data.sql           240 realistic reports at 17 Mauritian sites
  04_optional_oci_vision.sql OCI Vision photo tagging (optional)
apex/
  reefwatch_app.sql          the APEX application (7 pages), ready to import
  static/reefwatch.css       ReefWatch theme layer (embedded in the export)
  build/                     scripts that generated and customised the app
docs/
  DEPLOY_OCI.md              OCI Free Tier + APEX deployment, step by step
  APEX_BUILD_GUIDE.md        how to build every page of the app
  SUBMISSION.md              200-word description and submission text
pitch/
  ReefWatch_Pitch.pptx       5-slide pitch deck
scripts/
  generate_seed.py           regenerates the seed data
```

## Quick start

1. Create an Always Free Autonomous Database and APEX workspace: [docs/DEPLOY_OCI.md](docs/DEPLOY_OCI.md).
2. In APEX SQL Workshop, run `sql/01_schema.sql`, `sql/02_views.sql`, `sql/03_seed_data.sql`.
3. Import `apex/reefwatch_app.sql` (App Builder > Import). See [apex/README.md](apex/README.md).

The SQL scripts were tested on Oracle Database 23ai Free: all objects compile, the seed loads, and the
triggers and views return the expected results.

## Team

| Name | Role |
|---|---|
| [Name] | [Role] |

## Licence and originality

Original work by the team for the Island Innovation Challenge 2026. Released under the MIT licence.
Site names and coordinates are public geographic information. All report data is synthetic.

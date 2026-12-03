# ReefWatch Mauritius 🐠

**Citizen science for Mauritius's lagoons, built on Oracle APEX and Autonomous Database.**

Fishers, divers and beachgoers report coral bleaching, illegal dumping, sargassum, pollution and fish
catches from their phone, with a photo and GPS location. Every report lands on a live map, clusters into
hotspots, and feeds a dashboard that NGOs and the Ministry use to send cleanup and survey teams and to
measure how fast the island responds.

ReefWatch also watches the sea itself: it pulls NOAA satellite sea temperatures for Mauritius every six
hours and warns weeks ahead of a bleaching event, gives every site a live 0 to 100 Reef Health Score,
checks each photo with OCI Vision, and starts a response clock the moment a severe report comes in.

To keep people reporting, every report earns **Reef points and badges** on a public Reef Guardians
leaderboard, the whole app switches between **English, French and Kreol Morisien**, and anyone can
**ask ReefWatch a question** in plain words ("How is Blue Bay doing?") and get an answer from live data.

> Middlesex University Mauritius x Oracle **Island Innovation Challenge 2026**
> Tracks: Sustainability · Island Impact · Technology
> Team: **Backprop Pirates**

| | |
|---|---|
| **Live prototype** | [Open ReefWatch on OCI](https://g2d1f8394daf93d-reefwatch.adb.eu-frankfurt-1.oraclecloudapps.com/ords/r/reefwatch/reefwatch-mauritius/home) |
| **Demo officer login** | `DEMO_OFFICER` / password in submission notes |
| **Stack** | Oracle APEX 26.2 + ORDS · Oracle Autonomous Database 26ai (Always Free) · OCI Vision · OCI Generative AI (Select AI) · NOAA Coral Reef Watch |

---

## How we used Oracle

Everything in ReefWatch runs on Oracle Cloud Infrastructure. There is no separate app server.

| Oracle piece | What it does in ReefWatch |
|---|---|
| **Oracle APEX 26.2 + ORDS** | The whole app: 14 pages, a map of 17 monitored sites (reefs and marine parks), the report form with camera upload and GPS, faceted search, and an interactive grid for officers. Served by ORDS. |
| **Autonomous Database 26ai (Always Free, Frankfurt)** | Stores every report, site, alert and NOAA reading. The main logic is in PL/SQL packages (for example `rw_reef_pkg` for NOAA, health scores, Vision and alerts, `rw_today_pkg` for Lagoon Today, `rw_engage_pkg` for Guardians, languages and Ask ReefWatch), with triggers and a few standalone procedures. Reef Health Scores are computed live from reports and NOAA data when a page asks for them. A trigger links each report to the nearest site. |
| **DBMS_SCHEDULER** | Jobs that run on their own: `RW_NOAA_REFRESH` every 6 hours, `RW_AI_QUEUE` every 2 minutes, and `RW_DEMO_DATES` every 3 hours to keep the demo dates current. |
| **APEX_WEB_SERVICE** | Downloads NOAA Coral Reef Watch satellite sea temperatures and heat stress for Mauritius. |
| **OCI Vision** (via `DBMS_CLOUD.SEND_REQUEST`) | The database sends each new photo to OCI Vision, stores the labels and matches them to the report category, flagging photos that don't match. A rules engine in PL/SQL suggests the severity from the report itself. |
| **OCI Generative AI** (via Select AI / `DBMS_CLOUD_AI`) | Answers free-form English and French questions on Ask ReefWatch. The AI profile can only query aggregate summary views, not the report or reporter tables, so it cannot look up reporter names or contacts. Questions about the reefs' numbers are answered by the built-in engine from live queries; Kreol questions use the built-in engine only. |
| **OCI IAM resource principal** | The database calls Vision and Generative AI with its own identity (dynamic group + policy), so no API keys are stored anywhere. |

**One report through Oracle:** a fisher taps Report → APEX saves the photo and GPS and a trigger links the
nearest site → within 2 minutes `RW_AI_QUEUE` sends the photo to OCI Vision → a severity 5 report opens an alert
with a 24 hour countdown on the officer grid (72 hours for severity 4) → every 6 hours NOAA data feeds each
site's Reef Health Score → Lagoon Today warns about that reef the next morning (Careful, or Avoid when reports
pile up or the score is low), suggests a reef that is fine, and anyone can share the bulletin on WhatsApp.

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

### What makes it different

| Feature | What it does | Why it matters |
|---|---|---|
| **Bleaching early warning** | The database downloads NOAA Coral Reef Watch's 5 km satellite data for Mauritius every 6 hours: sea temperature, the bleaching threshold (28.7 °C), degree heating weeks and the official alert level. It works out the warming trend and says how many weeks are left before the threshold. | Bleaching becomes visible weeks after the heat starts. NGOs and dive centres can plan surveys and cut other stresses before corals die, instead of finding out afterwards. Mauritius saw 14 to 18 degree heating weeks in 2016, 2019, 2024 and 2025. |
| **Reef Health Score (0 to 100)** | Every site starts at 100 and loses points for recent threat reports (weighted by severity and fading over a month), the share of bleached coral reported, severe reports still waiting for action, and NOAA heat stress. Sites are graded Healthy, Fair, Stressed or Critical, with the change over 30 days. | One number per site that a minister, a hotel or a school can read in a second, and that tells officers where to go first. |
| **Reef Life & Restoration** | For each site: the endangered and vulnerable animals seen there with their IUCN Red List status (hawksbill turtle CR; green turtle, humphead wrasse, whale shark, black teatfish EN; Acropora corals VU), a care plan built from the site's main threat, score, NOAA heat stress and protection status, and a 5-step restoration plan with a suggested first patch. It also tracks four real Mauritian coral restoration projects (UNDP/Adaptation Fund, EcoMode at Pointe aux Feuilles and Pointe d'Esny, Reef Conservation at Le Morne) with milestones and sources. | It turns a score into a to-do list: what lives here, what is hurting it, and how to bring it back, linked to the work already under way on the island. |
| **Lagoon Today** | A daily reef bulletin, like a weather forecast for the lagoon. Pick who you are (fisher, skipper or tour guide, swimmer or family) and your district, and every reef gets a verdict for today: Go, Careful or Avoid, with plain reasons. It reads the citizen reports from the last 7 days (pollution, sargassum, dumping, bleaching), the Reef Health Score and NOAA heat stress, plus fixed rules: no fishing in the marine parks, no anchoring on coral, the large-net closed season and the cyclone season. When a reef should be avoided it names the nearest reef that is fine today. One tap shares a card or the whole district bulletin on WhatsApp in English, French or Kreol. | Mauritius has weather bulletins but nothing that tells a fisher in Mahebourg or a skipper at Ile aux Cerfs whether their reef is OK today. It turns every report into advice people use the same morning, spreads boats and nets away from stressed reefs, and travels the way news already travels on the island: WhatsApp groups. |
| **Reef Time Machine** | A map of Mauritius whose lagoon changes colour with the real NOAA sea temperature, week by week, over the last three years. Press Play and watch each reef turn amber, orange and red as heat stress builds, with citizen bleaching reports flashing up where they were filed. "Hottest week" jumps to the peak of the 2024 or 2025 bleaching event, and "In 12 weeks" runs a projection (today's anomaly fading into the seasonal average) so officers can see which reefs are next. Each reef's risk combines heat stress with its Reef Health Score. | It makes heat stress something a minister or a fisher understands in five seconds: you watch the island heat up and the reefs go red, then see what is coming. |
| **How ReefWatch works** | A page that follows one report from a fisher's phone to an officer's alert, step by step: APEX on Autonomous Database, OCI Vision, NOAA Coral Reef Watch, the alert rules, Select AI. Every step shows a live number read from the database (photos checked by Vision, days of satellite record, alerts opened, questions answered) and the background jobs with their last good run. | Judges and partners see in one minute that the Oracle pieces are real and running, not slides. |
| **AI photo triage** | Each photo goes to OCI Vision from inside the database (resource principal, no keys stored). The labels suggest a category and a severity, flag photos that don't match the chosen category, and spot off-topic photos such as selfies. A rules engine reads the measurements and the text as well. | Officers stop wasting time on wrong or joke reports, and serious ones are pushed up the queue. |
| **Auto-alerts with a response clock** | A severity 4 or 5 threat report raises an alert for the right team (beach authority, coast guard, marine parks) with a 24 or 72 hour deadline. A live countdown runs on the officer console and stops when an action is assigned. | The island can measure and publish how fast it responds, which is the KPI that matters most to citizens. |
| **Reef Guardians** | Every report earns Reef points: 10 for a report, plus extra for a photo, a severe threat, an officer verifying it, the problem being resolved and a cleanup. Reporters climb five levels (Hatchling to Reef Legend), unlock 9 badges, and their district competes in a monthly challenge. The thank-you message tells them their new total and any badge they just earned. | Citizen-science apps fail when people stop reporting. Points reward the reports officers actually need (photos, verified, severe), not just volume, and the district challenge turns it into community pride. |
| **English, French and Kreol Morisien** | A globe menu switches the whole public app, including menus, forms, list values and answers. A first visit follows the browser's language. All texts sit in one table (`rw_i18n`), so a volunteer can fix a translation without touching the app. | Most fishers speak Kreol first. A form in their own language is the difference between a report and no report. |
| **Ask ReefWatch** | A chat page that answers plain questions such as "How is Blue Bay doing?", "Where are the hotspots?" or "Is there a bleaching risk?" from live data, with links to the right page. Built-in answers come in English, French or Kreol. Free-form questions go to OCI Generative AI through Oracle Select AI in English and French only, and the AI can only query summary views, never the reporter tables. Without an AI profile the built-in engine still answers, so it always works. | Anyone, from a minister to a school pupil, gets an answer in one sentence without learning a dashboard. |

## Innovation

- **Fishers' catch logs and threat reports in one place.** Linking catch data with bleaching and
  pollution reports by site gives an early picture of how reef health affects fish stocks, something no
  existing channel captures.
- **Automatic geo-linking and hotspot scoring inside the database.** No GIS expertise needed: a haversine
  function and trigger in Autonomous Database place each report and score each site.
- **Closed loop.** Citizens see their report move from New to Verified to Resolved, which keeps people
  reporting.
- **Satellite plus citizen data.** NOAA heat stress from space and reports from people on the water are
  combined into one health score per site. Neither source can do that alone.
- **AI in the database.** OCI Vision is called from PL/SQL with the database's own resource principal,
  so photos never leave Oracle Cloud and no API keys are stored anywhere.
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
| **Bleaching early warning (live NOAA data)** | **Reef Health Score by site** |
| ![Early warning](docs/screenshots/06_early_warning.png) | ![Reef health](docs/screenshots/07_reef_health.png) |
| **Alerts with response countdown** | **AI triage on a report** |
| ![Alerts](docs/screenshots/08_alerts.png) | ![AI triage](docs/screenshots/09_ai_triage.png) |
| **Reef Guardians leaderboard** | **Ask ReefWatch** |
| ![Reef Guardians](docs/screenshots/10_guardians.png) | ![Ask ReefWatch](docs/screenshots/11_ask.png) |
| **Report form in Kreol Morisien** | **Dashboard in French** |
| ![Kreol](docs/screenshots/12_report_kreol.png) | ![French](docs/screenshots/13_home_french.png) |

## Architecture

```
 Phone / laptop browser (PWA)
        │  HTTPS
        ▼
 Oracle APEX app
  · Report form (GPS + camera)
  · Reef map + heat map
  · Faceted report search
  · Impact dashboard + Reef Health page
  · Reef Life & Restoration: species, care plan, restoration plan, real projects
  · Lagoon Today: daily Go / Careful / Avoid bulletin per reef, shared on WhatsApp
  · Reef Time Machine: 3 years of NOAA heat stress, animated, plus a 12-week projection
  · How ReefWatch works: the live pipeline with numbers from the database
  · Officer console: live alerts, countdowns, AI triage
        │  SQL / PL/SQL
        ▼
 Oracle Autonomous Database (Always Free, OCI) ─────► OCI Vision (photo labels, resource principal)
  · Tables: rw_sites, rw_reports, rw_reporters, rw_actions,      └───► NOAA Coral Reef Watch (HTTPS, every 6 h)
    rw_report_types, rw_heat_stress, rw_alerts, rw_config, rw_ai_label_map
  · Logic: rw_reef_pkg (NOAA loader, health score, triage rules, Vision call, alerts), rw_ui_pkg
  · Triggers: nearest site, workflow, AI triage, auto-alerts
  · Scheduler jobs: RW_NOAA_REFRESH (6 h), RW_AI_QUEUE (2 min)
  · Views: rw_site_health_v, rw_heat_status_v, rw_alerts_v, rw_hotspots_v, rw_kpi_v, ...
```

## Data model

| Table | Purpose |
|---|---|
| `rw_report_types` | Categories: coral bleaching, illegal dumping, sargassum, pollution, fish catch |
| `rw_sites` | 17 real Mauritian lagoon, reef, beach and islet sites with coordinates and reef area |
| `rw_reporters` | Citizens and officers (display names only) |
| `rw_reports` | Each report: category, GPS, photo (BLOB), severity, measurements, workflow status |
| `rw_actions` | Response actions by NGOs and agencies, with volunteers and waste removed |
| `rw_heat_stress` | Daily NOAA readings for southern Mauritius: sea temperature, anomaly, hotspot, degree heating weeks, alert level |
| `rw_alerts` | Auto-alerts for severe reports and heat stress, with deadline, acknowledgement and response time |
| `rw_ai_label_map` | Maps Vision labels (plastic, seaweed, coral...) to report categories |
| `rw_config` | Settings such as the NOAA station and Vision endpoint (no secrets) |
| `rw_i18n` | Every interface text in English, French and Kreol Morisien |
| `rw_badges` | The 9 Reef Guardian badges and what unlocks them |
| `rw_ask_log` | Questions asked to Ask ReefWatch, for improving answers |

Triggers link each report to its nearest site and move it through the workflow
(NEW → VERIFIED → ACTION_ASSIGNED → RESOLVED) as officers act.

## Repository layout

```
sql/
  01_schema.sql              tables, functions, triggers
  02_views.sql               hotspot, KPI, trend and map views
  03_seed_data.sql           240 realistic reports at 17 Mauritian sites
  04_optional_oci_vision.sql earlier stand-alone Vision sample (superseded by 05)
  05_features.sql            NOAA early warning, health score, AI triage, alerts, jobs
  06_ui.sql                  HTML renderers for the new regions (rw_ui_pkg)
  07_engage.sql              Reef Guardians, translations, Ask ReefWatch (rw_engage_pkg)
  08_demo_refresh.sql        daily job that keeps the demo report dates current
  09_select_ai.sql           optional: Select AI profile for Ask ReefWatch (OCI Generative AI)
  10_reef_life.sql           species (IUCN), restoration projects, care and restoration plans (rw_life_pkg)
  11_time_machine.sql        island map, home hero and Reef Time Machine (rw_art_pkg), map colours
  12_lagoon_today.sql        Lagoon Today daily reef bulletin and WhatsApp sharing (rw_today_pkg)
  13_field_notes.sql         hand-drawn Home charts and the How ReefWatch works page (rw_notes_pkg)
apex/
  reefwatch_app.sql          the APEX application (14 pages), ready to import
  static/reefwatch.css       ReefWatch theme layer (embedded in the export)
  build/                     scripts that generated and customised the app
docs/
  DEPLOY_OCI.md              OCI Free Tier + APEX deployment, step by step
  APEX_BUILD_GUIDE.md        how to build every page of the app
  SUBMISSION.md              200-word description and submission text
pitch/
  ReefWatch_Pitch.pptx       5-slide pitch deck (also .pdf), with speaker notes
  deck/                      the deck source: one HTML page, screenshots, talk track, build scripts
scripts/
  generate_seed.py           regenerates the seed data
```

## Design

ReefWatch looks like a field notebook, not a stock dashboard: paper and ink, lagoon and coral, Fraunces for headings
and IBM Plex for text and numbers. The 69 icons are our own hand-drawn ink set (a dodo for Reef Guardians, a pirogue
for fishers, a turtle for reef life), drawn as SVG in `design/icons.py` and applied as CSS masks over the Font APEX
classes, so every page picks them up without code changes. Verdicts are rubber stamps, charts are drawn as SVG by
PL/SQL (`rw_notes_pkg`), so the home page loads no chart library. Palette: ink `#10242B`, deep water `#0B3340`,
ocean `#13707A`, lagoon `#1F9C8F`, shallows `#A9DFD3`, paper `#F4EEE2`, coral `#E2553F`, sun `#E3A33A`, flame `#C8372D`.

## Quick start

1. Create an Always Free Autonomous Database and APEX workspace: [docs/DEPLOY_OCI.md](docs/DEPLOY_OCI.md).
2. In APEX SQL Workshop, run `sql/01_schema.sql`, `sql/02_views.sql`, `sql/03_seed_data.sql`,
   `sql/05_features.sql`, `sql/06_ui.sql`, `sql/07_engage.sql`, `sql/08_demo_refresh.sql`,
   `sql/10_reef_life.sql`, `sql/11_time_machine.sql`, `sql/12_lagoon_today.sql` and `sql/13_field_notes.sql`. For three years of heat history, then run
   `BEGIN rw_reef_pkg.refresh_heat_stress(1200); END;` once.
3. Import `apex/reefwatch_app.sql` (App Builder > Import). See [apex/README.md](apex/README.md).
4. Optional: switch on OCI Vision (one dynamic group, one policy, two ADMIN commands). See
   [docs/DEPLOY_OCI.md](docs/DEPLOY_OCI.md#switch-on-oci-vision). Without it, the rules engine still triages every report.
5. Optional: let Ask ReefWatch use OCI Generative AI (Select AI) for questions the built-in engine
   doesn't cover: add the policy and grant described in `docs/DEPLOY_OCI.md`, then run
   `sql/09_select_ai.sql`. Without it, the built-in answer engine replies.

The SQL scripts were tested on Oracle Database 23ai Free: all objects compile, the seed loads, and the
triggers and views return the expected results.

## Team

| Name | Role |
|---|---|
| [Name] | [Role] |

## Licence and originality

Original work by the team for the Island Innovation Challenge 2026. Released under the MIT licence.
Site names and coordinates are public geographic information. All report data is synthetic.

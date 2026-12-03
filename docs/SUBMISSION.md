# Submission text: ReefWatch Mauritius

Copy and paste these into the Island Innovation Challenge 2026 submission form. Replace the
`[brackets]` once you have them.

- **Team name:** Backprop Pirates
- **Project:** ReefWatch Mauritius
- **Tracks:** Sustainability (primary), Island Impact, Technology
- **GitHub repo:** https://github.com/sahiljeebun132-dev/reefwatch-mauritius
- **Prototype (APEX on OCI):** https://g2d1f8394daf93d-reefwatch.adb.eu-frankfurt-1.oraclecloudapps.com/ords/r/reefwatch/reefwatch-mauritius/home
- **Demo login for judges:** `DEMO_OFFICER` / [password]. Dashboard, map, report form and report list are public.

## Short description (under 200 words)

ReefWatch Mauritius turns the people who see our lagoons every day, and the satellites above them, into one early-warning network for the reef. Fishers, divers and beachgoers report coral bleaching, illegal dumping, sargassum, pollution and fish catches from their phone in 30 seconds, with a photo and GPS, in English, French or Kreol.

Built with Oracle APEX on an Always Free Autonomous Database, ReefWatch links every report to the nearest of 17 sites, maps it and flags hotspots. OCI Vision, called from inside the database, checks each photo and suggests a category and severity. Severe reports alert the right team with a 24 or 72 hour response countdown.

Every six hours the database pulls NOAA satellite sea temperatures and warns how many weeks remain before bleaching. Satellite and citizen data combine into a live 0 to 100 Reef Health Score per site.

Reporters earn Reef points and badges on a public leaderboard, and anyone can ask ReefWatch questions in plain words (free-form AI answers in English and French). A public dashboard measures hectares monitored, hotspots, response times and waste removed. ReefWatch supports SDG 14, costs almost nothing to run, and can scale across Mauritius.

## Problem statement

Mauritius's lagoon is protected by about 150 km of fringing reef that shields the coast, feeds artisanal
fishers and draws tourists. Marine heatwaves, rubbish dumped on beaches and in rivers, sargassum and
pollution are damaging it, as the 2020 MV Wakashio oil spill showed. The people who see problems first
(fishers, divers, beachgoers) have no simple way to report them. Observations get lost in phone calls and
social media, so nobody can see where the hotspots are or measure how quickly the island responds.

## Solution

A mobile-friendly Oracle APEX app on Autonomous Database. Citizens report a threat or a catch with a photo and
GPS in 30 seconds. The database links each report to the nearest monitored site, maps it, and scores
hotspots. NGO and Ministry officers verify reports and log cleanups, surveys and patrols. A public dashboard
tracks the results.

Nine features make it more than a reporting form:

- **Bleaching early warning.** Every 6 hours the database downloads NOAA Coral Reef Watch satellite data for
  Mauritius (sea temperature, degree heating weeks, alert level), works out the warming trend and says how
  many weeks are left before the 28.7 °C bleaching threshold.
- **Reef Health Score.** A live 0 to 100 score per site from recent threats, reported bleaching, unanswered
  severe reports and NOAA heat stress, graded Healthy, Fair, Stressed or Critical, with the 30-day trend.
- **Reef Life & Restoration.** For every site: the endangered animals seen there with their IUCN status, a care
  plan built from its main threat, score and heat stress, and a 5-step restoration plan. It also follows four real
  Mauritian coral restoration projects (UNDP, EcoMode, Reef Conservation) with milestones and sources.
- **Lagoon Today.** A daily reef bulletin, like a weather forecast for the lagoon. A fisher, skipper or swimmer
  picks their district and every reef gets Go, Careful or Avoid for today, with reasons drawn from this week's reports,
  the Reef Health Score, NOAA heat stress and real rules (marine parks, net season, cyclone season), plus the nearest
  reef that is fine instead. One tap shares it on WhatsApp in English, French or Kreol. Nothing like it exists in Mauritius.
- **Reef Time Machine.** A map of Mauritius whose lagoon changes colour with three years of real NOAA sea
  temperatures. Press Play to watch each reef turn red through the 2024 and 2025 bleaching events, with citizen
  reports appearing where they were filed, then look 12 weeks ahead with a projection of which reefs are next.
- **How ReefWatch works.** One page follows a report from a fisher's phone to an officer's alert through APEX,
  Autonomous Database, OCI Vision, NOAA, the alert rules and Select AI, with a live number from the database at
  every step and the background jobs' last good run. It shows judges the Oracle pieces are real and running.
- **AI photo triage.** OCI Vision, called from PL/SQL with the database's resource principal (no keys stored),
  labels each photo, suggests a category and severity, and flags photos that don't match or are off topic.
- **Auto-alerts with a response clock.** Severity 4 and 5 reports alert the right team with a 24 or 72 hour
  deadline and a live countdown on the officer console. The clock stops when an action is assigned.
- **Reef Guardians.** Every report earns Reef points, with extra for photos, severe threats, verified reports,
  resolved problems and cleanups. Five levels, 9 badges and a monthly district challenge keep people reporting.
- **English, French and Kreol Morisien.** A globe menu switches the whole public app, and a first visit follows
  the phone's language. All texts live in one table, so volunteers can improve translations without a developer.
- **Ask ReefWatch.** A chat page answers plain questions ("How is Blue Bay doing?", "Is there a bleaching risk?")
  from live data, in English, French or Kreol. Free-form questions go to Oracle Select AI (OCI Generative AI)
  in English and French only; the AI can only query summary views, never the reporter tables. A built-in engine answers otherwise.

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

## Innovation

- Combines fishers' catch logs with reef-threat reports at the same sites, linking reef health to livelihoods.
- Geo-linking, hotspot scoring and response-time tracking run inside the database, with no GIS skills or
  extra servers needed.
- A closed feedback loop (New, Verified, Action assigned, Resolved) keeps citizens engaged.
- Combines satellite heat-stress data with citizen reports into one health score per site, and warns weeks
  before bleaching becomes visible.
- AI photo triage with OCI Vision runs inside Autonomous Database, so photos never leave Oracle Cloud.
- Every severe report starts a public response clock, so the island can measure how fast it acts.
- Gamification that rewards useful reports (photos, verified, severe), not just more reports.
- The first reef app in Kreol Morisien, the language most fishers speak first.
- Runs on OCI Always Free and installs on phones as a web app, so it can be rolled out to any coastal
  community with just a link.

## Measurable sustainability impact

Computed live in the app (`rw_kpi_v`):

- **Reef and lagoon area monitored:** about 3,200 ha in the demo; pilot target 3,000+ ha across 3 districts.
- **Hotspots flagged:** 4 in the last 30 days in the demo; target is that every hotspot gets a response within a week.
- **Average response time:** in the demo, it falls from 58 h to 15 h; pilot target under 24 h.
- **Threat reports resolved:** 70% in the demo; target 80%.
- **Waste and sargassum removed** (kg) and **volunteers mobilised**, logged per cleanup.
- **Severe reports answered on time:** share of alerts acted on before their 24 or 72 hour deadline (91% in the demo).
- **Reef Health Score per site** and the island average (69, Fair, in the demo), tracked month to month.
- **Active citizen reporters (Reef Guardians):** 28 in the demo, with points and badges per reporter; pilot target 300.
- **Weeks of warning before bleaching:** from NOAA data, currently about 14 weeks before the threshold is reached.

Supports SDG 14 (Life Below Water), SDG 13 (Climate Action) and SDG 11 (Sustainable Communities).

## Documentation

- README: overview, architecture and data model
- docs/DEPLOY_OCI.md: deploying on OCI Free Tier with APEX
- docs/APEX_BUILD_GUIDE.md: building the app page by page
- sql/: tested DDL, views and Mauritius seed data

---

# 7-minute pitch script (5 slides)

Follows the deck in `pitch/ReefWatch_Pitch.pptx`; the full talk track is in its speaker notes (`pitch/deck/notes.json`).

| Time | Slide | What to say |
|---|---|---|
| 0:00 to 1:15 | 1. The problem | 150 km of fringing reef protects the coast, feeds fishers and brings tourists. April 2025: NOAA measured 17.2 degree heating weeks around Mauritius (Alert Level 4, severe bleaching). The 2020 Wakashio spill. Daily damage: sewage, dumping, sargassum, illegal nets. The people who see it first only have a phone call or a WhatsApp group; nothing is mapped or answered. |
| 1:15 to 2:30 | 2. The app: Check, Report, Warn, Act | Check: Lagoon Today gives every reef a daily Go, Careful or Avoid, and users share it to WhatsApp. Report: photo and GPS in 30 seconds in English, French or Kreol, with Reef Guardian points. Warn: NOAA sea heat every 6 hours, a 0 to 100 score per reef, weeks left before the bleaching line. Act: an AI-checked triage queue and a countdown on severe reports. Runs in any phone browser. |
| 2:30 to 4:15 | 3. How we used Oracle | APEX 26.2 (14 pages, served by ORDS) on one Autonomous Database 26ai, Always Free. Logic in PL/SQL packages and triggers. DBMS_SCHEDULER runs NOAA every 6 hours and the AI queue every 2 minutes. The database calls OCI Vision and OCI Generative AI (Select AI) with a resource principal, so no API keys anywhere. No app server. |
| 4:15 to 5:45 | 4. One report through Oracle | Follow a bleaching report: APEX saves it, a trigger links the nearest reef, RW_AI_QUEUE sends the photo to Vision, a severity 5 report opens a 24 h countdown (72 h for severity 4), NOAA feeds the score, Lagoon Today warns about the reef next morning and anyone can share it. Select AI answers English and French questions and can only query summary views, never the reporter tables. Live demo here if the Wi-Fi allows. |
| 5:45 to 7:00 | 5. Live today, cost, plan, ask | Scan the QR code. 17 sites scored, 3 languages, 3 jobs running on their own, zero servers. Always Free plus pay-per-call AI, so it costs almost nothing. Plan: pilot in Mahebourg and Blue Bay in early 2027, then a Ministry dashboard and WhatsApp reporting, then the whole island and Rodrigues. Ask: help us pilot with one coastal community and one NGO. |

**Have a backup:** record a 60-second screen video of the demo in case the venue Wi-Fi fails.

## Likely judge questions (3 minutes of Q&A)

- **How do you stop fake or spam reports?** OCI Vision checks every photo and flags ones that don't match the
  category or are off topic (selfies, screenshots). Officers verify reports before they count as hotspots,
  and rejected reports are excluded. Next step: a reporter reputation score.
- **Where does the early warning come from?** NOAA Coral Reef Watch, the global reference for bleaching
  alerts: the 5 km "Southern Mauritius" virtual station, refreshed every 6 hours by a database job.
- **How is the health score calculated?** 100 minus four capped penalties: threat pressure (40), reported
  bleaching (25), unanswered severe reports (15) and NOAA heat stress (20). The formula is shown on the page.
- **Why would fishers use it?** It is in Kreol, it takes 30 seconds, and their catch log becomes their own
  record. They see reports acted on, earn Reef points and badges, and their district competes each month.
- **Can't people farm points with fake reports?** Rejected reports earn nothing, and most points come from
  photos, officer verification, resolved problems and cleanups, which a fake report never reaches.
- **Is Ask ReefWatch a real AI?** Both. Questions about the reefs' numbers are answered by live
  database queries, so it never makes up figures. Anything else ("What can hotels do to protect the lagoon?")
  goes to OCI Generative AI through Oracle Select AI, in English or French. It can query the ReefWatch summary views
  itself, but not the report or reporter tables. Kreol questions use the built-in engine. Off-topic questions are politely declined, and if the AI is unavailable the built-in help answer shows.
- **Where do the species and restoration data come from?** Species status is from the IUCN Red List. The four
  restoration projects are real (UNDP/Adaptation Fund, EcoMode, Reef Conservation) and each card links to its
  source. Sightings per reef are demo data in this prototype; in a pilot they come from ReefWatch reports and
  NGO surveys.
- **What about people without data or smartphones?** It is a lightweight web app. A next step is WhatsApp or
  SMS reporting into the same database.
- **Who pays for it?** It runs on Always Free for a pilot. At scale: Ministry or NGO budgets, hotel CSR
  programmes (reef health protects tourism), and grants.
- **How is this different from existing apps?** Global reef apps are built for scientists. ReefWatch is
  local, multi-threat, includes fishers' catches, and closes the loop with Mauritian responders.
- **Data privacy?** Only display names are stored. Photo location is the report location. No personal data
  is shown publicly.

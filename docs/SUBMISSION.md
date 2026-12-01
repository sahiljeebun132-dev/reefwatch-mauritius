# Submission text: ReefWatch Mauritius

Copy and paste these into the Island Innovation Challenge 2026 submission form. Replace the
`[brackets]` once you have them.

- **Team name:** Backprop Pirates
- **Project:** ReefWatch Mauritius
- **Tracks:** Sustainability (primary), Island Impact, Technology
- **GitHub repo:** https://github.com/sahiljeebun132-dev/reefwatch-mauritius
- **Prototype (APEX on OCI):** https://g2d1f8394daf93d-reefwatch.adb.eu-frankfurt-1.oraclecloudapps.com/ords/r/reefwatch/reefwatch-mauritius/home
- **Demo login for judges:** `DEMO_OFFICER` / [password]. Dashboard, map, report form and report list are public.

## Short description (191 words)

ReefWatch Mauritius is a citizen-science app that turns the people who see our lagoons every day into a live early-warning network for the reef. Fishers, divers and beachgoers use their phone to report coral bleaching, illegal dumping, sargassum, pollution and fish catches in under 30 seconds, each with a photo and GPS location.

Built with Oracle APEX on an Always Free Autonomous Database in OCI, ReefWatch automatically links every report to the nearest of 17 monitored sites, from Blue Bay and Pointe d'Esny to Le Morne and Trou aux Biches. It shows reports on a live map with a heat map, and scores sites to flag hotspots. NGO and Ministry officers verify reports, assign cleanups, surveys or patrols, and close the loop, so citizens see their reports acted on.

A public impact dashboard measures what matters: hectares of reef monitored, hotspots flagged, average response time, threats resolved and waste removed. In our demo data, response time falls from 58 hours to 15. Optional OCI Vision tagging speeds up photo triage.

ReefWatch supports SDG 14, costs almost nothing to run, and can scale from one village to the whole Republic of Mauritius.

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

## Innovation

- Combines fishers' catch logs with reef-threat reports at the same sites, linking reef health to livelihoods.
- Geo-linking, hotspot scoring and response-time tracking run inside the database, with no GIS skills or
  extra servers needed.
- A closed feedback loop (New, Verified, Action assigned, Resolved) keeps citizens engaged.
- Optional OCI Vision auto-tags photos to speed up triage.
- Runs on OCI Always Free and installs on phones as a web app, so it can be rolled out to any coastal
  community with just a link.

## Measurable sustainability impact

Computed live in the app (`rw_kpi_v`):

- **Reef and lagoon area monitored:** about 3,200 ha in the demo; pilot target 3,000+ ha across 3 districts.
- **Hotspots flagged:** 4 in the last 30 days in the demo; target is that every hotspot gets a response within a week.
- **Average response time:** in the demo, it falls from 58 h to 15 h; pilot target under 24 h.
- **Threat reports resolved:** 70% in the demo; target 80%.
- **Waste and sargassum removed** (kg) and **volunteers mobilised**, logged per cleanup.

Supports SDG 14 (Life Below Water), SDG 13 (Climate Action) and SDG 11 (Sustainable Communities).

## Documentation

- README: overview, architecture and data model
- docs/DEPLOY_OCI.md: deploying on OCI Free Tier with APEX
- docs/APEX_BUILD_GUIDE.md: building the app page by page
- sql/: tested DDL, views and Mauritius seed data

---

# 7-minute pitch script (5 slides)

| Time | Slide | Who | What to say |
|---|---|---|---|
| 0:00 to 1:15 | 1. Problem | Speaker 1 | Open with a picture: a fisher in Mahébourg sees white coral, a diver at Trou aux Biches sees plastic. Who do they tell? Nobody tracks it. Mention the 150 km reef, bleaching events, and the Wakashio spill. |
| 1:15 to 2:30 | 2. Solution | Speaker 2 | ReefWatch: report in 30 seconds, see it on the map, flag hotspots, act, measure. |
| 2:30 to 4:45 | 3. Live demo | Speaker 3 (phone) + Speaker 2 (laptop) | Submit a report live from the phone (Use my location + photo). Refresh the map: the pin appears. Show the hotspot layer at Blue Bay. Log in as officer, assign a cleanup, show status change. |
| 4:45 to 6:00 | 4. Impact | Speaker 1 | The dashboard numbers: ha monitored, hotspots, response time down from 58 h to 15 h. Pilot targets. SDG 14. |
| 6:00 to 7:00 | 5. Tech and next steps | Speaker 4 | APEX + Autonomous DB on Always Free, OCI Vision. Next steps: pilot with an NGO and one fishing village, then nationwide, Rodrigues and the outer islands. Close with the ask. |

**Have a backup:** record a 60-second screen video of the demo in case the venue Wi-Fi fails.

## Likely judge questions (3 minutes of Q&A)

- **How do you stop fake or spam reports?** Officers verify reports before they count as hotspots. Rejected
  reports are excluded. Next step: reporter reputation score and OCI Vision checks.
- **Why would fishers use it?** Their catch log becomes their own record. They see reports acted on, and
  NGOs can recognise top reporters.
- **What about people without data or smartphones?** It is a lightweight web app. A next step is WhatsApp or
  SMS reporting into the same database.
- **Who pays for it?** It runs on Always Free for a pilot. At scale: Ministry or NGO budgets, hotel CSR
  programmes (reef health protects tourism), and grants.
- **How is this different from existing apps?** Global reef apps are built for scientists. ReefWatch is
  local, multi-threat, includes fishers' catches, and closes the loop with Mauritian responders.
- **Data privacy?** Only display names are stored. Photo location is the report location. No personal data
  is shown publicly.

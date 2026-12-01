# ReefWatch Mauritius: Oracle APEX application

`reefwatch_app.sql` is the complete APEX application export (built and tested on APEX 26.2,
Universal Theme). It contains seven pages:

| Page | Name | Who | What it does |
|---|---|---|---|
| 1 | Impact Dashboard (home) | Public | Hero, 6 live KPI cards from `rw_kpi_v`, response-time trend, reports by category, monthly trend, hotspot ranking |
| 2 | Report an Issue | Public | Mobile-first form: category pills, **Use my location** (GPS) or nearest-site picker, severity, photo upload (camera on phones), category-specific measurements |
| 3 | Reef Map | Public | Threat heat map, colour-coded report points with pop-ups, hotspot pins |
| 4 | Browse Reports | Public | Faceted search (category, status, district, site, severity, photo) over report cards |
| 5 | Officer Console | Signed-in officers | Triage queue of open threats, response log (editable grid) |
| 6 | Hotspot Watchlist | Public | Sites ranked by hotspot score with alert level |
| 7 | Triage Report | Signed-in officers | Verify / reject / resolve a report and assign a cleanup, survey or patrol team |

The look and feel comes from `static/reefwatch.css`, which is embedded in the export as an
application static file.

## Import

1. Run `sql/01_schema.sql`, `02_views.sql`, `03_seed_data.sql` in SQL Workshop first.
2. App Builder > Import > upload `reefwatch_app.sql` > Install. Keep the parsing schema `REEFWATCH`.
   Let APEX auto-assign a new application ID if 117 is taken.
3. Public photo uploads: in Administration Services > Manage Instance > Security, set
   **Allow Public File Upload = Yes** (otherwise only signed-in users can attach photos).
4. Create officer accounts under Administration > Manage Users and Groups (for example `DEMO_OFFICER`).
   Any signed-in user can use the Officer Console.

## How it was built

The skeleton was generated with the APEX Create App wizard from a blueprint, then each page was
customised in code. `build/` keeps those scripts so the work is reproducible:
`base_export_f117.sql` is the wizard output and `custom.py` (with `page1.py`, `page2.py`,
`page5.py`, `page7.py`) turns it into `reefwatch_app.sql`. The scripts use local paths from the
build machine; adjust them before rerunning.

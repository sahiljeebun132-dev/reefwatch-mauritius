# Deploying ReefWatch on OCI Free Tier (Autonomous Database + APEX)

Total time: about 30 minutes for the database, then 60 to 90 minutes to build the app
([APEX_BUILD_GUIDE.md](APEX_BUILD_GUIDE.md)). Everything here is **Always Free**, so it costs nothing.

You need: an email address, a phone for verification, and a credit or debit card (Oracle asks for one to
verify identity; Always Free resources are not charged).

---

## Step 1. Create the Oracle Cloud Free Tier account (you do this)

1. Go to <https://signup.cloud.oracle.com> and sign up.
2. **Home region:** choose one close to Mauritius with Always Free capacity, for example
   **South Africa Central (Johannesburg)**, **UAE East (Dubai)** or **UK South (London)**.
   You cannot change the home region later, and Always Free databases can only be created there.
3. Finish email, phone and card verification. Wait for the "Your account is ready" email (usually minutes,
   sometimes up to an hour).
4. Sign in at <https://cloud.oracle.com>.

## Step 2. Create an Always Free Autonomous Database

1. In the OCI Console, open the menu (top left) > **Oracle Database > Autonomous Database**.
2. Make sure the **compartment** on the left is your root compartment, then click **Create Autonomous Database**.
3. Fill in:
   - **Display name** and **Database name:** `REEFWATCH`
   - **Workload type:** **APEX** (or Transaction Processing; both include APEX)
   - **Always Free:** switch **ON** (very important, otherwise you will be billed after the trial)
   - **Database version:** 23ai (19c also works)
   - **ADMIN password:** choose a strong one and save it in a password manager. Do not commit it to Git.
   - **Network access:** Secure access from everywhere
   - **License:** License included
4. Click **Create Autonomous Database**. It turns green (**Available**) in 2 to 5 minutes.

## Step 3. Create the APEX workspace

1. On the database page, open the **Tool configuration** tab (older consoles: **Tools** tab).
2. Next to **Oracle APEX**, copy the **Public access URL** and open it.
3. Log in to **Administration Services** with the `ADMIN` password from step 2.
4. APEX offers to create a workspace. Click **Create Workspace**:
   - **Database User:** `REEFWATCH`
   - **Password:** a new password (this is the workspace admin login, save it)
   - **Workspace Name:** `REEFWATCH`
5. Click **Create Workspace**, then **Sign out** and sign in to the new workspace:
   Workspace `REEFWATCH`, User `REEFWATCH`, and the password you just set.

## Step 4. Load the database (tables, views and Mauritius data)

1. Download the repo (green **Code** button > **Download ZIP** on GitHub) and unzip it.
2. In APEX: **SQL Workshop > SQL Scripts > Upload**. Upload these nine files:
   - `sql/01_schema.sql`
   - `sql/02_views.sql`
   - `sql/03_seed_data.sql`
   - `sql/05_features.sql` (NOAA early warning, Reef Health Score, AI triage, alerts, scheduler jobs)
   - `sql/06_ui.sql` (the HTML for the new regions)
   - `sql/07_engage.sql` (Reef Guardians points and badges, English/French/Kreol texts, Ask ReefWatch)
   - `sql/08_demo_refresh.sql` (a job that moves the demo report dates forward every day, so the numbers stay fresh)
   - `sql/10_reef_life.sql` (endangered species, real restoration projects, care and restoration plans). The Reef Health
     cards link to this page, so `rw_ui_pkg` from 06 compiles fully once 10 has run; Oracle recompiles it automatically.
   - `sql/11_time_machine.sql` (the island map, the home page hero and the Reef Time Machine, plus the map colours).
     Then, for three years of heat history, run once in SQL Commands: `BEGIN rw_reef_pkg.refresh_heat_stress(1200); END;`
   - `sql/12_lagoon_today.sql` (Lagoon Today, the daily Go / Careful / Avoid reef bulletin with WhatsApp sharing).
     Season dates are in `rw_config` (`NET_CLOSED_SEASON`, `CYCLONE_SEASON`, as MMDD-MMDD) so officers can update them.
   - `sql/13_field_notes.sql` (the hand-drawn charts on Home and the How ReefWatch works page).
3. Run them **in that order**: click the run icon next to each script, then **Run Now**.
4. After each run, open the results and check that **Errors = 0**.
   (On a first run, the clean-up block at the top of 01 finds nothing to drop, which is fine.)
5. Check the data: **SQL Workshop > SQL Commands**, run:
   ```sql
   SELECT * FROM rw_kpi_v;
   ```
   You should see about 240 reports, 17 sites monitored, about 3,200 ha of reef and 4 hotspots.

The seed data uses dates relative to "now", so the dashboard always shows the last 120 days.
To refresh the dates before the pitch, run `03_seed_data.sql` again, then `05_features.sql` again
(it is safe to re-run and rebuilds the triage and alert history for the fresh reports).

`05_features.sql` ends by downloading about 400 days of NOAA Coral Reef Watch data for southern
Mauritius. Check it with `SELECT COUNT(*), MAX(obs_date) FROM rw_heat_stress;`. A scheduler job
(`RW_NOAA_REFRESH`) keeps it up to date every 6 hours.

## Step 5. Build the app

Follow [APEX_BUILD_GUIDE.md](APEX_BUILD_GUIDE.md). When done, the app URL looks like:

```
https://<random-id>-reefwatch.adb.<region>.oraclecloudapps.com/ords/r/reefwatch/reefwatch-mauritius/home
```

That is the **prototype link for the judges**. Test it in a private browser window: the dashboard,
map, report form and report list should open without logging in.

## Step 6. Before submission and before the pitch

- **Keep the database awake.** Always Free databases are **stopped after 7 days with no activity**.
  Open the app at least once a day between 3 and 5 December. If it was stopped, go to the database
  page and click **Start** (takes about a minute).
- **Fresh numbers are automatic.** `08_demo_refresh.sql` moves the demo reports forward every day, so
  "last 7 / 30 days" never empties out. Reports sent through the app are not touched. For a real pilot,
  switch it off: `UPDATE rw_config SET config_value = 'N' WHERE config_key = 'DEMO_REFRESH';`
- **Live demo idea:** during the pitch, a teammate submits a report from their phone at the venue
  (use **Use my location** + a photo of a plastic bottle). Refresh the map: the new pin appears.
  Then log in as `DEMO_OFFICER`, assign a cleanup, and show the response-time KPI.
- **Fix a translation** without touching the app: `UPDATE rw_i18n SET kr = '...' WHERE msg_key = '...';`
  The change shows on the next language switch or new session.
- **Optional Select AI for Ask ReefWatch (live on the demo since 2 Dec):** add the OCI policy
  `Allow dynamic-group <adb dynamic group> to use generative-ai-family in tenancy`, then as ADMIN
  `GRANT EXECUTE ON DBMS_CLOUD_AI TO <app schema>;` (the resource principal is already enabled for Vision),
  then run `sql/09_select_ai.sql` as the app schema. It creates the profile `REEFWATCH_AI` over the summary
  views only (no reporter names or contacts) and sets `rw_config.AI_PROFILE`. The built-in answers still come
  first; the AI is only asked when a question isn't covered, never for Kreol (the model's Kreol was poor), and
  any error falls back to the help answer. OCI Generative AI is not Always Free, so it stops when the trial
  credits end: turn it off with `UPDATE rw_config SET config_value = NULL WHERE config_key = 'AI_PROFILE';`.
- **Export the app** (Guide, section 9) and push `apex/reefwatch_app.sql` to GitHub.

## Switch on OCI Vision

ReefWatch calls OCI Vision from inside the database using the database's own **resource principal**,
so there is no API key or password to manage. Without these steps the app still works: the rules
engine triages every report and photos show "AI photo check is not switched on yet".

1. **Dynamic group.** OCI Console > **Identity & Security > Domains > Default > Dynamic groups >
   Create dynamic group**. Name `reefwatch-adb`, rule:
   ```
   resource.id = '<your Autonomous Database OCID>'
   ```
2. **Policy.** **Identity & Security > Policies** (root compartment) > **Create Policy** > manual editor:
   ```
   Allow dynamic-group reefwatch-adb to use ai-service-vision-family in tenancy
   ```
3. **Database.** On the database page: **Database actions > SQL** (opens as ADMIN). Run:
   ```sql
   EXEC DBMS_CLOUD_ADMIN.ENABLE_RESOURCE_PRINCIPAL();
   EXEC DBMS_CLOUD_ADMIN.ENABLE_RESOURCE_PRINCIPAL(username => 'WKSP_REEFWATCH');
   GRANT EXECUTE ON DBMS_CLOUD TO WKSP_REEFWATCH;
   ```
4. **Compartment.** Back in APEX SQL Commands (as REEFWATCH), tell Vision which compartment to bill:
   ```sql
   UPDATE rw_config SET config_value = LOWER('<your tenancy OCID>')
    WHERE config_key = 'VISION_COMPARTMENT';
   COMMIT;
   ```
   Keep this OCID in the database only, never in the repo. It must be lower case: OCI answers
   "404 not found" to an upper-case OCID.
5. **Test.** `BEGIN rw_reef_pkg.process_queue(TRUE); END;` then
   `SELECT ai_vision_status, ai_tags FROM rw_reports WHERE photo IS NOT NULL;`
   should show `DONE` and labels. From then on the `RW_AI_QUEUE` job checks new photos every
   2 minutes, and officers can press **Run AI photo check** on the triage page.

Never commit private keys, passwords or OCIDs to GitHub.

## Troubleshooting

| Problem | Fix |
|---|---|
| "Out of capacity" creating the database | Try again a bit later, or pick the other workload type. |
| Script error `ORA-00955 name is already used` | Run `01_schema.sql` again; its first block drops old objects. |
| Map shows no points | Check the layer's Longitude column is `LONGITUDE` and Latitude is `LATITUDE` (easy to swap). |
| "Use my location" does nothing | The browser blocked location. Allow it in the site settings, and use HTTPS. |
| Judges get a login page | Set **Authentication: Page Is Public** on pages 1 to 4. |
| App URL stopped working | The database was auto-stopped. Start it from the OCI console. |
| AI panel says the photo check failed with HTTP 404 | Policy not in place yet, or the compartment OCID in `rw_config` is not lower case. |
| Early warning shows no data | Run `BEGIN rw_reef_pkg.refresh_heat_stress(800); END;` and check the database can reach coralreefwatch.noaa.gov. |

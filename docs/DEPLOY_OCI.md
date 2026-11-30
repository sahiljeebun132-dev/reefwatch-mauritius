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
2. In APEX: **SQL Workshop > SQL Scripts > Upload**. Upload these three files:
   - `sql/01_schema.sql`
   - `sql/02_views.sql`
   - `sql/03_seed_data.sql`
3. Run them **in that order**: click the run icon next to each script, then **Run Now**.
4. After each run, open the results and check that **Errors = 0**.
   (On a first run, the clean-up block at the top of 01 finds nothing to drop, which is fine.)
5. Check the data: **SQL Workshop > SQL Commands**, run:
   ```sql
   SELECT * FROM rw_kpi_v;
   ```
   You should see about 240 reports, 17 sites monitored, about 3,200 ha of reef and 4 hotspots.

The seed data uses dates relative to "now", so the dashboard always shows the last 120 days.
To refresh the dates before the pitch, simply run `03_seed_data.sql` again.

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
- **Re-run `03_seed_data.sql`** on the morning of the pitch so "last 30 days" numbers look fresh.
  (This also deletes any test reports, so do it before your live demo, not after.)
- **Live demo idea:** during the pitch, a teammate submits a report from their phone at the venue
  (use **Use my location** + a photo of a plastic bottle). Refresh the map: the new pin appears.
  Then log in as `DEMO_OFFICER`, assign a cleanup, and show the response-time KPI.
- **Export the app** (Guide, section 9) and push `apex/reefwatch_app.sql` to GitHub.

## Optional: OCI Vision photo tagging

Only if you have spare time after everything above works.

1. **API key:** OCI Console > profile icon (top right) > **My profile > API keys > Add API key** >
   **Generate API key pair** > download the private key > **Add**. Copy the configuration preview
   (user OCID, fingerprint, tenancy OCID, region).
2. **Database actions:** on the database page click **Database actions > SQL** and sign in as `ADMIN`.
   Run the two ADMIN statements in the header of `sql/04_optional_oci_vision.sql`
   (`GRANT EXECUTE ON DBMS_CLOUD` and the network ACL for your region's Vision endpoint).
3. Back in APEX SQL Workshop (as REEFWATCH), run the `DBMS_CLOUD.CREATE_CREDENTIAL` block from the same
   header with your values. Paste the private key contents without the `-----BEGIN/END-----` lines.
4. Edit `c_endpoint` (your region) and `c_compartment` (your tenancy OCID) in the file, then upload
   and run it.
5. Test: `BEGIN rw_vision_pkg.tag_report(<a report id with a photo>); END;` then
   `SELECT ai_tags FROM rw_reports WHERE report_id = ...`.
6. Wire it into the form (see the end of the APEX guide).

Never commit the private key, passwords or OCIDs to GitHub.

## Troubleshooting

| Problem | Fix |
|---|---|
| "Out of capacity" creating the database | Try again a bit later, or pick the other workload type. |
| Script error `ORA-00955 name is already used` | Run `01_schema.sql` again; its first block drops old objects. |
| Map shows no points | Check the layer's Longitude column is `LONGITUDE` and Latitude is `LATITUDE` (easy to swap). |
| "Use my location" does nothing | The browser blocked location. Allow it in the site settings, and use HTTPS. |
| Judges get a login page | Set **Authentication: Page Is Public** on pages 1 to 4. |
| App URL stopped working | The database was auto-stopped. Start it from the OCI console. |

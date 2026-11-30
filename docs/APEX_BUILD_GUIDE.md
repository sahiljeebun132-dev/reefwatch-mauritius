# Building the ReefWatch APEX app, step by step

This guide builds the whole app in Oracle APEX in about 60 to 90 minutes. It assumes you have already
run the three SQL scripts in `sql/` (see [DEPLOY_OCI.md](DEPLOY_OCI.md), steps 1 to 4).

Written for APEX 24.x, the version on Oracle Autonomous Database today. Menu names can differ slightly
in older versions.

When you finish, export the app (step 9) and commit the file as `apex/reefwatch_app.sql`, so the
judges can see it in the repo and anyone can re-import it.

## What you will build

| Page | Name | Who sees it | What it does |
|---|---|---|---|
| 1 | Impact Dashboard | Public | KPI tiles, hotspot list, trend and category charts |
| 2 | Report an Issue | Public | Mobile form: category, GPS, photo, details |
| 3 | Reef Map | Public | Map of all reports, coloured by type, plus a heat map and hotspot layer |
| 4 | All Reports | Public | Faceted search of all reports |
| 5 | Triage Report | Officers | Verify a report, change status, log response actions |
| 9999 | Login | | Created by the wizard |

## 1. Create the app shell

1. In your workspace, go to **App Builder > Create > New Application** (the "Create an Application" page).
2. **Name:** `ReefWatch Mauritius`
3. **Appearance:** click the brush icon, choose **Vita** theme style, and **Navigation: Side Menu**.
   (Optional: pick a blue accent later in Theme Roller.)
4. The wizard adds a **Home** page. Click **Edit** on it and rename it to `Impact Dashboard`, type **Blank**.
5. Under **Features**, tick **Install Progressive Web App** (lets people add it to their phone home screen),
   **Access Control** and **About Page**.
6. Under **Settings**, set **Authentication** to **Oracle APEX Accounts**.
7. Click **Create Application**.

You now have page 1 (Home) and page 9999 (Login). Add the other pages next.

## 2. Page 2: Report an Issue (public form)

1. **Create Page > Form**. Page number `2`, name `Report an Issue`, page mode **Normal**.
2. **Data source:** table `RW_REPORTS`. Primary key `REPORT_ID`.
3. **Navigation:** add a navigation menu entry, icon `fa-camera`.
4. Click **Create Page**.

### Clean up the items

In Page Designer, **hide or delete** these items (set **Type = Hidden** for the ones listed as hidden):

- Delete: `P2_REPORTED_AT`, `P2_VERIFIED_BY`, `P2_VERIFIED_AT`, `P2_RESOLVED_AT`, `P2_AI_TAGS`,
  `P2_AI_CONFIDENCE`, `P2_PHOTO_UPDATED`, `P2_CREATED_BY`, `P2_SITE_ID` (the database trigger fills the site).
- Hidden: `P2_REPORT_ID`, `P2_STATUS` (default `NEW`), `P2_REPORTER_ID`, `P2_PHOTO_MIMETYPE`, `P2_PHOTO_FILENAME`.

### Category

`P2_TYPE_CODE`:
- **Type:** Radio Group, **Number of Columns:** 1, **Label:** `What did you see?`
- **List of Values > Type:** SQL Query:
  ```sql
  SELECT '<span class="fa ' || icon_css || '"></span> ' || type_name AS d, type_code AS r
    FROM rw_report_types ORDER BY display_order
  ```
- **Escape special characters:** Off (so the icons show). **Required:** On.

### Location (GPS)

`P2_LATITUDE` and `P2_LONGITUDE`: keep as **Number Field**, labels `Latitude` and `Longitude`.

Add a new page item **`P2_PICK_SITE`**, type **Select List**, label `Or pick the nearest site`,
**Source > Type: Null** (not saved), LOV SQL:
```sql
SELECT site_name AS d, site_id AS r FROM rw_sites ORDER BY site_name
```
Display Null Value: Yes, Null Display Value: `- choose a site -`.

Add a button **`GET_LOCATION`**, label `Use my location`, icon `fa-location-arrow`, action **Defined by Dynamic Action**,
placed just above the latitude field.

**Dynamic action 1 (GPS from phone):**
- Event: **Click**, Selection Type: Button, Button: `GET_LOCATION`
- True action: **Get Current Position**
  - Return Type: **Latitude and Longitude**
  - Latitude Item: `P2_LATITUDE`, Longitude Item: `P2_LONGITUDE`
  - High accuracy: On

**Dynamic action 2 (fill from a site):**
- Event: **Change**, Item: `P2_PICK_SITE`
- True action: **Set Value**, Set Type: **SQL Statement**:
  ```sql
  SELECT latitude, longitude FROM rw_sites WHERE site_id = :P2_PICK_SITE
  ```
  Items to Submit: `P2_PICK_SITE`, Affected Elements: `P2_LATITUDE,P2_LONGITUDE`.

> The phone browser asks for location permission the first time. GPS only works over HTTPS, which APEX on OCI already uses.

### Photo

`P2_PHOTO`:
- **Type:** File Upload (called "File Browse..." in older versions)
- **Label:** `Photo`
- **Storage > Type:** BLOB column specified in Item Source attribute
- **MIME Type Column:** `PHOTO_MIMETYPE`, **Filename Column:** `PHOTO_FILENAME`,
  **BLOB Last Updated Column:** `PHOTO_UPDATED`
- **File Types:** `image/*`
- **Capture Using:** Rear camera (opens the camera directly on phones)
- **Maximum File Size:** 8000 (KB)

### Details

- `P2_SEVERITY`: type **Star Rating** (5 stars), label `How serious? (1 to 5)`, default `3`.
- `P2_TITLE`: label `Short title`, placeholder `e.g. Bags of rubbish behind the car park`.
- `P2_DESCRIPTION`: Textarea, label `What did you see?`.

Category-specific items (keep as they are, then add show/hide):

| Item | Label | Show only when `P2_TYPE_CODE` = |
|---|---|---|
| `P2_BLEACHING_PCT` | `Roughly what % of coral looks white?` (type Number, or Slider/Range if offered) | `CORAL_BLEACHING` |
| `P2_WATER_TEMP_C` | `Water temperature (°C), if known` | `CORAL_BLEACHING` |
| `P2_SARGASSUM_COVER` | `How much sargassum?` (Radio: LOW, MEDIUM, HIGH) | `SARGASSUM` |
| `P2_WASTE_KIND` | `What kind of waste?` | `ILLEGAL_DUMPING` |
| `P2_SPECIES` | `Species caught` | `FISH_CATCH` |
| `P2_CATCH_KG` | `Catch weight (kg)` | `FISH_CATCH` |

Add **one dynamic action per category** to show and hide them:
- Event: **Change**, Item: `P2_TYPE_CODE`, Client-side Condition: **Item = Value**, Value: `CORAL_BLEACHING`
- True action: **Show**, items `P2_BLEACHING_PCT,P2_WATER_TEMP_C`. False action: **Hide**, same items.
- Fire on Initialization: On.

Repeat for `SARGASSUM`, `ILLEGAL_DUMPING` and `FISH_CATCH` with their items.

### Link the reporter and save

Add a process **before** the built-in "Process form Report an Issue" process:
- Name: `Set reporter`, Type: **Execute Code**, Point: Processing:
  ```sql
  BEGIN
    SELECT reporter_id INTO :P2_REPORTER_ID
      FROM rw_reporters WHERE UPPER(apex_username) = UPPER(:APP_USER);
  EXCEPTION WHEN NO_DATA_FOUND THEN :P2_REPORTER_ID := NULL;  -- anonymous public report
  END;
  ```

Buttons: keep **CREATE** (rename label to `Send report`, Hot), delete **SAVE** and **DELETE**, keep **CANCEL**.

After the form process, set the **Branch** to page 2 with **Clear Cache: 2**, and set the processing
**Success Message** to: `Thank you! Your report has been sent to the ReefWatch team.`

**Make it public:** click the page root (page 2) > **Security > Authentication: Page Is Public**.

## 3. Page 3: Reef Map (public)

1. **Create Page > Map**, page `3`, name `Reef Map`, nav icon `fa-map`.
2. First layer: table/view `RW_REPORTS_V`, **Geometry Column Data Type: Longitude/Latitude**,
   Longitude column `LONGITUDE`, Latitude column `LATITUDE`, Layer type **Points**.
3. Create the page, then in Page Designer edit the region:
   - **Attributes > Initial Position and Zoom:** Type Static, Longitude `57.57`, Latitude `-20.25`, Zoom `10`.
   - **Background:** Default (or "OSM Bright").
   - **Controls:** tick Zoom, Scale Bar, Rectangle Zoom, Infinite Map; **Legend:** On.

### Layers

Rename the first layer to `Coral bleaching` and set its **Source > Where Clause** to `type_code = 'CORAL_BLEACHING'`.
Then duplicate it (right-click > Duplicate) for each category:

| Layer name | Where clause | Point style: Fill color |
|---|---|---|
| Coral bleaching | `type_code = 'CORAL_BLEACHING'` | `#F4A261` |
| Illegal dumping | `type_code = 'ILLEGAL_DUMPING'` | `#E63946` |
| Sargassum | `type_code = 'SARGASSUM'` | `#8AB17D` |
| Oil / water pollution | `type_code = 'POLLUTION'` | `#6D597A` |
| Fish catch log | `type_code = 'FISH_CATCH'` | `#0077B6` |

For each layer:
- **Point Objects > Style:** Default (or Icon), Fill Color as above.
- **Tooltip > Advanced formatting:** On, HTML: `&TITLE. (&SITE_NAME.)`
- **Info Window > Advanced formatting:** On, HTML:
  ```html
  <strong>&TYPE_NAME.</strong> at &SITE_NAME.<br>
  &DESCRIPTION.<br>
  Severity &SEVERITY./5 · Status: &STATUS.<br>
  <small>&REPORTED_DATE.</small>
  ```
- **Link:** Target page 5, set `P5_REPORT_ID` = `&REPORT_ID.` (officers will be asked to log in).

Add two more layers:

**Heat map** (right-click Layers > Create Layer):
- Name `Threat heat map`, **Layer Type: Heat Map**
- Source: SQL Query `SELECT latitude, longitude, weight FROM rw_heatmap_v`
- Longitude/Latitude columns as before. If your version shows a **Value Column**, choose `WEIGHT`.
- Fill color spectrum: Sequential, e.g. "OrYel" or "Reds".

**Hotspots:**
- Name `Hotspots (last 30 days)`, Layer type **Points**
- Source: SQL Query
  ```sql
  SELECT site_name, latitude, longitude, hotspot_score, alert_level, main_threat_name, threat_reports
    FROM rw_hotspots_v WHERE is_hotspot = 'Y'
  ```
- Point style: **Icon**, icon `fa-warning`, Fill color `#D00000`, size large.
- Tooltip: `&SITE_NAME.: &ALERT_LEVEL. (score &HOTSPOT_SCORE.)`
- Info window: `<strong>&SITE_NAME.</strong><br>&THREAT_REPORTS. threat reports in 30 days.<br>Main threat: &MAIN_THREAT_NAME.`

Tip: in the layer list, tick **Display in Legend** on all layers and untick **Visible** by default on the
heat map, so viewers can toggle it on from the legend.

**Make it public:** page 3 > Security > Authentication: Page Is Public.

## 4. Page 1: Impact Dashboard (public)

Open page 1 in Page Designer.

### Region A: KPI tiles

- Create a region, **Type: Cards**, title `Impact so far`, template **Standard**, appearance **No Title** optional.
- Source: SQL Query
  ```sql
  SELECT 1 seq, TO_CHAR(reef_area_monitored_ha, 'FM999G990') || ' ha' AS value_txt,
         'Reef and lagoon monitored (90 days)' AS label, 'fa-globe' AS icon FROM rw_kpi_v
  UNION ALL
  SELECT 2, TO_CHAR(hotspots_flagged), 'Hotspots flagged (30 days)', 'fa-warning' FROM rw_kpi_v
  UNION ALL
  SELECT 3, TO_CHAR(avg_response_hours) || ' h', 'Average response time', 'fa-clock-o' FROM rw_kpi_v
  UNION ALL
  SELECT 4, TO_CHAR(total_reports), 'Citizen reports', 'fa-camera' FROM rw_kpi_v
  UNION ALL
  SELECT 5, TO_CHAR(ROUND(waste_removed_kg / 1000, 1)) || ' t', 'Waste and sargassum removed', 'fa-trash' FROM rw_kpi_v
  UNION ALL
  SELECT 6, TO_CHAR(pct_threats_resolved) || '%', 'Threat reports resolved', 'fa-check-circle' FROM rw_kpi_v
  ORDER BY 1
  ```
- **Attributes:** Layout **Grid**, 3 columns. Title column `VALUE_TXT`, Subtitle column `LABEL`,
  Icon source **Icon Class Column** `ICON`. Order by `SEQ`.

### Region B: Hotspots table

- Region **Type: Classic Report**, title `Hotspots needing attention (last 30 days)`
  ```sql
  SELECT site_name   AS "Site",
         district    AS "District",
         main_threat_name AS "Main threat",
         threat_reports   AS "Reports",
         open_reports     AS "Still open",
         hotspot_score    AS "Score",
         alert_level      AS "Level"
    FROM rw_hotspots_v
   WHERE alert_level <> 'LOW'
   ORDER BY hotspot_score DESC
  ```

### Region C: Monthly trend chart

- Region **Type: Chart**, title `Reports per month`.
- Chart attributes: Type **Bar**, Stack: On, Legend: On, position bottom.
- Series: Source SQL Query
  ```sql
  SELECT month_start, month_label, type_name, report_count
    FROM rw_monthly_trend_v ORDER BY month_start
  ```
  Series Name column: `TYPE_NAME`, Label: `MONTH_LABEL`, Value: `REPORT_COUNT`.
  (APEX splits it into one bar series per category automatically.)

### Region D: Reports by category

- Region **Type: Chart**, title `What people are reporting`, chart type **Donut**.
  ```sql
  SELECT type_name, COUNT(*) AS cnt FROM rw_reports_v GROUP BY type_name ORDER BY 2 DESC
  ```
  Label: `TYPE_NAME`, Value: `CNT`.

### Region E: Response time is improving

- Region **Type: Chart**, title `Average response time (hours)`, type **Line**.
  ```sql
  SELECT TO_CHAR(TRUNC(reported_date, 'MM'), 'Mon YYYY') AS month_label,
         TRUNC(reported_date, 'MM') AS m,
         ROUND(AVG(response_hours), 1) AS avg_hours
    FROM rw_reports_v
   WHERE response_hours IS NOT NULL
   GROUP BY TRUNC(reported_date, 'MM')
   ORDER BY m
  ```
  Label: `MONTH_LABEL`, Value: `AVG_HOURS`.

Layout: put A full width, then B (8 columns) next to D (4 columns), then C and E side by side
(set **Layout > Start New Row** off on the second one).

Add a button at the top: `Report an issue`, Hot, icon `fa-camera`, redirect to page 2.

**Make it public:** page 1 > Security > Authentication: Page Is Public.

## 5. Page 4: All Reports (public faceted search)

1. **Create Page > Faceted Search**, page `4`, name `All Reports`, nav icon `fa-list`.
2. Source: view `RW_REPORTS_V`. Report type: **Cards** (looks great) or Classic Report.
3. Let the wizard suggest facets, then keep: `TYPE_NAME`, `DISTRICT`, `SITE_NAME`, `STATUS`, `SEVERITY`,
   `REPORTER_ROLE`, `HAS_PHOTO`.
4. If using Cards: Title `TITLE`, Subtitle `&TYPE_NAME. · &SITE_NAME.`, Body `DESCRIPTION`,
   Secondary body `Severity &SEVERITY./5 · &STATUS.`, Icon class column `ICON_CSS`.
   Leave Media off (photos are shown on the triage page).
5. Order by `REPORTED_AT` descending.
6. Card action: **Full Card** link to page 5 with `P5_REPORT_ID` = `&REPORT_ID.`

Page 4 > Security > Authentication: Page Is Public.

## 6. Page 5: Triage Report (officers only)

### Authorization scheme

**Shared Components > Authorization Schemes > Create > From scratch:**
- Name `Is Officer`, Type **PL/SQL Function Returning Boolean**:
  ```sql
  DECLARE l NUMBER;
  BEGIN
    SELECT COUNT(*) INTO l FROM rw_reporters
     WHERE UPPER(apex_username) = UPPER(:APP_USER) AND reporter_role IN ('OFFICER','NGO');
    RETURN l > 0;
  END;
  ```
- Error message: `Only NGO and Ministry officers can triage reports.`
- Evaluation point: Once per session.

### The page

1. **Create Page > Form**, page `5`, name `Triage Report`, mode **Modal Dialog**, table `RW_REPORTS`, PK `REPORT_ID`.
2. Page 5 > Security > **Authorization Scheme: Is Officer**.
3. Make these items **Display Only**: `P5_TYPE_CODE` (use an LOV on rw_report_types to show the name),
   `P5_SITE_ID` (LOV on rw_sites), `P5_REPORTED_AT`, `P5_LATITUDE`, `P5_LONGITUDE`, `P5_TITLE`, `P5_DESCRIPTION`,
   and the measurement fields.
4. `P5_PHOTO`: change type to **Display Image**, **Based On: BLOB Column returned by SQL Statement**:
   ```sql
   SELECT photo FROM rw_reports WHERE report_id = :P5_REPORT_ID
   ```
   Server-side condition: `SELECT 1 FROM rw_reports WHERE report_id = :P5_REPORT_ID AND photo IS NOT NULL` (Rows returned).
5. `P5_STATUS`: **Select List**, static values
   `STATIC2:New;NEW,Verified;VERIFIED,Action assigned;ACTION_ASSIGNED,Resolved;RESOLVED,Rejected;REJECTED`.
6. Hide: `P5_VERIFIED_AT`, `P5_VERIFIED_BY`, `P5_RESOLVED_AT`, `P5_PHOTO_*`, `P5_CREATED_BY`, `P5_REPORTER_ID`.
   (The database trigger stamps verified and resolved times automatically.)

### Response actions (interactive grid)

Add a region below the form:
- **Type: Interactive Grid**, title `Response actions`, Source table `RW_ACTIONS`,
  Where clause `report_id = :P5_REPORT_ID`, Page Items to Submit `P5_REPORT_ID`.
- **Attributes > Edit: Enabled** (add, update, delete).
- Column `REPORT_ID`: type Hidden, **Default: Item** `P5_REPORT_ID`.
- Column `ACTION_ID`: Hidden, primary key.
- Column `ACTION_TYPE`: Select List, static values
  `STATIC2:Cleanup;CLEANUP,Survey;SURVEY,Patrol;PATROL,Coral restoration;CORAL_RESTORATION,Enforcement;ENFORCEMENT,Awareness;AWARENESS`.
- Column `ASSIGNED_AT`: Date Picker, default `SYSTIMESTAMP` (PL/SQL expression).

When an officer adds an action, the trigger sets the report to **ACTION_ASSIGNED**. Entering a
**Completed at** time marks it **RESOLVED**, and the dashboard response time updates.

## 7. Users for the demo

**Administration (top-right person icon) > Manage Users and Groups > Create User**:

| Username | Purpose | Notes |
|---|---|---|
| `DEMO_OFFICER` | Judges and NGO staff log in to triage | Matches the seeded `Ministry Officer` reporter row |
| `DEMO_CITIZEN` | Logged-in citizen reporting | Matches the seeded `Demo Citizen` reporter row |

Untick **Require Change of Password on First Use**. Give the judges the `DEMO_OFFICER` password in your
submission notes.

## 8. Final polish (10 minutes, high impact)

- **Shared Components > User Interface Attributes:** set the app **Logo** to Text `ReefWatch Mauritius` with
  icon `fa-life-ring` or `fa-tint`.
- **Theme Roller:** Vita, header colour `#023E8A`, accent `#0096C7`.
- **Shared Components > Navigation Menu:** order: Impact Dashboard, Report an Issue, Reef Map, All Reports.
- **Application > Edit Application Definition > Security:** Home page public means the app opens straight
  to the dashboard without login. Check by opening the app in a private browser window.
- Test the report form on your phone: open the app URL, tap **Use my location**, take a photo, send.
  It should appear on the map within seconds.

## 9. Export the app into the repo

1. **App Builder > ReefWatch Mauritius > Export / Import > Export**.
2. Export as **SQL**, Export Supporting Object Definitions: Yes. Download `f<app id>.sql`.
3. Save it in the repo as `apex/reefwatch_app.sql` and commit:
   ```bash
   git add apex/reefwatch_app.sql
   git commit -m "Add exported APEX application"
   git push
   ```

## Optional: OCI Vision photo tagging

See [`sql/04_optional_oci_vision.sql`](../sql/04_optional_oci_vision.sql). After setting it up, add a process
on page 2 **after** the form process:
```sql
rw_vision_pkg.tag_report(:P2_REPORT_ID);
```
(set the form process **Return Primary Key(s) after Insert** to On so `P2_REPORT_ID` has the new id).
Show `AI_TAGS` on page 5 and in the map info window.

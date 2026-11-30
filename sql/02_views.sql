--------------------------------------------------------------------------------
-- ReefWatch Mauritius : reporting views used by the APEX pages
-- Run after 01_schema.sql
--------------------------------------------------------------------------------

-- Every report with its labels, ready for reports, maps and the detail page
CREATE OR REPLACE VIEW rw_reports_v AS
SELECT r.report_id,
       r.type_code,
       t.type_name,
       t.map_colour,
       t.icon_css,
       t.is_threat,
       r.site_id,
       s.site_name,
       s.district,
       r.reporter_id,
       p.display_name   AS reporter_name,
       p.reporter_role,
       r.reported_at,
       CAST(r.reported_at AS DATE) AS reported_date,
       r.latitude,
       r.longitude,
       r.severity,
       r.title,
       r.description,
       r.bleaching_pct,
       r.water_temp_c,
       r.sargassum_cover,
       r.waste_kind,
       r.species,
       r.catch_kg,
       r.ai_tags,
       r.ai_confidence,
       r.status,
       r.verified_at,
       r.resolved_at,
       CASE WHEN r.photo IS NOT NULL THEN 'Y' ELSE 'N' END AS has_photo,
       r.photo_mimetype,
       r.photo_updated,
       a.first_action_at,
       ROUND((CAST(a.first_action_at AS DATE) - CAST(r.reported_at AS DATE)) * 24, 1) AS response_hours,
       ROUND((CAST(r.resolved_at     AS DATE) - CAST(r.reported_at AS DATE)) * 24, 1) AS resolve_hours,
       ROUND(rw_distance_km(r.latitude, r.longitude, s.latitude, s.longitude), 2)     AS km_from_site
  FROM rw_reports r
  JOIN rw_report_types t ON t.type_code = r.type_code
  LEFT JOIN rw_sites s     ON s.site_id = r.site_id
  LEFT JOIN rw_reporters p ON p.reporter_id = r.reporter_id
  LEFT JOIN (SELECT report_id, MIN(assigned_at) AS first_action_at
               FROM rw_actions GROUP BY report_id) a
         ON a.report_id = r.report_id;

-- Hotspots: sites with a cluster of serious threat reports in the last 30 days.
-- Score = sum of severities of open/verified threat reports. Flag at score >= 12.
CREATE OR REPLACE VIEW rw_hotspots_v AS
WITH recent AS (
  SELECT r.site_id, r.type_code, r.severity, r.status
    FROM rw_reports r
    JOIN rw_report_types t ON t.type_code = r.type_code AND t.is_threat = 'Y'
   WHERE r.reported_at >= SYSTIMESTAMP - INTERVAL '30' DAY
     AND r.status <> 'REJECTED'
), per_site AS (
  SELECT site_id,
         COUNT(*)                                          AS threat_reports,
         SUM(CASE WHEN status <> 'RESOLVED' THEN 1 ELSE 0 END) AS open_reports,
         ROUND(AVG(severity), 1)                           AS avg_severity,
         SUM(severity)                                     AS hotspot_score,
         STATS_MODE(type_code)                             AS main_threat
    FROM recent
   GROUP BY site_id
)
SELECT s.site_id,
       s.site_name,
       s.district,
       s.latitude,
       s.longitude,
       s.reef_area_ha,
       ps.threat_reports,
       ps.open_reports,
       ps.avg_severity,
       ps.hotspot_score,
       ps.main_threat,
       t.type_name AS main_threat_name,
       CASE WHEN ps.hotspot_score >= 12 THEN 'Y' ELSE 'N' END AS is_hotspot,
       CASE WHEN ps.hotspot_score >= 25 THEN 'CRITICAL'
            WHEN ps.hotspot_score >= 12 THEN 'HIGH'
            WHEN ps.hotspot_score >= 6  THEN 'WATCH'
            ELSE 'LOW' END AS alert_level
  FROM per_site ps
  JOIN rw_sites s        ON s.site_id = ps.site_id
  JOIN rw_report_types t ON t.type_code = ps.main_threat;

-- One row of headline impact numbers for the NGO / Ministry dashboard
CREATE OR REPLACE VIEW rw_kpi_v AS
SELECT
  (SELECT COUNT(*) FROM rw_reports)                                              AS total_reports,
  (SELECT COUNT(*) FROM rw_reports WHERE reported_at >= SYSTIMESTAMP - INTERVAL '30' DAY) AS reports_30d,
  (SELECT COUNT(DISTINCT reporter_id) FROM rw_reports
    WHERE reported_at >= SYSTIMESTAMP - INTERVAL '90' DAY)                       AS active_reporters_90d,
  (SELECT COUNT(DISTINCT site_id) FROM rw_reports
    WHERE reported_at >= SYSTIMESTAMP - INTERVAL '90' DAY)                       AS sites_monitored_90d,
  (SELECT NVL(SUM(reef_area_ha), 0) FROM rw_sites s
    WHERE EXISTS (SELECT 1 FROM rw_reports r WHERE r.site_id = s.site_id
                     AND r.reported_at >= SYSTIMESTAMP - INTERVAL '90' DAY))     AS reef_area_monitored_ha,
  (SELECT COUNT(*) FROM rw_hotspots_v WHERE is_hotspot = 'Y')                    AS hotspots_flagged,
  (SELECT ROUND(AVG(response_hours), 1) FROM rw_reports_v
    WHERE response_hours IS NOT NULL)                                            AS avg_response_hours,
  (SELECT ROUND(AVG(resolve_hours), 1) FROM rw_reports_v
    WHERE resolve_hours IS NOT NULL AND type_code = 'ILLEGAL_DUMPING')           AS avg_cleanup_hours,
  (SELECT ROUND(100 * SUM(CASE WHEN status = 'RESOLVED' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 0)
     FROM rw_reports r JOIN rw_report_types t ON t.type_code = r.type_code AND t.is_threat = 'Y') AS pct_threats_resolved,
  (SELECT NVL(SUM(waste_removed_kg), 0) FROM rw_actions)                         AS waste_removed_kg,
  (SELECT NVL(SUM(volunteers), 0) FROM rw_actions)                               AS volunteers_mobilised,
  (SELECT ROUND(AVG(bleaching_pct), 0) FROM rw_reports
    WHERE type_code = 'CORAL_BLEACHING'
      AND reported_at >= SYSTIMESTAMP - INTERVAL '30' DAY)                       AS avg_bleaching_pct_30d,
  (SELECT NVL(SUM(catch_kg), 0) FROM rw_reports WHERE type_code = 'FISH_CATCH')  AS catch_logged_kg
FROM dual;

-- Monthly counts per category, for the trend chart
CREATE OR REPLACE VIEW rw_monthly_trend_v AS
SELECT TRUNC(CAST(r.reported_at AS DATE), 'MM') AS month_start,
       TO_CHAR(TRUNC(CAST(r.reported_at AS DATE), 'MM'), 'Mon YYYY') AS month_label,
       t.type_name,
       t.map_colour,
       COUNT(*) AS report_count
  FROM rw_reports r
  JOIN rw_report_types t ON t.type_code = r.type_code
 GROUP BY TRUNC(CAST(r.reported_at AS DATE), 'MM'), t.type_name, t.map_colour;

-- Points for the heat-map layer: every threat report, weighted by severity
CREATE OR REPLACE VIEW rw_heatmap_v AS
SELECT r.report_id, r.latitude, r.longitude, r.severity AS weight, r.type_code
  FROM rw_reports r
  JOIN rw_report_types t ON t.type_code = r.type_code AND t.is_threat = 'Y'
 WHERE r.status <> 'REJECTED';

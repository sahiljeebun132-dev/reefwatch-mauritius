--------------------------------------------------------------------------------
-- ReefWatch Mauritius : HTML for the feature panels (used by APEX Dynamic
-- Content regions). Keeping the markup in the database means the panels can
-- be tested with plain SQL and improved without re-importing the app.
-- Run after 05_features.sql.
--------------------------------------------------------------------------------
CREATE OR REPLACE PACKAGE rw_ui_pkg AS
  FUNCTION heat_banner (p_full IN VARCHAR2 DEFAULT 'N') RETURN CLOB;
  FUNCTION health_grid RETURN CLOB;
  FUNCTION alerts_panel RETURN CLOB;
  FUNCTION ai_panel (p_report_id IN NUMBER) RETURN CLOB;
END rw_ui_pkg;
/

CREATE OR REPLACE PACKAGE BODY rw_ui_pkg AS

  FUNCTION e (p IN VARCHAR2) RETURN VARCHAR2 IS
  BEGIN
    RETURN apex_escape.html(p);
  END e;

  FUNCTION n1 (p IN NUMBER) RETURN VARCHAR2 IS
  BEGIN
    RETURN TO_CHAR(p, 'FM990.0', 'NLS_NUMERIC_CHARACTERS=''.,''');
  END n1;

  FUNCTION page_url (p_page IN NUMBER, p_items IN VARCHAR2 DEFAULT NULL, p_values IN VARCHAR2 DEFAULT NULL) RETURN VARCHAR2 IS
  BEGIN
    RETURN apex_page.get_url(p_page => p_page, p_items => p_items, p_values => p_values,
                             p_clear_cache => CASE WHEN p_items IS NOT NULL THEN TO_CHAR(p_page) END);
  EXCEPTION
    WHEN OTHERS THEN RETURN 'f?p=' || v('APP_ID') || ':' || p_page || ':' || v('APP_SESSION');
  END page_url;

  ------------------------------------------------------------------------------
  FUNCTION heat_banner (p_full IN VARCHAR2 DEFAULT 'N') RETURN CLOB IS
    l_out  CLOB;
    l_pos  NUMBER;
    l_peak_dhw  NUMBER;
    l_peak_date DATE;
    l_peak_baa  NUMBER;
    PROCEDURE p (s IN VARCHAR2) IS BEGIN l_out := l_out || s; END;
  BEGIN
    FOR h IN (SELECT * FROM rw_heat_status_v) LOOP
      -- marker position on a 22-31 °C scale
      l_pos := ROUND(LEAST(100, GREATEST(0, (h.sst - 22) / 9 * 100)));
      p('<div class="rw-warn' || CASE WHEN p_full = 'Y' THEN ' rw-warn--full' END || '" style="--rw-c:' || h.alert_colour || '">');
      p('<div class="rw-warn-main"><div class="rw-warn-icon"><span class="fa fa-thermometer-three-quarters" aria-hidden="true"></span></div>');
      p('<div class="rw-warn-text"><span class="rw-warn-eyebrow">Bleaching early warning &middot; NOAA satellite data</span>');
      p('<h3><span class="rw-warn-pill">' || e(h.alert_label) || '</span></h3>');
      p('<p>' || e(h.outlook) || '</p></div></div>');
      p('<div class="rw-warn-stats">');
      p('<div><b>' || n1(h.sst) || ' &deg;C</b><span>sea surface now</span></div>');
      p('<div><b>' || n1(h.bleaching_threshold) || ' &deg;C</b><span>bleaching threshold</span></div>');
      p('<div><b>' || n1(h.dhw) || '</b><span>degree heating weeks</span></div>');
      p('<div><b>' || CASE WHEN h.sst_trend_week >= 0 THEN '+' END || TO_CHAR(h.sst_trend_week, 'FM990.00', 'NLS_NUMERIC_CHARACTERS=''.,''') || ' &deg;C</b><span>change per week</span></div>');
      p('</div>');
      p('<div class="rw-warn-scale" aria-hidden="true"><i style="left:' || l_pos || '%"></i>'
        || '<em style="left:' || ROUND((h.bleaching_threshold - 22) / 9 * 100) || '%"></em>'
        || '<span>22 &deg;C</span><span>31 &deg;C</span></div>');

      IF p_full = 'Y' THEN
        SELECT MAX(dhw), MAX(obs_date) KEEP (DENSE_RANK LAST ORDER BY dhw, obs_date),
               MAX(baa_7day_max) KEEP (DENSE_RANK LAST ORDER BY dhw, obs_date)
          INTO l_peak_dhw, l_peak_date, l_peak_baa
          FROM rw_heat_stress WHERE obs_date >= ADD_MONTHS(SYSDATE, -24);
        p('<ol class="rw-baa">');
        FOR i IN 0 .. 7 LOOP
          p('<li class="' || CASE WHEN i = h.baa THEN 'is-current' END || '" style="--rw-b:' || rw_reef_pkg.baa_colour(i) || '">'
            || e(rw_reef_pkg.baa_label(i)) || '</li>');
        END LOOP;
        p('</ol>');
        IF l_peak_dhw > 0 THEN
          p('<p class="rw-warn-note"><span class="fa fa-history" aria-hidden="true"></span> Last two years peak: <b>' || n1(l_peak_dhw)
            || ' degree heating weeks</b> (' || e(rw_reef_pkg.baa_label(l_peak_baa)) || ') on ' || TO_CHAR(l_peak_date, 'DD Mon YYYY')
            || '. Corals start to bleach at 4 DHW; at 8+ widespread bleaching and deaths are likely.</p>');
        END IF;
        p('<p class="rw-warn-src">NOAA Coral Reef Watch 5 km regional virtual station (Southern Mauritius), daily data to '
          || TO_CHAR(h.obs_date, 'DD Mon YYYY') || '. Refreshed automatically every 6 hours by the database.</p>');
      ELSE
        p('<a class="t-Button t-Button--small rw-warn-link" href="' || page_url(8) || '">Reef health and heat stress <span class="fa fa-arrow-right" aria-hidden="true"></span></a>');
      END IF;
      p('</div>');
    END LOOP;

    IF l_out IS NULL THEN
      l_out := '<div class="rw-warn" style="--rw-c:#8D99AE"><div class="rw-warn-main"><div class="rw-warn-text">'
            || '<span class="rw-warn-eyebrow">Bleaching early warning</span><h3>Waiting for NOAA data</h3>'
            || '<p>The first satellite download runs within six hours of installing ReefWatch.</p></div></div></div>';
    END IF;
    RETURN l_out;
  END heat_banner;

  ------------------------------------------------------------------------------
  FUNCTION health_grid RETURN CLOB IS
    l_out CLOB;
    PROCEDURE p (s IN VARCHAR2) IS BEGIN l_out := l_out || s; END;
  BEGIN
    -- island summary
    FOR s IN (SELECT ROUND(AVG(score)) avg_score,
                     COUNT(CASE WHEN grade = 'Healthy'  THEN 1 END) healthy,
                     COUNT(CASE WHEN grade = 'Fair'     THEN 1 END) fair,
                     COUNT(CASE WHEN grade = 'Stressed' THEN 1 END) stressed,
                     COUNT(CASE WHEN grade = 'Critical' THEN 1 END) critical
                FROM rw_site_health_v) LOOP
      p('<div class="rw-hs-summary">');
      p('<div class="rw-hs-island" style="--rw-p:' || s.avg_score || ';--rw-c:' || rw_reef_pkg.health_colour(s.avg_score) || '">'
        || '<div class="rw-ring"><b>' || s.avg_score || '</b></div><div><span>Island average</span><strong>'
        || e(rw_reef_pkg.health_grade(s.avg_score)) || '</strong></div></div>');
      p('<div class="rw-hs-count" style="--rw-c:#2A9D8F"><b>' || s.healthy  || '</b><span>Healthy</span></div>');
      p('<div class="rw-hs-count" style="--rw-c:#E9C46A"><b>' || s.fair     || '</b><span>Fair</span></div>');
      p('<div class="rw-hs-count" style="--rw-c:#F4A261"><b>' || s.stressed || '</b><span>Stressed</span></div>');
      p('<div class="rw-hs-count" style="--rw-c:#E63946"><b>' || s.critical || '</b><span>Critical</span></div>');
      p('</div>');
    END LOOP;

    p('<div class="rw-hs-grid">');
    FOR r IN (SELECT * FROM rw_site_health_v ORDER BY score, site_name) LOOP
      p('<div class="rw-hs" style="--rw-p:' || r.score || ';--rw-c:' || r.colour || '">');
      p('<div class="rw-hs-head"><div class="rw-ring"><b>' || r.score || '</b></div>');
      p('<div><h4>' || e(r.site_name) || '</h4><span class="rw-hs-sub">' || e(r.district)
        || CASE WHEN r.is_protected = 'Y' THEN ' &middot; protected' END || '</span>');
      p('<span class="rw-hs-grade">' || e(r.grade) || '</span></div></div>');
      p('<p class="rw-hs-trend"><span class="fa ' || r.trend_icon || '" aria-hidden="true"></span> ' || e(r.trend_label)
        || ' (' || CASE WHEN r.score_change > 0 THEN '+' END || r.score_change || ')</p>');
      p('<ul class="rw-hs-facts">');
      p('<li><span class="fa fa-exclamation-triangle" aria-hidden="true"></span> ' || r.threats_90d || ' threat reports in 90 days</li>');
      IF r.open_severe > 0 THEN
        p('<li class="is-bad"><span class="fa fa-clock-o" aria-hidden="true"></span> ' || r.open_severe || ' severe report' || CASE WHEN r.open_severe > 1 THEN 's' END || ' waiting for action</li>');
      END IF;
      IF r.avg_bleaching_60d IS NOT NULL THEN
        p('<li><span class="fa fa-sun-o" aria-hidden="true"></span> ' || r.avg_bleaching_60d || '% average bleaching seen</li>');
      END IF;
      p('<li><span class="fa fa-crosshairs" aria-hidden="true"></span> Main threat: ' || e(r.main_threat) || '</li>');
      p('</ul><a class="rw-hs-life" href="' || rw_life_pkg.site_url(r.site_id) || '">Species, care plan and restoration <span class="fa fa-arrow-right" aria-hidden="true"></span></a></div>');
    END LOOP;
    p('</div>');
    RETURN l_out;
  END health_grid;

  ------------------------------------------------------------------------------
  FUNCTION alerts_panel RETURN CLOB IS
    l_out CLOB;
    l_n   PLS_INTEGER := 0;
    PROCEDURE p (s IN VARCHAR2) IS BEGIN l_out := l_out || s; END;
  BEGIN
    FOR k IN (SELECT * FROM rw_alert_kpi_v) LOOP
      p('<div class="rw-al-kpis">');
      p('<div class="' || CASE WHEN k.open_alerts > 0 THEN 'is-warn' END || '"><b>' || k.open_alerts || '</b><span>open alerts</span></div>');
      p('<div class="' || CASE WHEN k.overdue_alerts > 0 THEN 'is-bad' END || '"><b>' || k.overdue_alerts || '</b><span>past their deadline</span></div>');
      p('<div class="is-good"><b>' || NVL(TO_CHAR(k.pct_within_sla) || '%', '&ndash;') || '</b><span>answered on time</span></div>');
      p('<div><b>' || NVL(n1(k.avg_alert_response_hours), '&ndash;') || ' h</b><span>average response</span></div>');
      p('</div>');
    END LOOP;

    p('<ul class="rw-al-list">');
    FOR a IN (SELECT * FROM rw_alerts_v WHERE is_open = 'Y'
               ORDER BY CASE alert_level WHEN 'CRITICAL' THEN 1 WHEN 'HIGH' THEN 2 ELSE 3 END, due_at
               FETCH FIRST 12 ROWS ONLY) LOOP
      l_n := l_n + 1;
      p('<li class="rw-al rw-al--' || LOWER(a.alert_level) || ' rw-al--' || LOWER(a.sla_state) || '">');
      p('<div class="rw-al-clock"><span class="rw-al-level">' || e(a.alert_level) || '</span>'
        || '<span class="rw-cd" data-due="' || a.due_iso || '">' || CASE WHEN a.minutes_left < 0 THEN 'overdue' ELSE a.minutes_left || ' min' END || '</span>'
        || '<small>' || CASE WHEN a.minutes_left < 0 THEN 'past deadline' ELSE 'left to respond' END || '</small></div>');
      p('<div class="rw-al-body"><h4>' || e(a.headline) || '</h4>');
      IF a.details IS NOT NULL THEN p('<p>' || e(a.details) || '</p>'); END IF;
      p('<p class="rw-al-meta"><span class="fa fa-bell-o" aria-hidden="true"></span> Notified: ' || e(a.notify_team)
        || ' &middot; raised ' || TO_CHAR(a.created_at, 'DD Mon HH24:MI')
        || CASE WHEN a.acknowledged_at IS NOT NULL
                THEN ' &middot; <span class="rw-al-ack"><span class="fa fa-check" aria-hidden="true"></span> seen by ' || e(a.acknowledged_by) || '</span>' END
        || '</p></div>');
      p('<div class="rw-al-actions">');
      IF a.report_id IS NOT NULL THEN
        p('<a class="t-Button t-Button--small t-Button--hot" href="' || page_url(7, 'P7_REPORT_ID', a.report_id) || '">Respond</a>');
      END IF;
      IF a.acknowledged_at IS NULL THEN
        p('<button type="button" class="t-Button t-Button--small rw-ack" data-id="' || a.alert_id || '">Acknowledge</button>');
      END IF;
      p('</div></li>');
    END LOOP;
    p('</ul>');
    IF l_n = 0 THEN
      p('<p class="rw-al-empty"><span class="fa fa-check-circle" aria-hidden="true"></span> No open alerts. Every severe report has a response.</p>');
    END IF;
    RETURN l_out;
  END alerts_panel;

  ------------------------------------------------------------------------------
  FUNCTION ai_panel (p_report_id IN NUMBER) RETURN CLOB IS
    l_out CLOB;
    PROCEDURE p (s IN VARCHAR2) IS BEGIN l_out := l_out || s; END;
  BEGIN
    FOR r IN (SELECT v.*, st.type_name AS suggested_type_name
                FROM rw_reports_v v
                LEFT JOIN rw_report_types st ON st.type_code = v.ai_suggested_type
               WHERE v.report_id = p_report_id) LOOP
      p('<div class="rw-ai">');
      p('<div class="rw-ai-head"><span class="fa fa-magic" aria-hidden="true"></span><div><h4>AI triage</h4><span>'
        || CASE WHEN r.ai_source = 'VISION' THEN 'OCI Vision photo analysis + ReefWatch rules' ELSE 'ReefWatch rules engine' END
        || '</span></div></div>');

      p('<div class="rw-ai-sev"><div><span>Reporter said</span><b>' || r.severity || '/5</b></div>'
        || '<div class="' || CASE WHEN r.ai_suggested_severity > r.severity THEN 'is-up' WHEN r.ai_suggested_severity < r.severity THEN 'is-down' END
        || '"><span>AI suggests</span><b>' || NVL(TO_CHAR(r.ai_suggested_severity), '&ndash;') || '/5</b></div></div>');
      IF r.ai_suggested_severity > r.severity THEN
        p('<p class="rw-ai-msg is-warn"><span class="fa fa-arrow-up" aria-hidden="true"></span> The evidence points to a more serious case than reported. Consider raising the severity.</p>');
      END IF;

      CASE r.ai_flag
        WHEN 'CHECK_CATEGORY' THEN
          p('<p class="rw-ai-msg is-warn"><span class="fa fa-random" aria-hidden="true"></span> The photo looks more like <b>' || e(r.suggested_type_name)
            || '</b> than ' || e(r.type_name) || '. Check the category.</p>');
        WHEN 'OFF_TOPIC' THEN
          p('<p class="rw-ai-msg is-bad"><span class="fa fa-ban" aria-hidden="true"></span> The photo does not look like a coastal or marine scene. It may be a mistake or spam.</p>');
        WHEN 'PHOTO_MATCHES' THEN
          p('<p class="rw-ai-msg is-good"><span class="fa fa-check" aria-hidden="true"></span> The photo matches the reported category.</p>');
        ELSE NULL;
      END CASE;

      IF r.ai_notes IS NOT NULL THEN
        p('<p class="rw-ai-notes"><b>Why:</b> ' || e(r.ai_notes) || '</p>');
      END IF;
      IF r.ai_tags IS NOT NULL THEN
        p('<p class="rw-ai-tags"><b>Photo labels:</b> ' || e(r.ai_tags) || '</p>');
      END IF;

      IF r.has_photo = 'Y' THEN
        p('<p class="rw-ai-status">' ||
          CASE r.ai_vision_status
            WHEN 'DONE'    THEN '<span class="fa fa-check-circle" aria-hidden="true"></span> Photo checked by OCI Vision.'
            WHEN 'NO_VISION' THEN '<span class="fa fa-info-circle" aria-hidden="true"></span> OCI Vision is not switched on for this database yet, so the rules engine did the triage.'
            WHEN 'SKIPPED' THEN '<span class="fa fa-info-circle" aria-hidden="true"></span> This photo format or size cannot be sent to OCI Vision.'
            WHEN 'ERROR'   THEN '<span class="fa fa-exclamation-circle" aria-hidden="true"></span> The OCI Vision check failed. Try again.'
            ELSE '<span class="fa fa-hourglass-half" aria-hidden="true"></span> Photo queued for OCI Vision.' END
          || '</p>');
        p('<button type="button" class="t-Button t-Button--small t-Button--iconLeft rw-ai-run" data-id="' || r.report_id
          || '"><span class="t-Icon fa fa-refresh" aria-hidden="true"></span><span class="t-Button-label">Run AI photo check</span></button>');
      END IF;
      p('</div>');
    END LOOP;
    RETURN l_out;
  END ai_panel;

END rw_ui_pkg;
/

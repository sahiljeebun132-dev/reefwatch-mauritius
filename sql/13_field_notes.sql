-- =============================================================================
-- ReefWatch Mauritius - "field notes" charts for the home page and the
-- "How ReefWatch works" page for judges and partners.
-- Run after 12_lagoon_today.sql. Safe to re-run.
--
--   rw_notes_pkg.home_charts  four hand-drawn style SVG charts, rendered in the
--                             database (replaces the four JET charts on Home, so
--                             the home page no longer downloads ~2 MB of chart
--                             JavaScript).
--   rw_notes_pkg.how_it_works the live pipeline: phone -> APEX on Autonomous
--                             Database -> OCI Vision -> NOAA -> scheduler jobs
--                             -> Select AI -> officers, each step with a live
--                             number read from the database.
-- =============================================================================

DECLARE
  PROCEDURE t (k VARCHAR2, en VARCHAR2, fr VARCHAR2, kr VARCHAR2) IS
  BEGIN
    MERGE INTO rw_i18n m USING (SELECT k msg_key FROM dual) s ON (m.msg_key = s.msg_key)
     WHEN MATCHED THEN UPDATE SET m.en = t.en, m.fr = t.fr, m.kr = t.kr
     WHEN NOT MATCHED THEN INSERT (msg_key, en, fr, kr) VALUES (k, t.en, t.fr, t.kr);
  END;
BEGIN
  t('FN_KICKER',  'Field notes', 'Carnet de terrain', 'Kaye teren');
  t('FN_TITLE',   'What the island reported', 'Ce que l''île a signalé', 'Seki lil inn rapporte');
  t('FN_RESP',    'Hours from report to first action', 'Heures entre le signalement et la première action', 'Ler ant rapor ek premie aksion');
  t('FN_RESP_S',  'Monthly average. Lower is better.', 'Moyenne mensuelle. Plus bas, c''est mieux.', 'Mwayenn sak mwa. Pli ba pli bon.');
  t('FN_CAT',     'What people report', 'Ce que les gens signalent', 'Ki dimounn rapporte');
  t('FN_CAT_S',   'All reports so far', 'Tous les signalements', 'Tou rapor ziska ler');
  t('FN_MONTH',   'Reports each month', 'Signalements par mois', 'Rapor sak mwa');
  t('FN_MONTH_S', 'Last four full months', 'Les quatre derniers mois complets', 'Kat dernie mwa konple');
  t('FN_HOT',     'Reefs under most pressure', 'Récifs les plus menacés', 'Resif ki pli anba presion');
  t('FN_HOT_S',   'Threat score, last 30 days. Tap a reef.', 'Score de menace, 30 derniers jours. Touchez un récif.', 'Skor danze, 30 dernie zour. Tap enn resif.');
  t('FN_HOURS',   'h', 'h', 'h');
  t('NAV_HOW',    'How it works', 'Comment ça marche', 'Kouma li marse');
  t('HOW_TITLE',  'How ReefWatch works', 'Comment fonctionne ReefWatch', 'Kouma ReefWatch marse');
  t('HOW_TEXT',   'One report, followed from a fisher''s phone to an officer''s alert. Every number on this page is read live from the database.',
                  'Un signalement suivi du téléphone d''un pêcheur jusqu''à l''alerte d''un agent. Chaque chiffre de cette page est lu en direct dans la base.',
                  'Enn rapor, depi telefonn enn peser ziska lalert enn ofisie. Tou sif lor sa paz-la sorti direk dan baz done.');
  t('HOW_1',  'A fisher, diver or beachgoer reports', 'Un pêcheur, plongeur ou baigneur signale', 'Enn peser, plonzer ouswa beny-lamer rapporte');
  t('HOW_1S', 'Photo, GPS, category and severity, from any phone, in English, French or Kreol. No app store, no account.',
              'Photo, GPS, catégorie et gravité, depuis n''importe quel téléphone, en anglais, français ou kreol. Sans store, sans compte.',
              'Foto, GPS, kategori ek gravite, depi nimport ki telefonn, an angle, franse ouswa kreol. Pa bizin app store ni kont.');
  t('HOW_2',  'Oracle APEX on Autonomous Database 26ai', 'Oracle APEX sur Autonomous Database 26ai', 'Oracle APEX lor Autonomous Database 26ai');
  t('HOW_2S', 'The whole app, its rules and its data live in one Always Free database in Frankfurt.',
              'Toute l''application, ses règles et ses données vivent dans une seule base Always Free à Francfort.',
              'Tou aplikasion, so regleman ek so done dan enn sel baz Always Free Frankfurt.');
  t('HOW_3',  'OCI Vision checks the photo', 'OCI Vision vérifie la photo', 'OCI Vision verifie foto-la');
  t('HOW_3S', 'Every two minutes a job sends new photos to OCI Vision and flags reports whose photo does not match.',
              'Toutes les deux minutes, une tâche envoie les nouvelles photos à OCI Vision et signale celles qui ne correspondent pas.',
              'Sak de minit enn job avoy nouvo foto OCI Vision ek mark bann ki pa koresponn.');
  t('HOW_4',  'NOAA satellites watch the sea', 'Les satellites NOAA surveillent la mer', 'Satelit NOAA vey lamer');
  t('HOW_4S', 'Every six hours the database pulls Coral Reef Watch heat stress for Mauritius and scores every reef.',
              'Toutes les six heures, la base récupère le stress thermique Coral Reef Watch pour Maurice et note chaque récif.',
              'Sak sis er baz done-la pran stres sale Coral Reef Watch pou Moris ek donn sak resif enn skor.');
  t('HOW_5',  'Rules raise alerts with a deadline', 'Les règles lèvent des alertes avec un délai', 'Regleman lev lalert ar enn dat limit');
  t('HOW_5S', 'Severe reports and heat stress open an alert for the right team, with a countdown on the officer console.',
              'Les signalements graves et le stress thermique ouvrent une alerte pour la bonne équipe, avec un compte à rebours.',
              'Rapor grav ek stres sale ouver enn lalert pou bon lekip, ar enn kont-a-rebour.');
  t('HOW_6',  'Select AI answers questions', 'Select AI répond aux questions', 'Select AI reponn kestion');
  t('HOW_6S', 'Ask ReefWatch uses OCI Generative AI over summary views only, never over reporters'' personal data.',
              'Ask ReefWatch utilise OCI Generative AI sur des vues de synthèse, jamais sur les données personnelles.',
              'Ask ReefWatch servi OCI Generative AI lor vi rezime selman, zame lor done personel.');
  t('HOW_7',  'The island sees the result', 'L''île voit le résultat', 'Lil trouv rezilta');
  t('HOW_7S', 'Lagoon Today, the reef map and the Time Machine update for everyone, and Guardians earn points.',
              'Lagoon Today, la carte et la Machine à remonter le récif se mettent à jour pour tous, et les Gardiens gagnent des points.',
              'Lagoon Today, lakart ek Masinn letan resif met azour pou tou dimounn, ek Gardien gagn pwin.');
  t('HOW_LIVE',  'live', 'en direct', 'an direk');
  t('HOW_N1', 'reports filed', 'signalements', 'rapor');
  t('HOW_N1B','with a photo', 'avec photo', 'ar foto');
  t('HOW_N2', 'tables and views', 'tables et vues', 'tab ek vi');
  t('HOW_N3', 'photos checked by Vision', 'photos vérifiées par Vision', 'foto verifie par Vision');
  t('HOW_N4', 'days of satellite record', 'jours de relevés satellite', 'zour rekor satelit');
  t('HOW_N4B','last reading', 'dernière mesure', 'dernie mezir');
  t('HOW_N5', 'alerts opened', 'alertes ouvertes', 'lalert ouver');
  t('HOW_N5B','still open', 'encore ouvertes', 'ankor ouver');
  t('HOW_N6', 'questions answered', 'questions répondues', 'kestion reponn');
  t('HOW_N6B','by Generative AI', 'par l''IA générative', 'par IA zeneratif');
  t('HOW_N7', 'reefs scored today', 'récifs notés aujourd''hui', 'resif gagn skor zordi');
  t('HOW_JOBS', 'Background jobs in the database', 'Tâches de fond dans la base', 'Job dan baz done');
  t('HOW_JOB_LAST', 'last good run', 'dernier passage réussi', 'dernie fwa ki finn marse');
  t('HOW_EVERY', 'every', 'toutes les', 'sak');
  t('HOW_DAYS', 'day(s)', 'jour(s)', 'zour');
  t('HOW_STACK', 'Built with', 'Construit avec', 'Fer avek');
  COMMIT;
END;
/

CREATE OR REPLACE PACKAGE rw_notes_pkg AS
  FUNCTION home_charts RETURN CLOB;
  FUNCTION how_it_works RETURN CLOB;
END rw_notes_pkg;
/

CREATE OR REPLACE PACKAGE BODY rw_notes_pkg AS

  FUNCTION e (p IN VARCHAR2) RETURN VARCHAR2 IS BEGIN RETURN apex_escape.html(p); END;
  FUNCTION n (p IN NUMBER) RETURN VARCHAR2 IS
  BEGIN RETURN TO_CHAR(ROUND(p, 1), 'FM99990.0', 'NLS_NUMERIC_CHARACTERS=''.,'''); END;
  FUNCTION i (p IN NUMBER) RETURN VARCHAR2 IS
  BEGIN RETURN TO_CHAR(ROUND(p), 'FM999G999G990', 'NLS_NUMERIC_CHARACTERS=''. '''); END;

  FUNCTION mon (p IN DATE) RETURN VARCHAR2 IS
  BEGIN
    RETURN TO_CHAR(p, 'Mon', CASE rw_lang WHEN 'FR' THEN 'NLS_DATE_LANGUAGE=FRENCH' ELSE 'NLS_DATE_LANGUAGE=ENGLISH' END);
  END;

  -- the shared "ink" filter: a tiny displacement so lines look drawn, not plotted
  FUNCTION ink_defs (p_id IN VARCHAR2) RETURN VARCHAR2 IS
  BEGIN
    RETURN '<defs><filter id="' || p_id || '-ink" x="-5%" y="-5%" width="110%" height="110%">'
        || '<feTurbulence type="fractalNoise" baseFrequency=".04" numOctaves="2" seed="3"/>'
        || '<feDisplacementMap in="SourceGraphic" scale="2.2"/></filter></defs>';
  END;

  FUNCTION head (p_title IN VARCHAR2, p_sub IN VARCHAR2) RETURN VARCHAR2 IS
  BEGIN
    RETURN '<header><h3>' || e(p_title) || '</h3><p>' || e(p_sub) || '</p></header>';
  END;

  -- 1. response time: a hand-plotted line with the first and last value called out
  FUNCTION resp_chart RETURN CLOB IS
    l CLOB; c_w CONSTANT NUMBER := 420; c_h CONSTANT NUMBER := 190;
    TYPE t_n IS TABLE OF NUMBER INDEX BY PLS_INTEGER;
    TYPE t_s IS TABLE OF VARCHAR2(20) INDEX BY PLS_INTEGER;
    v t_n; m t_s; k PLS_INTEGER := 0; mx NUMBER := 1; x NUMBER; y NUMBER; pts VARCHAR2(4000);
    PROCEDURE a (p VARCHAR2) IS BEGIN l := l || p; END;
  BEGIN
    FOR r IN (SELECT trunc(reported_date, 'MM') mth, ROUND(AVG(response_hours), 1) hrs
                FROM rw_reports_v WHERE response_hours IS NOT NULL
               GROUP BY trunc(reported_date, 'MM') HAVING COUNT(*) >= 5
               ORDER BY 1 DESC FETCH FIRST 6 ROWS ONLY) LOOP
      k := k + 1; v(k) := r.hrs; m(k) := mon(r.mth); mx := GREATEST(mx, r.hrs);
    END LOOP;
    a('<figure class="rw-fn rw-fn--resp">' || head(rw_t('FN_RESP'), rw_t('FN_RESP_S')));
    IF k < 2 THEN RETURN l || '</figure>'; END IF;
    a('<svg viewBox="0 0 ' || c_w || ' ' || c_h || '" role="img" aria-label="' || e(rw_t('FN_RESP')) || '">' || ink_defs('fr'));
    -- faint ruled lines like a notebook page
    FOR g IN 0 .. 3 LOOP
      a('<line x1="0" x2="' || c_w || '" y1="' || (30 + g * 40) || '" y2="' || (30 + g * 40) || '" class="rw-fn-rule"/>');
    END LOOP;
    a('<g filter="url(#fr-ink)">');
    FOR j IN REVERSE 1 .. k LOOP  -- oldest first, left to right
      x := 30 + (k - j) * (c_w - 60) / (k - 1);
      y := 150 - (v(j) / mx) * 120;
      pts := pts || n(x) || ',' || n(y) || ' ';
    END LOOP;
    a('<polyline points="' || pts || '" class="rw-fn-line"/>');
    FOR j IN REVERSE 1 .. k LOOP
      x := 30 + (k - j) * (c_w - 60) / (k - 1);
      y := 150 - (v(j) / mx) * 120;
      a('<circle cx="' || n(x) || '" cy="' || n(y) || '" r="' || CASE WHEN j IN (1, k) THEN 6 ELSE 4 END || '" class="rw-fn-dot' || CASE WHEN j = 1 THEN ' is-now' END || '"/>');
    END LOOP;
    a('</g>');
    FOR j IN REVERSE 1 .. k LOOP
      x := 30 + (k - j) * (c_w - 60) / (k - 1);
      y := 150 - (v(j) / mx) * 120;
      a('<text x="' || n(x) || '" y="' || n(y - 13) || '" class="rw-fn-val' || CASE WHEN j = 1 THEN ' is-now' END || '">' || n(v(j)) || e(rw_t('FN_HOURS')) || '</text>');
      a('<text x="' || n(x) || '" y="182" class="rw-fn-x">' || e(m(j)) || '</text>');
    END LOOP;
    a('</svg></figure>');
    RETURN l;
  END resp_chart;

  -- 2. categories: hatched ink bars, longest first
  FUNCTION cat_chart RETURN CLOB IS
    l CLOB; mx NUMBER; w NUMBER;
    PROCEDURE a (p VARCHAR2) IS BEGIN l := l || p; END;
  BEGIN
    a('<figure class="rw-fn rw-fn--cat">' || head(rw_t('FN_CAT'), rw_t('FN_CAT_S')) || '<ul class="rw-fn-bars">');
    SELECT MAX(c) INTO mx FROM (SELECT COUNT(*) c FROM rw_reports_v GROUP BY type_code);
    FOR r IN (SELECT type_code, type_name, map_colour, COUNT(*) c FROM rw_reports_v
               GROUP BY type_code, type_name, map_colour ORDER BY 4 DESC) LOOP
      w := ROUND(100 * r.c / NULLIF(mx, 0));
      a('<li style="--c:' || e(r.map_colour) || ';--w:' || w || '%"><span class="rw-fn-lab">'
        || e(rw_t('TYPE_' || r.type_code, r.type_name)) || '</span><span class="rw-fn-bar"><i></i></span><b>' || i(r.c) || '</b></li>');
    END LOOP;
    a('</ul></figure>');
    RETURN l;
  END cat_chart;

  -- 3. reports per month: stacked hatched columns, one swatch per category
  FUNCTION month_chart RETURN CLOB IS
    l CLOB; lb VARCHAR2(4000); mx NUMBER := 1; col PLS_INTEGER := 0; y NUMBER; hgt NUMBER; x NUMBER; tot NUMBER;
    c_h CONSTANT NUMBER := 150;
    PROCEDURE a (p VARCHAR2) IS BEGIN l := l || p; END;
  BEGIN
    a('<figure class="rw-fn rw-fn--month">' || head(rw_t('FN_MONTH'), rw_t('FN_MONTH_S')));
    FOR r IN (SELECT month_start, SUM(report_count) t FROM rw_monthly_trend_v
               WHERE month_start < TRUNC(SYSDATE, 'MM') AND month_start >= ADD_MONTHS(TRUNC(SYSDATE, 'MM'), -4)
               GROUP BY month_start) LOOP
      mx := GREATEST(mx, r.t);
    END LOOP;
    a('<svg viewBox="0 0 420 190" role="img" aria-label="' || e(rw_t('FN_MONTH')) || '">' || ink_defs('fm') || '<defs>');
    FOR t IN (SELECT type_code, map_colour FROM rw_report_types) LOOP
      a('<pattern id="fm-' || e(t.type_code) || '" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        || '<rect width="6" height="6" fill="' || e(t.map_colour) || '" fill-opacity=".35"/><line x1="0" y1="0" x2="0" y2="6" stroke="' || e(t.map_colour) || '" stroke-width="3"/></pattern>');
    END LOOP;
    a('</defs><line x1="10" x2="410" y1="160" y2="160" class="rw-fn-base"/><g filter="url(#fm-ink)">');
    FOR mth IN (SELECT DISTINCT month_start FROM rw_monthly_trend_v
                 WHERE month_start < TRUNC(SYSDATE, 'MM') AND month_start >= ADD_MONTHS(TRUNC(SYSDATE, 'MM'), -4)
                 ORDER BY month_start) LOOP
      x := 40 + col * 95; y := 160; col := col + 1; tot := 0;
      FOR r IN (SELECT tv.report_count, rt.type_code FROM rw_monthly_trend_v tv JOIN rw_report_types rt ON rt.type_name = tv.type_name
                 WHERE tv.month_start = mth.month_start ORDER BY rt.type_code) LOOP
        hgt := r.report_count / mx * c_h * .85; tot := tot + r.report_count;
        y := y - hgt;
        a('<rect x="' || n(x) || '" y="' || n(y) || '" width="54" height="' || n(hgt) || '" fill="url(#fm-' || e(r.type_code) || ')" class="rw-fn-seg"/>');
      END LOOP;
      lb := lb || '<text x="' || n(x + 27) || '" y="' || n(y - 7) || '" class="rw-fn-val">' || i(tot) || '</text>'
               || '<text x="' || n(x + 27) || '" y="180" class="rw-fn-x">' || e(mon(mth.month_start)) || '</text>';
    END LOOP;
    a('</g>' || lb || '</svg>');
    a('<ul class="rw-fn-key">');
    FOR t IN (SELECT type_code, type_name, map_colour FROM rw_report_types ORDER BY type_code) LOOP
      a('<li style="--c:' || e(t.map_colour) || '">' || e(rw_t('TYPE_' || t.type_code, t.type_name)) || '</li>');
    END LOOP;
    a('</ul></figure>');
    RETURN l;
  END month_chart;

  -- 4. hotspots: a ranked list with ink bars and alert stamps, each linking to the reef
  FUNCTION hot_chart RETURN CLOB IS
    l CLOB; mx NUMBER; rk PLS_INTEGER := 0;
    PROCEDURE a (p VARCHAR2) IS BEGIN l := l || p; END;
  BEGIN
    a('<figure class="rw-fn rw-fn--hot">' || head(rw_t('FN_HOT'), rw_t('FN_HOT_S')) || '<ol class="rw-fn-rank">');
    SELECT NVL(MAX(hotspot_score), 1) INTO mx FROM rw_hotspots_v;
    FOR r IN (SELECT site_id, site_name, hotspot_score, alert_level FROM rw_hotspots_v
               WHERE hotspot_score > 0 ORDER BY hotspot_score DESC FETCH FIRST 6 ROWS ONLY) LOOP
      rk := rk + 1;
      a('<li class="is-' || LOWER(e(r.alert_level)) || '" style="--w:' || ROUND(100 * r.hotspot_score / mx) || '%"><a href="'
        || e(rw_life_pkg.site_url(r.site_id)) || '"><span class="rw-fn-rk">' || rk || '</span><span class="rw-fn-site">'
        || e(r.site_name) || '</span><span class="rw-fn-bar"><i></i></span><b>' || i(r.hotspot_score) || '</b></a></li>');
    END LOOP;
    a('</ol></figure>');
    RETURN l;
  END hot_chart;

  FUNCTION home_charts RETURN CLOB IS
    l CLOB;
  BEGIN
    l := '<section class="rw-fns"><p class="rw-fns-kicker">' || e(rw_t('FN_KICKER')) || '</p><h2>' || e(rw_t('FN_TITLE')) || '</h2><div class="rw-fns-grid">';
    BEGIN l := l || resp_chart;  EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN l := l || cat_chart;   EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN l := l || month_chart; EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN l := l || hot_chart;   EXCEPTION WHEN OTHERS THEN NULL; END;
    RETURN l || '</div></section>';
  END home_charts;

  ------------------------------------------------------------------ how it works
  FUNCTION how_it_works RETURN CLOB IS
    l CLOB;
    n_rep NUMBER := 0; n_photo NUMBER := 0; n_obj NUMBER := 0; n_vis NUMBER := 0;
    n_days NUMBER := 0; d_last DATE; n_sst NUMBER; n_al NUMBER := 0; n_al_open NUMBER := 0;
    n_ask NUMBER := 0; n_ask_ai NUMBER := 0; n_reefs NUMBER := 0;
    PROCEDURE a (p VARCHAR2) IS BEGIN l := l || p; END;
    PROCEDURE step (p_no PLS_INTEGER, p_ico VARCHAR2, p_big VARCHAR2, p_unit VARCHAR2, p_small VARCHAR2 DEFAULT NULL) IS
    BEGIN
      a('<li class="rw-how-step"><span class="rw-how-no">' || p_no || '</span><span class="rw-how-ico fa ' || p_ico || '" aria-hidden="true"></span>'
        || '<div class="rw-how-txt"><h3>' || e(rw_t('HOW_' || p_no)) || '</h3><p>' || e(rw_t('HOW_' || p_no || 'S')) || '</p></div>'
        || '<div class="rw-how-num"><b>' || e(p_big) || '</b><span>' || e(p_unit) || '</span>'
        || CASE WHEN p_small IS NOT NULL THEN '<small>' || e(p_small) || '</small>' END || '</div></li>');
    END;
  BEGIN
    BEGIN SELECT COUNT(*), SUM(CASE WHEN photo_filename IS NOT NULL OR photo_mimetype IS NOT NULL THEN 1 ELSE 0 END)
            INTO n_rep, n_photo FROM rw_reports; EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN SELECT COUNT(*) INTO n_obj FROM user_objects WHERE object_type IN ('TABLE', 'VIEW') AND object_name LIKE 'RW\_%' ESCAPE '\';
    EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN SELECT COUNT(*) INTO n_vis FROM rw_reports WHERE ai_vision_status = 'DONE'; EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN SELECT COUNT(DISTINCT obs_date), MAX(obs_date) INTO n_days, d_last FROM rw_heat_stress; EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN SELECT sst INTO n_sst FROM rw_heat_status_v; EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN SELECT COUNT(*), SUM(CASE WHEN responded_at IS NULL THEN 1 ELSE 0 END) INTO n_al, n_al_open FROM rw_alerts;
    EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN SELECT COUNT(*), SUM(CASE WHEN answer_source LIKE '%AI%' THEN 1 ELSE 0 END) INTO n_ask, n_ask_ai FROM rw_ask_log;
    EXCEPTION WHEN OTHERS THEN NULL; END;
    BEGIN SELECT COUNT(*) INTO n_reefs FROM rw_sites; EXCEPTION WHEN OTHERS THEN NULL; END;

    a('<div class="rw-hero rw-hero--small"><div class="rw-hero-text"><h1>' || e(rw_t('HOW_TITLE')) || '</h1><p>' || e(rw_t('HOW_TEXT')) || '</p></div></div>');
    a('<section class="rw-how"><ol class="rw-how-flow">');
    step(1, 'fa-camera',     i(n_rep),   rw_t('HOW_N1'), i(n_photo) || ' ' || rw_t('HOW_N1B'));
    step(2, 'fa-database',   i(n_obj),   rw_t('HOW_N2'));
    step(3, 'fa-eye',        i(n_vis),   rw_t('HOW_N3'));
    step(4, 'fa-sun-o',      i(n_days),  rw_t('HOW_N4'),
         CASE WHEN d_last IS NOT NULL THEN rw_t('HOW_N4B') || ' ' || TO_CHAR(d_last, 'DD Mon') || CASE WHEN n_sst IS NOT NULL THEN ' · ' || n(n_sst) || ' °C' END END);
    step(5, 'fa-bell-o',     i(n_al),    rw_t('HOW_N5'), i(NVL(n_al_open, 0)) || ' ' || rw_t('HOW_N5B'));
    step(6, 'fa-comments-o', i(n_ask),   rw_t('HOW_N6'), i(NVL(n_ask_ai, 0)) || ' ' || rw_t('HOW_N6B'));
    step(7, 'fa-dashboard',  i(n_reefs), rw_t('HOW_N7'));
    a('</ol>');

    a('<div class="rw-how-side"><h2>' || e(rw_t('HOW_JOBS')) || '</h2><ul class="rw-how-jobs">');
    BEGIN
      FOR j IN (SELECT job_name, repeat_interval,
                       (SELECT MAX(log_date) FROM user_scheduler_job_run_details d
                         WHERE d.job_name = j.job_name AND d.status = 'SUCCEEDED') last_ok
                  FROM user_scheduler_jobs j WHERE job_name LIKE 'RW\_%' ESCAPE '\' AND enabled = 'TRUE' ORDER BY job_name) LOOP
        a('<li class="' || CASE WHEN j.last_ok IS NOT NULL THEN 'is-ok' ELSE 'is-wait' END || '"><code>' || e(j.job_name) || '</code>'
          || '<span>' || e(rw_t('HOW_EVERY') || ' ' || NVL(REGEXP_SUBSTR(j.repeat_interval, 'INTERVAL=(\d+)', 1, 1, NULL, 1), '1') || ' '
             || CASE REGEXP_SUBSTR(j.repeat_interval, 'FREQ=(\w+)', 1, 1, NULL, 1) WHEN 'MINUTELY' THEN 'min' WHEN 'HOURLY' THEN 'h' WHEN 'DAILY' THEN rw_t('HOW_DAYS') ELSE '' END) || '</span>'
          || CASE WHEN j.last_ok IS NOT NULL THEN '<small>' || e(rw_t('HOW_JOB_LAST')) || ' ' || TO_CHAR(CAST(j.last_ok AS DATE), 'DD Mon HH24:MI') || '</small>' END
          || '</li>');
      END LOOP;
    EXCEPTION WHEN OTHERS THEN NULL;
    END;
    a('</ul><h2>' || e(rw_t('HOW_STACK')) || '</h2><ul class="rw-how-stack">'
      || '<li>Oracle APEX 26.2</li><li>Autonomous Database 26ai (Always Free)</li><li>OCI Vision</li><li>OCI Generative AI · Select AI</li>'
      || '<li>DBMS_SCHEDULER · DBMS_CLOUD</li><li>NOAA Coral Reef Watch</li><li>PL/SQL, SVG, no JavaScript framework</li></ul></div></section>');
    RETURN l;
  END how_it_works;

END rw_notes_pkg;
/

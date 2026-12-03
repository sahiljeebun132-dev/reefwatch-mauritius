-- =============================================================================
-- ReefWatch Mauritius - Lagoon Today, the daily reef bulletin
-- Run after 11_time_machine.sql (uses rw_t, rw_lang, rw_site_health_v,
-- rw_heat_status_v and rw_reports). Safe to re-run.
--
-- Mauritius has weather bulletins but no bulletin for the reef. Lagoon Today
-- gives every reef a verdict for today (Go / Careful / Avoid) for the person
-- asking: a fisher, a skipper or tour guide, or a swimmer and family.
-- The verdict comes from live data:
--   * citizen reports from the last 7 days at that reef (pollution, sargassum,
--     dumping, bleaching),
--   * the Reef Health Score (rw_site_health_v),
--   * NOAA Coral Reef Watch heat stress for Mauritius (rw_heat_status_v),
--   * fixed rules: no fishing in the marine parks, no anchoring on coral, the
--     large-net closed season and the cyclone season.
-- When a reef should be avoided, it names the nearest reef that is fine today,
-- so boats and fishers spread out instead of piling onto stressed reefs.
-- Every card and the whole bulletin can be shared on WhatsApp in English,
-- French or Kreol.
--
-- The rules are general guidance. Fishers and skippers must follow the
-- Fisheries Protection Service, the National Coast Guard and Mauritius
-- Meteorological Services. Season dates are in rw_config so officers can
-- update them without code.
-- =============================================================================

MERGE INTO rw_config c USING (
  SELECT 'NET_CLOSED_SEASON' k, '1001-0228' v, 'Large-net closed season as MMDD-MMDD (Lagoon Today). Check the latest Fisheries notice.' d FROM dual UNION ALL
  SELECT 'CYCLONE_SEASON',      '1101-0430',   'Cyclone season as MMDD-MMDD (Lagoon Today).' FROM dual
) s ON (c.config_key = s.k)
WHEN NOT MATCHED THEN INSERT (config_key, config_value, description) VALUES (s.k, s.v, s.d);

DECLARE
  PROCEDURE t (k VARCHAR2, en VARCHAR2, fr VARCHAR2, kr VARCHAR2) IS
  BEGIN
    MERGE INTO rw_i18n m USING (SELECT k msg_key FROM dual) s ON (m.msg_key = s.msg_key)
     WHEN MATCHED THEN UPDATE SET m.en = t.en, m.fr = t.fr, m.kr = t.kr
     WHEN NOT MATCHED THEN INSERT (msg_key, en, fr, kr) VALUES (k, t.en, t.fr, t.kr);
  END;
BEGIN
  t('NAV_LT',      'Lagoon Today', 'Lagon du jour', 'Lagon Zordi');
  t('LT_TITLE',    'Lagoon Today', 'Lagon du jour', 'Lagon Zordi');
  t('LT_TEXT',     'The reef bulletin for today. Go, careful or avoid for every lagoon, worked out from satellite sea data, reef health and what people reported this week.',
                   'Le bulletin du récif pour aujourd''hui. Allez-y, prudence ou à éviter pour chaque lagon, calculé à partir des données satellite, de la santé du récif et des signalements de la semaine.',
                   'Bilten resif pou zordi. Al, fer atansion ouswa evite pou sak lagon, kalkile ar done satelit, lasante resif ek seki dimoun inn raporte sa semenn-la.');
  t('LT_ROLE',     'I am a', 'Je suis', 'Mo enn');
  t('LT_R_FISHER', 'Fisher', 'Pêcheur', 'Pesker');
  t('LT_R_BOAT',   'Skipper or tour guide', 'Skipper ou guide', 'Skipper ouswa gid');
  t('LT_R_SWIM',   'Swimmer or family', 'Baigneur ou famille', 'Benyer ouswa fami');
  t('LT_ALL',      'All Mauritius', 'Toute l''île', 'Tou Moris');
  t('LT_V0',       'Go', 'Allez-y', 'Al');
  t('LT_V1',       'Careful', 'Prudence', 'Fer atansion');
  t('LT_V2',       'Avoid', 'À éviter', 'Evite');
  t('LT_INSTEAD',  'Better today', 'Mieux aujourd''hui', 'Pli bon zordi');
  t('LT_SHARE',    'Share', 'Partager', 'Partaz');
  t('LT_SHARE_ALL','Share this bulletin on WhatsApp', 'Partager ce bulletin sur WhatsApp', 'Partaz sa bilten-la lor WhatsApp');
  t('LT_NOTES',    'Today''s notes', 'À savoir aujourd''hui', 'Pou kone zordi');
  t('LT_FOR',      'Bulletin for', 'Bulletin pour', 'Bilten pou');
  t('LT_KM',       'km', 'km', 'km');
  t('LT_HEAD',     'ReefWatch - Lagoon Today', 'ReefWatch - Lagon du jour', 'ReefWatch - Lagon Zordi');
  t('LT_NOTE',     'How it works: each reef gets a verdict from the reports people sent in the last 7 days, its Reef Health Score and NOAA satellite heat stress, plus fixed rules (marine parks, net season, cyclone season). The rules are guidance only: always follow the Fisheries Protection Service, the National Coast Guard and Mauritius Meteorological Services. Reports in this demo are sample data.',
                   'Méthode : chaque récif reçoit un verdict selon les signalements des 7 derniers jours, son score de santé et le stress thermique satellite NOAA, plus des règles fixes (parcs marins, saison des filets, saison cyclonique). Ces règles sont indicatives : suivez toujours le Fisheries Protection Service, la Garde côtière nationale et les Services météorologiques de Maurice. Les signalements de cette démo sont des données d''exemple.',
                   'Kouma li marse: sak resif gagn enn verdik dapre rapor 7 dernie zour, so Skor Lasante ek stres sale satelit NOAA, plis bann regleman fix (park marin, sezon pou filet, sezon siklonik). Sa bann regleman-la zis pou gid: touzour swiv Fisheries Protection Service, National Coast Guard ek Meteo Moris. Rapor dan sa demo-la se done egzanp.');
  -- verdict reasons (%1 = number)
  t('LT_OK_FISHER','Nothing reported this week. Good fishing.', 'Rien de signalé cette semaine. Bonne pêche.', 'Nanyen raporte sa semenn-la. Bon lapes.');
  t('LT_OK_BOAT',  'Reef in good shape. Use a mooring buoy, never anchor on coral.', 'Récif en bon état. Utilisez une bouée, jamais l''ancre sur le corail.', 'Resif an bon leta. Servi enn bwe, zame zet lank lor koray.');
  t('LT_OK_SWIM',  'Clean water, nothing reported this week. Enjoy the lagoon.', 'Eau propre, rien de signalé cette semaine. Profitez du lagon.', 'Delo prop, nanyen raporte sa semenn-la. Profite lagon.');
  t('LT_PARK_FISHER','Marine park: fishing is not allowed here. Fish outside the park limits.', 'Parc marin : la pêche est interdite ici. Pêchez hors des limites du parc.', 'Park marin: lapes pa permet isi. Al pes deor limit park.');
  t('LT_PARK_BOAT','Marine park: use the park buoys, no anchoring, no fish feeding, no touching coral.', 'Parc marin : bouées du parc, pas d''ancre, pas de nourrissage, ne pas toucher le corail.', 'Park marin: servi bwe park, pa zet lank, pa donn pwason manze, pa tous koray.');
  t('LT_POLL_FISHER','Pollution reported here this week (%1). Do not fish or eat fish from here until officers clear it.', 'Pollution signalée ici cette semaine (%1). Ne pêchez pas et ne mangez pas le poisson d''ici avant le feu vert des autorités.', 'Polision raporte isi sa semenn-la (%1). Pa pes ek pa manz pwason isi ziska ki lotorite dir li korek.');
  t('LT_POLL_BOAT','Pollution reported here this week (%1). Keep guests out of the water.', 'Pollution signalée ici cette semaine (%1). Gardez les clients hors de l''eau.', 'Polision raporte isi sa semenn-la (%1). Pa les klian rant dan delo.');
  t('LT_POLL_SWIM','Pollution reported here this week (%1). Do not swim until officers clear it.', 'Pollution signalée ici cette semaine (%1). Ne vous baignez pas avant le feu vert des autorités.', 'Polision raporte isi sa semenn-la (%1). Pa benye ziska ki lotorite dir li korek.');
  t('LT_SARG_FISHER','Sargassum seaweed in the lagoon (%1 reports): nets and lines will clog.', 'Sargasses dans le lagon (%1 signalements) : filets et lignes vont s''encrasser.', 'Sargas dan lagon (%1 rapor): filet ek lalign pou bouse.');
  t('LT_SARG_BOAT','Sargassum in the lagoon (%1 reports): watch propellers and water intakes.', 'Sargasses dans le lagon (%1 signalements) : attention aux hélices et prises d''eau.', 'Sargas dan lagon (%1 rapor): get elis ek priz delo.');
  t('LT_SARG_SWIM','Sargassum on the beach (%1 reports): it smells and can irritate skin. Keep small children away.', 'Sargasses sur la plage (%1 signalements) : odeur et irritations. Éloignez les petits.', 'Sargas lor laplaz (%1 rapor): li sant move ek li kapav grat lapo. Pa amenn bann ti zanfan.');
  t('LT_DUMP_SWIM','Waste dumped here this week (%1 reports): wear water shoes and watch for glass.', 'Déchets jetés ici cette semaine (%1 signalements) : chaussures d''eau et attention au verre.', 'Salte zete isi sa semenn-la (%1 rapor): met soulie delo ek get ver kase.');
  t('LT_BLEACH_FISHER','Coral bleaching here (%1 reports this week). Release parrotfish and surgeonfish: they keep weak coral clean.', 'Blanchissement ici (%1 signalements). Relâchez poissons-perroquets et chirurgiens : ils nettoient le corail affaibli.', 'Blansisman isi (%1 rapor sa semenn-la). Larg kakatwa ek sirizien: zot netway koray ki feb.');
  t('LT_BLEACH_BOAT','Coral bleaching here (%1 reports this week). Stressed coral dies if touched or kicked: give it a rest.', 'Blanchissement ici (%1 signalements). Le corail stressé meurt si on le touche : laissez-le se reposer.', 'Blansisman isi (%1 rapor sa semenn-la). Koray stresse mor si tous li ouswa tap li: les li repoze.');
  t('LT_BLEACH_SWIM','Coral is bleaching here: look, but never stand on it.', 'Le corail blanchit ici : regardez, mais ne marchez jamais dessus.', 'Koray pe blansi isi: get li, me zame mars lor li.');
  t('LT_WEAK_FISHER','Reef under stress (Health %1/100): fish lightly and let the young fish go.', 'Récif fragilisé (santé %1/100) : pêchez peu et relâchez les petits.', 'Resif feb (Lasante %1/100): pes enn tigit ek larg bann ti pwason.');
  t('LT_WEAK_BOAT','Reef under stress (Health %1/100): fewer boats here helps it recover.', 'Récif fragilisé (santé %1/100) : moins de bateaux l''aide à récupérer.', 'Resif feb (Lasante %1/100): mwins bato isi ed li refer.');
  t('LT_CROWD_BOAT','Very busy with boats, most of all at weekends: go early or pick a quieter reef.', 'Très fréquenté, surtout le week-end : partez tôt ou choisissez un récif plus calme.', 'Boukou bato, sirtou wikenn: al boner ouswa swazir enn resif pli trankil.');
  -- notes at the top
  t('LT_N_HEAT',   'NOAA heat stress for Mauritius: %1. Report any pale coral you see.', 'Stress thermique NOAA pour Maurice : %1. Signalez tout corail pâle.', 'Stres sale NOAA pou Moris: %1. Raport tou koray pal ki ou trouve.');
  t('LT_N_COOL',   'Sea %1 °C, below the bleaching line. Corals are comfortable.', 'Mer à %1 °C, sous le seuil de blanchissement. Les coraux vont bien.', 'Lamer %1 °C, anba lalimit blansisman. Koray byen.');
  t('LT_N_NET',    'Large-net closed season today: no large nets. The dates are sometimes changed, check the latest Fisheries notice.', 'Fermeture de la pêche aux grands filets aujourd''hui. Les dates changent parfois, vérifiez le dernier avis de la Pêche.', 'Sezon ferme pou gran filet zordi. Bann dat kapav sanze, get dernie avi Lapes.');
  t('LT_N_CYCLONE','Cyclone season: check the Mauritius Meteorological Services bulletin before going to sea.', 'Saison cyclonique : consultez le bulletin de la météo de Maurice avant de sortir en mer.', 'Sezon siklonik: get bilten Meteo Moris avan ou al lamer.');
  t('LT_N_SHOES',  'Wear shoes on the reef flat: stonefish (laf) hide in the sand.', 'Portez des chaussures sur le platier : les poissons-pierres (laf) se cachent dans le sable.', 'Met soulie lor plato resif: laf kasiet dan disab.');
  t('LT_N_BUOY',   'Never anchor on coral. One anchor drop can break 50 years of growth.', 'Ne jetez jamais l''ancre sur le corail. Une ancre peut briser 50 ans de croissance.', 'Zame zet lank lor koray. Enn lank kapav kas 50 an kroisans.');
  t('LT_DUMP_FISHER','Waste dumped here this week (%1 reports): check your catch and nets for plastic.', 'Déchets jetés ici cette semaine (%1 signalements) : vérifiez vos prises et vos filets (plastique).', 'Salte zete isi sa semenn-la (%1 rapor): get si ena plastik dan ou pwason ek ou file.');
  t('LT_DUMP_BOAT','Waste dumped here this week (%1 reports): watch your propeller and keep guests away from the debris.', 'Déchets jetés ici cette semaine (%1 signalements) : attention à l''hélice et éloignez les clients des débris.', 'Salte zete isi sa semenn-la (%1 rapor): fer atansion elis ek pa les klian bengn kot salte.');
  t('LT_WEAK_SWIM','Reef under stress (Health %1/100): look, but do not touch or stand on the coral.', 'Récif fragilisé (santé %1/100) : regardez sans toucher ni marcher sur le corail.', 'Resif feb (Lasante %1/100): gete, me pa tous ni mars lor koray.');
  t('LT_HEAT_BOAT','NOAA heat stress is high (%1): keep snorkellers off stressed coral and report pale patches.', 'Stress thermique NOAA élevé (%1) : éloignez les plongeurs du corail stressé et signalez les zones pâles.', 'Stres sale NOAA for (%1): pa amenn plonzer lor koray fatige, raport bann plas pal.');
  t('LT_OK_FISHER_NET','Nothing reported this week. Large-net closed season is on, so line fishing only.', 'Rien de signalé cette semaine. Fermeture des grands filets en cours : pêche à la ligne seulement.', 'Nanyen raporte sa semenn-la. Sezon ferme pou gran filet: lapes ar ligne selman.');
  t('LT_N_STALE',  'NOAA heat data is %1 days old, so it is not used in today''s advice.', 'Les données NOAA datent de %1 jours : elles ne sont pas utilisées aujourd''hui.', 'Done NOAA ena %1 zour, alor nou pa servi li zordi.');
  COMMIT;
END;
/

CREATE OR REPLACE PACKAGE rw_today_pkg AS
  -- p_request: FISHER, BOAT or SWIM (default FISHER)
  FUNCTION page_html (p_request IN VARCHAR2 DEFAULT NULL) RETURN CLOB;
  -- Verdict for one reef and role: 0 Go, 1 Careful, 2 Avoid (used by tests and Ask)
  FUNCTION verdict (p_site_id IN NUMBER, p_role IN VARCHAR2 DEFAULT 'FISHER') RETURN NUMBER;
END rw_today_pkg;
/

CREATE OR REPLACE PACKAGE BODY rw_today_pkg AS

  TYPE t_reason IS RECORD (sev PLS_INTEGER, icon VARCHAR2(40), txt VARCHAR2(1000));
  TYPE t_reasons IS TABLE OF t_reason;
  TYPE t_site IS RECORD (
    site_id NUMBER, site_name VARCHAR2(100), district VARCHAR2(40), site_type VARCHAR2(20),
    lat NUMBER, lon NUMBER, score NUMBER, verdict PLS_INTEGER, reasons t_reasons);
  TYPE t_sites IS TABLE OF t_site INDEX BY PLS_INTEGER;

  -- NOAA heat status, read once per call; ignored when the feed is stale
  g_heat_read BOOLEAN := FALSE;
  g_baa NUMBER; g_label VARCHAR2(60); g_sst NUMBER; g_age NUMBER;
  c_max_age CONSTANT PLS_INTEGER := 10;

  FUNCTION e (p IN VARCHAR2) RETURN VARCHAR2 IS
  BEGIN
    RETURN apex_escape.html(p);
  END e;

  FUNCTION a (p IN VARCHAR2) RETURN VARCHAR2 IS
  BEGIN
    RETURN apex_escape.html_attribute(p);
  END a;

  FUNCTION today RETURN DATE IS
  BEGIN
    RETURN CAST(SYSTIMESTAMP AT TIME ZONE 'Indian/Mauritius' AS DATE);
  EXCEPTION WHEN OTHERS THEN RETURN SYSDATE;
  END today;

  -- is today inside a MMDD-MMDD window (which may wrap over new year)?
  FUNCTION in_season (p_key IN VARCHAR2) RETURN BOOLEAN IS
    l_v VARCHAR2(40); l_md VARCHAR2(4) := TO_CHAR(today, 'MMDD');
    l_from VARCHAR2(4); l_to VARCHAR2(4);
  BEGIN
    SELECT config_value INTO l_v FROM rw_config WHERE config_key = p_key;
    l_from := SUBSTR(l_v, 1, 4); l_to := SUBSTR(l_v, 6, 4);
    IF l_from IS NULL OR l_to IS NULL THEN RETURN FALSE; END IF;
    IF l_from <= l_to THEN RETURN l_md BETWEEN l_from AND l_to; END IF;
    RETURN l_md >= l_from OR l_md <= l_to;
  EXCEPTION WHEN OTHERS THEN RETURN FALSE;
  END in_season;

  FUNCTION km (lat1 NUMBER, lon1 NUMBER, lat2 NUMBER, lon2 NUMBER) RETURN NUMBER IS
  BEGIN
    RETURN SQRT(POWER((lat2 - lat1) * 111.2, 2) + POWER((lon2 - lon1) * 111.2 * COS(lat1 * 3.14159265 / 180), 2));
  END km;

  PROCEDURE read_heat IS
  BEGIN
    IF g_heat_read THEN RETURN; END IF;
    g_heat_read := TRUE;
    SELECT alert_label, baa, sst, data_age_days INTO g_label, g_baa, g_sst, g_age FROM rw_heat_status_v WHERE ROWNUM = 1;
    IF g_age > c_max_age THEN g_baa := NULL; END IF;
  EXCEPTION WHEN OTHERS THEN g_label := NULL; g_baa := NULL; g_sst := NULL; g_age := NULL;
  END read_heat;

  FUNCTION tx (p_key IN VARCHAR2, p1 IN VARCHAR2 DEFAULT NULL) RETURN VARCHAR2 IS
  BEGIN
    RETURN REPLACE(rw_t(p_key), '%1', p1);
  END tx;

  FUNCTION assess (p_site_id IN NUMBER, p_role IN VARCHAR2) RETURN t_site IS
    s     t_site;
    l_r   t_reasons := t_reasons();
    l_poll NUMBER; l_sarg NUMBER; l_dump NUMBER; l_bleach NUMBER; l_poll_what VARCHAR2(200);
    l_busy VARCHAR2(1);
    PROCEDURE add (p_sev PLS_INTEGER, p_icon VARCHAR2, p_txt VARCHAR2) IS
    BEGIN
      l_r.EXTEND; l_r(l_r.COUNT).sev := p_sev; l_r(l_r.COUNT).icon := p_icon; l_r(l_r.COUNT).txt := p_txt;
    END;
  BEGIN
    SELECT h.site_id, h.site_name, h.district, h.site_type, h.latitude, h.longitude, h.score,
           CASE WHEN LOWER(st.notes) LIKE '%boat%' OR LOWER(st.notes) LIKE '%busiest%' THEN 'Y' ELSE 'N' END
      INTO s.site_id, s.site_name, s.district, s.site_type, s.lat, s.lon, s.score, l_busy
      FROM rw_site_health_v h JOIN rw_sites st ON st.site_id = h.site_id
     WHERE h.site_id = p_site_id;

    SELECT COUNT(CASE WHEN type_code = 'POLLUTION' THEN 1 END),
           COUNT(CASE WHEN type_code = 'SARGASSUM' THEN 1 END),
           COUNT(CASE WHEN type_code = 'ILLEGAL_DUMPING' THEN 1 END),
           COUNT(CASE WHEN type_code = 'CORAL_BLEACHING' THEN 1 END),
           MAX(CASE WHEN type_code = 'POLLUTION' THEN NVL(title, 'water pollution') END)
      INTO l_poll, l_sarg, l_dump, l_bleach, l_poll_what
      FROM rw_reports
     WHERE site_id = p_site_id
       AND status NOT IN ('REJECTED', 'RESOLVED')
       AND reported_at >= SYSTIMESTAMP - INTERVAL '7' DAY;
    l_poll_what := SUBSTR(l_poll_what, 1, 60);

    IF p_role = 'BOAT' THEN
      IF l_poll > 0 THEN add(2, 'fa-tint', tx('LT_POLL_BOAT', l_poll_what)); END IF;
      IF l_bleach >= 2 OR s.score < 35 THEN
        add(2, 'fa-sun-o', CASE WHEN l_bleach > 0 THEN tx('LT_BLEACH_BOAT', l_bleach) ELSE tx('LT_WEAK_BOAT', s.score) END);
      ELSIF l_bleach = 1 THEN add(1, 'fa-sun-o', tx('LT_BLEACH_BOAT', l_bleach));
      ELSIF s.score < 50 THEN add(1, 'fa-heartbeat', tx('LT_WEAK_BOAT', s.score));
      END IF;
      IF l_sarg > 0 THEN add(1, 'fa-leaf', tx('LT_SARG_BOAT', l_sarg)); END IF;
      IF l_dump > 0 THEN add(1, 'fa-trash', tx('LT_DUMP_BOAT', l_dump)); END IF;
      read_heat;
      IF NVL(g_baa, 0) >= 2 THEN add(1, 'fa-thermometer-full', tx('LT_HEAT_BOAT', g_label)); END IF;
      IF l_busy = 'Y' THEN add(CASE WHEN TO_CHAR(today, 'DY', 'NLS_DATE_LANGUAGE=ENGLISH') IN ('SAT', 'SUN') THEN 1 ELSE 0 END, 'fa-ship', tx('LT_CROWD_BOAT')); END IF;
      IF s.site_type = 'MARINE_PARK' THEN add(0, 'fa-anchor', tx('LT_PARK_BOAT')); END IF;
    ELSIF p_role = 'SWIM' THEN
      IF l_poll > 0 THEN add(2, 'fa-tint', tx('LT_POLL_SWIM', l_poll_what)); END IF;
      IF l_dump > 0 THEN add(1, 'fa-trash', tx('LT_DUMP_SWIM', l_dump)); END IF;
      IF l_sarg > 0 THEN add(1, 'fa-leaf', tx('LT_SARG_SWIM', l_sarg)); END IF;
      IF s.score < 35 THEN add(1, 'fa-heartbeat', tx('LT_WEAK_SWIM', s.score));
      ELSIF l_bleach > 0 THEN add(0, 'fa-sun-o', tx('LT_BLEACH_SWIM'));
      END IF;
    ELSE -- FISHER
      IF s.site_type = 'MARINE_PARK' THEN add(2, 'fa-ban', tx('LT_PARK_FISHER')); END IF;
      IF l_poll > 0 THEN add(2, 'fa-tint', tx('LT_POLL_FISHER', l_poll_what)); END IF;
      IF l_sarg > 0 THEN add(1, 'fa-leaf', tx('LT_SARG_FISHER', l_sarg)); END IF;
      IF l_dump > 0 THEN add(1, 'fa-trash', tx('LT_DUMP_FISHER', l_dump)); END IF;
      IF l_bleach > 0 THEN add(1, 'fa-sun-o', tx('LT_BLEACH_FISHER', l_bleach));
      ELSIF s.score < 40 THEN add(1, 'fa-heartbeat', tx('LT_WEAK_FISHER', s.score));
      END IF;
    END IF;

    s.verdict := 0;
    FOR i IN 1 .. l_r.COUNT LOOP s.verdict := GREATEST(s.verdict, l_r(i).sev); END LOOP;
    -- the "all good" line only when nothing at all was reported (a severity-0 report keeps its own line)
    IF s.verdict = 0 AND l_poll + l_sarg + l_dump + l_bleach = 0 THEN
      l_r.EXTEND; l_r(l_r.COUNT).sev := 0; l_r(l_r.COUNT).icon := 'fa-check-circle'; l_r(l_r.COUNT).txt :=
        CASE WHEN p_role = 'FISHER' AND in_season('NET_CLOSED_SEASON') THEN tx('LT_OK_FISHER_NET') ELSE tx('LT_OK_' || p_role) END;
      -- put the "all good" line first
      IF l_r.COUNT > 1 THEN
        DECLARE x t_reason := l_r(l_r.COUNT);
        BEGIN
          FOR i IN REVERSE 2 .. l_r.COUNT LOOP l_r(i) := l_r(i - 1); END LOOP;
          l_r(1) := x;
        END;
      END IF;
    END IF;
    s.reasons := l_r;
    RETURN s;
  END assess;

  FUNCTION norm_role (p IN VARCHAR2) RETURN VARCHAR2 IS
  BEGIN
    RETURN CASE WHEN UPPER(p) IN ('BOAT', 'SWIM') THEN UPPER(p) ELSE 'FISHER' END;
  END norm_role;

  FUNCTION verdict (p_site_id IN NUMBER, p_role IN VARCHAR2 DEFAULT 'FISHER') RETURN NUMBER IS
  BEGIN
    RETURN assess(p_site_id, norm_role(p_role)).verdict;
  END verdict;

  FUNCTION role_url (p_role IN VARCHAR2) RETURN VARCHAR2 IS
  BEGIN
    RETURN apex_page.get_url(p_page => 13, p_request => p_role);
  EXCEPTION WHEN OTHERS THEN
    RETURN 'f?p=' || v('APP_ID') || ':13:' || v('APP_SESSION') || ':' || p_role;
  END role_url;

  FUNCTION page_html (p_request IN VARCHAR2 DEFAULT NULL) RETURN CLOB IS
    l_out   CLOB;
    l_role  VARCHAR2(10) := norm_role(p_request);
    l_sites t_sites;
    l_n     PLS_INTEGER := 0;
    l_cnt   SYS.ODCINUMBERLIST := SYS.ODCINUMBERLIST(0, 0, 0);
    l_best  PLS_INTEGER; l_bestkm NUMBER; l_d NUMBER;
    l_label VARCHAR2(60); l_baa NUMBER; l_sst NUMBER;
    l_date  VARCHAR2(60);
    l_share VARCHAR2(4000);
    TYPE t_vc IS TABLE OF VARCHAR2(30);
    l_roles t_vc := t_vc('FISHER', 'BOAT', 'SWIM');
    l_icons t_vc := t_vc('fa-ship', 'fa-compass', 'fa-life-ring');
    PROCEDURE p (s IN VARCHAR2) IS BEGIN l_out := l_out || s; END;
    PROCEDURE note (icon IN VARCHAR2, txt IN VARCHAR2, cls IN VARCHAR2 DEFAULT NULL) IS
    BEGIN
      p('<li' || CASE WHEN cls IS NOT NULL THEN ' class="' || cls || '"' END || ' data-share="' || a(txt) || '"><span class="fa '
        || icon || '" aria-hidden="true"></span><span>' || e(txt) || '</span></li>');
    END;
  BEGIN
    g_heat_read := FALSE;  -- fresh read for every page view
    l_date := TO_CHAR(today, 'Day DD Month YYYY', 'NLS_DATE_LANGUAGE=' || CASE rw_lang WHEN 'EN' THEN 'ENGLISH' ELSE 'FRENCH' END);
    l_date := REGEXP_REPLACE(INITCAP(l_date), '\s+', ' ');

    FOR r IN (SELECT site_id FROM rw_sites ORDER BY district, site_name) LOOP
      l_n := l_n + 1;
      l_sites(l_n) := assess(r.site_id, l_role);
      l_cnt(l_sites(l_n).verdict + 1) := l_cnt(l_sites(l_n).verdict + 1) + 1;
    END LOOP;

    -- role picker
    p('<div class="rw-lt" data-role="' || l_role || '" data-asked="' || CASE WHEN UPPER(p_request) IN ('FISHER', 'BOAT', 'SWIM') THEN 'Y' ELSE 'N' END || '" data-date="' || a(l_date) || '" data-head="' || a(rw_t('LT_HEAD'))
      || '" data-v0="' || a(rw_t('LT_V0')) || '" data-v1="' || a(rw_t('LT_V1')) || '" data-v2="' || a(rw_t('LT_V2'))
      || '" data-instead="' || a(rw_t('LT_INSTEAD')) || '" data-for="' || a(rw_t('LT_R_' || l_role)) || '" data-all="' || a(rw_t('LT_ALL')) || '">');
    p('<nav class="rw-lt-roles" aria-label="' || a(rw_t('LT_ROLE')) || '"><span>' || e(rw_t('LT_ROLE')) || '</span>');
    FOR i IN 1 .. l_roles.COUNT LOOP
      p('<a class="rw-lt-role' || CASE WHEN l_roles(i) = l_role THEN ' is-on" aria-current="page' END || '" data-role="' || l_roles(i) || '" href="' || role_url(l_roles(i))
        || '"><span class="fa ' || l_icons(i) || '" aria-hidden="true"></span> ' || e(rw_t('LT_R_' || l_roles(i))) || '</a>');
    END LOOP;
    p('</nav>');

    -- district filter (client side)
    p('<nav class="rw-lt-districts"><button type="button" class="rw-lt-d is-on" data-d="">' || e(rw_t('LT_ALL')) || '</button>');
    FOR d IN (SELECT DISTINCT district FROM rw_sites ORDER BY district) LOOP
      p('<button type="button" class="rw-lt-d" data-d="' || a(d.district) || '">' || e(d.district) || '</button>');
    END LOOP;
    p('</nav>');

    -- summary + notes
    read_heat;
    l_label := g_label; l_baa := g_baa; l_sst := g_sst;
    p('<section class="rw-lt-top"><div class="rw-lt-sum"><small>' || e(rw_t('LT_FOR')) || ' ' || e(rw_t('LT_R_' || l_role)) || '</small><h2>' || e(l_date) || '</h2>');
    p('<div class="rw-lt-count"><span class="v0"><b>' || l_cnt(1) || '</b> ' || e(rw_t('LT_V0')) || '</span><span class="v1"><b>' || l_cnt(2) || '</b> '
      || e(rw_t('LT_V1')) || '</span><span class="v2"><b>' || l_cnt(3) || '</b> ' || e(rw_t('LT_V2')) || '</span></div>');
    p('<button type="button" class="rw-lt-wa rw-lt-wa--all"><span class="fa fa-share-alt" aria-hidden="true"></span> ' || e(rw_t('LT_SHARE_ALL')) || '</button></div>');
    p('<div class="rw-lt-notes"><h3>' || e(rw_t('LT_NOTES')) || '</h3><ul>');
    IF g_age > c_max_age THEN
      note('fa-clock-o', tx('LT_N_STALE', g_age));
    ELSIF l_label IS NOT NULL AND NVL(l_baa, 0) >= 1 THEN
      note('fa-thermometer-full', tx('LT_N_HEAT', l_label), 'is-hot');
    ELSIF l_sst IS NOT NULL THEN
      note('fa-thermometer-half', tx('LT_N_COOL', TO_CHAR(l_sst, 'FM90.0')));
    END IF;
    IF in_season('CYCLONE_SEASON') THEN note('fa-cloud', tx('LT_N_CYCLONE')); END IF;
    IF l_role = 'FISHER' AND in_season('NET_CLOSED_SEASON') THEN note('fa-ban', tx('LT_N_NET'), 'is-rule'); END IF;
    IF l_role = 'BOAT' THEN note('fa-anchor', tx('LT_N_BUOY')); END IF;
    IF l_role = 'SWIM' THEN note('fa-exclamation-circle', tx('LT_N_SHOES')); END IF;
    p('</ul></div></section>');

    -- one card per reef
    p('<div class="rw-lt-grid">');
    FOR v IN REVERSE 0 .. 2 LOOP  -- problems first
    FOR i IN 1 .. l_n LOOP
      CONTINUE WHEN l_sites(i).verdict <> v;
      l_best := NULL; l_bestkm := NULL;
      IF l_sites(i).verdict > 0 THEN
        FOR j IN 1 .. l_n LOOP
          IF j <> i AND l_sites(j).verdict = 0 THEN
            l_d := km(l_sites(i).lat, l_sites(i).lon, l_sites(j).lat, l_sites(j).lon);
            IF l_bestkm IS NULL OR l_d < l_bestkm THEN l_best := j; l_bestkm := l_d; END IF;
          END IF;
        END LOOP;
      END IF;
      l_share := NULL;
      FOR k IN 1 .. l_sites(i).reasons.COUNT LOOP
        IF l_sites(i).reasons(k).sev = l_sites(i).verdict THEN
          l_share := SUBSTR(l_share || CASE WHEN l_share IS NOT NULL THEN ' ' END || l_sites(i).reasons(k).txt, 1, 1500);
        END IF;
      END LOOP;
      p('<article class="rw-lt-card is-v' || l_sites(i).verdict || '" data-d="' || a(l_sites(i).district) || '" data-v="' || l_sites(i).verdict
        || '" data-name="' || a(l_sites(i).site_name) || '" data-txt="' || a(l_share) || '"'
        || CASE WHEN l_best IS NOT NULL THEN ' data-alt="' || a(l_sites(l_best).site_name || ' (' || ROUND(l_bestkm) || ' ' || rw_t('LT_KM') || ')') || '"' END || '>');
      p('<header><div><h3>' || e(l_sites(i).site_name) || '</h3><small>' || e(l_sites(i).district) || ' &middot; '
        || e(rw_t('LIFE_HEALTH', 'Health')) || ' ' || l_sites(i).score || '/100</small></div><span class="rw-lt-pill">'
        || e(rw_t('LT_V' || l_sites(i).verdict)) || '</span></header><ul>');
      FOR k IN 1 .. l_sites(i).reasons.COUNT LOOP
        p('<li class="s' || l_sites(i).reasons(k).sev || '"><span class="fa ' || l_sites(i).reasons(k).icon || '" aria-hidden="true"></span><span>'
          || e(l_sites(i).reasons(k).txt) || '</span></li>');
      END LOOP;
      p('</ul>');
      IF l_best IS NOT NULL THEN
        p('<p class="rw-lt-alt"><span class="fa fa-arrow-circle-right" aria-hidden="true"></span> ' || e(rw_t('LT_INSTEAD')) || ': <b>'
          || e(l_sites(l_best).site_name) || '</b> &middot; ' || ROUND(l_bestkm) || ' ' || e(rw_t('LT_KM')) || '</p>');
      END IF;
      p('<button type="button" class="rw-lt-wa"><span class="fa fa-share-alt" aria-hidden="true"></span> ' || e(rw_t('LT_SHARE')) || '</button>');
      p('</article>');
    END LOOP;
    END LOOP;
    p('</div><p class="rw-lt-method">' || e(rw_t('LT_NOTE')) || '</p></div>');

    -- district filter + WhatsApp sharing
    p('<script>' || q'~
(function () {
  var root = document.querySelector('.rw-lt'); if (!root) return;
  var ds = root.dataset, dot = ['🟢', '🟡', '🔴'];
  function cards() { return Array.prototype.slice.call(root.querySelectorAll('.rw-lt-card')).filter(function (c) { return !c.hidden; }); }
  function line(c) {
    var v = +c.dataset.v, s = dot[v] + ' *' + c.dataset.name + '*: ' + ds['v' + v] + '. ' + (c.dataset.txt || '');
    if (c.dataset.alt) s += ' ➡️ ' + ds.instead + ': ' + c.dataset.alt;
    return s;
  }
  function link() {
    if (!/^http/.test(location.protocol)) return '';
    var on = root.querySelector('.rw-lt-role.is-on'), u;
    try { u = new URL(on ? on.href : location.href); } catch (e) { return location.origin + location.pathname; }
    ['session', 'cs', 'clear'].forEach(function (k) { u.searchParams.delete(k); });
    u.hash = root.dataset.place && root.dataset.place !== ds.all ? 'd=' + encodeURIComponent(root.dataset.place) : '';
    return u.toString();
  }
  function sig() { var l = link(); return '\n\nReefWatch Mauritius' + (l ? ' ' + l : ''); }
  // keep the chosen role when the page reloads for another reason (e.g. a language switch)
  try {
    if (ds.asked === 'Y') sessionStorage.setItem('rwLtRole', ds.role);
    else {
      var keep = sessionStorage.getItem('rwLtRole');
      if (keep && keep !== ds.role) {
        var go = root.querySelector('.rw-lt-role[data-role="' + keep + '"]');
        if (go) { location.replace(go.href.split('#')[0] + location.hash); return; }
      }
    }
  } catch (e) {}
  function open(t) { window.open('https://wa.me/?text=' + encodeURIComponent(t), '_blank', 'noopener'); }
  function head(place) { return '🌊 *' + ds.head + '*\n' + ds.date + ' · ' + ds['for'] + ' · ' + place + '\n'; }
  function count() {
    var n = [0, 0, 0]; cards().forEach(function (c) { n[+c.dataset.v]++; });
    ['v0', 'v1', 'v2'].forEach(function (k, i) { var b = root.querySelector('.rw-lt-count .' + k + ' b'); if (b) b.textContent = n[i]; });
  }
  function pick(d) {
    root.querySelectorAll('.rw-lt-d').forEach(function (b) { b.classList.toggle('is-on', b.dataset.d === d); });
    root.querySelectorAll('.rw-lt-card').forEach(function (c) { c.hidden = !!d && c.dataset.d !== d; });
    root.dataset.place = d || ds.all;
    root.querySelectorAll('.rw-lt-role').forEach(function (a) { a.href = a.href.split('#')[0] + (d ? '#d=' + encodeURIComponent(d) : ''); });
    try { history.replaceState(null, '', d ? '#d=' + encodeURIComponent(d) : location.pathname + location.search); } catch (e) {}
    count();
  }
  root.addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b) return;
    if (b.classList.contains('rw-lt-d')) { pick(b.dataset.d); return; }
    if (b.classList.contains('rw-lt-wa--all')) {
      var notes = Array.prototype.map.call(root.querySelectorAll('.rw-lt-notes li'), function (l) { return 'ℹ️ ' + l.dataset.share; });
      var cs = cards().sort(function (x, y) { return y.dataset.v - x.dataset.v; });
      open(head(root.dataset.place || ds.all) + '\n' + cs.map(line).join('\n\n') + (notes.length ? '\n\n' + notes.join('\n') : '') + sig());
      return;
    }
    if (b.classList.contains('rw-lt-wa')) { var c = b.closest('.rw-lt-card'); open(head(c.dataset.d) + '\n' + line(c) + sig()); }
  });
  var m = /#d=([^&]+)/.exec(location.hash); pick(m ? decodeURIComponent(m[1]) : '');
})();
~' || '</script>');
    RETURN l_out;
  END page_html;

END rw_today_pkg;
/

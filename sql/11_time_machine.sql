-- =============================================================================
-- ReefWatch Mauritius - island artwork, live home hero and the Reef Time Machine
-- Run after 10_reef_life.sql (uses rw_t, rw_site_health_v, rw_heat_status_v and
-- rw_life_pkg.site_url). Safe to re-run.
--
--   rw_art_pkg.island_svg    hand-drawn style map of Mauritius (Natural Earth
--                            coastline, smoothed) with lagoon, reef crest and
--                            depth contours; optional live reef dots.
--   rw_art_pkg.home_hero     the home page hero: live island + today's sea.
--   rw_art_pkg.time_machine  drag through the NOAA Coral Reef Watch record for
--                            Mauritius and 12 weeks of projection; each reef is
--                            shaded by its bleaching risk.
--
-- For a longer record (the 2024 and 2025 bleaching seasons), load more NOAA
-- history once:   BEGIN rw_reef_pkg.refresh_heat_stress(1200); END;
-- =============================================================================

DECLARE
  PROCEDURE t (k VARCHAR2, en VARCHAR2, fr VARCHAR2, kr VARCHAR2) IS
  BEGIN
    MERGE INTO rw_i18n m USING (SELECT k msg_key FROM dual) s ON (m.msg_key = s.msg_key)
     WHEN MATCHED THEN UPDATE SET m.en = t.en, m.fr = t.fr, m.kr = t.kr
     WHEN NOT MATCHED THEN INSERT (msg_key, en, fr, kr) VALUES (k, t.en, t.fr, t.kr);
  END;
BEGIN
  t('NAV_TM',      'Reef Time Machine', 'Machine à remonter le récif', 'Masinn letan resif');
  t('TM_TITLE',    'Reef Time Machine', 'Machine à remonter le récif', 'Masinn letan resif');
  t('TM_TEXT',     'Slide through the satellite record of the sea around Mauritius, then twelve weeks into the future, and see which reefs would bleach.',
                   'Parcourez les relevés satellite de la mer autour de Maurice, puis douze semaines dans le futur, et voyez quels récifs blanchiraient.',
                   'Glis atraver rekor satelit lamer otour Moris, apre dou semenn dan lavenir, ek get ki resif ki ti pou blansi.');
  t('TM_PLAY',     'Play', 'Lecture', 'Zwe');
  t('TM_PAUSE',    'Pause', 'Pause', 'Poz');
  t('TM_TODAY',    'Today', 'Aujourd''hui', 'Zordi');
  t('TM_WORST',    'Hottest week on record', 'Semaine la plus chaude', 'Semenn pli so');
  t('TM_AHEAD',    'In 12 weeks', 'Dans 12 semaines', 'Dan 12 semenn');
  t('TM_WEEKOF',   'Week of', 'Semaine du', 'Semenn');
  t('TM_RECORD',   'NOAA satellite record', 'Relevé satellite NOAA', 'Rekor satelit NOAA');
  t('TM_PROJ',     'Projection', 'Projection', 'Projeksion');
  t('TM_SST',      'sea surface', 'surface de la mer', 'lasirfas lamer');
  t('TM_DHW',      'heat stress (°C-weeks)', 'stress thermique (°C-semaines)', 'stres sale (°C-semenn)');
  t('TM_THRESH',   'bleaching line', 'seuil de blanchissement', 'lalimit blansisman');
  t('TM_ATRISK',   'reefs at risk of bleaching', 'récifs menacés de blanchissement', 'resif an risk blansi');
  t('TM_REPORTS',  'bleaching reports from citizens that week', 'signalements de blanchissement cette semaine', 'rapor blansisman sa semenn-la');
  t('TM_MSG0',     'Calm water. The corals are comfortable.', 'Eau calme. Les coraux sont à l''aise.', 'Delo kalm. Koray byen.');
  t('TM_MSG1',     'Warm water. The corals start to feel the heat.', 'Eau chaude. Les coraux commencent à souffrir.', 'Delo so. Koray koumans santi lasaler.');
  t('TM_MSG2',     'Heat stress is building: pale corals likely on the weakest reefs.', 'Le stress thermique monte : coraux pâles probables sur les récifs fragiles.', 'Stres sale pe monte: koray pal lor resif pli feb.');
  t('TM_MSG3',     'Bleaching likely across the island. Survey the reefs and cut every other stress.', 'Blanchissement probable sur toute l''île. Surveillez les récifs et réduisez les autres pressions.', 'Blansisman probab partou. Sirveye resif ek diminie lezot stres.');
  t('TM_MSG4',     'Severe bleaching and coral death likely.', 'Blanchissement sévère et mortalité des coraux probables.', 'Blansisman sever ek lamor koray probab.');
  t('TM_LEG',      'Bleaching risk', 'Risque de blanchissement', 'Risk blansisman');
  t('TM_L0',       'Low', 'Faible', 'Ba');
  t('TM_L1',       'Watch', 'Vigilance', 'Vizilans');
  t('TM_L2',       'Likely', 'Probable', 'Probab');
  t('TM_L3',       'Severe', 'Sévère', 'Sever');
  t('TM_NOTE',     'How it works: weekly sea temperature and degree heating weeks from NOAA Coral Reef Watch (5 km station, southern Mauritius). The future part is a projection: the usual temperature for that week of the year plus today''s anomaly, fading over two months. Each reef''s risk also uses its Health Score today, because stressed reefs bleach sooner.',
                   'Méthode : température de la mer et degrés-semaines de chauffe NOAA Coral Reef Watch (station 5 km, sud de Maurice). Le futur est une projection : la température habituelle de la semaine plus l''anomalie actuelle, qui s''estompe en deux mois. Le risque de chaque récif tient compte de son score de santé actuel, car un récif fragile blanchit plus tôt.',
                   'Kouma li marse: tanperatir lamer ek degre-semenn NOAA Coral Reef Watch (stasion 5 km, sid Moris). Lavenir se enn projeksion: tanperatir normal sa semenn-la plis anomali zordi, ki diminie lor de mwa. Risk sak resif servi osi so Skor Lasante zordi, parski enn resif feb blansi pli vit.');
  t('HERO_TITLE',  '150 km of reef. 1.2 million pairs of eyes.', '150 km de récif. 1,2 million de paires d''yeux.', '150 km resif. 1,2 milion per lizie.');
  t('HERO_TODAY',  'Sea today', 'La mer aujourd''hui', 'Lamer zordi');
  t('HERO_AWAY',   'weeks from the bleaching line at this rate', 'semaines avant le seuil de blanchissement à ce rythme', 'semenn avan lalimit blansisman lor sa ritm-la');
  t('HERO_OVER',   'above the bleaching line', 'au-dessus du seuil de blanchissement', 'lao lalimit blansisman');
  t('HERO_TAP',    'Tap a reef to see who lives there and how to help it recover.', 'Touchez un récif pour voir qui y vit et comment l''aider.', 'Tous enn resif pou get ki viv laba ek kouma ed li.');
  t('HERO_TM',     'Open the Reef Time Machine', 'Ouvrir la machine à remonter le récif', 'Ouver Masinn letan resif');
  COMMIT;
END;
/

CREATE OR REPLACE PACKAGE rw_art_pkg AS
  -- Map projection used by the island artwork (viewBox units)
  FUNCTION px (p_lon IN NUMBER) RETURN NUMBER DETERMINISTIC;
  FUNCTION py (p_lat IN NUMBER) RETURN NUMBER DETERMINISTIC;
  -- Island drawing. p_dots='Y' adds one live dot per reef (coloured by Health Score)
  FUNCTION island_svg (p_id IN VARCHAR2, p_dots IN VARCHAR2 DEFAULT 'N', p_labels IN VARCHAR2 DEFAULT 'Y') RETURN CLOB;
  FUNCTION home_hero RETURN CLOB;
  FUNCTION time_machine RETURN CLOB;
END rw_art_pkg;
/

CREATE OR REPLACE PACKAGE BODY rw_art_pkg AS

  c_coast CONSTANT VARCHAR2(4000) := 'M486.0 264.0C486.4 269.8 483.3 278.7 482.2 287.0C481.1 295.3 481.6 304.3 479.4 314.0C477.2 323.7 471.4 337.3 469.1 345.0C466.7 352.7 464.8 355.0 465.3 360.0C465.8 365.0 474.7 371.2 471.9 375.0C469.1 378.8 456.8 378.2 448.4 383.0C439.9 387.8 427.9 396.7 421.1 404.0C414.4 411.3 409.1 420.3 408.0 427.0C406.9 433.7 413.4 440.0 414.5 444.0C415.6 448.0 413.9 448.5 414.5 451.0C415.2 453.5 417.2 456.8 418.3 459.0C419.4 461.2 421.1 461.3 421.1 464.0C421.1 466.7 419.9 473.0 418.3 475.0C416.7 477.0 414.1 475.8 411.7 476.0C409.4 476.2 405.9 475.7 404.2 476.0C402.5 476.3 404.2 473.7 401.4 478.0C398.6 482.3 390.7 496.3 387.3 502.0C383.8 507.7 384.0 509.0 380.7 512.0C377.4 515.0 382.7 514.3 367.5 520.0C352.3 525.7 315.5 539.8 289.5 546.0C263.5 552.2 229.5 555.3 211.5 557.0C193.5 558.7 193.8 558.8 181.4 556.0C169.0 553.2 148.5 542.8 137.2 540.0C126.0 537.2 121.1 537.8 113.7 539.0C106.4 540.2 105.4 553.8 93.1 547.0C80.7 540.2 50.8 508.3 39.5 498.0C28.2 487.7 28.2 489.5 25.4 485.0C22.6 480.5 20.8 474.5 22.6 471.0C24.3 467.5 29.6 464.2 35.7 464.0C41.8 463.8 53.0 469.3 59.2 470.0C65.5 470.7 69.9 470.7 73.3 468.0C76.8 465.3 78.3 461.0 79.9 454.0C81.5 447.0 82.2 432.3 82.7 426.0C83.2 419.7 84.3 418.7 82.7 416.0C81.2 413.3 73.8 414.8 73.3 410.0C72.8 405.2 78.8 400.2 79.9 387.0C81.0 373.8 78.8 345.3 79.9 331.0C81.0 316.7 84.3 308.8 86.5 301.0C88.7 293.2 88.5 294.2 93.1 284.0C97.6 273.8 109.2 248.5 113.7 240.0C118.3 231.5 118.6 234.7 120.3 233.0C122.0 231.3 120.2 233.7 124.1 230.0C128.0 226.3 138.8 214.7 143.8 211.0C148.8 207.3 149.0 209.7 154.2 208.0C159.3 206.3 170.3 202.7 174.8 201.0C179.4 199.3 177.5 201.3 181.4 198.0C185.3 194.7 195.0 187.0 198.3 181.0C201.6 175.0 200.7 168.2 201.2 162.0C201.6 155.8 198.8 151.5 201.2 144.0C203.5 136.5 210.7 127.5 215.3 117.0C219.8 106.5 225.6 88.7 228.4 81.0C231.2 73.3 230.5 73.8 232.2 71.0C233.9 68.2 233.7 68.5 238.8 64.0C243.8 59.5 257.2 47.8 262.3 44.0C267.3 40.2 265.4 41.5 268.8 41.0C272.3 40.5 280.1 41.7 282.9 41.0C285.8 40.3 284.0 38.7 285.8 37.0C287.5 35.3 291.6 33.5 293.3 31.0C295.0 28.5 293.9 24.0 296.1 22.0C298.3 20.0 301.9 19.0 306.4 19.0C311.0 19.0 313.8 19.5 323.4 22.0C332.9 24.5 355.3 30.8 363.8 34.0C372.2 37.2 371.3 38.2 374.1 41.0C376.9 43.8 380.7 46.5 380.7 51.0C380.7 55.5 374.6 63.5 374.1 68.0C373.6 72.5 376.2 74.7 377.9 78.0C379.6 81.3 382.3 83.5 384.5 88.0C386.7 92.5 388.2 100.0 391.0 105.0C393.9 110.0 399.2 113.8 401.4 118.0C403.6 122.2 403.1 126.8 404.2 130.0C405.3 133.2 406.7 135.8 408.0 137.0C409.2 138.2 409.5 137.3 411.7 137.0C413.9 136.7 418.9 135.0 421.1 135.0C423.3 135.0 422.1 135.3 424.9 137.0C427.7 138.7 435.8 142.5 438.0 145.0C440.2 147.5 438.5 145.5 438.0 152.0C437.6 158.5 434.0 177.0 435.2 184.0C436.5 191.0 442.7 190.8 445.6 194.0C448.4 197.2 449.3 197.0 452.1 203.0C455.0 209.0 457.9 221.8 462.5 230.0C467.0 238.2 475.5 246.3 479.4 252.0C483.3 257.7 485.5 258.2 486.0 264.0Z';

  FUNCTION e (p IN VARCHAR2) RETURN VARCHAR2 IS BEGIN RETURN apex_escape.html(p); END;
  FUNCTION n1 (p IN NUMBER) RETURN VARCHAR2 IS BEGIN RETURN TO_CHAR(ROUND(p, 1), 'FM99990.0', 'NLS_NUMERIC_CHARACTERS=''.,'''); END;
  FUNCTION n2 (p IN NUMBER) RETURN VARCHAR2 IS BEGIN RETURN TO_CHAR(ROUND(p, 2), 'FM99990.00', 'NLS_NUMERIC_CHARACTERS=''.,'''); END;

  FUNCTION px (p_lon IN NUMBER) RETURN NUMBER DETERMINISTIC IS
  BEGIN RETURN ROUND(((p_lon - 57) * 1000 - 280) * 0.94, 1); END;
  FUNCTION py (p_lat IN NUMBER) RETURN NUMBER DETERMINISTIC IS
  BEGIN RETURN ROUND((-20 - p_lat) * 1000 + 40, 1); END;

  -- Health grade colours of the Lagoon palette
  FUNCTION grade_colour (p_score IN NUMBER) RETURN VARCHAR2 IS
  BEGIN
    RETURN CASE WHEN p_score >= 80 THEN '#1F9C8F' WHEN p_score >= 60 THEN '#E3A33A'
                WHEN p_score >= 40 THEN '#E0703A' ELSE '#C8372D' END;
  END;

  FUNCTION island_svg (p_id IN VARCHAR2, p_dots IN VARCHAR2 DEFAULT 'N', p_labels IN VARCHAR2 DEFAULT 'Y') RETURN CLOB IS
    l CLOB;
    PROCEDURE a (p VARCHAR2) IS BEGIN l := l || p; END;
    FUNCTION ring (p_scale NUMBER, p_cls VARCHAR2) RETURN VARCHAR2 IS
    BEGIN
      RETURN '<use href="#' || p_id || '-coast" class="' || p_cls || '" transform="translate(288 278) scale(' || n2(p_scale) || ') translate(-288 -278)"/>';
    END;
  BEGIN
    a('<svg class="rw-isl" id="' || p_id || '" viewBox="-70 -60 650 700" role="img" aria-label="Map of Mauritius">');
    a('<defs><path id="' || p_id || '-coast" d="' || c_coast || '"/>');
    a('<pattern id="' || p_id || '-hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="7" class="rw-isl-hatch"/></pattern></defs>');
    a('<rect class="rw-isl-sea" x="-70" y="-60" width="650" height="700"/>');
    a('<g class="rw-isl-depth">' || ring(1.62, 'c4') || ring(1.44, 'c3') || ring(1.28, 'c2') || ring(1.15, 'c1') || '</g>');
    a('<use href="#' || p_id || '-coast" class="rw-isl-lagoon"/>');
    a(ring(1.045, 'rw-isl-crest'));
    a('<use href="#' || p_id || '-coast" class="rw-isl-land"/>');
    a('<use href="#' || p_id || '-coast" class="rw-isl-tex" fill="url(#' || p_id || '-hatch)"/>');
    -- a few hand-drawn peaks: Le Pouce and Pieter Both, the Black River gorges, Le Morne Brabant
    a('<g class="rw-isl-relief">');
    a('<path d="M' || px(57.52) || ' ' || py(-20.20) || 'l9 -16 7 10 6 -7 9 13"/>');
    a('<path d="M' || px(57.43) || ' ' || py(-20.38) || 'l10 -18 8 11 7 -9 11 16"/>');
    a('<path d="M' || px(57.55) || ' ' || py(-20.33) || 'l7 -12 6 8 5 -5 7 9"/>');
    a('<path d="M' || px(57.325) || ' ' || py(-20.448) || 'l9 -15 6 6 10 11"/>');
    a('</g>');
    IF p_labels = 'Y' THEN
      a('<g class="rw-isl-lbl">');
      a('<text x="' || px(57.405) || '" y="' || py(-20.16) || '" text-anchor="end">Port Louis</text>');
      a('<text x="' || px(57.745) || '" y="' || py(-20.395) || '">Mahébourg</text>');
      a('<text x="' || px(57.30) || '" y="' || py(-20.50) || '" text-anchor="end">Le Morne</text>');
      a('<text x="' || px(57.625) || '" y="' || py(-19.975) || '">Grand Baie</text>');
      a('<text class="rw-isl-ocean" x="-40" y="600">Indian Ocean</text>');
      a('</g>');
      a('<g class="rw-isl-north" transform="translate(520 0)"><path d="M0 -26 L8 6 L0 0 L-8 6Z"/><text y="22" text-anchor="middle">N</text></g>');
    END IF;
    IF p_dots = 'Y' THEN
      a('<g class="rw-isl-dots">');
      FOR r IN (SELECT site_id, site_name, longitude, latitude, score, grade, reef_area_ha FROM rw_site_health_v ORDER BY score DESC) LOOP
        a('<a href="' || e(rw_life_pkg.site_url(r.site_id)) || '" class="rw-dot' || CASE WHEN r.score < 40 THEN ' is-critical' END
          || '" style="--c:' || grade_colour(r.score) || '" transform="translate(' || px(r.longitude) || ' ' || py(r.latitude) || ')">'
          || '<title>' || e(r.site_name) || ': ' || r.score || ' (' || e(r.grade) || ')</title>'
          || '<circle class="rw-dot-halo" r="' || n1(9 + LEAST(r.reef_area_ha, 400) / 40) || '"/>'
          || '<circle class="rw-dot-core" r="6.5"/></a>');
      END LOOP;
      a('</g>');
    END IF;
    a('</svg>');
    RETURN l;
  END island_svg;

  FUNCTION home_hero RETURN CLOB IS
    l CLOB;
    l_sst NUMBER; l_thr NUMBER; l_wk NUMBER; l_deg NUMBER;
    PROCEDURE a (p VARCHAR2) IS BEGIN l := l || p; END;
  BEGIN
    BEGIN
      SELECT sst, bleaching_threshold, weeks_to_threshold, degrees_to_threshold INTO l_sst, l_thr, l_wk, l_deg FROM rw_heat_status_v;
    EXCEPTION WHEN OTHERS THEN NULL;
    END;
    a('<section class="rw-h"><div class="rw-h-text">');
    a('<p class="rw-h-kicker"><span class="rw-live-dot" aria-hidden="true"></span>' || e(rw_t('HOME_EYEBROW')) || '</p>');
    a('<h1>' || e(rw_t('HERO_TITLE')) || '</h1>');
    a('<p class="rw-h-lead">' || e(rw_t('HOME_TEXT')) || '</p>');
    a('<div class="rw-h-cta"><a class="rw-btn rw-btn--coral" href="' || e(apex_page.get_url(p_page => 2)) || '"><span class="fa fa-camera" aria-hidden="true"></span>'
      || e(rw_t('HOME_CTA_REPORT')) || '</a>');
    a('<a class="rw-btn rw-btn--line" href="' || e(apex_page.get_url(p_page => 12)) || '"><span class="fa fa-history" aria-hidden="true"></span>'
      || e(rw_t('HERO_TM')) || '</a>');
    a('<a class="rw-btn rw-btn--line" href="' || e(apex_page.get_url(p_page => 13)) || '"><span class="fa fa-sun-o" aria-hidden="true"></span>'
      || e(rw_t('NAV_LT', 'Lagoon Today')) || '</a></div>');
    IF l_sst IS NOT NULL THEN
      a('<dl class="rw-h-today"><div><dt>' || e(rw_t('HERO_TODAY')) || '</dt><dd>' || n1(l_sst) || ' °C</dd></div>');
      a('<div><dt>' || e(rw_t('TM_THRESH')) || '</dt><dd>' || n1(l_thr) || ' °C</dd></div>');
      IF l_deg < 0 THEN
        a('<div class="is-hot"><dt>' || e(rw_t('HERO_OVER')) || '</dt><dd>+' || n1(-l_deg) || ' °C</dd></div>');
      ELSIF l_wk IS NOT NULL THEN
        a('<div><dt>' || e(rw_t('HERO_AWAY')) || '</dt><dd>' || l_wk || '</dd></div>');
      END IF;
      a('</dl>');
    END IF;
    a('</div><figure class="rw-h-map">' || island_svg('rw-home-isl', 'Y', 'Y'));
    a('<figcaption><span class="rw-key"><i style="--c:#1F9C8F"></i>Healthy</span><span class="rw-key"><i style="--c:#E3A33A"></i>Fair</span>'
      || '<span class="rw-key"><i style="--c:#E0703A"></i>Stressed</span><span class="rw-key"><i style="--c:#C8372D"></i>Critical</span>'
      || '<span class="rw-h-tap">' || e(rw_t('HERO_TAP')) || '</span></figcaption></figure></section>');
    RETURN l;
  END home_hero;

  FUNCTION time_machine RETURN CLOB IS
    l CLOB;
    l_mmm NUMBER;
    l_first BOOLEAN;
    PROCEDURE a (p VARCHAR2) IS BEGIN l := l || p; END;
    FUNCTION jt (k VARCHAR2) RETURN VARCHAR2 IS
    BEGIN RETURN '"' || k || '":"' || REPLACE(REPLACE(rw_t(k), '\', '\\'), '"', '\"') || '"'; END;
  BEGIN
    SELECT mmm INTO l_mmm FROM rw_heat_status_v;
    a('<div class="rw-tm" id="rw-tm">');
    a('<div class="rw-tm-stage"><div class="rw-tm-map">' || island_svg('rw-tm-isl', 'N', 'Y') || '</div>');
    a('<aside class="rw-tm-panel" aria-live="polite">');
    a('<p class="rw-tm-kind" id="rw-tm-kind"></p><h2 class="rw-tm-date" id="rw-tm-date"></h2>');
    a('<div class="rw-tm-read"><div><b id="rw-tm-sst"></b><span>' || e(rw_t('TM_SST')) || '</span></div>');
    a('<div><b id="rw-tm-dhw"></b><span>' || e(rw_t('TM_DHW')) || '</span></div></div>');
    a('<p class="rw-tm-alert" id="rw-tm-alert"></p>');
    a('<p class="rw-tm-risk"><b id="rw-tm-n"></b> / <span id="rw-tm-of"></span> ' || e(rw_t('TM_ATRISK')) || '</p>');
    a('<p class="rw-tm-msg" id="rw-tm-msg"></p>');
    a('<p class="rw-tm-rep" id="rw-tm-rep"></p>');
    a('<div class="rw-tm-leg"><span>' || e(rw_t('TM_LEG')) || '</span><i class="r0"></i>' || e(rw_t('TM_L0')) || '<i class="r1"></i>' || e(rw_t('TM_L1'))
      || '<i class="r2"></i>' || e(rw_t('TM_L2')) || '<i class="r3"></i>' || e(rw_t('TM_L3')) || '</div>');
    a('</aside></div>');
    a('<div class="rw-tm-time"><div class="rw-tm-ctl"><button type="button" class="rw-btn rw-btn--ink" id="rw-tm-play"><span class="fa fa-play" aria-hidden="true"></span><span id="rw-tm-playl"></span></button>');
    a('<button type="button" class="rw-chip" data-jump="worst">' || e(rw_t('TM_WORST')) || '</button>');
    a('<button type="button" class="rw-chip" data-jump="today">' || e(rw_t('TM_TODAY')) || '</button>');
    a('<button type="button" class="rw-chip" data-jump="ahead">' || e(rw_t('TM_AHEAD')) || '</button></div>');
    a('<svg class="rw-tm-chart" id="rw-tm-chart" viewBox="0 0 1000 170" preserveAspectRatio="none" aria-hidden="true"></svg>');
    a('<div class="rw-tm-axis" id="rw-tm-axis"></div>');
    a('<input type="range" class="rw-tm-slider" id="rw-tm-slider" min="0" max="10" value="0" aria-label="Week">');
    a('</div><p class="rw-tm-note">' || e(rw_t('TM_NOTE')) || '</p></div>');

    -- data for the script
    a('<script type="application/json" id="rw-tm-data">{"mmm":' || n2(l_mmm) || ',"lang":"' || LOWER(rw_lang) || '","t":{');
    a(jt('TM_PLAY') || ',' || jt('TM_PAUSE') || ',' || jt('TM_WEEKOF') || ',' || jt('TM_RECORD') || ',' || jt('TM_PROJ') || ',' || jt('TM_THRESH') || ',');
    a(jt('TM_REPORTS') || ',' || jt('TM_MSG0') || ',' || jt('TM_MSG1') || ',' || jt('TM_MSG2') || ',' || jt('TM_MSG3') || ',' || jt('TM_MSG4') || ',' || jt('TM_TODAY'));
    a('},"baa":[');
    FOR i IN 0 .. 7 LOOP
      a(CASE WHEN i > 0 THEN ',' END || '["' || rw_reef_pkg.baa_label(i) || '","' || rw_reef_pkg.baa_colour(i) || '"]');
    END LOOP;
    a('],"days":[');
    l_first := TRUE;
    FOR r IN (SELECT TO_CHAR(obs_date, 'YYYY-MM-DD') d, sst_90, dhw, baa_7day_max FROM rw_heat_stress
               WHERE obs_date >= ADD_MONTHS(TRUNC(SYSDATE), -36) AND sst_90 IS NOT NULL ORDER BY obs_date) LOOP
      a(CASE WHEN NOT l_first THEN ',' END || '["' || r.d || '",' || n2(r.sst_90) || ',' || n2(NVL(r.dhw, 0)) || ',' || NVL(r.baa_7day_max, 0) || ']');
      l_first := FALSE;
    END LOOP;
    a('],"sites":[');
    l_first := TRUE;
    FOR r IN (SELECT site_id, site_name, longitude, latitude, score FROM rw_site_health_v ORDER BY site_id) LOOP
      a(CASE WHEN NOT l_first THEN ',' END || '{"id":' || r.site_id || ',"n":"' || REPLACE(r.site_name, '"', '') || '","x":' || n1(px(r.longitude))
        || ',"y":' || n1(py(r.latitude)) || ',"s":' || r.score || ',"u":"' || rw_life_pkg.site_url(r.site_id) || '"}');
      l_first := FALSE;
    END LOOP;
    a('],"rep":[');
    l_first := TRUE;
    FOR r IN (SELECT site_id, TO_CHAR(TRUNC(reported_at), 'YYYY-MM-DD') d FROM rw_reports
               WHERE type_code = 'CORAL_BLEACHING' AND status <> 'REJECTED' AND site_id IS NOT NULL ORDER BY reported_at) LOOP
      a(CASE WHEN NOT l_first THEN ',' END || '[' || r.site_id || ',"' || r.d || '"]');
      l_first := FALSE;
    END LOOP;
    a(']}</script>');
    a('<script>' || q'~
(function () {
  var D = JSON.parse(document.getElementById('rw-tm-data').textContent), T = D.t, mmm = D.mmm;
  var root = document.getElementById('rw-tm'), svg = document.getElementById('rw-tm-isl');
  var NS = 'http://www.w3.org/2000/svg', DAY = 86400000;
  function el(n, at, p) { var x = document.createElementNS(NS, n); for (var k in at) x.setAttribute(k, at[k]); if (p) p.appendChild(x); return x; }
  function dt(s) { return new Date(s + 'T00:00:00Z'); }
  function iso(d) { return d.toISOString().slice(0, 10); }
  var loc = D.lang === 'fr' ? 'fr-FR' : 'en-GB';
  function fmt(d, o) { return d.toLocaleDateString(loc, o || { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }); }
  if (!D.days.length) { root.innerHTML = '<p>No NOAA data loaded yet.</p>'; return; }

  // daily series -> weeks (history)
  var days = D.days.map(function (r) { return { d: dt(r[0]), sst: r[1], dhw: r[2], baa: r[3] }; });
  var W = [], i, j;
  for (i = 0; i < days.length; i += 7) {
    var ch = days.slice(i, i + 7), s = 0, b = 0;
    ch.forEach(function (x) { s += x.sst; b = Math.max(b, x.baa); });
    W.push({ d: ch[ch.length - 1].d, sst: s / ch.length, dhw: ch[ch.length - 1].dhw, baa: b, proj: false });
  }
  var nowIdx = W.length - 1, last = days[days.length - 1];

  // projection: usual temperature for that day of year + today's anomaly fading over ~8 weeks
  function doy(d) { return Math.floor((d - Date.UTC(d.getUTCFullYear(), 0, 1)) / DAY); }
  function clim(d) {
    var k = doy(d), s = 0, n = 0;
    days.forEach(function (x) {
      if (last.d - x.d > 200 * DAY) { var dd = Math.abs(doy(x.d) - k); if (dd > 182) dd = 365 - dd; if (dd <= 4) { s += x.sst; n++; } }
    });
    return n ? s / n : null;
  }
  var tail = days.slice(-7), an = 0, an_n = 0;
  tail.forEach(function (x) { var c = clim(x.d); if (c !== null) { an += x.sst - c; an_n++; } });
  an = an_n ? an / an_n : 0;
  var hs = days.slice(-84).map(function (x) { var h = x.sst - mmm; return h >= 1 ? h : 0; });
  var calc0 = hs.reduce(function (p, c) { return p + c; }, 0) / 7, off = last.dhw - calc0;
  var trend = 0; if (days.length > 14) { trend = (last.sst - days[days.length - 15].sst) / 2; }
  var dayN = 0, wk = [];
  for (i = 1; i <= 84; i++) {
    var d = new Date(last.d.getTime() + i * DAY), c = clim(d), sst;
    sst = c !== null ? c + an * Math.exp(-i / 56) : last.sst + trend * i / 7 * Math.exp(-i / 56);
    var h = sst - mmm; hs.push(h >= 1 ? h : 0); hs.shift();
    var dhw = Math.max(0, hs.reduce(function (p, c) { return p + c; }, 0) / 7 + off * Math.max(0, 1 - i / 84));
    var baa = h <= 0 ? 0 : (h < 1 ? 1 : (dhw < 4 ? 2 : (dhw < 8 ? 3 : (dhw < 12 ? 4 : (dhw < 16 ? 5 : (dhw < 20 ? 6 : 7))))));
    wk.push({ sst: sst, dhw: dhw, baa: baa });
    if (i % 7 === 0) {
      var s2 = 0, b2 = 0; wk.forEach(function (x) { s2 += x.sst; b2 = Math.max(b2, x.baa); });
      W.push({ d: d, sst: s2 / 7, dhw: dhw, baa: b2, proj: true }); wk = [];
    }
  }

  // reefs on the map
  var dotsG = el('g', { 'class': 'rw-tm-dots' }, svg), sparks = el('g', { 'class': 'rw-tm-sparks' }, svg);
  var sea = svg.querySelector('.rw-isl-sea');
  D.sites.forEach(function (s) {
    var a = el('a', { href: s.u, transform: 'translate(' + s.x + ' ' + s.y + ')', 'class': 'rw-tm-dot' }, dotsG);
    el('title', {}, a).textContent = s.n;
    s.halo = el('circle', { r: 18, 'class': 'h' }, a); s.core = el('circle', { r: 7, 'class': 'c' }, a);
  });
  function risk(dhw, score) { var e = dhw * (1 + (65 - score) / 100); return e < 1 ? 0 : (e < 4 ? 1 : (e < 8 ? 2 : 3)); }
  var RC = ['#1F9C8F', '#E3A33A', '#E0703A', '#C8372D'];
  function mix(a, b, t) {
    var pa = [1, 3, 5].map(function (k) { return parseInt(a.substr(k, 2), 16); }), pb = [1, 3, 5].map(function (k) { return parseInt(b.substr(k, 2), 16); });
    return 'rgb(' + pa.map(function (v, k) { return Math.round(v + (pb[k] - v) * t); }).join(',') + ')';
  }
  function seaColour(sst) {
    var stops = ['#0E4A5E', '#1E7A86', '#5FB3A8', '#E3A33A', '#C8372D'], t = (sst - (mmm - 4)) / 5.5;
    t = Math.max(0, Math.min(0.999, t)) * (stops.length - 1); var k = Math.floor(t);
    return mix(stops[k], stops[k + 1], t - k);
  }

  // timeline chart
  var ch = document.getElementById('rw-tm-chart'), n = W.length, X = function (k) { return k / (n - 1) * 1000; };
  var lo = Math.min.apply(null, W.map(function (w) { return w.sst; })) - 0.3, hi = Math.max(mmm + 1.6, Math.max.apply(null, W.map(function (w) { return w.sst; })) + 0.3);
  var Y = function (v) { return 160 - (v - lo) / (hi - lo) * 150; };
  var dmax = Math.max(8, Math.max.apply(null, W.map(function (w) { return w.dhw; })));
  var YD = function (v) { return 168 - v / dmax * 120; };
  el('rect', { x: X(nowIdx), y: 0, width: 1000 - X(nowIdx), height: 170, 'class': 'rw-tm-future' }, ch);
  var area = 'M0 168', line = '';
  W.forEach(function (w, k) { area += 'L' + X(k).toFixed(1) + ' ' + YD(w.dhw).toFixed(1); line += (k ? 'L' : 'M') + X(k).toFixed(1) + ' ' + Y(w.sst).toFixed(1); });
  el('path', { d: area + 'L1000 168Z', 'class': 'rw-tm-dhwarea' }, ch);
  el('line', { x1: 0, x2: 1000, y1: Y(mmm + 1), y2: Y(mmm + 1), 'class': 'rw-tm-thr' }, ch);
  el('text', { x: 6, y: Y(mmm + 1) - 5, 'class': 'rw-tm-thrl' }, ch).textContent = T.TM_THRESH + ' ' + (mmm + 1).toFixed(1) + ' °C';
  el('path', { d: line, 'class': 'rw-tm-sstline' }, ch);
  el('line', { x1: X(nowIdx), x2: X(nowIdx), y1: 0, y2: 170, 'class': 'rw-tm-now' }, ch);
  var cur = el('line', { x1: 0, x2: 0, y1: 0, y2: 170, 'class': 'rw-tm-cur' }, ch);
  var curDot = el('circle', { r: 5, 'class': 'rw-tm-curdot' }, ch);
  // month / year axis
  var ax = document.getElementById('rw-tm-axis'), lastLbl = -99;
  W.forEach(function (w, k) {
    var m = w.d.getUTCMonth(), prev = k ? W[k - 1].d.getUTCMonth() : -1;
    if (m !== prev) {
      if ((m % 3 === 0 || k === nowIdx) ? (k - lastLbl > 6) : false) {
        var sp = document.createElement('span'); sp.style.left = (k / (n - 1) * 100) + '%';
        sp.textContent = m === 0 ? w.d.getUTCFullYear() : fmt(w.d, { month: 'short', timeZone: 'UTC' });
        if (m === 0) sp.className = 'is-year';
        ax.appendChild(sp); lastLbl = k;
      }
    }
  });

  var slider = document.getElementById('rw-tm-slider'); slider.max = n - 1; slider.value = nowIdx;
  var g = function (id) { return document.getElementById(id); };
  function show(k) {
    var w = W[k], lvl = 0, atRisk = 0;
    sea.style.fill = seaColour(w.sst);
    D.sites.forEach(function (s) {
      var r = risk(w.dhw, s.s); if (r >= 2) atRisk++;
      s.core.style.fill = RC[r]; s.halo.style.fill = RC[r];
      s.halo.setAttribute('class', 'h' + (r >= 2 ? ' is-hot' : '')); s.halo.setAttribute('r', 12 + r * 6);
    });
    lvl = w.baa <= 0 ? 0 : (w.baa === 1 ? 1 : (w.baa === 2 ? 2 : (w.baa === 3 ? 3 : 4)));
    g('rw-tm-kind').textContent = (w.proj ? T.TM_PROJ : T.TM_RECORD) + (k === nowIdx ? ' · ' + T.TM_TODAY : '');
    g('rw-tm-kind').className = 'rw-tm-kind' + (w.proj ? ' is-proj' : '');
    g('rw-tm-date').textContent = T.TM_WEEKOF + ' ' + fmt(new Date(w.d.getTime() - 6 * DAY));
    g('rw-tm-sst').textContent = w.sst.toFixed(1) + ' °C';
    g('rw-tm-dhw').textContent = w.dhw.toFixed(1);
    var b = D.baa[Math.min(7, w.baa)]; g('rw-tm-alert').textContent = b[0]; g('rw-tm-alert').style.background = b[1];
    g('rw-tm-n').textContent = atRisk; g('rw-tm-of').textContent = D.sites.length;
    g('rw-tm-msg').textContent = T['TM_MSG' + lvl];
    var from = w.d.getTime() - 7 * DAY, cnt = 0; sparks.innerHTML = '';
    D.rep.forEach(function (r) {
      var t = dt(r[1]).getTime();
      if (t > from) { if (t <= w.d.getTime()) {
        cnt++; var s = D.sites.filter(function (x) { return x.id === r[0]; })[0];
        if (s) el('circle', { cx: s.x + (cnt % 3 - 1) * 9, cy: s.y - 14 - (cnt % 2) * 6, r: 3.2, 'class': 'rw-spark' }, sparks);
      } }
    });
    g('rw-tm-rep').textContent = cnt ? cnt + ' ' + T.TM_REPORTS : '';
    cur.setAttribute('x1', X(k)); cur.setAttribute('x2', X(k));
    curDot.setAttribute('cx', X(k)); curDot.setAttribute('cy', Y(w.sst));
    root.classList.toggle('is-proj', w.proj);
  }
  slider.addEventListener('input', function () { stop(); show(+slider.value); });
  var timer = null, playL = g('rw-tm-playl'), playB = g('rw-tm-play'); playL.textContent = T.TM_PLAY;
  function stop() { if (timer) { clearInterval(timer); timer = null; } playL.textContent = T.TM_PLAY; playB.querySelector('.fa').className = 'fa fa-play'; }
  playB.addEventListener('click', function () {
    if (timer) { stop(); return; }
    if (+slider.value >= n - 1) slider.value = 0;
    playL.textContent = T.TM_PAUSE; playB.querySelector('.fa').className = 'fa fa-pause';
    timer = setInterval(function () { var v = +slider.value + 1; if (v > n - 1) { stop(); return; } slider.value = v; show(v); }, 160);
  });
  var worst = 0; W.forEach(function (w, k) { if (!w.proj) { if (w.dhw > W[worst].dhw) worst = k; } });
  root.querySelectorAll('[data-jump]').forEach(function (b) {
    b.addEventListener('click', function () {
      stop(); var j = b.getAttribute('data-jump'), v = j === 'worst' ? worst : (j === 'today' ? nowIdx : n - 1);
      slider.value = v; show(v);
    });
  });
  show(nowIdx);
})();
~' || '</script>');
    RETURN l;
  END time_machine;

END rw_art_pkg;
/

-- Lagoon palette for the report categories (map pins and charts)
UPDATE rw_report_types SET map_colour = CASE type_code
         WHEN 'CORAL_BLEACHING' THEN '#E3A33A'
         WHEN 'ILLEGAL_DUMPING' THEN '#C8372D'
         WHEN 'SARGASSUM'       THEN '#7A8F3A'
         WHEN 'POLLUTION'       THEN '#4B3F5C'
         WHEN 'FISH_CATCH'      THEN '#13707A'
         ELSE map_colour END;
COMMIT;

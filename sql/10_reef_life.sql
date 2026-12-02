-- =============================================================================
-- ReefWatch Mauritius - Reef Life & Restoration
-- Run after 07_engage.sql (uses rw_i18n / rw_t and the Reef Health Score views).
-- Safe to re-run.
--
--   1. Endangered and vulnerable species found around Mauritian reefs, with their
--      IUCN Red List status, why they matter and how people can help.
--   2. Where they were seen (per site). The sightings in this file are demo data;
--      in a pilot they come from verified ReefWatch reports and NGO surveys.
--   3. A care plan for every reef, worked out from its live Reef Health Score,
--      main threat, NOAA heat stress and protection status ("how to nourish it").
--   4. Real restoration projects in Mauritius with their milestones, plus a
--      ReefWatch restoration plan proposed for each reef.
-- =============================================================================

DECLARE
  PROCEDURE ddl (p_sql VARCHAR2) IS
  BEGIN
    EXECUTE IMMEDIATE p_sql;
  EXCEPTION WHEN OTHERS THEN
    IF SQLCODE NOT IN (-955, -2260, -2261, -2275, -1430) THEN RAISE; END IF;
  END;
BEGIN
  ddl('CREATE TABLE rw_species (
         species_id      NUMBER        CONSTRAINT rw_species_pk PRIMARY KEY,
         common_name     VARCHAR2(80)  NOT NULL,
         scientific_name VARCHAR2(80)  NOT NULL,
         group_code      VARCHAR2(10)  NOT NULL,
         iucn_code       VARCHAR2(2)   NOT NULL CONSTRAINT rw_species_iucn_ck CHECK (iucn_code IN (''CR'',''EN'',''VU'',''NT'',''LC'')),
         iucn_note       VARCHAR2(120),
         icon            VARCHAR2(40),
         reef_role       VARCHAR2(400),
         threats         VARCHAR2(400),
         how_to_help     VARCHAR2(400))');
  ddl('CREATE TABLE rw_site_species (
         site_id         NUMBER NOT NULL CONSTRAINT rw_ss_site_fk REFERENCES rw_sites,
         species_id      NUMBER NOT NULL CONSTRAINT rw_ss_species_fk REFERENCES rw_species,
         sightings_12m   NUMBER DEFAULT 1 NOT NULL,
         last_seen_days  NUMBER DEFAULT 30 NOT NULL,
         CONSTRAINT rw_site_species_pk PRIMARY KEY (site_id, species_id))');
  ddl('CREATE TABLE rw_restoration_projects (
         project_id      NUMBER        CONSTRAINT rw_restoration_projects_pk PRIMARY KEY,
         site_id         NUMBER        CONSTRAINT rw_rp_site_fk REFERENCES rw_sites,
         place_name      VARCHAR2(100) NOT NULL,
         project_name    VARCHAR2(200) NOT NULL,
         lead_org        VARCHAR2(200) NOT NULL,
         partners        VARCHAR2(400),
         method          VARCHAR2(400) NOT NULL,
         started_on      DATE,
         ends_on         DATE,
         headline        VARCHAR2(300),
         funding         VARCHAR2(120),
         source_url      VARCHAR2(400))');
  ddl('CREATE TABLE rw_restoration_milestones (
         project_id      NUMBER        NOT NULL CONSTRAINT rw_rm_project_fk REFERENCES rw_restoration_projects ON DELETE CASCADE,
         seq             NUMBER        NOT NULL,
         title           VARCHAR2(200) NOT NULL,
         milestone_date  DATE,
         is_done         CHAR(1) DEFAULT ''N'' NOT NULL,
         CONSTRAINT rw_restoration_milestones_pk PRIMARY KEY (project_id, seq))');
END;
/

-- ---------------------------------------------------------------- species (IUCN Red List status)
MERGE INTO rw_species d
USING (
  SELECT 1 id, 'Hawksbill turtle' cn, 'Eretmochelys imbricata' sn, 'TURTLE' g, 'CR' iu, NULL note, 'fa-life-ring' ic,
         'Eats sponges that would otherwise smother corals, keeping space open for new coral to grow.' rr,
         'Bycatch in nets, plastic, boat strikes, loss of nesting beaches, the illegal shell trade.' th,
         'Keep 3 m away, never feed or touch. Report sightings and any turtle caught in a net to ReefWatch.' hh FROM dual UNION ALL
  SELECT 2, 'Green turtle', 'Chelonia mydas', 'TURTLE', 'EN', NULL, 'fa-life-ring',
         'Grazes seagrass beds like a lawnmower, which keeps lagoons healthy and feeds many young fish.',
         'Plastic bags mistaken for food, fishing lines, boat strikes, lights on nesting beaches.',
         'Say no to plastic bags on the beach, slow down boats in lagoons, report stranded or tangled turtles.' FROM dual UNION ALL
  SELECT 3, 'Humphead (Napoleon) wrasse', 'Cheilinus undulatus', 'FISH', 'EN', NULL, 'fa-anchor',
         'One of the few predators of crown-of-thorns starfish and boxfish; a sign of a healthy, lightly fished reef.',
         'Spearfishing and the live reef-fish trade; it grows slowly and breeds late.',
         'Never buy or spear it. Divers: log every sighting, it shows where protection is working.' FROM dual UNION ALL
  SELECT 4, 'Whale shark', 'Rhincodon typus', 'SHARK', 'EN', NULL, 'fa-ship',
         'A filter feeder that moves nutrients across the ocean; seen off the west coast in some seasons.',
         'Boat strikes, nets, disturbance by too many tour boats.',
         'Follow the code of conduct: no touching, 4 m distance, one boat at a time. Report sightings.' FROM dual UNION ALL
  SELECT 5, 'Black teatfish (sea cucumber)', 'Holothuria nobilis', 'INVERT', 'EN', NULL, 'fa-recycle',
         'Cleans the sand by eating and recycling detritus, returning nutrients that corals and seagrass need.',
         'Heavy harvesting for export across the Western Indian Ocean.',
         'Do not collect sea cucumbers. Report illegal harvesting to the Fisheries Protection Service.' FROM dual UNION ALL
  SELECT 6, 'Table and staghorn corals', 'Acropora spp.', 'CORAL', 'VU', 'Many species Vulnerable or Near Threatened', 'fa-tree',
         'Fast-growing corals that build the reef frame, break the waves and shelter young fish.',
         'Marine heatwaves (bleaching), anchors, trampling, sediment and sewage.',
         'Never stand on coral, use mooring buoys, report bleaching early so officers can act during heat stress.' FROM dual UNION ALL
  SELECT 7, 'Indo-Pacific bottlenose dolphin', 'Tursiops aduncus', 'MAMMAL', 'NT', NULL, 'fa-tint',
         'A top predator of coastal waters; healthy dolphin groups mean healthy fish stocks.',
         'Crowding by tour boats, swimmers chasing pods, nets and pollution.',
         'Choose operators that respect the dolphin code: no chasing, no swimming among resting pods.' FROM dual UNION ALL
  SELECT 8, 'Parrotfish', 'Scaridae', 'FISH', 'LC', 'Most species Least Concern, but heavily fished', 'fa-leaf',
         'Graze the algae that would choke corals and turn dead coral into white sand for our beaches.',
         'Net and trap fishing; fewer parrotfish lets seaweed take over a stressed reef.',
         'Avoid eating parrotfish; fishers: release them. Healthy grazers help bleached reefs recover.' FROM dual
) s ON (d.species_id = s.id)
WHEN MATCHED THEN UPDATE SET d.common_name = s.cn, d.scientific_name = s.sn, d.group_code = s.g, d.iucn_code = s.iu,
  d.iucn_note = s.note, d.icon = s.ic, d.reef_role = s.rr, d.threats = s.th, d.how_to_help = s.hh
WHEN NOT MATCHED THEN INSERT (species_id, common_name, scientific_name, group_code, iucn_code, iucn_note, icon, reef_role, threats, how_to_help)
  VALUES (s.id, s.cn, s.sn, s.g, s.iu, s.note, s.ic, s.rr, s.th, s.hh);

-- ---------------------------------------------------------------- sightings per site (DEMO DATA)
DELETE FROM rw_site_species;
INSERT INTO rw_site_species (site_id, species_id, sightings_12m, last_seen_days)
SELECT site_id, species_id, n, d FROM (
  SELECT 1 site_id, 1 species_id, 6 n, 12 d FROM dual UNION ALL SELECT 1, 2, 14, 3 FROM dual UNION ALL SELECT 1, 3, 2, 40 FROM dual UNION ALL
  SELECT 1, 5, 9, 8 FROM dual UNION ALL SELECT 1, 6, 30, 2 FROM dual UNION ALL SELECT 1, 8, 25, 1 FROM dual UNION ALL
  SELECT 2, 2, 5, 15 FROM dual UNION ALL SELECT 2, 6, 12, 6 FROM dual UNION ALL SELECT 2, 8, 9, 4 FROM dual UNION ALL
  SELECT 3, 2, 3, 30 FROM dual UNION ALL SELECT 3, 8, 6, 10 FROM dual UNION ALL
  SELECT 4, 1, 3, 25 FROM dual UNION ALL SELECT 4, 2, 7, 9 FROM dual UNION ALL SELECT 4, 6, 10, 14 FROM dual UNION ALL SELECT 4, 8, 8, 6 FROM dual UNION ALL
  SELECT 5, 1, 4, 20 FROM dual UNION ALL SELECT 5, 2, 8, 7 FROM dual UNION ALL SELECT 5, 3, 3, 33 FROM dual UNION ALL
  SELECT 5, 4, 1, 120 FROM dual UNION ALL SELECT 5, 6, 18, 5 FROM dual UNION ALL SELECT 5, 8, 15, 3 FROM dual UNION ALL
  SELECT 6, 7, 40, 1 FROM dual UNION ALL SELECT 6, 2, 3, 21 FROM dual UNION ALL
  SELECT 7, 2, 9, 5 FROM dual UNION ALL SELECT 7, 4, 2, 95 FROM dual UNION ALL SELECT 7, 6, 11, 9 FROM dual UNION ALL
  SELECT 7, 7, 6, 18 FROM dual UNION ALL SELECT 7, 8, 12, 4 FROM dual UNION ALL
  SELECT 8, 2, 2, 45 FROM dual UNION ALL SELECT 8, 8, 5, 12 FROM dual UNION ALL
  SELECT 9, 1, 2, 60 FROM dual UNION ALL SELECT 9, 2, 6, 11 FROM dual UNION ALL SELECT 9, 5, 4, 22 FROM dual UNION ALL
  SELECT 9, 6, 9, 13 FROM dual UNION ALL SELECT 9, 8, 10, 6 FROM dual UNION ALL
  SELECT 10, 2, 11, 2 FROM dual UNION ALL SELECT 10, 6, 8, 16 FROM dual UNION ALL SELECT 10, 8, 14, 3 FROM dual UNION ALL
  SELECT 11, 2, 4, 19 FROM dual UNION ALL SELECT 11, 8, 7, 8 FROM dual UNION ALL
  SELECT 12, 2, 3, 26 FROM dual UNION ALL SELECT 12, 8, 6, 9 FROM dual UNION ALL
  SELECT 13, 1, 3, 30 FROM dual UNION ALL SELECT 13, 3, 4, 17 FROM dual UNION ALL SELECT 13, 6, 14, 10 FROM dual UNION ALL SELECT 13, 8, 11, 7 FROM dual UNION ALL
  SELECT 14, 5, 3, 28 FROM dual UNION ALL SELECT 14, 6, 6, 20 FROM dual UNION ALL
  SELECT 15, 2, 4, 14 FROM dual UNION ALL SELECT 15, 6, 7, 11 FROM dual UNION ALL SELECT 15, 8, 9, 5 FROM dual UNION ALL
  SELECT 16, 2, 5, 10 FROM dual UNION ALL SELECT 16, 6, 9, 8 FROM dual UNION ALL SELECT 16, 8, 8, 6 FROM dual UNION ALL
  SELECT 17, 2, 3, 24 FROM dual UNION ALL SELECT 17, 8, 5, 9 FROM dual
) x WHERE EXISTS (SELECT 1 FROM rw_sites s WHERE s.site_id = x.site_id);

-- ---------------------------------------------------------------- real restoration projects in Mauritius
-- Sources are stored with each project. Numbers are only what the sources state.
MERGE INTO rw_restoration_projects d
USING (
  SELECT 1 id, CAST(NULL AS NUMBER) site_id, 'Mauritius and Rodrigues (several lagoons)' place,
         'Restoring marine ecosystem services by rehabilitating coral reefs to meet a changing climate future' pname,
         'UNDP, funded by the Adaptation Fund' lead,
         'Ministry of Blue Economy, Marine Resources, Fisheries and Shipping; Mauritius Oceanography Institute; Albion Fisheries Research Centre; Eco-Sud; Reef Conservation; Shoals Rodrigues' partners,
         'Ocean nurseries in protected areas (ropes, tables, frames) and land-based nurseries: asexual propagation at the Mauritius Oceanography Institute, sexual reproduction at Albion.' method,
         DATE '2019-01-01' st, DATE '2028-05-31' en,
         'Target: at least 3.2 ha of reef restored in Mauritius (1 ha in Rodrigues) with farmed corals, and 10% more live coral, fish density and diversity.' headline,
         'USD 9.1 million grant' funding,
         'https://www.undp.org/mauritius-seychelles/projects/restoring-marine-ecosystem-services-rehabilitating-coral-reefs-meet-changing-climate-future' url FROM dual UNION ALL
  SELECT 2, NULL, 'Pointe aux Feuilles, east coast',
         'Tech4Nature coral restoration with real-time reef monitoring',
         'EcoMode Society with Huawei Mauritius and IUCN',
         'University of Mauritius (data analysis)',
         'Micro-fragmentation on seabed nurseries (concrete, galvanised frames, basalt rock), monitored by solar buoys, underwater sensors and cameras sending data over 4G to the cloud.',
         DATE '2021-01-01', NULL,
         '25,000 coral fragments transplanted by August 2023, towards a goal of 50,000.',
         NULL,
         'https://www.huawei.com/en/tech4all/stories/restoring-mauritius-coral-reef-ecosystem' FROM dual UNION ALL
  SELECT 3, (SELECT MIN(site_id) FROM rw_sites WHERE site_name LIKE 'Le Morne%'), 'Le Morne (more sites to follow)',
         'Land-based coral culture for restoration, conservation and education',
         'Reef Conservation',
         'Beachcomber Resorts & Hotels; European Union',
         'A land-based coral sanctuary for rare and locally threatened corals, acclimatised before transplanting, plus lagoon surveys, Voluntary Marine Conservation Areas and citizen science.',
         DATE '2024-03-01', DATE '2029-02-28',
         'Keeps a living bank of rare Mauritian corals safe on land, ready to restore reefs after heatwaves.',
         'EUR 999,326 from the EU (95%)',
         'https://www.eeas.europa.eu/delegations/mauritius/mauritius-land-based-coral-culture-restoration-conservation-and-education_en' FROM dual UNION ALL
  SELECT 4, (SELECT MIN(site_id) FROM rw_sites WHERE site_name LIKE 'Pointe d%Esny%'), 'Pointe d''Esny, south-east coast',
         'Rescuing the genetic legacy of corals hit by the MV Wakashio oil spill',
         'EcoMode Society',
         'UNDP GEF Small Grants Programme',
         'Coral rescue and propagation after the MV Wakashio grounding of 25 July 2020, which spilled about 1,000 tonnes of oil near Pointe d''Esny.',
         DATE '2020-07-25', NULL,
         'Saves coral genes from the area hit hardest by Mauritius''s worst oil spill.',
         NULL,
         'https://sgp.undp.org/resources-155/our-stories/829-the-ripple-effect-how-local-action-shaped-a-young-scientist-and-sparked-a-massive-community-driven-movement-to-heal-coral-reefs-in-mauritius.html' FROM dual
) s ON (d.project_id = s.id)
WHEN MATCHED THEN UPDATE SET d.site_id = s.site_id, d.place_name = s.place, d.project_name = s.pname, d.lead_org = s.lead,
  d.partners = s.partners, d.method = s.method, d.started_on = s.st, d.ends_on = s.en, d.headline = s.headline,
  d.funding = s.funding, d.source_url = s.url
WHEN NOT MATCHED THEN INSERT (project_id, site_id, place_name, project_name, lead_org, partners, method, started_on, ends_on, headline, funding, source_url)
  VALUES (s.id, s.site_id, s.place, s.pname, s.lead, s.partners, s.method, s.st, s.en, s.headline, s.funding, s.url);

DELETE FROM rw_restoration_milestones WHERE project_id IN (1, 2, 3, 4);
INSERT INTO rw_restoration_milestones (project_id, seq, title, milestone_date, is_done)
SELECT 1, 1, 'Project starts with the Adaptation Fund grant', DATE '2019-01-01', 'Y' FROM dual UNION ALL
SELECT 1, 2, 'Land-based coral nurseries running at the Oceanography Institute and Albion', NULL, 'Y' FROM dual UNION ALL
SELECT 1, 3, 'Farmed corals out-planted in protected lagoons', NULL, 'Y' FROM dual UNION ALL
SELECT 1, 4, '3.2 ha restored in Mauritius and 10% more live coral', DATE '2028-05-31', 'N' FROM dual UNION ALL
SELECT 2, 1, 'Seabed nurseries and monitoring buoys installed', DATE '2021-01-01', 'Y' FROM dual UNION ALL
SELECT 2, 2, '25,000 fragments transplanted', DATE '2023-08-01', 'Y' FROM dual UNION ALL
SELECT 2, 3, '50,000 fragments grown in the nurseries', NULL, 'N' FROM dual UNION ALL
SELECT 3, 1, 'EU-funded project starts', DATE '2024-03-01', 'Y' FROM dual UNION ALL
SELECT 3, 2, 'Land-based coral sanctuary at Le Morne', NULL, 'N' FROM dual UNION ALL
SELECT 3, 3, 'Acclimatised corals transplanted to the lagoon', NULL, 'N' FROM dual UNION ALL
SELECT 3, 4, 'Project ends, sanctuary keeps running', DATE '2029-02-28', 'N' FROM dual UNION ALL
SELECT 4, 1, 'MV Wakashio runs aground, about 1,000 t of oil spilled', DATE '2020-07-25', 'Y' FROM dual UNION ALL
SELECT 4, 2, 'Surviving corals rescued and propagated', NULL, 'Y' FROM dual UNION ALL
SELECT 4, 3, 'Rescued corals returned to the Pointe d''Esny lagoon', NULL, 'N' FROM dual;

COMMIT;

-- ---------------------------------------------------------------- texts (English, French, Kreol)
DECLARE
  PROCEDURE t (k VARCHAR2, en VARCHAR2, fr VARCHAR2, kr VARCHAR2) IS
  BEGIN
    MERGE INTO rw_i18n m USING (SELECT k msg_key FROM dual) s ON (m.msg_key = s.msg_key)
     WHEN MATCHED THEN UPDATE SET m.en = t.en, m.fr = t.fr, m.kr = t.kr
     WHEN NOT MATCHED THEN INSERT (msg_key, en, fr, kr) VALUES (k, t.en, t.fr, t.kr);
  END;
BEGIN
  t('NAV_LIFE',      'Reef Life & Restoration', 'Vie du récif et restauration', 'Lavi resif ek restorasion');
  t('LIFE_TITLE',    'Reef life & restoration', 'Vie du récif et restauration', 'Lavi resif ek restorasion');
  t('LIFE_TEXT',     'Which endangered animals live on each reef, what that reef needs to recover, and where Mauritius is already growing corals back.',
                     'Les espèces menacées de chaque récif, ce dont il a besoin pour se rétablir, et où Maurice fait déjà repousser les coraux.',
                     'Ki zanimo an danze ki viv lor sak resif, ki sa resif-la bizin pou refer so lasante, ek kot Moris pe fer koray repouse deza.');
  t('LIFE_PICK',     'Choose a reef', 'Choisir un récif', 'Swazir enn resif');
  t('LIFE_CARE',     'How to help this reef recover', 'Comment aider ce récif à se rétablir', 'Kouma ed sa resif-la refer so lasante');
  t('LIFE_SPECIES',  'Endangered and vulnerable life seen here', 'Espèces menacées et vulnérables observées ici', 'Lavi an danze ki finn trouve isi');
  t('LIFE_PLAN',     'ReefWatch restoration plan for this reef', 'Plan de restauration ReefWatch pour ce récif', 'Plan restorasion ReefWatch pou sa resif-la');
  t('LIFE_PROJECTS', 'Coral restoration already under way in Mauritius', 'Restauration des coraux déjà en cours à Maurice', 'Restorasion koray ki pe fer deza Moris');
  t('LIFE_SPECIES_ALL', 'Species to protect around Mauritius', 'Espèces à protéger autour de Maurice', 'Lespes pou protez otour Moris');
  t('LIFE_DEMO',     'Sightings per reef are demo data in this prototype; species status comes from the IUCN Red List.',
                     'Les observations par récif sont des données de démonstration; le statut des espèces vient de la Liste rouge de l''UICN.',
                     'Bann obzervasion par resif se done demo; stati bann lespes sorti dan Lalis Rouz IUCN.');
  t('LIFE_HEALTH',   'Reef Health Score', 'Indice de santé du récif', 'Nivo lasante resif');
  t('LIFE_SOURCE',   'Source', 'Source', 'Sours');
END;
/
COMMIT;

-- ---------------------------------------------------------------- page builder
CREATE OR REPLACE PACKAGE rw_life_pkg AS
  -- HTML of the Reef Life & Restoration page. p_request = 'SITE_<id>' picks the reef.
  FUNCTION page_html (p_request IN VARCHAR2 DEFAULT NULL) RETURN CLOB;
  -- Link to the page for one reef (used by the Reef Health cards)
  FUNCTION site_url (p_site_id IN NUMBER) RETURN VARCHAR2;
END rw_life_pkg;
/

CREATE OR REPLACE PACKAGE BODY rw_life_pkg AS

  FUNCTION e (p IN VARCHAR2) RETURN VARCHAR2 IS
  BEGIN
    RETURN apex_escape.html(p);
  END e;

  FUNCTION site_url (p_site_id IN NUMBER) RETURN VARCHAR2 IS
  BEGIN
    RETURN apex_page.get_url(p_page => 11, p_request => 'SITE_' || p_site_id);
  EXCEPTION WHEN OTHERS THEN
    RETURN 'f?p=' || v('APP_ID') || ':11:' || v('APP_SESSION') || ':SITE_' || p_site_id;
  END site_url;

  FUNCTION iucn_label (p_code IN VARCHAR2) RETURN VARCHAR2 IS
  BEGIN
    RETURN CASE p_code WHEN 'CR' THEN 'Critically Endangered' WHEN 'EN' THEN 'Endangered' WHEN 'VU' THEN 'Vulnerable'
                       WHEN 'NT' THEN 'Near Threatened' ELSE 'Least Concern' END;
  END iucn_label;

  FUNCTION page_html (p_request IN VARCHAR2 DEFAULT NULL) RETURN CLOB IS
    l_out     CLOB;
    l_site    NUMBER;
    l_heat    VARCHAR2(60);
    l_dhw     NUMBER;
    l_n       PLS_INTEGER;
    PROCEDURE p (s IN VARCHAR2) IS BEGIN l_out := l_out || s; END;
    PROCEDURE li (icon IN VARCHAR2, txt IN VARCHAR2, cls IN VARCHAR2 DEFAULT NULL) IS
    BEGIN
      p('<li' || CASE WHEN cls IS NOT NULL THEN ' class="' || cls || '"' END || '><span class="fa ' || icon
        || '" aria-hidden="true"></span><span>' || txt || '</span></li>');
    END;
  BEGIN
    IF p_request LIKE 'SITE\_%' ESCAPE '\' THEN
      l_site := TO_NUMBER(REGEXP_SUBSTR(p_request, '[0-9]+'));
    END IF;
    SELECT COUNT(*) INTO l_n FROM rw_sites WHERE site_id = l_site;
    IF l_n = 0 THEN
      SELECT MIN(site_id) KEEP (DENSE_RANK FIRST ORDER BY score, site_name) INTO l_site FROM rw_site_health_v;
    END IF;
    BEGIN
      SELECT alert_label, dhw INTO l_heat, l_dhw FROM rw_heat_status_v WHERE ROWNUM = 1;
    EXCEPTION WHEN OTHERS THEN l_heat := NULL;
    END;

    -- reef picker, worst first
    p('<nav class="rw-life-pick" aria-label="' || e(rw_t('LIFE_PICK')) || '"><span>' || e(rw_t('LIFE_PICK')) || '</span>');
    FOR r IN (SELECT site_id, site_name, score, colour FROM rw_site_health_v ORDER BY score, site_name) LOOP
      p('<a class="rw-life-chip' || CASE WHEN r.site_id = l_site THEN ' is-on" aria-current="page' END || '" href="'
        || site_url(r.site_id) || '" style="--rw-c:' || r.colour || '"><i aria-hidden="true"></i>' || e(r.site_name)
        || ' <b>' || r.score || '</b></a>');
    END LOOP;
    p('</nav>');

    FOR s IN (SELECT * FROM rw_site_health_v WHERE site_id = l_site) LOOP
      -- header card with the live health score
      p('<section class="rw-life-site" style="--rw-p:' || s.score || ';--rw-c:' || s.colour || '">');
      p('<div class="rw-life-head"><div class="rw-ring"><b>' || s.score || '</b></div><div><h2>' || e(s.site_name) || '</h2>');
      p('<p>' || e(s.district) || ' &middot; ' || TO_CHAR(s.reef_area_ha) || ' ha of reef and lagoon'
        || CASE WHEN s.is_protected = 'Y' THEN ' &middot; protected area' END || '</p>');
      p('<span class="rw-life-grade">' || e(rw_t('LIFE_HEALTH')) || ': ' || e(s.grade) || ' &middot; <span class="fa '
        || s.trend_icon || '" aria-hidden="true"></span> ' || e(s.trend_label) || '</span></div></div>');

      p('<div class="rw-life-cols">');
      -- 1. care plan ("how to nourish it"), from the live data
      p('<div class="rw-life-card"><h3><span class="fa fa-medkit" aria-hidden="true"></span> ' || e(rw_t('LIFE_CARE')) || '</h3><ul class="rw-life-care">');
      IF s.main_threat = 'Coral bleaching' THEN
        li('fa-sun-o', '<b>Lower the stress during hot spells.</b> ' || NVL(TO_CHAR(s.avg_bleaching_60d), 'Some') || '% of coral seen bleached here lately. Pause anchoring, snorkel crowds and fish feeding on the bleached patches until the sea cools.');
        li('fa-leaf', '<b>Protect the grazers.</b> Parrotfish and surgeonfish keep seaweed off weakened coral; ask fishers to release them here.');
        li('fa-thermometer-half', '<b>Find the survivors.</b> Corals that stay colourful in a heatwave are heat-tolerant: mark them for the coral nursery.');
      ELSIF s.main_threat = 'Illegal dumping' THEN
        li('fa-trash', '<b>Stop waste reaching the lagoon.</b> Clear the dumping spots reported on ReefWatch and ask the District Council for bins and fines where it repeats.');
        li('fa-tint', '<b>Clean the water.</b> Waste and runoff feed algae that smother coral; check drains and outfalls that open onto this beach.');
        li('fa-users', '<b>Organise a cleanup.</b> Volunteers and hotels can adopt this beach; every cleanup logged on ReefWatch earns Reef points.');
      ELSIF s.main_threat = 'Sargassum' THEN
        li('fa-pagelines', '<b>Remove sargassum early.</b> Thick mats block light and rot on the reef flat; clear them before they sink.');
        li('fa-recycle', '<b>Use it, don''t burn it.</b> Collected sargassum can be composted for farms away from the shore.');
        li('fa-tint', '<b>Cut nutrient runoff.</b> Fertiliser and sewage make sargassum and algae grow faster near the coast.');
      ELSIF s.main_threat = 'Oil / water pollution' THEN
        li('fa-exclamation-triangle', '<b>Contain the pollution.</b> Alert the National Coast Guard and the Ministry of Environment; booms first, then cleanup.');
        li('fa-heartbeat', '<b>Check the corals after.</b> Rescue surviving fragments to a nursery, as was done after the MV Wakashio spill.');
      ELSE
        li('fa-check-circle', '<b>Keep it healthy.</b> Few threats are reported here: keep reporting monthly so changes are caught early.');
      END IF;
      IF s.score < 40 THEN
        li('fa-heartbeat', '<b>Restoration candidate.</b> With a score of ' || s.score || ', this reef needs active help: see the restoration plan below.', 'is-bad');
      ELSIF s.score < 60 THEN
        li('fa-shield', '<b>Let it heal first.</b> Remove the main stress for a season; if the score does not climb back, start a small coral nursery.', 'is-warn');
      ELSE
        li('fa-shield', '<b>Healthy enough to help others.</b> Strong colonies here can supply fragments for nurseries at weaker reefs.', 'is-good');
      END IF;
      IF l_heat IS NOT NULL AND l_heat NOT IN ('No stress', 'No Stress') THEN
        li('fa-fire', '<b>NOAA heat stress: ' || e(l_heat) || '.</b> Report bleaching every week so officers can act during the heatwave.', 'is-bad');
      END IF;
      IF s.is_protected <> 'Y' THEN
        li('fa-map-signs', '<b>Not protected yet.</b> Mooring buoys and a no-anchor zone would stop anchor damage; a Voluntary Marine Conservation Area is a good first step.');
      END IF;
      li('fa-tree', '<b>From the land:</b> keep mangroves and plant buffer strips along rivers and cane fields so less mud and fertiliser reach the reef.');
      p('</ul></div>');

      -- 2. species seen here
      p('<div class="rw-life-card"><h3><span class="fa fa-paw" aria-hidden="true"></span> ' || e(rw_t('LIFE_SPECIES')) || '</h3>');
      l_n := 0;
      p('<ul class="rw-life-sp">');
      FOR x IN (SELECT sp.*, ss.sightings_12m, ss.last_seen_days
                  FROM rw_site_species ss JOIN rw_species sp ON sp.species_id = ss.species_id
                 WHERE ss.site_id = l_site
                 ORDER BY DECODE(sp.iucn_code, 'CR', 1, 'EN', 2, 'VU', 3, 'NT', 4, 5), ss.sightings_12m DESC) LOOP
        l_n := l_n + 1;
        p('<li><span class="rw-iucn rw-iucn--' || LOWER(x.iucn_code) || '" title="' || e(iucn_label(x.iucn_code)) || '">' || x.iucn_code || '</span>');
        p('<div><b>' || e(x.common_name) || '</b> <i>' || e(x.scientific_name) || '</i><small>' || x.sightings_12m || ' sightings in 12 months &middot; last seen '
          || CASE WHEN x.last_seen_days <= 1 THEN 'yesterday' ELSE x.last_seen_days || ' days ago' END || '</small></div></li>');
      END LOOP;
      IF l_n = 0 THEN
        p('<li><div>No endangered species logged here yet. Divers and fishers: report what you see.</div></li>');
      END IF;
      p('</ul><p class="rw-life-note">' || e(rw_t('LIFE_DEMO')) || '</p></div>');
      p('</div>'); -- cols

      -- 3. ReefWatch restoration plan for this reef
      p('<div class="rw-life-card rw-life-plan"><h3><span class="fa fa-calendar-check-o" aria-hidden="true"></span> ' || e(rw_t('LIFE_PLAN')) || '</h3>');
      p('<p class="rw-life-plan-lead">' || CASE
          WHEN s.score < 40 THEN 'Priority: <b>start now</b>. Suggested first restoration patch: <b>' || TO_CHAR(LEAST(1, ROUND(s.reef_area_ha * 0.005, 1)), 'FM990.0') || ' ha</b>, after the main threat is under control.'
          WHEN s.score < 60 THEN 'Priority: <b>watch and prepare</b>. Reduce the main threat for one season, then decide on a nursery.'
          ELSE 'Priority: <b>protect</b>. This reef can act as a donor site for coral fragments.' END || '</p>');
      p('<ol class="rw-life-steps">');
      FOR st IN (SELECT 1 n, 'Baseline survey' t, 'Month 1' w, 'Divers record live coral cover, fish counts and the species above; ReefWatch reports give the threat history.' d FROM dual UNION ALL
                 SELECT 2, 'Remove the main stress', 'Months 1-3', 'Act on the care plan: ' || LOWER(NVL(s.main_threat, 'monitoring')) || ' first, plus mooring buoys where boats anchor.' FROM dual UNION ALL
                 SELECT 3, 'Coral nursery', 'Months 3-9', 'Rope and table nurseries in the lagoon, stocked with fragments from heat-tolerant colonies (method used by the UNDP and EcoMode projects).' FROM dual UNION ALL
                 SELECT 4, 'Out-planting', 'Months 9-15', 'Fix nursery corals onto the damaged reef with frames or marine cement, with local fishers and volunteers.' FROM dual UNION ALL
                 SELECT 5, 'Monitor and report', 'Months 15-36', 'Check survival at 1, 6 and 12 months. Goal: 10% more live coral and fish, the national target. The Reef Health Score tracks progress.' FROM dual) LOOP
        p('<li class="' || CASE WHEN s.score >= 60 AND st.n IN (3, 4) THEN 'is-skip' END || '"><b>' || st.n || '</b><div><strong>' || e(st.t) || '</strong> <span>' || e(st.w) || '</span><p>' || e(st.d) || '</p></div></li>');
      END LOOP;
      p('</ol></div>');
      p('</section>');
    END LOOP;

    -- 4. restoration projects already running in Mauritius
    p('<h2 class="rw-life-h2"><span class="fa fa-pagelines" aria-hidden="true"></span> ' || e(rw_t('LIFE_PROJECTS')) || '</h2><div class="rw-life-projects">');
    FOR r IN (SELECT pr.*, CASE WHEN pr.ends_on > pr.started_on THEN LEAST(100, GREATEST(0, ROUND((SYSDATE - pr.started_on) / (pr.ends_on - pr.started_on) * 100))) END pct
                FROM rw_restoration_projects pr
               ORDER BY CASE WHEN pr.site_id = l_site THEN 0 ELSE 1 END, pr.started_on) LOOP
      p('<article class="rw-life-proj' || CASE WHEN r.site_id = l_site THEN ' is-here' END || '">');
      p('<span class="rw-life-place"><span class="fa fa-map-marker" aria-hidden="true"></span> ' || e(r.place_name) || '</span>');
      p('<h3>' || e(r.project_name) || '</h3><p class="rw-life-org">' || e(r.lead_org) || '</p>');
      IF r.headline IS NOT NULL THEN p('<p class="rw-life-headline">' || e(r.headline) || '</p>'); END IF;
      p('<p class="rw-life-method"><b>Method:</b> ' || e(r.method) || '</p>');
      IF r.pct IS NOT NULL THEN
        p('<div class="rw-life-bar" title="Time elapsed"><i style="width:' || r.pct || '%"></i></div><small>' || TO_CHAR(r.started_on, 'Mon YYYY') || ' &ndash; '
          || TO_CHAR(r.ends_on, 'Mon YYYY') || ' &middot; ' || r.pct || '% of the time elapsed</small>');
      ELSE
        p('<small>Since ' || TO_CHAR(r.started_on, 'Mon YYYY') || '</small>');
      END IF;
      p('<ul class="rw-life-ms">');
      FOR m IN (SELECT * FROM rw_restoration_milestones WHERE project_id = r.project_id ORDER BY seq) LOOP
        p('<li class="' || CASE WHEN m.is_done = 'Y' THEN 'is-done' END || '"><span class="fa ' || CASE WHEN m.is_done = 'Y' THEN 'fa-check-circle' ELSE 'fa-circle-o' END
          || '" aria-hidden="true"></span> ' || e(m.title) || CASE WHEN m.milestone_date IS NOT NULL THEN ' <small>' || TO_CHAR(m.milestone_date, 'Mon YYYY') || '</small>' END || '</li>');
      END LOOP;
      p('</ul>');
      IF r.funding IS NOT NULL OR r.partners IS NOT NULL THEN
        p('<p class="rw-life-small">' || e(r.partners) || CASE WHEN r.funding IS NOT NULL THEN ' &middot; ' || e(r.funding) END || '</p>');
      END IF;
      p('<a class="rw-life-src" href="' || e(r.source_url) || '" target="_blank" rel="noopener">' || e(rw_t('LIFE_SOURCE')) || ' <span class="fa fa-external-link" aria-hidden="true"></span></a>');
      p('</article>');
    END LOOP;
    p('</div>');

    -- 5. species guide
    p('<h2 class="rw-life-h2"><span class="fa fa-paw" aria-hidden="true"></span> ' || e(rw_t('LIFE_SPECIES_ALL')) || '</h2><div class="rw-life-guide">');
    FOR x IN (SELECT sp.*, (SELECT COUNT(*) FROM rw_site_species ss WHERE ss.species_id = sp.species_id) n_sites
                FROM rw_species sp ORDER BY DECODE(sp.iucn_code, 'CR', 1, 'EN', 2, 'VU', 3, 'NT', 4, 5), sp.common_name) LOOP
      p('<article class="rw-life-spc"><div class="rw-life-spc-head"><span class="rw-life-spc-ico fa ' || x.icon || '" aria-hidden="true"></span><div><h3>'
        || e(x.common_name) || '</h3><i>' || e(x.scientific_name) || '</i></div><span class="rw-iucn rw-iucn--' || LOWER(x.iucn_code) || '">'
        || x.iucn_code || '</span></div>');
      p('<p class="rw-life-status">' || e(iucn_label(x.iucn_code)) || CASE WHEN x.iucn_note IS NOT NULL THEN ' (' || e(x.iucn_note) || ')' END
        || ' &middot; seen at ' || x.n_sites || ' reef' || CASE WHEN x.n_sites <> 1 THEN 's' END || '</p>');
      p('<dl><dt>Why it matters</dt><dd>' || e(x.reef_role) || '</dd><dt>Threats</dt><dd>' || e(x.threats) || '</dd><dt>How you can help</dt><dd>' || e(x.how_to_help) || '</dd></dl>');
      p('</article>');
    END LOOP;
    p('</div>');
    RETURN l_out;
  END page_html;

END rw_life_pkg;
/

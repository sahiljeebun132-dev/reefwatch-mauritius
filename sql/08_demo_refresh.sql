-- =============================================================================
-- ReefWatch Mauritius - keep the demo data fresh
-- Run after 03_seed_data.sql and 05_features.sql. Safe to re-run.
--
-- The seed data is generated relative to the day it is loaded. Without this, the
-- "last 7 / 30 days" numbers slowly empty out between loading and the pitch.
-- A daily job moves the demo reports (ids up to DEMO_MAX_ID), their actions and
-- their alerts forward by whole days, so the newest demo report is always from
-- the last 24 hours. Real reports sent through the app are never touched, and the
-- NOAA heat-stress data is real and is left alone.
--
-- Turn it off for a real pilot:
--   UPDATE rw_config SET config_value = 'N' WHERE config_key = 'DEMO_REFRESH';
-- =============================================================================

MERGE INTO rw_config c
USING (SELECT 'DEMO_REFRESH' k, 'Y' v, 'Y = move demo report dates forward every day (08_demo_refresh.sql)' d FROM dual
       UNION ALL
       SELECT 'DEMO_MAX_ID', '240', 'Reports with an id up to this value are demo data (03_seed_data.sql makes 240)' FROM dual) s
ON (c.config_key = s.k)
WHEN NOT MATCHED THEN INSERT (config_key, config_value, description) VALUES (s.k, s.v, s.d);
COMMIT;

CREATE OR REPLACE PROCEDURE rw_demo_refresh (p_force IN BOOLEAN DEFAULT FALSE) IS
  l_on     VARCHAR2(10);
  l_max_id NUMBER;
  l_days   NUMBER;
  PROCEDURE trg (p_name VARCHAR2, p_state VARCHAR2) IS
  BEGIN
    EXECUTE IMMEDIATE 'ALTER TRIGGER ' || p_name || ' ' || p_state;
  EXCEPTION WHEN OTHERS THEN NULL;
  END;
BEGIN
  SELECT MAX(CASE config_key WHEN 'DEMO_REFRESH' THEN config_value END),
         TO_NUMBER(MAX(CASE config_key WHEN 'DEMO_MAX_ID' THEN config_value END))
    INTO l_on, l_max_id
    FROM rw_config WHERE config_key IN ('DEMO_REFRESH', 'DEMO_MAX_ID');
  IF NVL(l_on, 'N') <> 'Y' AND NOT p_force THEN RETURN; END IF;

  -- whole days since the newest demo report; never moves anything into the future
  SELECT FLOOR(SYSDATE - CAST(MAX(reported_at) AS DATE)) INTO l_days
    FROM rw_reports WHERE report_id <= l_max_id;
  IF NVL(l_days, 0) < 1 THEN RETURN; END IF;

  -- the workflow triggers must not react to a pure date shift
  trg('RW_REPORTS_BIU', 'DISABLE');
  trg('RW_ACTIONS_AIU', 'DISABLE');
  BEGIN
    UPDATE rw_reports
       SET reported_at   = reported_at + NUMTODSINTERVAL(l_days, 'DAY'),
           verified_at   = verified_at + NUMTODSINTERVAL(l_days, 'DAY'),
           resolved_at   = resolved_at + NUMTODSINTERVAL(l_days, 'DAY'),
           photo_updated = photo_updated + l_days
     WHERE report_id <= l_max_id;
    UPDATE rw_actions
       SET assigned_at  = assigned_at + NUMTODSINTERVAL(l_days, 'DAY'),
           completed_at = completed_at + NUMTODSINTERVAL(l_days, 'DAY')
     WHERE report_id <= l_max_id;
    UPDATE rw_alerts
       SET created_at      = created_at + NUMTODSINTERVAL(l_days, 'DAY'),
           due_at          = due_at + NUMTODSINTERVAL(l_days, 'DAY'),
           acknowledged_at = acknowledged_at + NUMTODSINTERVAL(l_days, 'DAY'),
           responded_at    = responded_at + NUMTODSINTERVAL(l_days, 'DAY')
     WHERE report_id <= l_max_id;
    COMMIT;
  EXCEPTION WHEN OTHERS THEN
    ROLLBACK;
    trg('RW_REPORTS_BIU', 'ENABLE');
    trg('RW_ACTIONS_AIU', 'ENABLE');
    RAISE;
  END;
  trg('RW_REPORTS_BIU', 'ENABLE');
  trg('RW_ACTIONS_AIU', 'ENABLE');
END rw_demo_refresh;
/

BEGIN
  BEGIN DBMS_SCHEDULER.DROP_JOB('RW_DEMO_DATES', force => TRUE); EXCEPTION WHEN OTHERS THEN NULL; END;
  DBMS_SCHEDULER.CREATE_JOB(
    job_name        => 'RW_DEMO_DATES',
    job_type        => 'PLSQL_BLOCK',
    job_action      => 'BEGIN rw_demo_refresh; END;',
    start_date      => SYSTIMESTAMP,
    repeat_interval => 'FREQ=HOURLY;INTERVAL=3',
    enabled         => TRUE,
    comments        => 'ReefWatch: keep demo report dates current (turn off with rw_config DEMO_REFRESH = N)');
END;
/

-- bring the demo data up to date now
BEGIN rw_demo_refresh; END;
/

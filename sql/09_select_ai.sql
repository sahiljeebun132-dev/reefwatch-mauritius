-- =============================================================================
-- ReefWatch Mauritius - connect Ask ReefWatch to OCI Generative AI (Select AI)
-- Run as the app schema (APEX SQL Scripts) after 07_engage.sql. Safe to re-run.
--
-- Needs, once, outside this script:
--   * an OCI policy:  Allow dynamic-group <adb dynamic group> to use generative-ai-family in tenancy
--   * as ADMIN:       EXEC DBMS_CLOUD_ADMIN.ENABLE_RESOURCE_PRINCIPAL(username => '<app schema>');
--                     GRANT EXECUTE ON DBMS_CLOUD_AI TO <app schema>;
-- OCI Generative AI is not part of Always Free (trial credits or a paid account).
--
-- Ask ReefWatch keeps its built-in answers; the AI is only asked when a question is
-- not covered, and any failure falls back to the built-in help answer.
-- The profile only sees aggregate views: no reporter names or contact details.
--
-- Turn the AI off again at any time:
--   UPDATE rw_config SET config_value = NULL WHERE config_key = 'AI_PROFILE'; COMMIT;
-- =============================================================================

DECLARE
  l_owner VARCHAR2(128) := SYS_CONTEXT('USERENV', 'CURRENT_SCHEMA');
  l_list  VARCHAR2(4000);
BEGIN
  FOR v IN (SELECT column_value n FROM TABLE(sys.odcivarchar2list(
              'RW_SITE_HEALTH_V', 'RW_KPI_V', 'RW_HOTSPOTS_V', 'RW_HEAT_STATUS_V',
              'RW_ALERT_KPI_V', 'RW_MONTHLY_TREND_V', 'RW_DISTRICT_CHALLENGE_V'))) LOOP
    l_list := l_list || CASE WHEN l_list IS NOT NULL THEN ',' END
           || '{"owner":"' || l_owner || '","name":"' || v.n || '"}';
  END LOOP;
  BEGIN DBMS_CLOUD_AI.DROP_PROFILE('REEFWATCH_AI'); EXCEPTION WHEN OTHERS THEN NULL; END;
  DBMS_CLOUD_AI.CREATE_PROFILE(
    profile_name => 'REEFWATCH_AI',
    attributes   => '{"provider":"oci","credential_name":"OCI$RESOURCE_PRINCIPAL",'
                 || '"region":"eu-frankfurt-1","comments":true,"object_list":[' || l_list || ']}',
    description  => 'Ask ReefWatch free-form questions');
END;
/

-- quick check before switching it on: this must return a sentence, not an error
SELECT DBMS_CLOUD_AI.GENERATE(prompt => 'In one sentence, why do corals bleach?',
                              profile_name => 'REEFWATCH_AI', action => 'chat') AS ai_check
  FROM dual;

UPDATE rw_config SET config_value = 'REEFWATCH_AI' WHERE config_key = 'AI_PROFILE';
COMMIT;

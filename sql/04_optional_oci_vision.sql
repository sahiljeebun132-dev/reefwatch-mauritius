--------------------------------------------------------------------------------
-- ReefWatch Mauritius : OPTIONAL OCI Vision auto-tagging of report photos
--
-- Sends a report photo to OCI Vision (image classification) and stores the top
-- labels in RW_REPORTS.AI_TAGS / AI_CONFIDENCE. Only works on Autonomous
-- Database (uses DBMS_CLOUD). Skip this file if you are short on time: the app
-- works fully without it.
--
-- One-time setup (see docs/DEPLOY_OCI.md, "Optional: OCI Vision"):
--   1. In OCI Console > Identity > Users > your user > API Keys > Add API Key.
--      Download the private key and note the fingerprint, user OCID, tenancy OCID.
--   2. As ADMIN, allow your workspace schema to use DBMS_CLOUD:
--        GRANT EXECUTE ON DBMS_CLOUD TO REEFWATCH;
--   3. As ADMIN, allow outbound calls to OCI Vision (replace the region):
--        BEGIN
--          DBMS_NETWORK_ACL_ADMIN.APPEND_HOST_ACE(
--            host => 'vision.aiservice.uk-london-1.oci.oraclecloud.com',
--            ace  => xs$ace_type(privilege_list => xs$name_list('http'),
--                                principal_name => 'REEFWATCH',
--                                principal_type => xs_acl.ptype_db));
--        END;
--        /
--   4. As REEFWATCH, create the credential (paste the key without the BEGIN/END lines):
--        BEGIN
--          DBMS_CLOUD.CREATE_CREDENTIAL(
--            credential_name => 'OCI_VISION_CRED',
--            user_ocid       => 'ocid1.user.oc1..xxxx',
--            tenancy_ocid    => 'ocid1.tenancy.oc1..xxxx',
--            private_key     => 'MIIEv...',
--            fingerprint     => 'aa:bb:cc:...');
--        END;
--        /
--   5. Edit the two constants below (region endpoint and compartment OCID), then run this file.
--------------------------------------------------------------------------------

CREATE OR REPLACE PACKAGE rw_vision_pkg AS
  -- Classify the photo of one report and save the labels on it.
  PROCEDURE tag_report (p_report_id IN NUMBER);
END rw_vision_pkg;
/

CREATE OR REPLACE PACKAGE BODY rw_vision_pkg AS

  c_endpoint    CONSTANT VARCHAR2(200) :=
    'https://vision.aiservice.uk-london-1.oci.oraclecloud.com/20220125/actions/analyzeImage';
  c_compartment CONSTANT VARCHAR2(200) := 'ocid1.tenancy.oc1..replace_me';   -- tenancy OCID works for Free Tier
  c_credential  CONSTANT VARCHAR2(30)  := 'OCI_VISION_CRED';

  -- Base64-encode a BLOB into a CLOB without line breaks
  FUNCTION blob_to_base64 (p_blob IN BLOB) RETURN CLOB IS
    l_clob   CLOB;
    l_step   PLS_INTEGER := 12000;   -- multiple of 3, so chunks encode cleanly
    l_chunk  VARCHAR2(32767);
  BEGIN
    DBMS_LOB.CREATETEMPORARY(l_clob, TRUE);
    FOR i IN 0 .. TRUNC((DBMS_LOB.GETLENGTH(p_blob) - 1) / l_step) LOOP
      l_chunk := UTL_RAW.CAST_TO_VARCHAR2(
                   UTL_ENCODE.BASE64_ENCODE(DBMS_LOB.SUBSTR(p_blob, l_step, i * l_step + 1)));
      l_chunk := REPLACE(REPLACE(l_chunk, CHR(13)), CHR(10));
      DBMS_LOB.WRITEAPPEND(l_clob, LENGTH(l_chunk), l_chunk);
    END LOOP;
    RETURN l_clob;
  END blob_to_base64;

  -- Convert a CLOB to a BLOB (UTF-8) for the HTTP request body
  FUNCTION clob_to_blob (p_clob IN CLOB) RETURN BLOB IS
    l_blob    BLOB;
    l_dest    INTEGER := 1;
    l_src     INTEGER := 1;
    l_ctx     INTEGER := DBMS_LOB.DEFAULT_LANG_CTX;
    l_warn    INTEGER;
  BEGIN
    DBMS_LOB.CREATETEMPORARY(l_blob, TRUE);
    DBMS_LOB.CONVERTTOBLOB(l_blob, p_clob, DBMS_LOB.LOBMAXSIZE, l_dest, l_src,
                           NLS_CHARSET_ID('AL32UTF8'), l_ctx, l_warn);
    RETURN l_blob;
  END clob_to_blob;

  PROCEDURE tag_report (p_report_id IN NUMBER) IS
    l_photo    BLOB;
    l_body     CLOB;
    l_resp     DBMS_CLOUD_TYPES.resp;
    l_json     CLOB;
    l_tags     VARCHAR2(400);
    l_best     NUMBER;
  BEGIN
    SELECT photo INTO l_photo FROM rw_reports WHERE report_id = p_report_id;
    IF l_photo IS NULL OR DBMS_LOB.GETLENGTH(l_photo) = 0 THEN
      RETURN;
    END IF;

    l_body := TO_CLOB('{"compartmentId":"' || c_compartment || '",'
           || '"features":[{"featureType":"IMAGE_CLASSIFICATION","maxResults":5}],'
           || '"image":{"source":"INLINE","data":"');
    DBMS_LOB.APPEND(l_body, blob_to_base64(l_photo));
    DBMS_LOB.APPEND(l_body, TO_CLOB('"}}'));

    l_resp := DBMS_CLOUD.SEND_REQUEST(
                credential_name => c_credential,
                uri             => c_endpoint,
                method          => DBMS_CLOUD.METHOD_POST,
                headers         => JSON_OBJECT('content-type' VALUE 'application/json'),
                body            => clob_to_blob(l_body));
    l_json := DBMS_CLOUD.GET_RESPONSE_TEXT(l_resp);

    -- Response looks like {"labels":[{"name":"Coral reef","confidence":0.93}, ...], ...}
    SELECT LISTAGG(name || ' ' || TO_CHAR(ROUND(confidence * 100)) || '%', ', ')
             WITHIN GROUP (ORDER BY confidence DESC),
           ROUND(MAX(confidence) * 100, 2)
      INTO l_tags, l_best
      FROM JSON_TABLE(l_json, '$.labels[*]'
             COLUMNS (name       VARCHAR2(100) PATH '$.name',
                      confidence NUMBER        PATH '$.confidence'));

    UPDATE rw_reports
       SET ai_tags = SUBSTR(l_tags, 1, 400), ai_confidence = l_best
     WHERE report_id = p_report_id;
  EXCEPTION
    WHEN OTHERS THEN
      -- never block a citizen's report because tagging failed
      UPDATE rw_reports SET ai_tags = SUBSTR('tagging failed: ' || SQLERRM, 1, 400)
       WHERE report_id = p_report_id;
  END tag_report;

END rw_vision_pkg;
/

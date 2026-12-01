import page2
from page2 import q, js, attrs, item, NUM, TXT, SEL
REG = "wwv_flow_imp.id(9100000000001001)"
def build():
    page2._n[0] = 9100000000001100
    nid = page2.nid
    I = lambda *a, **k: item(*a, region=REG, **k)
    P = ["""prompt --application/pages/page_00007
begin
wwv_flow_imp_page.create_page(
 p_id=>7
,p_name=>'Triage Report'
,p_alias=>'TRIAGE'
,p_step_title=>'Triage report'
,p_autocomplete_on_off=>'OFF'
,p_step_template=>4075783602716660119
,p_page_template_options=>'#DEFAULT#'
,p_protection_level=>'C'
,p_page_component_map=>'02'
);
wwv_flow_imp_page.create_page_plug(
 p_id=>%s
,p_plug_name=>'Report details'
,p_region_template_options=>'#DEFAULT#:t-Region--scrollBody'
,p_plug_template=>4075786578761660127
,p_plug_display_sequence=>5
,p_query_type=>'SQL'
,p_plug_source=>%s
,p_plug_source_type=>'NATIVE_DYNAMIC_CONTENT'
,p_ajax_items_to_submit=>'P7_REPORT_ID'
,p_function_body_language=>'PLSQL'
,p_attributes=>%s
);""" % (nid(), "null", "null")]
    # simpler: details as display-only items instead of dynamic content
    P = [P[0].split("wwv_flow_imp_page.create_page_plug(")[0]]
    P.append("""wwv_flow_imp_page.create_page_plug(
 p_id=>%s
,p_plug_name=>'Triage report'
,p_region_template_options=>'#DEFAULT#:t-Region--scrollBody'
,p_region_css_classes=>'rw-form'
,p_plug_template=>4075786578761660127
,p_plug_display_sequence=>10
,p_plug_item_display_point=>'ABOVE'
,p_query_type=>'TABLE'
,p_query_table=>'RW_REPORTS'
,p_include_rowid_column=>false
,p_is_editable=>true
,p_edit_operations=>'u'
,p_lost_update_check_type=>'VALUES'
,p_plug_source_type=>'NATIVE_FORM'
);""".replace("p_id=>%s", "p_id=>" + REG))
    DISP = {'based_on': 'VALUE', 'format': 'TEXT', 'send_on_page_submit': 'N', 'show_line_breaks': 'Y'}
    P.append(I('P7_REPORT_ID', 10, 'Report ID', 'NATIVE_HIDDEN', 'REPORT_ID', 'NUMBER',
               extra={'p_is_primary_key': 'true', 'p_protection_level': "'S'"}, a={'value_protected': 'Y'}))
    RO = {'p_is_query_only': 'true', 'p_read_only_when_type': "'ALWAYS'"}
    P.append(I('P7_TITLE', 20, 'Title', 'NATIVE_TEXT_FIELD', 'TITLE', extra=RO, a=TXT))
    P.append(I('P7_TYPE_CODE', 30, 'Category', 'NATIVE_SELECT_LIST', 'TYPE_CODE',
               extra=dict(RO, p_named_lov="'RW_REPORT_TYPES.TYPE_NAME'", p_lov_display_null="'NO'"), a=SEL, grid_cols=4))
    P.append(I('P7_SITE_ID', 40, 'Site', 'NATIVE_SELECT_LIST', 'SITE_ID', 'NUMBER',
               extra=dict(RO, p_named_lov="'RW_SITES.SITE_NAME'", p_lov_display_null="'YES'"), a=SEL, grid_cols=4, newline=False))
    P.append(I('P7_SEVERITY', 50, 'Severity (1-5)', 'NATIVE_NUMBER_FIELD', 'SEVERITY', 'NUMBER', extra=RO, a=NUM, grid_cols=4, newline=False))
    P.append(I('P7_DESCRIPTION', 60, 'Details', 'NATIVE_TEXTAREA', 'DESCRIPTION', extra=dict(RO, p_cHeight="3"), a={'auto_height': 'Y', 'character_counter': 'N', 'resizable': 'N', 'trim_spaces': 'BOTH'}))
    P.append(I('P7_STATUS', 70, 'Status', 'NATIVE_RADIOGROUP', 'STATUS', required=True,
               extra={'p_lov': q('STATIC2:New;NEW,Verified;VERIFIED,Action assigned;ACTION_ASSIGNED,Resolved;RESOLVED,Rejected;REJECTED'), 'p_lov_display_null': "'NO'"},
               a={'number_of_columns': '5', 'page_action_on_selection': 'NONE'}))
    P[-1] = P[-1].replace(",p_item_template_options=>'#DEFAULT#'", ",p_item_template_options=>'#DEFAULT#:t-Form-fieldContainer--radioButtonGroup:t-Form-fieldContainer--stretchInputs'")
    P.append(I('P7_ACTION_TYPE', 80, 'Assign a response (optional)', 'NATIVE_SELECT_LIST',
               extra={'p_lov': q('STATIC2:Cleanup;CLEANUP,Survey;SURVEY,Patrol;PATROL,Coral restoration;CORAL_RESTORATION,Enforcement;ENFORCEMENT,Awareness;AWARENESS'),
                      'p_lov_display_null': "'YES'", 'p_lov_null_text': q('- No new action -')}, a=SEL, grid_cols=6))
    P.append(I('P7_AGENCY', 90, 'Team / agency', 'NATIVE_SELECT_LIST',
               extra={'p_lov': q('STATIC2:Reef Conservation;Reef Conservation,Mauritius Marine Conservation Society;MMCS,Ministry of Blue Economy;Ministry of Blue Economy,National Coast Guard;National Coast Guard,Beach Authority;Beach Authority,Local volunteers;Local volunteers'),
                      'p_lov_display_null': "'YES'"}, a=SEL, grid_cols=6, newline=False))
    P.append(I('P7_ACTION_NOTES', 100, 'Notes for the team', 'NATIVE_TEXTAREA', extra={'p_cSize': '60', 'p_cMaxlength': '1000', 'p_cHeight': '2'},
               a={'auto_height': 'Y', 'character_counter': 'N', 'resizable': 'Y', 'trim_spaces': 'BOTH'}))
    P.append("""wwv_flow_imp_page.create_page_button(
 p_id=>%s
,p_button_sequence=>10
,p_button_plug_id=>%s
,p_button_name=>'CANCEL'
,p_button_action=>'REDIRECT_PAGE'
,p_button_template_options=>'#DEFAULT#'
,p_button_template_id=>4075790603270660137
,p_button_image_alt=>'Back'
,p_button_position=>'CLOSE'
,p_button_redirect_url=>'f?p=&APP_ID.:5:&SESSION.::&DEBUG.:::'
);
wwv_flow_imp_page.create_page_button(
 p_id=>%s
,p_button_sequence=>20
,p_button_plug_id=>%s
,p_button_name=>'SAVE'
,p_button_action=>'SUBMIT'
,p_button_template_options=>'#DEFAULT#:t-Button--iconLeft'
,p_button_template_id=>4075790603270660137
,p_button_is_hot=>'Y'
,p_button_image_alt=>'Save triage'
,p_button_position=>'CHANGE'
,p_icon_css_classes=>'fa-check'
,p_database_action=>'UPDATE'
);
wwv_flow_imp_page.create_page_branch(
 p_id=>%s
,p_branch_name=>'Back to console'
,p_branch_action=>'f?p=&APP_ID.:5:&SESSION.::&DEBUG.:::&success_msg=#SUCCESS_MSG#'
,p_branch_point=>'AFTER_PROCESSING'
,p_branch_type=>'REDIRECT_URL'
,p_branch_sequence=>10
);
wwv_flow_imp_page.create_page_validation(
 p_id=>%s
,p_validation_name=>'Agency needed'
,p_static_id=>'agency-needed'
,p_validation_sequence=>10
,p_validation=>':P7_ACTION_TYPE is null or :P7_AGENCY is not null'
,p_validation2=>'PLSQL'
,p_validation_type=>'EXPRESSION'
,p_error_message=>'Choose the team that will carry out this action.'
,p_error_display_location=>'INLINE_IN_NOTIFICATION'
);
wwv_flow_imp_page.create_page_process(
 p_id=>%s
,p_process_sequence=>10
,p_process_point=>'BEFORE_HEADER'
,p_region_id=>%s
,p_process_type=>'NATIVE_FORM_INIT'
,p_process_name=>'Initialize form'
,p_static_id=>'init-triage'
,p_attributes=>wwv_flow_t_plugin_attributes(wwv_flow_t_varchar2(
  'current_row_total_item', '',
  'next_primary_key_items', '',
  'previous_primary_key_items', '')).to_clob
);
wwv_flow_imp_page.create_page_process(
 p_id=>%s
,p_process_sequence=>10
,p_process_point=>'AFTER_SUBMIT'
,p_region_id=>%s
,p_process_type=>'NATIVE_FORM_DML'
,p_process_name=>'Save status'
,p_static_id=>'save-status'
,p_attributes=>wwv_flow_t_plugin_attributes(wwv_flow_t_varchar2(
  'lock_row', 'Y',
  'prevent_lost_updates', 'Y',
  'return_primary_keys_after_insert', 'Y',
  'target_type', 'REGION_SOURCE')).to_clob
,p_error_display_location=>'INLINE_IN_NOTIFICATION'
,p_process_success_message=>'Report updated.'
);
wwv_flow_imp_page.create_page_process(
 p_id=>%s
,p_process_sequence=>20
,p_process_point=>'AFTER_SUBMIT'
,p_process_type=>'NATIVE_PLSQL'
,p_process_name=>'Assign action'
,p_static_id=>'assign-action'
,p_process_sql_clob=>%s
,p_process_clob_language=>'PLSQL'
,p_process_when=>'P7_ACTION_TYPE'
,p_process_when_type=>'ITEM_IS_NOT_NULL'
,p_process_success_message=>'Response assigned.'
);
end;
/
""" % (nid(), REG, nid(), REG, nid(), nid(), nid(), REG, nid(), REG, nid(), js([
"if :P7_ACTION_TYPE is not null then",
"  insert into rw_actions (report_id, agency, action_type, notes)",
"  values (:P7_REPORT_ID, :P7_AGENCY, :P7_ACTION_TYPE, :P7_ACTION_NOTES);",
"end if;"])))
    return "\n".join(P)

# Generates page 2 (Report an Issue) export block
REG = "wwv_flow_imp.id(8474845344176536)"
_n = [9100000000000100]
def nid():
    _n[0] += 1
    return "wwv_flow_imp.id(%d)" % _n[0]
def q(s): return "'" + s.replace("'", "''") + "'"
def js(lines):
    return "wwv_flow_string.join(wwv_flow_t_varchar2(\n" + ",\n".join(q(l) for l in lines) + "))"
def attrs(d):
    return "wwv_flow_t_plugin_attributes(wwv_flow_t_varchar2(\n" + ",\n".join("  %s, %s" % (q(k), q(v)) for k, v in d.items()) + ")).to_clob"
FLD_OPT = 1612549609962752680   # optional floating label template
FLD_REQ = 1612549789555753698   # required

def item(name, seq, prompt, display_as, source=None, dtype='VARCHAR2', required=False, extra=None, a=None, newline=True, grid_cols=None, help=None, placeholder=None, region=REG, source_region=True):
    out = ["wwv_flow_imp_page.create_page_item(", " p_id=>" + nid(), ",p_name=>" + q(name)]
    if source: out.append(",p_source_data_type=>" + q(dtype))
    if required: out.append(",p_is_required=>true")
    out += [",p_item_sequence=>%d" % seq, ",p_item_plug_id=>" + region]
    if source and source_region: out.append(",p_item_source_plug_id=>" + region)
    if prompt: out.append(",p_prompt=>" + q(prompt))
    if placeholder: out.append(",p_placeholder=>" + q(placeholder))
    if source: out.append(",p_source=>" + q(source))
    else: out.append(",p_source_type=>'NONE'" if False else "")
    out.append(",p_display_as=>" + q(display_as))
    for k, v in (extra or {}).items(): out.append(",%s=>%s" % (k, v))
    if not newline: out.append(",p_begin_on_new_line=>'N'")
    if grid_cols: out.append(",p_colspan=>%d" % grid_cols)
    out.append(",p_field_template=>%d" % (FLD_REQ if required else FLD_OPT))
    out.append(",p_item_template_options=>'#DEFAULT#'")
    if help: out.append(",p_inline_help_text=>" + q(help))
    if source: out.append(",p_is_persistent=>'N'")
    if a: out.append(",p_attributes=>" + attrs(a))
    out.append(");")
    return "\n".join(x for x in out if x)

NUM = {'number_alignment': 'left', 'virtual_keyboard': 'decimal'}
TXT = {'disabled': 'N', 'submit_when_enter_pressed': 'N', 'subtype': 'TEXT', 'trim_spaces': 'BOTH'}
SEL = {'page_action_on_selection': 'NONE'}

PAGE_JS = [
"// ReefWatch report form: GPS, site picker and category-specific fields",
"window.rw = window.rw || {};",
"rw.fields = {",
"  CORAL_BLEACHING: ['P2_BLEACHING_PCT','P2_WATER_TEMP_C'],",
"  ILLEGAL_DUMPING: ['P2_WASTE_KIND'],",
"  SARGASSUM:       ['P2_SARGASSUM_COVER'],",
"  POLLUTION:       ['P2_WATER_TEMP_C'],",
"  FISH_CATCH:      ['P2_SPECIES','P2_CATCH_KG']",
"};",
"rw.allExtra = ['P2_BLEACHING_PCT','P2_WATER_TEMP_C','P2_WASTE_KIND','P2_SARGASSUM_COVER','P2_SPECIES','P2_CATCH_KG'];",
"rw.toggle = function () {",
"  var t = apex.item('P2_TYPE_CODE').getValue(), show = rw.fields[t] || [];",
"  rw.allExtra.forEach(function (i) { if (show.indexOf(i) >= 0) { apex.item(i).show(); } else { apex.item(i).hide(); } });",
"  $('#rw-extra').toggle(show.length > 0);",
"};",
"rw.setPos = function (lat, lon, label) {",
"  apex.item('P2_LATITUDE').setValue((+lat).toFixed(6));",
"  apex.item('P2_LONGITUDE').setValue((+lon).toFixed(6));",
"  $('#rw-gps-status').html('<span class=\"fa fa-check-circle\"></span> ' + apex.util.escapeHTML(label));",
"};",
"rw.locate = function () {",
"  if (!navigator.geolocation) { apex.message.alert('Location is not available in this browser. Please pick the nearest site instead.'); return; }",
"  $('#rw-gps-status').html('<span class=\"fa fa-spinner fa-anim-spin\"></span> Finding you...');",
"  navigator.geolocation.getCurrentPosition(function (p) {",
"    var lat = p.coords.latitude, lon = p.coords.longitude;",
"    if (lat < -21 || lat > -19.5 || lon < 57.2 || lon > 58) {",
"      $('#rw-gps-status').html('<span class=\"fa fa-warning\"></span> You seem to be outside Mauritius. Pick the nearest site below.');",
"      return;",
"    }",
"    rw.setPos(lat, lon, 'Location captured (accuracy ' + Math.round(p.coords.accuracy) + ' m)');",
"  }, function () {",
"    $('#rw-gps-status').html('<span class=\"fa fa-warning\"></span> Location blocked. Pick the nearest site below.');",
"  }, { enableHighAccuracy: true, timeout: 15000 });",
"};",
]
PAGE_ONLOAD = [
"rw.toggle();",
"$('#P2_TYPE_CODE').on('change', rw.toggle);",
"$('#rw-locate').on('click', function (e) { e.preventDefault(); rw.locate(); });",
"$('#P2_PICK_SITE').on('change', function () {",
"  var v = apex.item('P2_PICK_SITE').getValue(); if (!v) return;",
"  var p = v.split(','); rw.setPos(p[0], p[1], 'Using ' + $('#P2_PICK_SITE option:selected').text());",
"});",
]

def build():
    P = []
    P.append("""prompt --application/pages/page_00002
begin
wwv_flow_imp_page.create_page(
 p_id=>2
,p_page_is_public_y_n=>'Y'
,p_name=>'Report an Issue'
,p_alias=>'REPORT'
,p_step_title=>'Report an Issue'
,p_autocomplete_on_off=>'OFF'
,p_javascript_code=>%s
,p_javascript_code_onload=>%s
,p_step_template=>4075783602716660119
,p_page_template_options=>'#DEFAULT#'
,p_protection_level=>'C'
,p_page_component_map=>'02'
);""" % (js(PAGE_JS), js(PAGE_ONLOAD)))
    P.append("""wwv_flow_imp_page.create_page_plug(
 p_id=>%s
,p_plug_name=>'Report intro'
,p_plug_template=>4501440665235496320
,p_region_template_options=>'#DEFAULT#'
,p_plug_display_sequence=>5
,p_plug_display_point=>'REGION_POSITION_01'
,p_plug_source=>%s
,p_plug_query_num_rows=>15
,p_attributes=>%s
);""" % (nid(), js([
"<div class=\"rw-hero rw-hero--small\">",
"  <div class=\"rw-hero-text\"><h1>Report what you see</h1>",
"  <p>Takes 30 seconds. Your report goes straight onto the live reef map and to the NGO and Ministry teams.</p></div>",
"</div>"]), attrs({'expand_shortcuts': 'N', 'output_as': 'HTML'})))
    P.append("""wwv_flow_imp_page.create_page_plug(
 p_id=>%s
,p_plug_name=>'Report'
,p_static_id=>'report-an-issue'
,p_region_template_options=>'#DEFAULT#:t-Region--removeHeader js-removeLandmark:t-Region--scrollBody'
,p_region_css_classes=>'rw-form'
,p_plug_template=>4075786578761660127
,p_plug_display_sequence=>10
,p_plug_item_display_point=>'ABOVE'
,p_query_type=>'TABLE'
,p_query_table=>'RW_REPORTS'
,p_include_rowid_column=>false
,p_is_editable=>true
,p_edit_operations=>'i'
,p_lost_update_check_type=>'VALUES'
,p_plug_source_type=>'NATIVE_FORM'
);""".replace("p_id=>%s", "p_id=>" + REG))
    # step headings are static text items (display only) -> use region HTML in between via items' pre text
    P.append(item('P2_REPORT_ID', 10, 'Report ID', 'NATIVE_HIDDEN', 'REPORT_ID', 'NUMBER',
                  extra={'p_is_primary_key': 'true', 'p_is_query_only': 'true', 'p_protection_level': "'S'"},
                  a={'value_protected': 'Y'}))
    P.append(item('P2_TYPE_CODE', 20, 'What did you see?', 'NATIVE_RADIOGROUP', 'TYPE_CODE', required=True,
                  extra={'p_lov': q("select '<span class=\"fa '||icon_css||'\" style=\"color:'||map_colour||'\"></span> '||type_name d, type_code r from rw_report_types order by display_order"),
                         'p_lov_display_null': "'NO'", 'p_escape_on_http_output': "'N'"},
                  a={'number_of_columns': '5', 'page_action_on_selection': 'NONE'}))
    P[-1] = P[-1].replace(",p_item_template_options=>'#DEFAULT#'", ",p_item_template_options=>'#DEFAULT#:t-Form-fieldContainer--radioButtonGroup:t-Form-fieldContainer--stretchInputs'")
    P.append(item('P2_LOCATE_INFO', 30, None, 'NATIVE_DISPLAY_ONLY',
                  extra={'p_pre_element_text': q('<button type="button" id="rw-locate" class="t-Button t-Button--hot t-Button--large t-Button--iconLeft rw-locate"><span class="t-Icon fa fa-location-arrow" aria-hidden="true"></span><span class="t-Button-label">Use my location</span></button> <span id="rw-gps-status" class="rw-gps-status"></span>'),
                         'p_escape_on_http_output': "'N'"},
                  a={'based_on': 'VALUE', 'format': 'HTML', 'send_on_page_submit': 'N', 'show_line_breaks': 'N'}))
    P.append(item('P2_PICK_SITE', 40, 'Or pick the nearest site', 'NATIVE_SELECT_LIST',
                  extra={'p_lov': q("select site_name||' ('||district||')' d, to_char(latitude,'TM9','NLS_NUMERIC_CHARACTERS=''.,''')||','||to_char(longitude,'TM9','NLS_NUMERIC_CHARACTERS=''.,''') r from rw_sites order by site_name"),
                         'p_lov_display_null': "'YES'", 'p_lov_null_text': q('- Choose a site -')}, a=SEL))
    P.append(item('P2_LATITUDE', 50, 'Latitude', 'NATIVE_NUMBER_FIELD', 'LATITUDE', 'NUMBER', required=True, a=NUM, grid_cols=6))
    P.append(item('P2_LONGITUDE', 60, 'Longitude', 'NATIVE_NUMBER_FIELD', 'LONGITUDE', 'NUMBER', required=True, a=NUM, newline=False, grid_cols=6))
    P.append(item('P2_SEVERITY', 70, 'How serious is it? (1 = minor, 5 = severe)', 'NATIVE_RADIOGROUP', 'SEVERITY', 'NUMBER', required=True,
                  extra={'p_item_default': "'3'", 'p_lov': q('STATIC2:1;1,2;2,3;3,4;4,5;5'), 'p_lov_display_null': "'NO'"},
                  a={'number_of_columns': '5', 'page_action_on_selection': 'NONE'}))
    P[-1] = P[-1].replace(",p_item_template_options=>'#DEFAULT#'", ",p_item_template_options=>'#DEFAULT#:t-Form-fieldContainer--radioButtonGroup:t-Form-fieldContainer--stretchInputs'")
    P.append(item('P2_TITLE', 80, 'Short title', 'NATIVE_TEXT_FIELD', 'TITLE', placeholder='e.g. Plastic bags near the jetty',
                  extra={'p_cSize': '60', 'p_cMaxlength': '120'}, a=TXT))
    P.append(item('P2_DESCRIPTION', 90, 'Details (optional)', 'NATIVE_TEXTAREA', 'DESCRIPTION',
                  extra={'p_cSize': '60', 'p_cMaxlength': '2000', 'p_cHeight': '3'},
                  a={'auto_height': 'Y', 'character_counter': 'N', 'resizable': 'Y', 'trim_spaces': 'BOTH'}))
    P.append(item('P2_BLEACHING_PCT', 100, 'Coral bleached (%)', 'NATIVE_NUMBER_FIELD', 'BLEACHING_PCT', 'NUMBER',
                  extra={'p_pre_element_text': q('<div id="rw-extra" class="rw-step rw-step--sub"><span class="fa fa-sliders"></span> Measurements</div>')},
                  a={'number_alignment': 'left', 'virtual_keyboard': 'decimal', 'min_value': '0', 'max_value': '100'}, grid_cols=6))
    P.append(item('P2_WATER_TEMP_C', 110, 'Water temperature (°C)', 'NATIVE_NUMBER_FIELD', 'WATER_TEMP_C', 'NUMBER', a=NUM, grid_cols=6, newline=False))
    P.append(item('P2_SARGASSUM_COVER', 120, 'Sargassum cover', 'NATIVE_RADIOGROUP', 'SARGASSUM_COVER',
                  extra={'p_lov': q('STATIC2:Low;LOW,Medium;MEDIUM,High;HIGH'), 'p_lov_display_null': "'NO'"},
                  a={'number_of_columns': '3', 'page_action_on_selection': 'NONE'}))
    P[-1] = P[-1].replace(",p_item_template_options=>'#DEFAULT#'", ",p_item_template_options=>'#DEFAULT#:t-Form-fieldContainer--radioButtonGroup'")
    P.append(item('P2_WASTE_KIND', 130, 'Type of waste', 'NATIVE_SELECT_LIST', 'WASTE_KIND',
                  extra={'p_lov': q('STATIC2:Plastic;Plastic,Fishing nets / gear;Fishing gear,Glass and cans;Glass/cans,Construction rubble;Rubble,Household rubbish;Household,Mixed;Mixed'), 'p_lov_display_null': "'YES'"}, a=SEL))
    P.append(item('P2_SPECIES', 140, 'Species', 'NATIVE_TEXT_FIELD', 'SPECIES', placeholder='e.g. Cordonnier, Capitaine, Vieille rouge',
                  extra={'p_cSize': '40', 'p_cMaxlength': '80'}, a=TXT, grid_cols=6))
    P.append(item('P2_CATCH_KG', 150, 'Catch (kg)', 'NATIVE_NUMBER_FIELD', 'CATCH_KG', 'NUMBER', a=NUM, grid_cols=6, newline=False))
    P.append(item('P2_PHOTO', 160, 'Add a photo', 'NATIVE_FILE', 'PHOTO', 'BLOB',
                  a={'allow_copy_paste': 'N', 'allow_multiple_files': 'N', 'capture_using': 'ENVIRONMENT', 'content_disposition': 'inline', 'display_as': 'DROPZONE_INLINE',
                     'display_download_link': 'N', 'storage_type': 'DB_COLUMN', 'filename_column': 'PHOTO_FILENAME', 'mime_type_column': 'PHOTO_MIMETYPE',
                     'file_types': 'image/*', 'max_file_size': '8000', 'dropzone_title': 'Take or choose a photo', 'dropzone_description': 'Tap here to open the camera'}))
    P.append(item('P2_PHOTO_FILENAME', 170, None, 'NATIVE_HIDDEN', 'PHOTO_FILENAME', a={'value_protected': 'N'}))
    P.append(item('P2_PHOTO_MIMETYPE', 180, None, 'NATIVE_HIDDEN', 'PHOTO_MIMETYPE', a={'value_protected': 'N'}))
    P.append(item('P2_REPORTER_ID', 190, None, 'NATIVE_HIDDEN', 'REPORTER_ID', 'NUMBER', a={'value_protected': 'Y'}))
    # submit button
    P.append("""wwv_flow_imp_page.create_page_button(
 p_id=>%s
,p_button_sequence=>40
,p_button_plug_id=>%s
,p_button_name=>'CREATE'
,p_static_id=>'create'
,p_button_action=>'SUBMIT'
,p_button_template_options=>'#DEFAULT#:t-Button--large:t-Button--stretch:t-Button--iconLeft'
,p_button_template_id=>4075790603270660137
,p_button_is_hot=>'Y'
,p_button_image_alt=>'Send report'
,p_button_position=>'BELOW_BOX'
,p_icon_css_classes=>'fa-paper-plane'
,p_database_action=>'INSERT'
);""" % (nid(), REG))
    P.append("""wwv_flow_imp_page.create_page_branch(
 p_id=>%s
,p_branch_name=>'Go to the map'
,p_branch_action=>'f?p=&APP_ID.:3:&SESSION.::&DEBUG.:::&success_msg=#SUCCESS_MSG#'
,p_branch_point=>'AFTER_PROCESSING'
,p_branch_type=>'REDIRECT_URL'
,p_branch_sequence=>10
);""" % nid())
    P.append("""wwv_flow_imp_page.create_page_validation(
 p_id=>%s
,p_validation_name=>'Location in Mauritius'
,p_static_id=>'location-in-mauritius'
,p_validation_sequence=>10
,p_validation=>':P2_LATITUDE between -21 and -19.5 and :P2_LONGITUDE between 57.2 and 58'
,p_validation2=>'PLSQL'
,p_validation_type=>'EXPRESSION'
,p_error_message=>'That location is outside Mauritius. Use your location at the coast, or pick the nearest site.'
,p_error_display_location=>'INLINE_WITH_FIELD_AND_NOTIFICATION'
);""" % (nid(),))
    P.append("""wwv_flow_imp_page.create_page_process(
 p_id=>%s
,p_process_sequence=>10
,p_process_point=>'BEFORE_HEADER'
,p_region_id=>%s
,p_process_type=>'NATIVE_FORM_INIT'
,p_process_name=>'Initialize form'
,p_static_id=>'initialize-form'
,p_attributes=>wwv_flow_t_plugin_attributes(wwv_flow_t_varchar2(
  'current_row_total_item', '',
  'next_primary_key_items', '',
  'previous_primary_key_items', '')).to_clob
);
wwv_flow_imp_page.create_page_process(
 p_id=>%s
,p_process_sequence=>5
,p_process_point=>'AFTER_SUBMIT'
,p_process_type=>'NATIVE_PLSQL'
,p_process_name=>'Set reporter and title'
,p_static_id=>'set-reporter'
,p_process_sql_clob=>%s
,p_process_clob_language=>'PLSQL'
);
wwv_flow_imp_page.create_page_process(
 p_id=>%s
,p_process_sequence=>10
,p_process_point=>'AFTER_SUBMIT'
,p_region_id=>%s
,p_process_type=>'NATIVE_FORM_DML'
,p_process_name=>'Save report'
,p_static_id=>'save-report'
,p_attributes=>wwv_flow_t_plugin_attributes(wwv_flow_t_varchar2(
  'lock_row', 'Y',
  'prevent_lost_updates', 'Y',
  'return_primary_keys_after_insert', 'Y',
  'target_type', 'REGION_SOURCE')).to_clob
,p_error_display_location=>'INLINE_IN_NOTIFICATION'
,p_process_success_message=>'Thank you! Your report is now on the reef map.'
);
end;
/""" % (nid(), REG, nid(), js([
"begin",
"  select max(reporter_id) into :P2_REPORTER_ID from rw_reporters where upper(apex_username) = upper(:APP_USER);",
"exception when no_data_found then null;",
"end;",
"if :P2_TITLE is null then",
"  select type_name into :P2_TITLE from rw_report_types where type_code = :P2_TYPE_CODE;",
"end if;"]), nid(), REG))
    return "\n".join(P) + "\n"

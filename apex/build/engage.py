# Adds the community features to the app export (run from apex/ after features.py):
#   - English / French / Kreol Morisien: language menu, translated navigation,
#     page headers and the whole report form (texts come from rw_i18n, sql/07_engage.sql)
#   - Reef Guardians page (9): points, levels, badges, leaderboard, district challenge
#   - Optional nickname on the report form, and "+15 Reef points" after sending
#   - Ask ReefWatch page (10): plain-language questions about the live data
import re, sys
sys.path.insert(0, 'build')
from page2 import q, js, attrs

PATH = 'reefwatch_app.sql'
s = open(PATH).read()
if "'REEF-GUARDIANS'" in s:
    print('engagement features already added')
    sys.exit(0)

_n = [9100000000003000]
def nid():
    _n[0] += 1
    return "wwv_flow_imp.id(%d)" % _n[0]

BLANK = 4501440665235496320
STD = 4075786578761660127
FLD_OPT = 1612549609962752680
used = set()          # translation keys used as &RW_T_<KEY>.

def T(key):
    used.add(key)
    return '&RW_T_%s.' % key

def replace_once(old, new, start=0, end=None):
    global s
    end = len(s) if end is None else end
    i = s.index(old, start, end)
    s = s[:i] + new + s[i + len(old):]

def insert_before(marker, text, start=0):
    global s
    i = s.index(marker, start)
    s = s[:i] + text + s[i:]

def page_bounds(n):
    a = s.index("prompt --application/pages/page_%05d" % n)
    b = s.index("prompt --application/pages/page_", a + 10)
    return a, b

def static(name, seq, html, tpl=BLANK, opts='#DEFAULT#', pos=None, css=None):
    o = ["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>" + q(name)]
    if css: o.append(",p_region_css_classes=>" + q(css))
    o += [",p_region_template_options=>" + q(opts), ",p_plug_template=>%d" % tpl, ",p_plug_display_sequence=>%d" % seq]
    if pos: o.append(",p_plug_display_point=>" + q(pos))
    o += [",p_plug_source=>" + js(html), ",p_attributes=>" + attrs({'expand_shortcuts': 'N', 'output_as': 'HTML'}), ");"]
    return "\n".join(o) + "\n"

def dyn(name, seq, body, tpl=BLANK, opts='#DEFAULT#', css=None):
    o = ["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>" + q(name)]
    if css: o.append(",p_region_css_classes=>" + q(css))
    o += [",p_region_template_options=>" + q(opts), ",p_plug_template=>%d" % tpl, ",p_plug_display_sequence=>%d" % seq,
          ",p_location=>null", ",p_function_body_language=>'PLSQL'", ",p_plug_source=>" + q(body),
          ",p_lazy_loading=>false", ",p_plug_source_type=>'NATIVE_DYNAMIC_CONTENT'", ");"]
    return "\n".join(o) + "\n"

def ajax(name, seq, plsql):
    return "\n".join(["wwv_flow_imp_page.create_page_process(", " p_id=>" + nid(), ",p_process_sequence=>%d" % seq,
                      ",p_process_point=>'ON_DEMAND'", ",p_process_type=>'NATIVE_PLSQL'", ",p_process_name=>" + q(name),
                      ",p_static_id=>" + q(name.lower().replace('_', '-')), ",p_process_sql_clob=>" + js(plsql),
                      ",p_process_clob_language=>'PLSQL'", ");"]) + "\n"

def hero(title_key, text_key, icon):
    return ['<div class="rw-hero rw-hero--small"><div class="rw-hero-text"><h1>%s</h1>' % T(title_key),
            '<p>%s</p></div>' % T(text_key),
            '<div class="rw-hero-art" aria-hidden="true"><span class="fa %s"></span></div></div>' % icon]

# ------------------------------------------------------------------ navigation menu
NAV = {'Impact Dashboard': 'NAV_HOME', 'Report an Issue': 'NAV_REPORT', 'Reef Map': 'NAV_MAP', 'Browse Reports': 'NAV_BROWSE',
       'Hotspot Watchlist': 'NAV_HOTSPOTS', 'Officer Console': 'NAV_OFFICER', 'Reef Health': 'NAV_HEALTH'}
a = s.index("prompt --application/shared_components/navigation/lists/navigation_menu")
b = s.index("prompt --application/shared_components/navigation/listentry")
for label, key in NAV.items():
    replace_once(",p_list_item_link_text=>%s\n" % q(label), ",p_list_item_link_text=>%s\n" % q(T(key)), a, b)
    b = s.index("prompt --application/shared_components/navigation/listentry")
NEW_NAV = ""
for seq, key, page, icon, sid in ((37, 'NAV_GUARDIANS', 9, 'fa-trophy', 'reef-guardians'), (38, 'NAV_ASK', 10, 'fa-comments-o', 'ask-reefwatch')):
    NEW_NAV += """wwv_flow_imp_shared.create_list_item(
 p_id=>%s
,p_list_item_display_sequence=>%d
,p_list_item_link_text=>%s
,p_static_id=>%s
,p_list_item_link_target=>'f?p=&APP_ID.:%d:&APP_SESSION.::&DEBUG.:::'
,p_list_item_icon=>%s
,p_list_item_current_type=>'TARGET_PAGE'
);
""" % (nid(), seq, q(T(key)), q(sid), page, q(icon))
insert_before("end;\n/\nprompt --application/shared_components/navigation/listentry", NEW_NAV)

# ------------------------------------------------------------------ language menu (navigation bar)
lang_parent = nid()
LANG = """wwv_flow_imp_shared.create_list_item(
 p_id=>%s
,p_list_item_display_sequence=>5
,p_list_item_link_text=>%s
,p_static_id=>'language'
,p_list_item_link_target=>'#'
,p_list_item_icon=>'fa-globe'
,p_list_item_current_type=>'NEVER'
);
""" % (lang_parent, q(T('LANG_NAME')))
for seq, code, label in ((1, 'EN', 'English'), (2, 'FR', 'Français'), (3, 'KR', 'Kreol Morisien')):
    LANG += """wwv_flow_imp_shared.create_list_item(
 p_id=>%s
,p_list_item_display_sequence=>%d
,p_list_item_link_text=>%s
,p_static_id=>%s
,p_list_item_link_target=>'f?p=&APP_ID.:&APP_PAGE_ID.:&APP_SESSION.:LANG_%s:&DEBUG.:::'
,p_parent_list_item_id=>%s
,p_list_item_current_type=>'NEVER'
);
""" % (nid(), seq, q(label), q('lang-' + code.lower()), code, lang_parent)
insert_before("end;\n/\nprompt --application/shared_components/navigation/lists/navigation_menu", LANG)

# ------------------------------------------------------------------ page heroes
def sub(page, old, new):
    a, b = page_bounds(page)
    replace_once(old, new, a, b)

sub(1, "Live from Mauritius''s lagoons", T('HOME_EYEBROW'))
sub(1, "<h1>Every reef report, on one map.</h1>", "<h1>%s</h1>" % T('HOME_TITLE'))
sub(1, "<p>Fishers, divers and beachgoers report coral bleaching, dumping, sargassum and pollution in 30 seconds. NGOs and the Ministry see the hotspots and act.</p>",
    "<p>%s</p>" % T('HOME_TEXT'))
sub(1, '<span class="t-Button-label">Report an issue</span>', '<span class="t-Button-label">%s</span>' % T('HOME_CTA_REPORT'))
sub(1, '<span class="t-Button-label">Open the reef map</span>', '<span class="t-Button-label">%s</span>' % T('HOME_CTA_MAP'))
sub(2, "<h1>Report what you see</h1>", "<h1>%s</h1>" % T('REPORT_TITLE'))
sub(2, "<p>Takes 30 seconds. Your report goes straight onto the live reef map and to the NGO and Ministry teams.</p>", "<p>%s</p>" % T('REPORT_TEXT'))
sub(3, "<h1>Live reef map</h1>", "<h1>%s</h1>" % T('MAP_TITLE'))
sub(3, "<p>Every citizen report from the last 120 days. The heat map shows where threats cluster; pins mark hotspot sites that need a response. Click any point for details.</p>",
    "<p>%s</p>" % T('MAP_TEXT'))
for name, code in (('Coral bleaching', 'CORAL_BLEACHING'), ('Illegal dumping', 'ILLEGAL_DUMPING'), ('Sargassum', 'SARGASSUM'),
                   ('Oil / water pollution', 'POLLUTION'), ('Fish catch log', 'FISH_CATCH')):
    sub(3, '">%s</span>' % name, '">%s</span>' % T('TYPE_' + code))
sub(4, "<h1>Browse reports</h1><p>Search and filter every citizen report by category, status, district, site and severity.</p>",
    "<h1>%s</h1><p>%s</p>" % (T('BROWSE_TITLE'), T('BROWSE_TEXT')))
sub(6, "<h1>Hotspot watchlist</h1>", "<h1>%s</h1>" % T('HOT_TITLE'))
sub(6, "<p>Each site scores the sum of severities of threat reports in the last 30 days. 6+ is WATCH, 12+ is HIGH, 25+ is CRITICAL. NGOs and the Ministry start here.</p>",
    "<p>%s</p>" % T('HOT_TEXT'))
sub(8, "<h1>Reef health</h1>", "<h1>%s</h1>" % T('HEALTH_TITLE'))
sub(8, "<p>A live 0 to 100 health score for every monitored site, plus a bleaching early warning from NOAA satellite sea temperatures. Lower scores need attention first.</p>",
    "<p>%s</p>" % T('HEALTH_TEXT'))

# ------------------------------------------------------------------ report form (page 2)
LABELS = [('What did you see?', 'F_TYPE'), ('Or pick the nearest site', 'F_PICK_SITE'),
          ('How serious is it? (1 = minor, 5 = severe)', 'F_SEVERITY'), ('Short title', 'F_TITLE'),
          ('Details (optional)', 'F_DETAILS'), ('Coral bleached (%)', 'F_BLEACH'), ('Water temperature (°C)', 'F_TEMP'),
          ('Sargassum cover', 'F_SARG'), ('Type of waste', 'F_WASTE'), ('Species', 'F_SPECIES'), ('Catch (kg)', 'F_CATCH'),
          ('Add a photo', 'F_PHOTO')]
for label, key in LABELS:
    sub(2, ",p_prompt=>%s\n" % q(label), ",p_prompt=>%s\n" % q(T(key)))
sub(2, ",p_placeholder=>'e.g. Plastic bags near the jetty'", ",p_placeholder=>%s" % q(T('F_TITLE_PH')))
sub(2, ",p_lov_null_text=>'- Choose a site -'", ",p_lov_null_text=>%s" % q(T('F_PICK_NULL')))
sub(2, '<span class="t-Button-label">Use my location</span>', '<span class="t-Button-label">%s</span>' % T('F_LOCATE'))
sub(2, ",p_button_image_alt=>'Send report'", ",p_button_image_alt=>%s" % q(T('F_SEND')))
sub(2, "select ''<span class=\"fa ''||icon_css||''\" style=\"color:''||map_colour||''\"></span> ''||type_name d, type_code r from rw_report_types order by display_order",
    "select ''<span class=\"fa ''||icon_css||''\" style=\"color:''||map_colour||''\"></span> ''||apex_escape.html(rw_t(''TYPE_''||type_code, type_name)) d, type_code r from rw_report_types order by display_order")
sub(2, ",p_lov=>'STATIC2:Low;LOW,Medium;MEDIUM,High;HIGH'",
    ",p_lov=>%s" % q("select rw_t('SARG_'||r) d, r from (select 'LOW' r, 1 o from dual union all select 'MEDIUM', 2 from dual union all select 'HIGH', 3 from dual) order by o"))
sub(2, ",p_lov=>'STATIC2:Plastic;Plastic,Fishing nets / gear;Fishing gear,Glass and cans;Glass/cans,Construction rubble;Rubble,Household rubbish;Household,Mixed;Mixed'",
    ",p_lov=>%s" % q("select rw_t(k) d, r from (select 'WASTE_PLASTIC' k, 'Plastic' r, 1 o from dual union all select 'WASTE_GEAR', 'Fishing gear', 2 from dual union all "
                     "select 'WASTE_GLASS', 'Glass/cans', 3 from dual union all select 'WASTE_RUBBLE', 'Rubble', 4 from dual union all "
                     "select 'WASTE_HOUSE', 'Household', 5 from dual union all select 'WASTE_MIXED', 'Mixed', 6 from dual) order by o"))

# nickname + role, shown after the photo
REG = "wwv_flow_imp.id(8474845344176536)"
NEW_ITEMS = """wwv_flow_imp_page.create_page_item(
 p_id=>%s
,p_name=>'P2_NICKNAME'
,p_item_sequence=>170
,p_item_plug_id=>%s
,p_item_default=>':RW_NICK'
,p_item_default_type=>'EXPRESSION'
,p_item_default_language=>'PLSQL'
,p_prompt=>%s
,p_placeholder=>%s
,p_display_as=>'NATIVE_TEXT_FIELD'
,p_cSize=>40
,p_cMaxlength=>40
,p_begin_on_new_line=>'Y'
,p_colspan=>8
,p_field_template=>%d
,p_item_icon_css_classes=>'fa-trophy'
,p_item_template_options=>'#DEFAULT#'
,p_attributes=>%s
);
wwv_flow_imp_page.create_page_item(
 p_id=>%s
,p_name=>'P2_REPORTER_ROLE'
,p_item_sequence=>175
,p_item_plug_id=>%s
,p_item_default=>'BEACHGOER'
,p_prompt=>%s
,p_display_as=>'NATIVE_SELECT_LIST'
,p_lov=>%s
,p_lov_display_null=>'NO'
,p_begin_on_new_line=>'N'
,p_colspan=>4
,p_field_template=>%d
,p_item_template_options=>'#DEFAULT#'
,p_attributes=>%s
);
""" % (nid(), REG, q(T('F_NICK')), q(T('F_NICK_PH')), FLD_OPT,
       attrs({'disabled': 'N', 'submit_when_enter_pressed': 'N', 'subtype': 'TEXT', 'trim_spaces': 'BOTH'}),
       nid(), REG, q(T('F_ROLE')),
       q("select rw_t('ROLE_'||r) d, r from (select 'BEACHGOER' r, 1 o from dual union all select 'FISHER', 2 from dual union all "
         "select 'DIVER', 3 from dual union all select 'NGO', 4 from dual) order by o"),
       FLD_OPT, attrs({'page_action_on_selection': 'NONE'}))
a, b = page_bounds(2)
insert_before("wwv_flow_imp_page.create_page_item(\n p_id=>wwv_flow_imp.id(9100000000000120)", NEW_ITEMS, a)

# reporter from nickname, points message after saving
sub(2, "'  select max(reporter_id) into :P2_REPORTER_ID from rw_reporters where upper(apex_username) = upper(:APP_USER);',",
    "'  select max(reporter_id) into :P2_REPORTER_ID from rw_reporters where upper(apex_username) = upper(:APP_USER);',\n"
    "'  if :P2_REPORTER_ID is null and trim(:P2_NICKNAME) is not null then',\n"
    "'    :P2_REPORTER_ID := rw_engage_pkg.reporter_for_nickname(:P2_NICKNAME, :P2_REPORTER_ROLE);',\n"
    "'    :RW_NICK := trim(:P2_NICKNAME);',\n"
    "'  end if;',")
sub(2, ",p_process_success_message=>'Thank you! Your report is now on the reef map.'",
    ",p_process_success_message=>%s" % q(T('REPORT_THANKS')))
POINTS = """wwv_flow_imp_page.create_page_process(
 p_id=>%s
,p_process_sequence=>20
,p_process_point=>'AFTER_SUBMIT'
,p_process_type=>'NATIVE_PLSQL'
,p_process_name=>'Reef Guardian points'
,p_static_id=>'guardian-points'
,p_process_sql_clob=>%s
,p_process_clob_language=>'PLSQL'
,p_error_display_location=>'INLINE_IN_NOTIFICATION'
,p_process_success_message=>%s
);
""" % (nid(), js(["begin", "  :RW_GUARDIAN_MSG := rw_engage_pkg.points_message(:P2_REPORT_ID, :P2_REPORTER_ID);",
                  "exception when others then :RW_GUARDIAN_MSG := null;", "end;"]), q('&RW_GUARDIAN_MSG.'))
a, b = page_bounds(2)
insert_before("end;\n/\nprompt --application/pages/page_00003", POINTS, a)

# ------------------------------------------------------------------ page 9: Reef Guardians
page9 = ["prompt --application/pages/page_00009", "begin", """wwv_flow_imp_page.create_page(
 p_id=>9
,p_page_is_public_y_n=>'Y'
,p_name=>'Reef Guardians'
,p_alias=>'REEF-GUARDIANS'
,p_step_title=>'Reef Guardians'
,p_autocomplete_on_off=>'OFF'
,p_step_template=>4075783602716660119
,p_page_template_options=>'#DEFAULT#'
,p_page_css_classes=>'rw-guardians-page'
,p_protection_level=>'C'
,p_page_component_map=>'13'
);"""]
page9.append(static('Guardians intro', 5, hero('GUARD_TITLE', 'GUARD_TEXT', 'fa-trophy'), pos='REGION_POSITION_01'))
page9.append(dyn('Reef Guardians', 10, "return rw_engage_pkg.guardians_html;", css='rw-gd-region'))
page9.append("end;\n/\n")

# ------------------------------------------------------------------ page 10: Ask ReefWatch
ASK_HTML = [
'<div class="rw-ask">',
'  <div class="rw-ask-form">',
'    <label for="rw-ask-q" class="u-VisuallyHidden">%s</label>' % T('ASK_TITLE'),
'    <span class="fa fa-comments-o rw-ask-ico" aria-hidden="true"></span>',
'    <input id="rw-ask-q" type="text" maxlength="300" autocomplete="off" placeholder="%s">' % T('ASK_PH'),
'    <button type="button" id="rw-ask-go" class="t-Button t-Button--hot t-Button--iconLeft"><span class="t-Icon fa fa-paper-plane" aria-hidden="true"></span><span class="t-Button-label">%s</span></button>' % T('ASK_BTN'),
'  </div>',
'  <div class="rw-ask-chips"><span>%s</span>' % T('ASK_TRY')] + \
['    <button type="button" class="rw-ask-chip">%s</button>' % T('ASK_Q%d' % i) for i in range(1, 7)] + [
'  </div>',
'  <div id="rw-ask-log" class="rw-ask-log" aria-live="polite" data-thinking="%s"></div>' % T('ASK_THINKING'),
'</div>']
ASK_JS = [
"// ReefWatch: Ask ReefWatch chat",
"function rwAsk(q) {",
"  q = (q || '').trim();",
"  if (!q) { $('#rw-ask-q').focus(); return; }",
"  var log = $('#rw-ask-log');",
"  $('<div class=\"rw-ask-q\"></div>').text(q).appendTo(log);",
"  var wait = $('<div class=\"rw-ask-a is-wait\"><span class=\"rw-ask-bot\" aria-hidden=\"true\"><span class=\"fa fa-life-ring fa-spin\"></span></span><div><p></p></div></div>');",
"  wait.find('p').text(log.attr('data-thinking'));",
"  wait.appendTo(log);",
"  $('#rw-ask-go').prop('disabled', true);",
"  apex.server.process('ASK', { x01: q }, { dataType: 'text' }).then(function (html) {",
"    wait.replaceWith(html);",
"  }, function () {",
"    wait.find('p').text('Sorry, something went wrong. Please try again.');",
"  }).always(function () {",
"    $('#rw-ask-go').prop('disabled', false);",
"    var last = log.children().last()[0]; if (last) { last.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }",
"  });",
"}",
"$('#rw-ask-go').on('click', function () { var i = $('#rw-ask-q'); rwAsk(i.val()); i.val(''); });",
"$('#rw-ask-q').on('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); $('#rw-ask-go').trigger('click'); } });",
"$(document).on('click', '.rw-ask-chip', function () { rwAsk($(this).text()); });"]
page10 = ["prompt --application/pages/page_00010", "begin", """wwv_flow_imp_page.create_page(
 p_id=>10
,p_page_is_public_y_n=>'Y'
,p_name=>'Ask ReefWatch'
,p_alias=>'ASK-REEFWATCH'
,p_step_title=>'Ask ReefWatch'
,p_autocomplete_on_off=>'OFF'
,p_javascript_code_onload=>%s
,p_step_template=>4075783602716660119
,p_page_template_options=>'#DEFAULT#'
,p_page_css_classes=>'rw-ask-page'
,p_protection_level=>'C'
,p_page_component_map=>'13'
);""" % js(ASK_JS)]
page10.append(static('Ask intro', 5, hero('ASK_TITLE', 'ASK_TEXT', 'fa-comments-o'), pos='REGION_POSITION_01'))
page10.append(static('Ask ReefWatch', 10, ASK_HTML, tpl=STD, opts='#DEFAULT#:t-Region--hideHeader js-addHiddenHeadingRoleDesc:t-Region--scrollBody', css='rw-ask-region'))
page10.append(ajax('ASK', 100, [
    "declare",
    "  l clob := rw_engage_pkg.ask(apex_application.g_x01);",
    "begin",
    "  for i in 0 .. trunc((dbms_lob.getlength(l) - 1) / 8000) loop",
    "    htp.prn(dbms_lob.substr(l, 8000, i * 8000 + 1));",
    "  end loop;",
    "end;"]))
page10.append("end;\n/\n")
insert_before("prompt --application/pages/page_09999", "\n".join(page9) + "\n".join(page10))

# ------------------------------------------------------------------ application items + language process
items = ['RW_LANG', 'RW_LANG_LOADED', 'RW_GUARDIAN_MSG', 'RW_NICK'] + ['RW_T_' + k for k in sorted(used)]
keys_in_sql = set(re.findall(r"\bt\('([A-Z0-9_]+)'", open('../sql/07_engage.sql').read()))
missing = sorted(k for k in used if k not in keys_in_sql)
assert not missing, ('keys missing from sql/07_engage.sql', missing)
APP = ["prompt --application/shared_components/logic/application_processes/load_language", "begin",
       """wwv_flow_imp_shared.create_flow_process(
 p_id=>%s
,p_process_sequence=>1
,p_process_point=>'BEFORE_HEADER'
,p_process_type=>'NATIVE_PLSQL'
,p_process_name=>'Load language'
,p_static_id=>'load-language'
,p_process_sql_clob=>%s
,p_process_clob_language=>'PLSQL'
);""" % (nid(), js([
    "-- English, French or Kreol Morisien. ?request=LANG_FR switches; first visit follows the browser.",
    "declare",
    "  l_lang varchar2(2);",
    "begin",
    "  if :REQUEST in ('LANG_EN', 'LANG_FR', 'LANG_KR') then",
    "    l_lang := substr(:REQUEST, 6, 2);",
    "  elsif :RW_LANG is null then",
    "    l_lang := case when lower(owa_util.get_cgi_env('HTTP_ACCEPT_LANGUAGE')) like 'fr%' then 'FR' else 'EN' end;",
    "  end if;",
    "  if l_lang is not null then",
    "    :RW_LANG := l_lang;",
    "  end if;",
    "  if :RW_LANG_LOADED is null or :RW_LANG_LOADED <> :RW_LANG then",
    "    for r in (select i.item_name, rw_t(substr(i.item_name, 6), null, :RW_LANG) txt",
    "                from apex_application_items i",
    "               where i.application_id = :APP_ID",
    "                 and i.item_name like 'RW\\_T\\_%' escape '\\') loop",
    "      apex_util.set_session_state(r.item_name, r.txt);",
    "    end loop;",
    "    :RW_LANG_LOADED := :RW_LANG;",
    "  end if;",
    "end;"])), "end;", "/",
       "prompt --application/shared_components/logic/application_items", "begin"]
for it in items:
    APP.append("""wwv_flow_imp_shared.create_flow_item(
 p_id=>%s
,p_name=>%s
,p_protection_level=>'I'
);""" % (nid(), q(it)))
APP += ["end;", "/", ""]
insert_before("prompt --application/shared_components/logic/application_settings", "\n".join(APP))

open(PATH, 'w').write(s)
print('engagement features added:', len(used), 'translated texts,', len(items), 'application items')

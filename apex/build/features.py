# Adds the standout features to the app export (run from apex/):
#   - Reef Health page (8): NOAA bleaching early warning, SST chart, Reef Health Score grid
#   - Early-warning banner on the dashboard (page 1)
#   - Live alerts with response countdown on the Officer Console (page 5)
#   - AI triage panel on the Triage page (page 7)
# The HTML of the panels comes from the rw_ui_pkg package (sql/06_ui.sql).
import sys
sys.path.insert(0, 'build')
from page2 import q, js, attrs
import page1

PATH = 'reefwatch_app.sql'
s = open(PATH).read()
if "'REEF-HEALTH'" in s:
    print('features already added')
    sys.exit(0)

_n = [9100000000002000]
def nid():
    _n[0] += 1
    return "wwv_flow_imp.id(%d)" % _n[0]
page1._n[0] = 9100000000002500   # chart helper ids

BLANK = 4501440665235496320
STD = 4075786578761660127

def insert_before(marker, text, start=0):
    global s
    i = s.index(marker, start)
    s = s[:i] + text + s[i:]

def dyn(name, seq, body, tpl=BLANK, opts='#DEFAULT#', pos=None, css=None, static_id=None, extra=None):
    o = ["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>" + q(name)]
    if static_id: o.append(",p_static_id=>" + q(static_id))
    if css: o.append(",p_region_css_classes=>" + q(css))
    o += [",p_region_template_options=>" + q(opts), ",p_plug_template=>%d" % tpl, ",p_plug_display_sequence=>%d" % seq]
    if pos: o.append(",p_plug_display_point=>" + q(pos))
    o += [",p_location=>null", ",p_function_body_language=>'PLSQL'", ",p_plug_source=>" + q(body),
          ",p_lazy_loading=>false", ",p_plug_source_type=>'NATIVE_DYNAMIC_CONTENT'"]
    for k, v in (extra or {}).items(): o.append(",%s=>%s" % (k, v))
    o.append(");")
    return "\n".join(o) + "\n"

def static(name, seq, html, tpl=BLANK, opts='#DEFAULT#', pos=None, css=None):
    o = ["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>" + q(name)]
    if css: o.append(",p_region_css_classes=>" + q(css))
    o += [",p_region_template_options=>" + q(opts), ",p_plug_template=>%d" % tpl, ",p_plug_display_sequence=>%d" % seq]
    if pos: o.append(",p_plug_display_point=>" + q(pos))
    o += [",p_plug_source=>" + js(html), ",p_attributes=>" + attrs({'expand_shortcuts': 'N', 'output_as': 'HTML'}), ");"]
    return "\n".join(o) + "\n"

def ajax(name, seq, plsql):
    return "\n".join(["wwv_flow_imp_page.create_page_process(", " p_id=>" + nid(), ",p_process_sequence=>%d" % seq,
                      ",p_process_point=>'ON_DEMAND'", ",p_process_type=>'NATIVE_PLSQL'", ",p_process_name=>" + q(name),
                      ",p_static_id=>" + q(name.lower().replace('_', '-')), ",p_process_sql_clob=>" + js(plsql),
                      ",p_process_clob_language=>'PLSQL'", ");"]) + "\n"

# ---------------------------------------------------------------- navigation
insert_before("end;\n/\nprompt --application/shared_components/navigation/listentry", """wwv_flow_imp_shared.create_list_item(
 p_id=>%s
,p_list_item_display_sequence=>35
,p_list_item_link_text=>'Reef Health'
,p_static_id=>'reef-health'
,p_list_item_link_target=>'f?p=&APP_ID.:8:&APP_SESSION.::&DEBUG.:::'
,p_list_item_icon=>'fa-heartbeat'
,p_list_item_current_type=>'TARGET_PAGE'
);
""" % nid())

# ---------------------------------------------------------------- page 1 banner
p1 = s.index("prompt --application/pages/page_00001")
insert_before("wwv_flow_imp_page.create_page_plug(\n p_id=>wwv_flow_imp.id(9100000000000502)",
              dyn('Bleaching early warning', 7, "return rw_ui_pkg.heat_banner('N');", css='rw-warn-region'), p1)

# ---------------------------------------------------------------- page 5 alerts
COUNTDOWN_JS = [
"// ReefWatch: live response countdowns and alert acknowledgement",
"function rwTick() {",
"  document.querySelectorAll('.rw-cd[data-due]').forEach(function (el) {",
"    var ms = new Date(el.getAttribute('data-due')) - Date.now(), neg = ms < 0;",
"    ms = Math.abs(ms);",
"    var d = Math.floor(ms / 86400000), h = Math.floor(ms % 86400000 / 3600000),",
"        m = Math.floor(ms % 3600000 / 60000), sec = Math.floor(ms % 60000 / 1000);",
"    var txt = d > 0 ? d + 'd ' + h + 'h ' + m + 'm' : h + 'h ' + String(m).padStart(2, '0') + 'm ' + String(sec).padStart(2, '0') + 's';",
"    el.textContent = (neg ? '-' : '') + txt;",
"  });",
"}",
"rwTick();",
"setInterval(rwTick, 1000);",
"$(document).on('click', '.rw-ack', function () {",
"  var b = this; b.disabled = true; b.textContent = 'Saving...';",
"  apex.server.process('ACK_ALERT', { x01: b.getAttribute('data-id') }).then(function () { location.reload(); });",
"});"]
p5 = s.index("prompt --application/pages/page_00005")
i = s.index(",p_page_component_map=>'21'", p5)
s = s[:i] + ",p_javascript_code_onload=>" + js(COUNTDOWN_JS) + "\n" + s[i:]
insert_before("wwv_flow_imp_page.create_page_plug(\n p_id=>wwv_flow_imp.id(9100000000000972)",
              dyn('Live alerts and response deadlines', 6, "return rw_ui_pkg.alerts_panel;", tpl=STD,
                  opts='#DEFAULT#:t-Region--scrollBody', static_id='rw-alerts', css='rw-alerts-region',
                  extra={'p_plug_header': q('<p class="rw-al-intro">Severe reports raise an alert automatically and notify the response team. The clock stops when an officer assigns an action.</p>')}), p5)
end5 = s.index("prompt --application/pages/page_00006")
insert_before("end;\n/\nprompt --application/pages/page_00006",
              ajax('ACK_ALERT', 100, ["begin", "  rw_reef_pkg.acknowledge_alert(to_number(apex_application.g_x01));", "  htp.p('{\"ok\":true}');", "end;"]))

# ---------------------------------------------------------------- page 7 AI panel
AI_JS = [
"// ReefWatch: run the AI photo check on demand",
"$(document).on('click', '.rw-ai-run', function () {",
"  var b = this; b.disabled = true;",
"  b.querySelector('.t-Button-label').textContent = 'Checking photo...';",
"  apex.server.process('RUN_AI', { x01: b.getAttribute('data-id') }).then(function () { location.reload(); });",
"});"]
p7 = s.index("prompt --application/pages/page_00007")
i = s.index(",p_page_component_map=>'02'", p7)
s = s[:i] + ",p_javascript_code_onload=>" + js(AI_JS) + "\n" + s[i:]
insert_before("wwv_flow_imp_page.create_page_plug(\n p_id=>wwv_flow_imp.id(9100000000001001)",
              dyn('AI triage', 5, "return rw_ui_pkg.ai_panel(:P7_REPORT_ID);", css='rw-form rw-ai-region'), p7)
insert_before("end;\n/\nprompt --application/pages/page_09999",
              ajax('RUN_AI', 100, ["begin", "  rw_reef_pkg.vision_check(to_number(apex_application.g_x01));", "  commit;", "  htp.p('{\"ok\":true}');", "end;"]))

# ---------------------------------------------------------------- page 8 Reef Health
HERO8 = ['<div class="rw-hero rw-hero--small"><div class="rw-hero-text"><h1>Reef health</h1>',
         '<p>A live 0 to 100 health score for every monitored site, plus a bleaching early warning from NOAA satellite sea temperatures. Lower scores need attention first.</p></div></div>']
METHOD = [
'<div class="rw-method">',
'<h3>How the Reef Health Score works</h3>',
'<p>Every site starts at 100. Four penalties are taken off, all computed live in the database:</p>',
'<ul>',
'<li><b>Threat pressure (up to 40):</b> the severity of every threat report in the last 90 days, fading over about a month so recent problems count most.</li>',
'<li><b>Bleaching (up to 25):</b> the average share of bleached coral that citizens and divers have reported in the last 60 days.</li>',
'<li><b>Open severe reports (up to 15):</b> severity 4 and 5 reports that nobody has acted on yet.</li>',
'<li><b>Heat stress (up to 20):</b> NOAA degree heating weeks for Mauritius, 2.5 points per week.</li>',
'</ul>',
'<p>80 and above is <b>Healthy</b>, 60 to 79 <b>Fair</b>, 40 to 59 <b>Stressed</b>, below 40 <b>Critical</b>. The arrow compares with the score 30 days ago.</p>',
'</div>']

page8 = ["prompt --application/pages/page_00008", "begin", """wwv_flow_imp_page.create_page(
 p_id=>8
,p_page_is_public_y_n=>'Y'
,p_name=>'Reef Health'
,p_alias=>'REEF-HEALTH'
,p_step_title=>'Reef health'
,p_autocomplete_on_off=>'OFF'
,p_step_template=>4075783602716660119
,p_page_template_options=>'#DEFAULT#'
,p_page_css_classes=>'rw-health-page'
,p_protection_level=>'C'
,p_page_component_map=>'13'
);"""]
page8.append(static('Reef health intro', 5, HERO8, pos='REGION_POSITION_01'))
page8.append(dyn('Bleaching early warning', 10, "return rw_ui_pkg.heat_banner('Y');", css='rw-warn-region'))
chart = page1.chart('Sea temperature vs bleaching threshold (last 2 years)', 20, 'line', [
    {'p_name': "'Sea surface temperature (°C)'",
     'p_data_source': q("select obs_date, sst from rw_heat_series_v order by obs_date"),
     'p_items_value_column_name': "'SST'", 'p_items_label_column_name': "'OBS_DATE'",
     'p_color': "'#0E7C86'", 'p_line_style': "'solid'", 'p_line_width': '3', 'p_line_type': "'curved'",
     'p_marker_rendered': "'off'", 'p_items_label_rendered': 'false'},
    {'p_name': "'Bleaching threshold (°C)'",
     'p_data_source': q("select obs_date, bleaching_threshold from rw_heat_series_v order by obs_date"),
     'p_items_value_column_name': "'BLEACHING_THRESHOLD'", 'p_items_label_column_name': "'OBS_DATE'",
     'p_color': "'#E63946'", 'p_line_style': "'dashed'", 'p_line_width': '2', 'p_line_type': "'straight'",
     'p_marker_rendered': "'off'", 'p_items_label_rendered': 'false'},
    {'p_name': "'Degree heating weeks'",
     'p_data_source': q("select obs_date, dhw from rw_heat_series_v order by obs_date"),
     'p_series_type': "'area'", 'p_assigned_to_y2': "'on'",
     'p_items_value_column_name': "'DHW'", 'p_items_label_column_name': "'OBS_DATE'",
     'p_color': "'rgba(244,162,97,0.45)'", 'p_line_type': "'straight'", 'p_marker_rendered': "'off'", 'p_items_label_rendered': 'false'}],
    span=12, height=340,
    chart_extra={'p_orientation': "'vertical'", 'p_time_axis_type': "'enabled'", 'p_legend_rendered': "'on'",
                 'p_legend_position': "'bottom'", 'p_connect_nulls': "'Y'", 'p_fill_multi_series_gaps': 'true',
                 'p_show_value': 'false', 'p_stack': "'off'"})
# second y axis for heating weeks
cid = chart.split("wwv_flow_imp_page.create_jet_chart(\n p_id=>")[1].split("\n")[0]
chart += "\n" + page1.axis(cid, 'y2', {'p_title': "'Degree heating weeks'", 'p_format_type': "'decimal'", 'p_decimal_places': '0',
                                       'p_position': "'auto'"})
# readable y axis range for temperatures
chart = chart.replace(",p_axis=>'y'\n", ",p_axis=>'y'\n,p_title=>'°C'\n,p_min=>20\n", 1)
page8.append(chart)
page8.append(dyn('Reef Health Score by site', 30, "return rw_ui_pkg.health_grid;", tpl=STD,
                 opts='#DEFAULT#:t-Region--scrollBody', css='rw-health-region'))
page8.append(static('How the score works', 40, METHOD, tpl=STD, opts='#DEFAULT#:t-Region--scrollBody:t-Region--hideHeader js-addHiddenHeadingRoleDesc'))
page8.append("end;\n/\n")
insert_before("prompt --application/pages/page_09999", "\n".join(page8))

open(PATH, 'w').write(s)
print('features added')

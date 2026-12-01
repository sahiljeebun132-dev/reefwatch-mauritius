from page2 import q, js, attrs
_n = [9100000000000500]
def nid():
    _n[0] += 1
    return "wwv_flow_imp.id(%d)" % _n[0]
REGION_STD = 4075786578761660127
CARDS_TPL = 2076152157930740558

def plug(name, seq, src_type=None, extra=None, tpl=REGION_STD, opts='#DEFAULT#:t-Region--scrollBody', pos=None, newrow=True, span=None, pid=None):
    pid = pid or nid()
    o = ["wwv_flow_imp_page.create_page_plug(", " p_id=>" + pid, ",p_plug_name=>" + q(name),
         ",p_region_template_options=>" + q(opts), ",p_plug_template=>%d" % tpl, ",p_plug_display_sequence=>%d" % seq]
    if pos: o.append(",p_plug_display_point=>" + q(pos))
    if not newrow: o.append(",p_plug_new_grid_row=>false")
    if span: o.append(",p_plug_grid_column_span=>%d" % span)
    for k, v in (extra or {}).items(): o.append(",%s=>%s" % (k, v))
    if src_type: o.append(",p_plug_source_type=>" + q(src_type))
    o.append(");")
    return pid, "\n".join(o)

def axis(chart, ax, extra=None):
    o = ["wwv_flow_imp_page.create_jet_chart_axis(", " p_id=>" + nid(), ",p_chart_id=>" + chart, ",p_static_id=>" + q(ax), ",p_axis=>" + q(ax),
         ",p_is_rendered=>'on'", ",p_format_scaling=>'auto'", ",p_scaling=>'linear'", ",p_baseline_scaling=>'zero'",
         ",p_major_tick_rendered=>'auto'", ",p_minor_tick_rendered=>'off'", ",p_tick_label_rendered=>'on'"]
    for k, v in (extra or {}).items(): o.append(",%s=>%s" % (k, v))
    o.append(");")
    return "\n".join(o)

def chart(name, seq, ctype, series, newrow=True, span=6, chart_extra=None, axes=True, height=None, opts='#DEFAULT#:t-Region--scrollBody'):
    rid, txt = plug(name, seq, 'NATIVE_JET_CHART', newrow=newrow, span=span, opts=opts)
    cid = nid()
    o = [txt, "wwv_flow_imp_page.create_jet_chart(", " p_id=>" + cid, ",p_region_id=>" + rid, ",p_chart_type=>" + q(ctype)]
    if height: o.append(",p_height=>" + q(str(height)))
    base = {'p_animation_on_display': "'auto'", 'p_animation_on_data_change': "'auto'", 'p_data_cursor': "'auto'",
            'p_data_cursor_behavior': "'auto'", 'p_hover_behavior': "'dim'", 'p_tooltip_rendered': "'Y'",
            'p_show_series_name': 'true', 'p_show_group_name': 'true', 'p_show_value': 'true', 'p_overview_rendered': "'off'"}
    base.update(chart_extra or {})
    for k, v in base.items(): o.append(",%s=>%s" % (k, v))
    o.append(");")
    for i, s in enumerate(series):
        so = ["wwv_flow_imp_page.create_jet_chart_series(", " p_id=>" + nid(), ",p_chart_id=>" + cid, ",p_static_id=>" + q('s%d' % i),
              ",p_seq=>%d" % (10 * (i + 1)), ",p_data_source_type=>'SQL'", ",p_include_rowid_column=>false"]
        for k, v in s.items(): so.append(",%s=>%s" % (k, v))
        so.append(");")
        o.append("\n".join(so))
    if axes:
        o.append(axis(cid, 'x', {'p_tick_label_rotation': "'auto'", 'p_tick_label_position': "'outside'"}))
        o.append(axis(cid, 'y', {'p_format_type': "'decimal'", 'p_decimal_places': '0', 'p_position': "'auto'"}))
    return "\n".join(o)

KPI_SQL = """select 1 seq, 'Reef & lagoon monitored' label, to_char(reef_area_monitored_ha,'FM999G999') kpi, 'hectares, last 90 days' unit, 'fa fa-globe' icon, 'rw-k1' cls from rw_kpi_v
union all select 2, 'Hotspots flagged', to_char(hotspots_flagged), 'sites need action now', 'fa fa-fire', 'rw-k2' from rw_kpi_v
union all select 3, 'Average response', to_char(round(avg_response_hours)), 'hours from report to action', 'fa fa-clock-o', 'rw-k3' from rw_kpi_v
union all select 4, 'Threats resolved', to_char(pct_threats_resolved)||'%', 'of all threat reports', 'fa fa-check-circle', 'rw-k4' from rw_kpi_v
union all select 5, 'Waste removed', to_char(round(waste_removed_kg/1000,1),'FM990D0'), 'tonnes of rubbish and sargassum', 'fa fa-trash', 'rw-k5' from rw_kpi_v
union all select 6, 'Citizen reporters', to_char(active_reporters_90d), 'people reporting, last 90 days', 'fa fa-users', 'rw-k6' from rw_kpi_v"""

HERO = [
"<div class=\"rw-hero\">",
"  <div class=\"rw-hero-text\">",
"    <span class=\"rw-eyebrow\"><span class=\"fa fa-circle rw-live\"></span> Live from Mauritius's lagoons</span>",
"    <h1>Every reef report, on one map.</h1>",
"    <p>Fishers, divers and beachgoers report coral bleaching, dumping, sargassum and pollution in 30 seconds. NGOs and the Ministry see the hotspots and act.</p>",
"    <div class=\"rw-hero-cta\">",
"      <a class=\"t-Button t-Button--hot t-Button--large t-Button--iconLeft\" href=\"f?p=&APP_ID.:2:&APP_SESSION.\"><span class=\"t-Icon fa fa-camera\"></span><span class=\"t-Button-label\">Report an issue</span></a>",
"      <a class=\"t-Button t-Button--large t-Button--iconLeft rw-btn-ghost\" href=\"f?p=&APP_ID.:3:&APP_SESSION.\"><span class=\"t-Icon fa fa-map-o\"></span><span class=\"t-Button-label\">Open the reef map</span></a>",
"    </div>",
"  </div>",
"  <div class=\"rw-hero-art\" aria-hidden=\"true\"><span class=\"fa fa-life-ring\"></span></div>",
"</div>"]

def build():
    P = ["""prompt --application/pages/page_00001
begin
wwv_flow_imp_page.create_page(
 p_id=>1
,p_page_is_public_y_n=>'Y'
,p_name=>'Impact Dashboard'
,p_alias=>'HOME'
,p_step_title=>'ReefWatch Mauritius'
,p_autocomplete_on_off=>'OFF'
,p_step_template=>4075783602716660119
,p_page_template_options=>'#DEFAULT#'
,p_page_css_classes=>'rw-home'
,p_protection_level=>'C'
,p_page_component_map=>'13'
);"""]
    P.append(plug('Hero', 5, None, pos='REGION_POSITION_01', tpl=4501440665235496320, opts='#DEFAULT#',
                  extra={'p_plug_source': js(HERO), 'p_attributes': attrs({'expand_shortcuts': 'N', 'output_as': 'HTML'})})[1])
    kid, ktxt = plug('Impact at a glance', 10, 'NATIVE_CARDS', tpl=CARDS_TPL, opts='#DEFAULT#:t-CardsRegion--hideHeader js-addHiddenHeadingRoleDesc',
                     extra={'p_region_css_classes': q('rw-kpis'), 'p_query_type': "'SQL'", 'p_plug_source': q(KPI_SQL),
                            'p_include_rowid_column': 'false', 'p_lazy_loading': 'false', 'p_plug_query_num_rows': '6',
                            'p_plug_query_num_rows_type': "'SET'", 'p_show_total_row_count': 'false'})
    P.append(ktxt)
    P.append("""wwv_flow_imp_page.create_card(
 p_id=>%s
,p_region_id=>%s
,p_layout_type=>'GRID'
,p_grid_column_count=>3
,p_card_css_classes=>'rw-kpi &CLS.'
,p_title_adv_formatting=>false
,p_title_column_name=>'LABEL'
,p_sub_title_adv_formatting=>false
,p_body_adv_formatting=>true
,p_body_html_expr=>'<div class="rw-kpi-value">&KPI.</div><div class="rw-kpi-unit">&UNIT.</div>'
,p_second_body_adv_formatting=>false
,p_icon_source_type=>'DYNAMIC_CLASS'
,p_icon_class_column_name=>'ICON'
,p_icon_position=>'START'
,p_media_adv_formatting=>false
);""" % (nid(), kid))
    # Response time trend (impact story)
    P.append(chart('Response time is falling', 20, 'line', [{
        'p_name': "'Average hours to first action'",
        'p_data_source': q("select to_char(trunc(reported_date,'MM'),'Mon YYYY') month_label, round(avg(response_hours),1) hours from rw_reports_v where response_hours is not null group by trunc(reported_date,'MM') having count(*) >= 5 order by trunc(reported_date,'MM')"),
        'p_series_type': "'lineWithArea'", 'p_items_value_column_name': "'HOURS'", 'p_items_label_column_name': "'MONTH_LABEL'",
        'p_color': "'#0E7C86'", 'p_line_style': "'solid'", 'p_line_width': '4', 'p_line_type': "'curved'", 'p_marker_rendered': "'on'", 'p_marker_shape': "'circle'",
        'p_items_label_rendered': 'true', 'p_items_label_position': "'aboveMarker'", 'p_reference_line_values': "'24'", 'p_reference_line_colors': "'#E63946'"}],
        span=6, chart_extra={'p_orientation': "'vertical'", 'p_legend_rendered': "'off'", 'p_connect_nulls': "'Y'", 'p_fill_multi_series_gaps': 'true'}, height=320))
    P.append(chart('Reports by category', 30, 'donut', [{
        'p_name': "'Reports'",
        'p_data_source': q("select type_name, map_colour, count(*) reports from rw_reports_v group by type_name, map_colour order by 3 desc"),
        'p_items_value_column_name': "'REPORTS'", 'p_items_label_column_name': "'TYPE_NAME'", 'p_color': "'&MAP_COLOUR.'",
        'p_items_label_rendered': 'true', 'p_items_label_position': "'auto'", 'p_items_label_display_as': "'PERCENT'"}],
        newrow=False, span=6, axes=False, height=320,
        chart_extra={'p_legend_rendered': "'on'", 'p_legend_position': "'end'", 'p_pie_other_threshold': '0', 'p_pie_selection_effect': "'highlight'", 'p_value_format_type': "'decimal'", 'p_value_decimal_places': '0', 'p_show_label': 'true', 'p_value_text_type': "'number'"}))
    P.append(chart('Monthly reports by category', 40, 'bar', [{
        'p_name': "'Reports'",
        'p_data_source': q("select month_start, to_char(month_start,'Mon YY') month_label, type_name, map_colour, report_count from rw_monthly_trend_v where month_start < trunc(sysdate,'MM') order by month_start, type_name"),
        'p_series_name_column_name': "'TYPE_NAME'", 'p_color': "'&MAP_COLOUR.'", 'p_items_value_column_name': "'REPORT_COUNT'", 'p_items_label_column_name': "'MONTH_START'", 'p_items_label_rendered': 'false'}],
        span=6, height=320, chart_extra={'p_orientation': "'vertical'", 'p_stack': "'on'", 'p_stack_label': "'off'", 'p_time_axis_type': "'enabled'", 'p_legend_rendered': "'on'", 'p_legend_position': "'bottom'", 'p_fill_multi_series_gaps': 'true', 'p_connect_nulls': "'Y'"}))
    P.append(chart('Hotspot score by site (30 days)', 50, 'bar', [{
        'p_name': "'Hotspot score'",
        'p_data_source': q("select site_name, hotspot_score, case alert_level when 'CRITICAL' then '#B5179E' when 'HIGH' then '#E63946' when 'WATCH' then '#F4A261' else '#8AB17D' end colour from rw_hotspots_v order by hotspot_score desc fetch first 10 rows only"),
        'p_items_value_column_name': "'HOTSPOT_SCORE'", 'p_items_label_column_name': "'SITE_NAME'", 'p_color': "'&COLOUR.'",
        'p_items_label_rendered': 'true', 'p_items_label_position': "'insideBarEdge'", 'p_reference_line_values': "'12'", 'p_reference_line_colors': "'#E63946'",
        'p_link_target': q('f?p=&APP_ID.:3:&APP_SESSION.'), 'p_link_target_type': "'REDIRECT_URL'"}],
        newrow=False, span=6, height=320, chart_extra={'p_orientation': "'horizontal'", 'p_legend_rendered': "'off'", 'p_stack': "'off'"}))
    P.append("end;\n/\n")
    return "\n".join(P)

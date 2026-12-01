import re, sys
src = open('/tmp/claude-0/f117.sql').read()
s = src

def replace_once(old, new):
    global s
    assert s.count(old) == 1, ('not unique', old[:80], s.count(old))
    s = s.replace(old, new)

replace_once("'REEFWATCH-MAURITIUS117')", "'REEFWATCH-MAURITIUS')")
# ---------- MAP PAGE (3) ----------
start = s.index("wwv_flow_imp_page.create_map_region_layer(\n p_id=>wwv_flow_imp.id(8500933574176677)")
end = s.index("end;\n/", start)
layers = r"""wwv_flow_imp_page.create_map_region_layer(
 p_id=>wwv_flow_imp.id(8500933574176677)
,p_map_region_id=>wwv_flow_imp.id(8500870530176677)
,p_name=>'Threat heat map'
,p_static_id=>'heat'
,p_layer_type=>'HEATMAP'
,p_display_sequence=>10
,p_location=>'LOCAL'
,p_query_type=>'TABLE'
,p_table_name=>'RW_HEATMAP_V'
,p_where_clause=>'type_code <> ''FISH_CATCH'''
,p_include_rowid_column=>false
,p_has_spatial_index=>false
,p_geometry_column_data_type=>'LONLAT_COLUMNS'
,p_longitude_column=>'LONGITUDE'
,p_latitude_column=>'LATITUDE'
,p_fill_color_spectr_name=>'Peach'
,p_fill_color_spectr_type=>'SEQUENTIAL'
,p_fill_value_column=>'WEIGHT'
,p_fill_opacity=>.7
,p_allow_hide=>true
);
wwv_flow_imp_page.create_map_region_layer(
 p_id=>wwv_flow_imp.id(8500933574176901)
,p_map_region_id=>wwv_flow_imp.id(8500870530176677)
,p_name=>'Citizen reports'
,p_static_id=>'reports'
,p_layer_type=>'POINT'
,p_display_sequence=>20
,p_location=>'LOCAL'
,p_query_type=>'SQL'
,p_layer_source=>'select report_id, type_name, map_colour, site_name, title, severity, status, latitude, longitude, to_char(reported_at,''DD Mon YYYY'') reported_on from rw_reports_v where reported_at >= systimestamp - 120'
,p_include_rowid_column=>false
,p_use_vector_tiles=>false
,p_has_spatial_index=>false
,p_pk_column=>'REPORT_ID'
,p_geometry_column_data_type=>'LONLAT_COLUMNS'
,p_longitude_column=>'LONGITUDE'
,p_latitude_column=>'LATITUDE'
,p_stroke_color=>'#ffffff'
,p_fill_color=>'&MAP_COLOUR.'
,p_fill_opacity=>.95
,p_point_display_type=>'SVG'
,p_point_svg_shape=>'Circle'
,p_point_svg_shape_scale=>'1.1'
,p_feature_clustering=>false
,p_tooltip_adv_formatting=>true
,p_tooltip_html_expr=>'<strong>&TYPE_NAME.</strong> &middot; &SITE_NAME.'
,p_info_window_adv_formatting=>true
,p_info_window_html_expr=>'<div class="rw-iw"><span class="rw-iw-type" style="background:&MAP_COLOUR.">&TYPE_NAME.</span><h4>&TITLE.</h4><p>&SITE_NAME. &middot; &REPORTED_ON.</p><p>Severity <b>&SEVERITY.</b>/5 &middot; <b>&STATUS.</b></p></div>'
,p_display_in_legend=>true
,p_legend_adv_formatting=>false
,p_allow_hide=>true
);
wwv_flow_imp_page.create_map_region_layer(
 p_id=>wwv_flow_imp.id(8500933574176902)
,p_map_region_id=>wwv_flow_imp.id(8500870530176677)
,p_name=>'Hotspots (last 30 days)'
,p_static_id=>'hotspots'
,p_layer_type=>'POINT'
,p_display_sequence=>30
,p_location=>'LOCAL'
,p_query_type=>'SQL'
,p_layer_source=>'select site_id, site_name, alert_level, hotspot_score, threat_reports, open_reports, main_threat_name, latitude, longitude, case alert_level when ''CRITICAL'' then ''#B5179E'' else ''#E63946'' end colour from rw_hotspots_v where is_hotspot = ''Y'''
,p_include_rowid_column=>false
,p_use_vector_tiles=>false
,p_has_spatial_index=>false
,p_pk_column=>'SITE_ID'
,p_geometry_column_data_type=>'LONLAT_COLUMNS'
,p_longitude_column=>'LONGITUDE'
,p_latitude_column=>'LATITUDE'
,p_stroke_color=>'#ffffff'
,p_stroke_width=>2
,p_fill_color=>'&COLOUR.'
,p_fill_opacity=>.9
,p_point_display_type=>'SVG'
,p_point_svg_shape=>'Pin Circle'
,p_point_svg_shape_scale=>'1.8'
,p_feature_clustering=>false
,p_tooltip_adv_formatting=>true
,p_tooltip_html_expr=>'<strong>&SITE_NAME.</strong>: &ALERT_LEVEL. hotspot'
,p_info_window_adv_formatting=>true
,p_info_window_html_expr=>'<div class="rw-iw"><span class="rw-iw-type" style="background:&COLOUR.">&ALERT_LEVEL. HOTSPOT</span><h4>&SITE_NAME.</h4><p>Score <b>&HOTSPOT_SCORE.</b> from &THREAT_REPORTS. threat reports, &OPEN_REPORTS. still open</p><p>Main threat: <b>&MAIN_THREAT_NAME.</b></p></div>'
,p_display_in_legend=>true
,p_legend_adv_formatting=>false
,p_allow_hide=>true
);
"""
s = s[:start] + layers + s[end:]
replace_once(",p_height=>640\n", ",p_height=>680\n")
replace_once(",p_plug_name=>'Reef Map'\n,p_static_id=>'reef-map'\n,p_region_template_options=>'#DEFAULT#'", ",p_plug_name=>'Live reef map'\n,p_static_id=>'reef-map'\n,p_region_template_options=>'#DEFAULT#:t-Region--removeHeader js-removeLandmark:t-Region--noPadding'")
legend = """wwv_flow_imp_page.create_page_plug(
 p_id=>wwv_flow_imp.id(9100000000000801)
,p_plug_name=>'Map intro'
,p_plug_template=>4501440665235496320
,p_region_template_options=>'#DEFAULT#'
,p_plug_display_sequence=>5
,p_plug_display_point=>'REGION_POSITION_01'
,p_plug_source=>wwv_flow_string.join(wwv_flow_t_varchar2(
'<div class="rw-hero rw-hero--small"><div class="rw-hero-text"><h1>Live reef map</h1>',
'<p>Every citizen report from the last 120 days. The heat map shows where threats cluster; pins mark hotspot sites that need a response. Click any point for details.</p></div></div>',
'<div class="rw-maplegend"><span style="--c:#F4A261">Coral bleaching</span><span style="--c:#E63946">Illegal dumping</span><span style="--c:#8AB17D">Sargassum</span><span style="--c:#6D597A">Oil / water pollution</span><span style="--c:#0077B6">Fish catch log</span><span style="--c:#B5179E">Critical hotspot</span></div>'))
,p_attributes=>wwv_flow_t_plugin_attributes(wwv_flow_t_varchar2(
  'expand_shortcuts', 'N',
  'output_as', 'HTML')).to_clob
);
"""
i = s.index("wwv_flow_imp_page.create_page_plug(\n p_id=>wwv_flow_imp.id(8500726116176677)")
s = s[:i] + legend + s[i:]

# ---------- PAGE 2 rebuild ----------
import importlib.util, sys
sys.path.insert(0,'/tmp/claude-0/app'); import page2
a = s.index('prompt --application/pages/page_00002'); b = s.index('prompt --application/pages/page_00003')
s = s[:a] + page2.build() + s[b:]
import page1
a = s.index('prompt --application/pages/page_00001'); b = s.index('prompt --application/pages/page_00002')
s = s[:a] + page1.build() + s[b:]
# ---------- PAGE 4: cards instead of classic report ----------
a = s.index("wwv_flow_imp_page.create_report_region(\n p_id=>wwv_flow_imp.id(8504057370176721)")
b = s.index("end;\n/", a)
cards = """wwv_flow_imp_page.create_page_plug(
 p_id=>wwv_flow_imp.id(8504057370176721)
,p_plug_name=>'Reports'
,p_static_id=>'search-results'
,p_region_template_options=>'#DEFAULT#:t-CardsRegion--hideHeader js-addHiddenHeadingRoleDesc'
,p_region_css_classes=>'rw-reports'
,p_plug_template=>2076152157930740558
,p_plug_display_sequence=>20
,p_query_type=>'SQL'
,p_plug_source=>wwv_flow_string.join(wwv_flow_t_varchar2(
'select report_id, title, site_name, district, type_name, map_colour, ''fa ''||icon_css icon_class, status,',
'       replace(initcap(replace(status,''_'','' '')),''Action Assigned'',''Action assigned'') status_label,',
'       severity, rpad(''&#9679;'', severity * 7, ''&#9679;'') sev_dots, reported_at, to_char(reported_at,''DD Mon YYYY, HH24:MI'') reported_on,',
'       description, has_photo, case has_photo when ''Y'' then ''With photo'' else ''No photo'' end photo_label, ai_tags',
'  from rw_reports_v'))
,p_query_order_by_type=>'STATIC'
,p_query_order_by=>'REPORTED_AT desc'
,p_include_rowid_column=>false
,p_lazy_loading=>false
,p_plug_source_type=>'NATIVE_CARDS'
,p_plug_query_num_rows_type=>'SCROLL'
,p_plug_query_num_rows=>24
,p_show_total_row_count=>false
);
wwv_flow_imp_page.create_card(
 p_id=>wwv_flow_imp.id(9100000000000901)
,p_region_id=>wwv_flow_imp.id(8504057370176721)
,p_layout_type=>'GRID'
,p_grid_column_count=>3
,p_card_css_classes=>'rw-report-card'
,p_title_adv_formatting=>false
,p_title_column_name=>'TITLE'
,p_sub_title_adv_formatting=>true
,p_sub_title_html_expr=>'<span class="fa fa-map-marker"></span> &SITE_NAME. &middot; &REPORTED_ON.'
,p_body_adv_formatting=>true
,p_body_html_expr=>'<span class="rw-iw-type" style="background:&MAP_COLOUR.">&TYPE_NAME.</span> <span class="rw-status rw-status-&STATUS.">&STATUS_LABEL.</span><p class="rw-desc">&DESCRIPTION.</p>'
,p_second_body_adv_formatting=>true
,p_second_body_html_expr=>'<span class="rw-sev" title="Severity &SEVERITY. of 5">Severity <b>&SEVERITY.</b>/5</span>{if HAS_PHOTO/} <span class="rw-photo"><span class="fa fa-camera"></span> photo</span>{endif/}'
,p_icon_source_type=>'DYNAMIC_CLASS'
,p_icon_class_column_name=>'ICON_CLASS'
,p_icon_position=>'START'
,p_media_adv_formatting=>false
,p_pk1_column_name=>'REPORT_ID'
);
"""
s = s[:a] + cards + s[b:]
for old,new in [("'Type Name'","'Category'"),("'Site Name'","'Site'"),("'Has Photo'","'Photo attached'")]:
    s = s.replace(",p_prompt=>"+old+"\n", ",p_prompt=>"+new+"\n")
# ---------- PAGE 6: hotspot cards ----------
a = s.index("wwv_flow_imp_page.create_page_plug(\n p_id=>wwv_flow_imp.id(8539029288176893)")
b = s.index("end;\n/", a)
hot = """wwv_flow_imp_page.create_page_plug(
 p_id=>wwv_flow_imp.id(9100000000000951)
,p_plug_name=>'Hotspots intro'
,p_plug_template=>4501440665235496320
,p_region_template_options=>'#DEFAULT#'
,p_plug_display_sequence=>5
,p_plug_display_point=>'REGION_POSITION_01'
,p_plug_source=>wwv_flow_string.join(wwv_flow_t_varchar2(
'<div class="rw-hero rw-hero--small"><div class="rw-hero-text"><h1>Hotspot watchlist</h1>',
'<p>Each site scores the sum of severities of threat reports in the last 30 days. 6+ is WATCH, 12+ is HIGH, 25+ is CRITICAL. NGOs and the Ministry start here.</p></div></div>'))
,p_attributes=>wwv_flow_t_plugin_attributes(wwv_flow_t_varchar2(
  'expand_shortcuts', 'N',
  'output_as', 'HTML')).to_clob
);
wwv_flow_imp_page.create_page_plug(
 p_id=>wwv_flow_imp.id(8539029288176893)
,p_plug_name=>'Hotspots'
,p_static_id=>'hotspots'
,p_region_template_options=>'#DEFAULT#:t-CardsRegion--hideHeader js-addHiddenHeadingRoleDesc'
,p_plug_template=>2076152157930740558
,p_plug_display_sequence=>10
,p_query_type=>'SQL'
,p_plug_source=>'select site_id, site_name, district, alert_level, hotspot_score, threat_reports, open_reports, avg_severity, main_threat_name, reef_area_ha, least(100, round(hotspot_score / 30 * 100)) pct from rw_hotspots_v'
,p_query_order_by_type=>'STATIC'
,p_query_order_by=>'HOTSPOT_SCORE desc'
,p_include_rowid_column=>false
,p_lazy_loading=>false
,p_plug_source_type=>'NATIVE_CARDS'
,p_plug_query_num_rows_type=>'SCROLL'
,p_show_total_row_count=>false
);
wwv_flow_imp_page.create_card(
 p_id=>wwv_flow_imp.id(8539442630176896)
,p_region_id=>wwv_flow_imp.id(8539029288176893)
,p_layout_type=>'GRID'
,p_grid_column_count=>3
,p_card_css_classes=>'rw-hot rw-hot-&ALERT_LEVEL.'
,p_title_adv_formatting=>false
,p_title_column_name=>'SITE_NAME'
,p_sub_title_adv_formatting=>false
,p_sub_title_column_name=>'DISTRICT'
,p_body_adv_formatting=>true
,p_body_html_expr=>'<div class="rw-hot-row"><span class="rw-score">&HOTSPOT_SCORE.</span><span class="rw-badge">&ALERT_LEVEL.</span></div><div class="rw-bar"><i style="width:&PCT.%"></i></div><p class="rw-desc">Main threat: <b>&MAIN_THREAT_NAME.</b></p>'
,p_second_body_adv_formatting=>true
,p_second_body_html_expr=>'<span class="rw-sev">&THREAT_REPORTS. threat reports &middot; <b>&OPEN_REPORTS.</b> still open &middot; avg severity &AVG_SEVERITY.</span>'
,p_icon_source_type=>'STATIC_CLASS'
,p_icon_css_classes=>'fa-fire'
,p_icon_position=>'START'
,p_media_adv_formatting=>false
,p_pk1_column_name=>'SITE_ID'
);
"""
s = s[:a] + hot + s[b:]
def hero_plug(pid, title, text):
    return """wwv_flow_imp_page.create_page_plug(
 p_id=>wwv_flow_imp.id(%d)
,p_plug_name=>'Intro'
,p_plug_template=>4501440665235496320
,p_region_template_options=>'#DEFAULT#'
,p_plug_display_sequence=>5
,p_plug_display_point=>'REGION_POSITION_01'
,p_plug_source=>'<div class="rw-hero rw-hero--small"><div class="rw-hero-text"><h1>%s</h1><p>%s</p></div></div>'
,p_attributes=>wwv_flow_t_plugin_attributes(wwv_flow_t_varchar2(
  'expand_shortcuts', 'N',
  'output_as', 'HTML')).to_clob
);
""" % (pid, title, text.replace("'", "''"))
i = s.index("wwv_flow_imp_page.create_page_plug(\n p_id=>wwv_flow_imp.id(8504119748176721)")
s = s[:i] + hero_plug(9100000000000961, 'Browse reports', 'Search and filter every citizen report by category, status, district, site and severity.') + s[i:]
replace_once(",p_list_item_link_text=>'Response Actions'\n,p_static_id=>'response-actions'\n,p_list_item_link_target=>'f?p=&APP_ID.:5:&APP_SESSION.::&DEBUG.:::'\n,p_list_item_icon=>'fa-life-ring'", ",p_list_item_link_text=>'Officer Console'\n,p_static_id=>'response-actions'\n,p_list_item_link_target=>'f?p=&APP_ID.:5:&APP_SESSION.::&DEBUG.:::'\n,p_list_item_icon=>'fa-shield'")
replace_once(",p_list_item_display_sequence=>50\n,p_list_item_link_text=>'Officer Console'", ",p_list_item_display_sequence=>60\n,p_list_item_link_text=>'Officer Console'")
replace_once(",p_list_item_display_sequence=>60\n,p_list_item_link_text=>'Hotspots'", ",p_list_item_display_sequence=>40\n,p_list_item_link_text=>'Hotspot Watchlist'")
replace_once(",p_list_item_display_sequence=>40\n,p_list_item_link_text=>'Browse Reports'", ",p_list_item_display_sequence=>50\n,p_list_item_link_text=>'Browse Reports'")
replace_once(",p_list_item_link_text=>'Report an Issue'", ",p_list_item_link_text=>'Report an Issue'\n,p_list_item_icon_attributes=>null")
import page5
s = page5.apply(s, hero_plug, replace_once)
# ---------- PUBLIC PAGES ----------
for pid in (3,4,6):
    pat = re.compile(r"(wwv_flow_imp_page\.create_page\(\n p_id=>%d\n)" % pid)
    assert len(pat.findall(s)) == 1, pid
    s = pat.sub(lambda m: m.group(1) + ",p_page_is_public_y_n=>'Y'\n", s)

# ---------- STATIC CSS FILE ----------
css = open('/home/user/reefwatch/apex/static/reefwatch.css','rb').read().hex().upper()
chunks = [css[i:i+200] for i in range(0, len(css), 200)]
blk = "prompt --application/shared_components/files/reefwatch_css\nbegin\nwwv_flow_imp.g_varchar2_table := wwv_flow_imp.empty_varchar2_table;\n"
blk += "".join("wwv_flow_imp.g_varchar2_table(%d) := '%s';\n" % (i+1, c) for i, c in enumerate(chunks))
blk += "wwv_flow_imp_shared.create_app_static_file(\n p_id=>wwv_flow_imp.id(9100000000009001)\n,p_file_name=>'reefwatch.css'\n,p_mime_type=>'text/css'\n,p_file_charset=>'utf-8'\n,p_file_content=>wwv_flow_imp.varchar2_to_blob(wwv_flow_imp.g_varchar2_table)\n);\nend;\n/\n"
a = s.index('prompt --application/shared_components/files/icons_app_icon_256_rounded_png')
s = s[:a] + blk + s[a:]
replace_once(",p_css_file_urls=>'#THEME_FILES#css/Core#MIN#.css?v=#APEX_VERSION#'", ",p_css_file_urls=>wwv_flow_string.join(wwv_flow_t_varchar2(\n'#THEME_FILES#css/Core#MIN#.css?v=#APEX_VERSION#',\n'#APP_FILES#reefwatch.css?v=#APP_FILES_VERSION#'))")
open('/tmp/claude-0/app/f117c.sql','w').write(s)
print('ok')

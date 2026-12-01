QUEUE_SQL = "select report_id, title, site_name, type_name, map_colour, 'fa '||icon_css icon_class, status, replace(initcap(replace(status,'_',' ')),'Action Assigned','Action assigned') status_label, severity, to_char(reported_at,'DD Mon, HH24:MI') reported_on, reported_at from rw_reports_v where status in ('NEW','VERIFIED') and is_threat = 'Y'"
def q(s): return "'" + s.replace("'", "''") + "'"
def apply(s, hero_plug, replace_once):
    s = s.replace(",p_name=>'Response Actions'\n,p_alias=>'RESPONSE-ACTIONS'\n,p_step_title=>'Response Actions'", ",p_name=>'Officer Console'\n,p_alias=>'OFFICER'\n,p_step_title=>'Officer console'")
    i = s.index("prompt --application/pages/page_00005"); j = s.index("wwv_flow_imp_page.create_page_plug(", i)
    queue = hero_plug(9100000000000971, 'Officer console', 'Triage new reports, assign cleanups and surveys, and log results. Every action updates the public dashboard instantly.') + """wwv_flow_imp_page.create_page_plug(
 p_id=>wwv_flow_imp.id(9100000000000972)
,p_plug_name=>'Triage queue: threats waiting for a response'
,p_region_template_options=>'#DEFAULT#'
,p_plug_template=>4075786578761660127
,p_plug_display_sequence=>8
,p_query_type=>'SQL'
,p_plug_source=>""" + q(QUEUE_SQL) + """
,p_query_order_by_type=>'STATIC'
,p_query_order_by=>'SEVERITY desc, REPORTED_AT desc'
,p_include_rowid_column=>false
,p_lazy_loading=>false
,p_plug_source_type=>'NATIVE_CARDS'
,p_plug_query_num_rows_type=>'SCROLL'
,p_plug_query_num_rows=>12
,p_show_total_row_count=>true
);
wwv_flow_imp_page.create_card(
 p_id=>wwv_flow_imp.id(9100000000000973)
,p_region_id=>wwv_flow_imp.id(9100000000000972)
,p_layout_type=>'GRID'
,p_grid_column_count=>3
,p_card_css_classes=>'rw-report-card'
,p_title_adv_formatting=>false
,p_title_column_name=>'TITLE'
,p_sub_title_adv_formatting=>true
,p_sub_title_html_expr=>'<span class="fa fa-map-marker"></span> &SITE_NAME. &middot; &REPORTED_ON.'
,p_body_adv_formatting=>true
,p_body_html_expr=>'<span class="rw-iw-type" style="background:&MAP_COLOUR.">&TYPE_NAME.</span> <span class="rw-status rw-status-&STATUS.">&STATUS_LABEL.</span> <span class="rw-sev">Severity <b>&SEVERITY.</b>/5</span>'
,p_second_body_adv_formatting=>false
,p_icon_source_type=>'DYNAMIC_CLASS'
,p_icon_class_column_name=>'ICON_CLASS'
,p_icon_position=>'START'
,p_media_adv_formatting=>false
,p_pk1_column_name=>'REPORT_ID'
);
wwv_flow_imp_page.create_card_action(
 p_id=>wwv_flow_imp.id(9100000000000974)
,p_card_id=>wwv_flow_imp.id(9100000000000973)
,p_action_type=>'FULL_CARD'
,p_display_sequence=>10
,p_link_target_type=>'REDIRECT_URL'
,p_link_target=>'f?p=&APP_ID.:7:&SESSION.::&DEBUG.:7:P7_REPORT_ID:&REPORT_ID.'
);
"""
    s = s[:j] + queue + s[j:]
    s = s.replace(",p_plug_name=>'Actions'\n", ",p_plug_name=>'Response log'\n", 1)
    import page7
    k = s.index("prompt --application/pages/page_09999")
    return s[:k] + page7.build() + s[k:]

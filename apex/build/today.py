# Lagoon Today (run from apex/ after lagoon.py, before patch_export.py):
#  adds page 13, the daily reef bulletin (rw_today_pkg.page_html in
#  sql/12_lagoon_today.sql), to the menu. ?request=FISHER|BOAT|SWIM picks the role.
import sys
sys.path.insert(0, 'build')
from page2 import q, js, attrs

PATH = 'reefwatch_app.sql'
s = open(PATH).read()
if "'LAGOON-TODAY'" in s:
    print('lagoon today already applied')
    sys.exit(0)

_n = [9100000000013000]
def nid():
    _n[0] += 1
    return "wwv_flow_imp.id(%d)" % _n[0]

BLANK = 4501440665235496320

def insert_before(marker, text):
    global s
    i = s.index(marker)
    s = s[:i] + text + s[i:]

insert_before("end;\n/\nprompt --application/shared_components/navigation/listentry", """wwv_flow_imp_shared.create_list_item(
 p_id=>%s
,p_list_item_display_sequence=>15
,p_list_item_link_text=>'&RW_T_NAV_LT.'
,p_static_id=>'lagoon-today'
,p_list_item_link_target=>'f?p=&APP_ID.:13:&APP_SESSION.::&DEBUG.:::'
,p_list_item_icon=>'fa-sun-o'
,p_list_item_current_type=>'TARGET_PAGE'
);
""" % nid())

hero = ['<div class="rw-hero rw-hero--small"><div class="rw-hero-text"><h1>&RW_T_LT_TITLE.</h1>',
        '<p>&RW_T_LT_TEXT.</p></div></div>']
page = ["prompt --application/pages/page_00013", "begin", """wwv_flow_imp_page.create_page(
 p_id=>13
,p_page_is_public_y_n=>'Y'
,p_name=>'Lagoon Today'
,p_alias=>'LAGOON-TODAY'
,p_step_title=>'Lagoon Today'
,p_autocomplete_on_off=>'OFF'
,p_step_template=>4075783602716660119
,p_page_template_options=>'#DEFAULT#'
,p_page_css_classes=>'rw-lt-page'
,p_protection_level=>'N'
,p_page_component_map=>'13'
);""",
"\n".join(["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>'Lagoon Today intro'",
           ",p_region_template_options=>'#DEFAULT#'", ",p_plug_template=>%d" % BLANK, ",p_plug_display_sequence=>5",
           ",p_plug_display_point=>'REGION_POSITION_01'", ",p_plug_source=>" + js(hero),
           ",p_attributes=>" + attrs({'expand_shortcuts': 'N', 'output_as': 'HTML'}), ");"]),
"\n".join(["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>'Lagoon Today'",
           ",p_region_css_classes=>'rw-lt-region'", ",p_region_template_options=>'#DEFAULT#'",
           ",p_plug_template=>%d" % BLANK, ",p_plug_display_sequence=>10", ",p_location=>null",
           ",p_function_body_language=>'PLSQL'", ",p_plug_source=>'return rw_today_pkg.page_html(:REQUEST);'",
           ",p_lazy_loading=>false", ",p_plug_source_type=>'NATIVE_DYNAMIC_CONTENT'", ");"]),
"end;", "/", ""]
insert_before("prompt --application/pages/page_09999", "\n".join(page))

items = "".join("""wwv_flow_imp_shared.create_flow_item(
 p_id=>%s
,p_name=>%s
,p_protection_level=>'I'
);
""" % (nid(), q('RW_T_' + k)) for k in ('NAV_LT', 'LT_TITLE', 'LT_TEXT'))
m = "prompt --application/shared_components/logic/application_items\nbegin\n"
a = s.index(m) + len(m)
s = s[:a] + items + s[a:]

open(PATH, 'w').write(s)
print('lagoon today applied')

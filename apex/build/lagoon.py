# "Lagoon" redesign (run from apex/ after reeflife.py, before patch_export.py):
#  - home hero becomes rw_art_pkg.home_hero (live island map of the reefs)
#  - adds page 12, the Reef Time Machine (rw_art_pkg.time_machine), to the menu
# Both packages are in sql/11_time_machine.sql.
import sys
sys.path.insert(0, 'build')
from page2 import q, js, attrs

PATH = 'reefwatch_app.sql'
s = open(PATH).read()
if "'TIME-MACHINE'" in s:
    print('lagoon changes already applied')
    sys.exit(0)

_n = [9100000000012000]
def nid():
    _n[0] += 1
    return "wwv_flow_imp.id(%d)" % _n[0]

BLANK = 4501440665235496320

def insert_before(marker, text):
    global s
    i = s.index(marker)
    s = s[:i] + text + s[i:]

# 1. home hero -> dynamic content
a = s.index(" p_id=>wwv_flow_imp.id(9100000000000501)\n,p_plug_name=>'Hero'")
b = s.index(");\n", s.index("'output_as', 'HTML')).to_clob", a)) + 3
s = s[:a] + """ p_id=>wwv_flow_imp.id(9100000000000501)
,p_plug_name=>'Hero'
,p_region_template_options=>'#DEFAULT#'
,p_plug_template=>%d
,p_plug_display_sequence=>5
,p_plug_display_point=>'REGION_POSITION_01'
,p_location=>null
,p_function_body_language=>'PLSQL'
,p_plug_source=>'return rw_art_pkg.home_hero;'
,p_lazy_loading=>false
,p_plug_source_type=>'NATIVE_DYNAMIC_CONTENT'
);
""" % BLANK + s[b:]

# 2. navigation entry
insert_before("end;\n/\nprompt --application/shared_components/navigation/listentry", """wwv_flow_imp_shared.create_list_item(
 p_id=>%s
,p_list_item_display_sequence=>32
,p_list_item_link_text=>'&RW_T_NAV_TM.'
,p_static_id=>'time-machine'
,p_list_item_link_target=>'f?p=&APP_ID.:12:&APP_SESSION.::&DEBUG.:::'
,p_list_item_icon=>'fa-history'
,p_list_item_current_type=>'TARGET_PAGE'
);
""" % nid())

hero = ['<div class="rw-hero rw-hero--small"><div class="rw-hero-text"><h1>&RW_T_TM_TITLE.</h1>',
        '<p>&RW_T_TM_TEXT.</p></div></div>']
page = ["prompt --application/pages/page_00012", "begin", """wwv_flow_imp_page.create_page(
 p_id=>12
,p_page_is_public_y_n=>'Y'
,p_name=>'Reef Time Machine'
,p_alias=>'TIME-MACHINE'
,p_step_title=>'Reef Time Machine'
,p_autocomplete_on_off=>'OFF'
,p_step_template=>4075783602716660119
,p_page_template_options=>'#DEFAULT#'
,p_page_css_classes=>'rw-tm-page'
,p_protection_level=>'N'
,p_page_component_map=>'13'
);""",
"\n".join(["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>'Time machine intro'",
           ",p_region_template_options=>'#DEFAULT#'", ",p_plug_template=>%d" % BLANK, ",p_plug_display_sequence=>5",
           ",p_plug_display_point=>'REGION_POSITION_01'", ",p_plug_source=>" + js(hero),
           ",p_attributes=>" + attrs({'expand_shortcuts': 'N', 'output_as': 'HTML'}), ");"]),
"\n".join(["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>'Reef Time Machine'",
           ",p_region_css_classes=>'rw-tm-region'", ",p_region_template_options=>'#DEFAULT#'",
           ",p_plug_template=>%d" % BLANK, ",p_plug_display_sequence=>10", ",p_location=>null",
           ",p_function_body_language=>'PLSQL'", ",p_plug_source=>'return rw_art_pkg.time_machine;'",
           ",p_lazy_loading=>false", ",p_plug_source_type=>'NATIVE_DYNAMIC_CONTENT'", ");"]),
"end;", "/", ""]
insert_before("prompt --application/pages/page_09999", "\n".join(page))

items = "".join("""wwv_flow_imp_shared.create_flow_item(
 p_id=>%s
,p_name=>%s
,p_protection_level=>'I'
);
""" % (nid(), q('RW_T_' + k)) for k in ('NAV_TM', 'TM_TITLE', 'TM_TEXT'))
m = "prompt --application/shared_components/logic/application_items\nbegin\n"
a = s.index(m) + len(m)
s = s[:a] + items + s[a:]

open(PATH, 'w').write(s)
print('lagoon changes applied')

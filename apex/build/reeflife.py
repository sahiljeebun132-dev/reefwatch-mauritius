# Adds the Reef Life & Restoration page (11) to the app export (run from apex/ after
# review_fixes.py, before patch_export.py). The page content comes from
# rw_life_pkg.page_html in sql/10_reef_life.sql; ?request=SITE_<id> picks the reef.
import sys
sys.path.insert(0, 'build')
from page2 import q, js, attrs

PATH = 'reefwatch_app.sql'
s = open(PATH).read()
if "'REEF-LIFE'" in s:
    print('reef life page already added')
    sys.exit(0)

_n = [9100000000010000]
def nid():
    _n[0] += 1
    return "wwv_flow_imp.id(%d)" % _n[0]

BLANK = 4501440665235496320

def insert_before(marker, text):
    global s
    i = s.index(marker)
    s = s[:i] + text + s[i:]

# navigation entry, after Reef Health
insert_before("end;\n/\nprompt --application/shared_components/navigation/listentry", """wwv_flow_imp_shared.create_list_item(
 p_id=>%s
,p_list_item_display_sequence=>36
,p_list_item_link_text=>'&RW_T_NAV_LIFE.'
,p_static_id=>'reef-life'
,p_list_item_link_target=>'f?p=&APP_ID.:11:&APP_SESSION.::&DEBUG.:::'
,p_list_item_icon=>'fa-pagelines'
,p_list_item_current_type=>'TARGET_PAGE'
);
""" % nid())

hero = ['<div class="rw-hero rw-hero--small"><div class="rw-hero-text"><h1>&RW_T_LIFE_TITLE.</h1>',
        '<p>&RW_T_LIFE_TEXT.</p></div>',
        '<div class="rw-hero-art" aria-hidden="true"><span class="fa fa-pagelines"></span></div></div>']
page = ["prompt --application/pages/page_00011", "begin", """wwv_flow_imp_page.create_page(
 p_id=>11
,p_page_is_public_y_n=>'Y'
,p_name=>'Reef Life & Restoration'
,p_alias=>'REEF-LIFE'
,p_step_title=>'Reef life & restoration'
,p_autocomplete_on_off=>'OFF'
,p_step_template=>4075783602716660119
,p_page_template_options=>'#DEFAULT#'
,p_page_css_classes=>'rw-life-page'
,p_protection_level=>'N'
,p_page_component_map=>'13'
);""",
"\n".join(["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>'Reef life intro'",
           ",p_region_template_options=>'#DEFAULT#'", ",p_plug_template=>%d" % BLANK, ",p_plug_display_sequence=>5",
           ",p_plug_display_point=>'REGION_POSITION_01'", ",p_plug_source=>" + js(hero),
           ",p_attributes=>" + attrs({'expand_shortcuts': 'N', 'output_as': 'HTML'}), ");"]),
"\n".join(["wwv_flow_imp_page.create_page_plug(", " p_id=>" + nid(), ",p_plug_name=>'Reef life and restoration'",
           ",p_region_css_classes=>'rw-life-region'", ",p_region_template_options=>'#DEFAULT#'",
           ",p_plug_template=>%d" % BLANK, ",p_plug_display_sequence=>10", ",p_location=>null",
           ",p_function_body_language=>'PLSQL'", ",p_plug_source=>'return rw_life_pkg.page_html(:REQUEST);'",
           ",p_lazy_loading=>false", ",p_plug_source_type=>'NATIVE_DYNAMIC_CONTENT'", ");"]),
"end;", "/", ""]
insert_before("prompt --application/pages/page_09999", "\n".join(page))

# application items for the translated texts used above (filled by the "Load language" process)
items = "".join("""wwv_flow_imp_shared.create_flow_item(
 p_id=>%s
,p_name=>%s
,p_protection_level=>'I'
);
""" % (nid(), q('RW_T_' + k)) for k in ('NAV_LIFE', 'LIFE_TITLE', 'LIFE_TEXT'))
a = s.index("prompt --application/shared_components/logic/application_items\nbegin\n") + len("prompt --application/shared_components/logic/application_items\nbegin\n")
s = s[:a] + items + s[a:]

open(PATH, 'w').write(s)
print('reef life page added')

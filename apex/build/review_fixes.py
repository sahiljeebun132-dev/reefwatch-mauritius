# Fixes from the citizen / officer / judge walkthrough (run from apex/ after engage.py,
# before patch_export.py):
#   - public visitors see "Officer sign in" instead of the APEX user name "nobody"
#   - remove the empty "Total Row Count" line on Browse Reports
import sys

PATH = 'reefwatch_app.sql'
s = open(PATH).read()
def once(old, new):
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)

# 3. (added later) translate the "Critical hotspot" map legend entry
if '&RW_T_MAP_CRITICAL.' not in s:
    once('<span style="--c:#B5179E">Critical hotspot</span>', '<span style="--c:#B5179E">&RW_T_MAP_CRITICAL.</span>')
    once("""wwv_flow_imp_shared.create_flow_item(
 p_id=>wwv_flow_imp.id(9100000000003074)
,p_name=>'RW_T_NAV_OFFICER'
,p_protection_level=>'I'
);
""", """wwv_flow_imp_shared.create_flow_item(
 p_id=>wwv_flow_imp.id(9100000000003074)
,p_name=>'RW_T_NAV_OFFICER'
,p_protection_level=>'I'
);
wwv_flow_imp_shared.create_flow_item(
 p_id=>wwv_flow_imp.id(9100000000009103)
,p_name=>'RW_T_MAP_CRITICAL'
,p_protection_level=>'I'
);
""")
    open(PATH, 'w').write(s)
    print('legend fix applied')

if "'officer-sign-in'" in s:
    print('review fixes already applied')
    sys.exit(0)

# 1. user menu only for signed-in users, plus a sign-in link for everyone else
once(""",p_list_item_link_text=>'&APP_USER.'
,p_static_id=>'app-user'
,p_list_item_link_target=>'#'
,p_list_item_icon=>'fa-user'
,p_list_text_02=>'has-username'
""", """,p_list_item_link_text=>'&APP_USER.'
,p_static_id=>'app-user'
,p_list_item_link_target=>'#'
,p_list_item_icon=>'fa-user'
,p_list_text_02=>'has-username'
,p_list_item_disp_cond_type=>'USER_IS_NOT_PUBLIC_USER'
""")
once("""wwv_flow_imp_shared.create_list_item(
 p_id=>wwv_flow_imp.id(8579412602176947)
""", """wwv_flow_imp_shared.create_list_item(
 p_id=>wwv_flow_imp.id(9100000000009101)
,p_list_item_display_sequence=>25
,p_list_item_link_text=>'&RW_T_NAV_SIGNIN.'
,p_static_id=>'officer-sign-in'
,p_list_item_link_target=>'f?p=&APP_ID.:OFFICER:&APP_SESSION.::&DEBUG.:::'
,p_list_item_icon=>'fa-sign-in'
,p_list_item_disp_cond_type=>'USER_IS_PUBLIC_USER'
,p_list_item_current_type=>'NEVER'
);
wwv_flow_imp_shared.create_list_item(
 p_id=>wwv_flow_imp.id(8579412602176947)
""")
# application item that holds the translated label (filled by the "Load language" process)
once("""wwv_flow_imp_shared.create_flow_item(
 p_id=>wwv_flow_imp.id(9100000000003074)
,p_name=>'RW_T_NAV_OFFICER'
,p_protection_level=>'I'
);
""", """wwv_flow_imp_shared.create_flow_item(
 p_id=>wwv_flow_imp.id(9100000000003074)
,p_name=>'RW_T_NAV_OFFICER'
,p_protection_level=>'I'
);
wwv_flow_imp_shared.create_flow_item(
 p_id=>wwv_flow_imp.id(9100000000009102)
,p_name=>'RW_T_NAV_SIGNIN'
,p_protection_level=>'I'
);
""")

# 2. Browse Reports: the faceted search's row count rendered as a bare "Total Row Count" label
once("""  'show_current_facets', 'E',
  'show_total_row_count', 'Y')).to_clob""", """  'show_current_facets', 'E',
  'show_total_row_count', 'N')).to_clob""")

open(PATH, 'w').write(s)
print('review fixes applied')

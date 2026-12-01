"""Post-build patches applied to reefwatch_app.sql (run from apex/):
 - re-embed static/reefwatch.css into the app static file
 - start the reef map on Mauritius instead of fitting to query results
"""
import re
p='reefwatch_app.sql'
s=open(p).read()
css=open('static/reefwatch.css','rb').read().hex().upper()
rows=[css[i:i+400] for i in range(0,len(css),400)]
tbl="wwv_flow_imp.g_varchar2_table := wwv_flow_imp.empty_varchar2_table;\n"+"".join(f"wwv_flow_imp.g_varchar2_table({n+1}) := '{r}';\n" for n,r in enumerate(rows))
start=s.index("prompt --application/shared_components/files/reefwatch_css\nbegin\n")+len("prompt --application/shared_components/files/reefwatch_css\nbegin\n")
end=s.index("wwv_flow_imp_shared.create_app_static_file(\n p_id=>wwv_flow_imp.id(9100000000009001)",start)
s=s[:start]+tbl+s[end:]
old=",p_init_position_zoom_type=>'QUERY_RESULTS'\n"
new=",p_init_position_zoom_type=>'STATIC'\n,p_init_position_lon_static=>'57.58'\n,p_init_position_lat_static=>'-20.24'\n,p_init_zoomlevel_static=>'9'\n"
if old in s: s=s.replace(old,new,1)
# bump app files version so CDN/browser caches pick up the new CSS
import time
s=re.sub(r"(prompt --application/create_application[\s\S]*?,p_files_version=>)\d+", lambda m: m.group(1)+str(int(time.time())), s, count=1)
open(p,'w').write(s)
print('ok', len(rows), 'css rows;', 'STATIC' in s)

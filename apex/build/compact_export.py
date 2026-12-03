"""Write apex/reefwatch_app_compact.sql: same app export, but the reefwatch.css
static file is carried as plain text literals and hex-encoded inside PL/SQL at
import time. Halves the file so it fits the SQL Scripts upload limit.
Run from apex/ after patch_export.py."""
s = open('reefwatch_app.sql').read()
head = "prompt --application/shared_components/files/reefwatch_css\nbegin\n"
start = s.index(head) + len(head)
end = s.index("wwv_flow_imp_shared.create_app_static_file(\n p_id=>wwv_flow_imp.id(9100000000009001)", start)
css = open('static/reefwatch.css', encoding='utf-8').read()
assert css.isascii() and "~'" not in css
flat = ' '.join(l for l in css.splitlines() if l.strip())
chunks = [flat[i:i+3000] for i in range(0, len(flat), 3000)]
body = ["declare\n n pls_integer := 0;\n procedure a(p varchar2) is begin\n"
        "  for i in 0 .. ceil(length(p)/200) - 1 loop\n   n := n + 1;\n"
        "   wwv_flow_imp.g_varchar2_table(n) := rawtohex(utl_raw.cast_to_raw(substr(p, i*200+1, 200)));\n"
        "  end loop;\n end;\nbegin\nwwv_flow_imp.g_varchar2_table := wwv_flow_imp.empty_varchar2_table;\n"]
body += [f"a(q'~{c}~');\n" for c in chunks]
body.append("end;\n")
out = s[:start] + ''.join(body) + s[end:]
open('reefwatch_app_compact.sql', 'w').write(out)
print(len(out), 'bytes,', len(chunks), 'chunks')

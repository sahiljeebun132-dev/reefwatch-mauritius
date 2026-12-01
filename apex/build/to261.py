import sys,re
src,dst,date=sys.argv[1],sys.argv[2],sys.argv[3]
s=open(src).read()
s=s.replace("p_version_yyyy_mm_dd=>'2026.04.07'",f"p_version_yyyy_mm_dd=>'{date}'")
s=s.replace("p_release=>'26.2.0'","p_release=>'26.1.6'")
s=s.replace("--   Version:         26.2.0","--   Version:         26.1.6")
s=s.replace("p_version_identifier=>'26.2'","p_version_identifier=>'26.1'")
s=s.replace("themes/theme_42/26.2/","themes/theme_42/26.1/")
s=s.replace("'universal-theme',8842.262)","'universal-theme',8842.261)")
s=s.replace(",p_current_theme_style_id=>4194319937007846\n","\n")  # Iris style exists only in 26.2
open(dst,'w').write(s)
print(s.count("26.2"))

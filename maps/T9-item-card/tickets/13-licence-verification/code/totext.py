import sys,re,html,json
for f in sys.argv[1:]:
    b=open(f,'rb').read().decode('utf8','replace')
    b=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>',' ',b)
    t=re.sub(r'(?s)<[^>]+>',' ',b); t=html.unescape(t); t=re.sub(r'[ \t\r\f\v]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
    open(f.replace('.raw','.txt'),'w').write(t)

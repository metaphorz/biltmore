import sys,re,html
s=open(sys.argv[1],errors='ignore').read()
s=re.sub(r'(?s)<(script|style|svg|noscript|nav|header|footer).*?</\1>',' ',s)
s=re.sub(r'<(p|h\d|li|br|div|figcaption)[^>]*>','\n',s); s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s)
s=re.sub(r'[ \t\r]+',' ',s); s=re.sub(r'\n\s*\n+','\n',s)
print(s)

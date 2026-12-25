# Splits a flattened page into top-level pieces, each with the CSS for classes not sent before.
import json,sys,re,hashlib,os
sys.path.insert(0,'../webflow');from preview import MEDIA
k=sys.argv[1];d=json.load(open(f'../webflow/out/{k}.json'));sent=set(json.load(open('../webflow/out/sent.json'))) if os.path.exists('../webflow/out/sent.json') else set()
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s):super().__init__(convert_charrefs=False);s.depth=0;s.starts=[];s.ends=[]
    def handle_starttag(s,t,a):
        if s.depth==0:s.starts.append(s.getpos())
        if t not in('br','img','input','hr'):s.depth+=1
    def handle_startendtag(s,t,a):
        if s.depth==0:s.starts.append(s.getpos())
    def handle_endtag(s,t):
        s.depth-=1
h=d['html'].strip().replace('\n',' ');p=P();p.feed(h);offs=[c for l,c in p.starts]+[len(h)]
parts=[h[offs[i]:offs[i+1]].strip() for i in range(len(offs)-1)]
out=[]
def css_for(names):
    o=''
    for bp in ('main','medium','small','tiny'):
        r=''.join('.'+'.'.join(n.split())+'{'+';'.join(f'{p}:{v}' for p,v in sorted(d['css'][n][bp].items()))+'}' for n in names if d['css'][n][bp])
        if r:o+=r if bp=='main' else f'{MEDIA[bp]}{{{r}}}'
    return o
for i,part in enumerate(parts):
    used=[]
    for c in re.findall(r'class="([^"]*)"',part):
        t=c.split();base=t[0]
        for n in ([base]+([c] if len(t)>1 else [])):
            if n in d['css'] and n not in sent and n not in used:used.append(n)
    if i==0 and 'page-wrapper' not in sent:used.insert(0,'page-wrapper')
    sent.update(used);lab=re.search(r'class="([^" ]*)',part).group(1)
    for nm,txt in (('html',part),('css',css_for(used))):
        f=f'/home/claude/lume-trobexis/webflow/out/{k}-{i:02d}-{lab}.{nm}';open(f,'w').write(txt)
    out.append((i,lab,len(part),len(css_for(used)),hashlib.sha256(part.encode()).hexdigest(),hashlib.sha256(css_for(used).encode()).hexdigest()))
json.dump(sorted(sent),open('../webflow/out/sent.json','w'))
for o in out:print(*o)

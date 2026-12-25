# Renders a flattened page the way Webflow will, to check it against the prototype.
import json,sys,re,base64
sys.path.insert(0,".")
from playwright.sync_api import sync_playwright
k=sys.argv[1];d=json.load(open(f'../webflow/out/{k}.json'))
MEDIA={'medium':'@media screen and (max-width: 991px)','small':'@media screen and (max-width: 767px)','tiny':'@media screen and (max-width: 479px)'}
def css(d):
    o=''
    for bp in ('main','medium','small','tiny'):
        r=''.join('.'+'.'.join(n.split())+'{'+';'.join(f'{p}:{v}' for p,v in sorted(v[bp].items()))+'}' for n,v in d['css'].items() if v[bp])
        o+=r if bp=='main' else f'{MEDIA[bp]}{{{r}}}'
    return o
if __name__=='__main__':
    import trobexis as T
    b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
    h=d['html']
    h=h.replace('loading="lazy"','')
    h=re.sub(r'data-photo="(\w+)" src="[^"]*"',lambda m:f'data-photo="{m.group(1)}" src="data:image/webp;base64,{b64("../assets/photos/"+m.group(1)+".webp")}"',h)
    h=re.sub(r'data-svg="([\w-]+)" src="[^"]*"',lambda m:'src="data:image/svg+xml;base64,'+base64.b64encode(d['svgs'][m.group(1)].encode()).decode()+'"',h)
    V=':root{--_color---text--primary:#001632;--_color---text--secondary:#44566E;--_color---text--tertiary:#586B84;--_color---text--inverse:#EDF1F5;--_color---text--inverse-muted:#9DAEC2;--_color---text--on-brand:#fff;--_color---background--primary:#EDF1F5;--_color---background--surface:#fff;--_color---background--alternate:#DEE6EE;--_color---background--studio:#E2E7EC;--_color---background--inverse:#001632;--_color---background--inverse-raised:#0B2745;--_color---background--track:#C9D4E0;--_color---background--map-dot:#BDCAD8;--_color---background--brand:#004E89;--_color---border--primary:#C9D4E0;--_color---border--secondary:#BDCAD8;--_color---border--strong:#001632;--_color---border--field:#586B84;--_accent---accent--main:#FFB607;--_accent---accent--deep:#E89C00;--_accent---accent--muted-text:#6B4500}'
    WF='*{box-sizing:border-box}body{margin:0;min-height:100%;background:#fff;font-family:Arial,sans-serif;font-size:14px;line-height:20px;color:#333}img{max-width:100%;vertical-align:middle;display:inline-block;border:0}h1{font-size:38px;line-height:44px;margin:20px 0 10px;font-weight:bold}h2{font-size:32px;line-height:36px;margin:20px 0 10px;font-weight:bold}h3{font-size:24px;line-height:30px;margin:20px 0 10px;font-weight:bold}p{margin:0 0 10px}a{background:transparent}blockquote{margin:0 0 10px;padding:10px 20px;border-left:5px solid #e2e2e2;font-size:18px;line-height:22px}b{font-weight:bold}'
    f=T.font.replace("font-family:'Funnel Display'","font-family:'Funnel Display Local'").replace("font-family:'Funnel Sans'","font-family:'Funnel Sans Local'").replace("font-family:'Geist Mono'","font-family:'Geist Mono Local'")
    doc=f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{f}{V}{WF}{css(d)}</style></head><body><div class="page-wrapper">{h}</div></body></html>'
    open(f'../webflow/out/{k}-preview.html','w').write(doc)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page()
        for w in (1440,1100,820,390):
            g.set_viewport_size({'width':w,'height':900});g.goto(f'file:///home/claude/lume-trobexis/webflow/out/{k}-preview.html');g.wait_for_timeout(500);g.screenshot(path=f'/tmp/shots/wf-{k}-{w}.png',full_page=True)
            print(w,g.evaluate("[document.documentElement.scrollWidth,document.documentElement.scrollHeight]"))
        b.close()

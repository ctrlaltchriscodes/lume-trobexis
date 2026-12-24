import sys
from playwright.sync_api import sync_playwright
U='file:///home/claude/lume-trobexis/trobexis-prototype.html'
only=sys.argv[1:] 
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);er=[]
    pg=b.new_page(viewport={'width':1440,'height':900});pg.on('pageerror',lambda e:er.append(str(e)));pg.on('console',lambda m:er.append(m.text) if m.type=='error' else None)
    pg.goto(U);pg.wait_for_timeout(1200)
    keys=pg.evaluate("[...document.querySelectorAll('.page')].map(p=>p.dataset.page)")
    print('dead',pg.evaluate("[...new Set([...document.querySelectorAll('a[href=\"#\"]')].map(a=>a.textContent.trim().slice(0,40)))]"))
    print('bad targets',pg.evaluate("[...document.querySelectorAll('a[href^=\"#/\"]')].filter(a=>!document.querySelector(`.page[data-page=\"${a.getAttribute('href').slice(2)}\"]`)).map(a=>a.getAttribute('href'))"),'h1',pg.evaluate("[...document.querySelectorAll('.page')].filter(p=>p.querySelectorAll('h1').length!==1).map(p=>p.dataset.page)"))
    print('labels',pg.evaluate("[...document.querySelectorAll('input,select,textarea')].filter(i=>!i.getAttribute('aria-label')&&!document.querySelector(`label[for=\"${i.id}\"]`)).length"))
    for w in (1920,1440,1280,1100,992,820,600,390,360):
        pg.set_viewport_size({'width':w,'height':900});bad=[]
        for k in keys:
            pg.evaluate(f"location.hash='#/{k}'");pg.wait_for_timeout(60)
            r=pg.evaluate("()=>{const P=document.querySelector('.page:not([hidden])');const W=innerWidth;const o=[];P.querySelectorAll('*').forEach(e=>{if(e.closest('svg,.platform_panel,.network-map'))return;const r=e.getBoundingClientRect();if(r.width&&(r.right>W+1||r.left<-30))o.push(e.className+Math.round(r.right-W));const c=getComputedStyle(e);if(e.scrollWidth>e.clientWidth+3&&e.clientWidth&&c.display!='inline'&&e.tagName!='INPUT'&&c.overflowX!=='hidden')o.push('sw '+e.className)});return [...new Set(o)].slice(0,4)}")
            if r: bad.append((k,r))
        print(w,bad)
    for w in (1440,390):
        pg.set_viewport_size({'width':w,'height':900})
        for k in (only or keys):
            pg.evaluate(f"location.hash='#/{k}'");pg.wait_for_timeout(250)
            pg.add_style_tag(content='.w{opacity:1!important}.cover-slide{display:none!important}')
            pg.evaluate("document.querySelectorAll('.record_bars,.speed,.week,.steps').forEach(e=>e.classList.add('in'))")
            pg.screenshot(path=f'/tmp/shots/{k}-{w}.png',full_page=True)
    print('errors',er);b.close()

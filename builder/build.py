import base64,glob,json,sys,re
from barcode.codex import Code128
import content as CT
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
PH='../assets/photos/'
key=dict(hero='hero-truck',air='air-freight',sea='container-ship',road='road-and-rail',warehouse='warehouse',case='cold-chain-case',turbine='turbine-blade',port='port-crane',dock='loading-docks',ops='operations-room',wine='wine-pallet')
by_file={f'assets/photos/{v}.webp':k for k,v in key.items()}
thumb={k:'data:image/webp;base64,'+b64(PH+v+'.webp') for k,v in key.items()}
F='node_modules/@fontsource-variable/'
font=''.join(f"@font-face{{font-family:'{n}';font-weight:300 800;src:url(data:font/woff2;base64,{b64(F+p)}) format('woff2')}}" for n,p in [('Funnel Display','funnel-display/files/funnel-display-latin-wght-normal.woff2'),('Funnel Sans','funnel-sans/files/funnel-sans-latin-wght-normal.woff2'),('Geist Mono','geist-mono/files/geist-mono-latin-wght-normal.woff2')])
bits=Code128('WB44710926').build()[0]
def bar(cls,color='#0F1416',h=100):
    d='';i=0
    while i<len(bits):
        if bits[i]=='1':
            j=i
            while j<len(bits) and bits[j]=='1': j+=1
            d+=f'M{i} 0h{j-i}v{h}h-{j-i}z';i=j
        else:i+=1
    return f'<svg class="{cls}" viewBox="0 0 {len(bits)} {h}" preserveAspectRatio="none" aria-hidden="true"><path d="{d}" fill="{color}"/></svg>'
hexr=json.loads('["7d75007ff000000208ffff08000","0f93f87ff0001c001fffffffe00","fdff5c3f80007fd7fbffffffffe","fffe783c0e00e73fffffffffffc","fff148180003dffffffffffff78","ffe070000003c3ffffffffff900","fff83e000021dffffffffff0300","ffff7f0000511fffffffffe0200","ffff7f800037fffffffffff8000","7ffffac0001ffffffffffff4000","7ffffc40001ffffbfffffff0000","7ffff400000f7c77ffffffe4000","7ffff0000078ddb9ffffff80000","7fffc000007017f9fffff908000","3fffc000000f03fffffffd90000","1fff8000007f00fffffffff800000","0fff0000007fdefffffffc00000","03e0000000fffffbfffffc00000","07e0000001ffff78fffff800000","01c0000003ffff7f0ffff400000","00e4400003ffffbf0fcf8000000","007c500003ffffbe078f8000000","000e000003ffffdc07038400000","0002000003fffff00301c200000","0000380001fffffc03008000000","00007f0000fffff801020300000","00007fc00073fff800050800000","00007fe00001fff000033800000","0000ffe00001ffe000033000000","00007ff80001ffc000013410000","0000ffff0000ff800000001c000","00007fff00007fc00000200e000","00007fff00007fc000000001000","00003ffe0000ffc000000060000","00003ffe0000ffc8000001e4040","00000ffc0000ff98000003fc000","00000ffc00007f1800000ffe000","00000ff800007f1000001fff000","00000fe000007e0000001fff800","00000fe000003e0000001fff800","00001fe000003c0000000fff800","00001fc00000380000000e3f000","00001f00000000000000000f000","00001e000000000000000000008","00001c000000000000000002010","00001c000000000000000000020","000038000000000000000000000"]')
dots=''
for y,r in enumerate(hexr):
    r=r[:27]; row=''.join(bin(int(c,16))[2:].zfill(4) for c in r)
    for x,c in enumerate(row[:107]):
        if c=='1': dots+=f'M{x*12+4} {y*12+4}h4v4h-4z'
C=dict(SYD=[1153,499],RTM=[547,102],SIN=[957,336],LAX=[40,185],DXB=[757,226],NRT=[1108,177],JFK=[224,154],SCL=[236,497])
def arc(a,b,lift,col='#0F1416',w=1.5,dash=''):
    (x1,y1),(x2,y2)=C[a],C[b];return f'<path d="M{x1} {y1}Q{(x1+x2)/2} {min(y1,y2)-lift} {x2} {y2}" fill="none" stroke="{col}" stroke-width="{w}" {dash}/>'
def pin(a,dx=12,dy=5,anchor='start',on=False):
    x,y=C[a];return f'<circle cx="{x}" cy="{y}" r="{9 if on else 6}" fill="{"#D6FF3D" if on else "#fff"}" stroke="#0F1416" stroke-width="2"/><text x="{x+dx}" y="{y+dy}" text-anchor="{anchor}" font-family="Geist Mono" font-size="14" font-weight="500" fill="#0F1416">{a}</text>'
mp=f'<svg class="platform_map" viewBox="0 0 1280 564" aria-hidden="true"><path d="{dots}" fill="#C3CCD0" class="map_dots"/>'+arc('RTM','JFK',60)+arc('JFK','LAX',50)+arc('RTM','DXB',50)+arc('DXB','SIN',40)+arc('SIN','SYD',30)+arc('NRT','SIN',10)+pin('RTM',0,-18,'middle',True)+pin('SYD',18,6,'start',True)+pin('SIN',-14,22,'end')+pin('DXB',0,28,'middle')+pin('NRT',14,5)+pin('JFK',14,18)+pin('LAX',4,28)+'</svg>'
mp2=mp #'</svg>',f'<path d="M224 154Q330 330 236 497" fill="none" stroke="#0F1416" stroke-width="1.5"/>'+pin('SCL',14,5)+pin('JFK',14,18)+'</svg>')
ic=lambda p,c='icon',n='':f'<svg class="{c}" data-icon="{n}" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="#0F1416" stroke-width="1.5" stroke-linecap="square" aria-hidden="true">{p}</svg>'
ARW=ic('<path d="M4 10h11M10.5 5.5 15 10l-4.5 4.5"/>',n='Arrow'); OUT=ic('<path d="M6 14 14 6M7.5 6H14v6.5"/>','icon is-small',n='Link')
AIR=ic('<path d="M10 2.5v15M10 7.5 2.5 12M10 7.5l7.5 4.5M7 17.5h6"/>',n='Air');SEA=ic('<path d="M3 11h14l-2 5H5zM6 11V7h8v4M10 7V3.500"/>',n='Ocean');RD=ic('<path d="M2.500 5.500h9v8h-9zM11.500 8.500h3.500l2.500 2.500v2.500h-6"/><circle cx="6" cy="14.500" r="1.500"/><circle cx="14" cy="14.500" r="1.500"/>',n='Road')
GL='<svg class="label_bars" width="17" height="12" viewBox="0 0 17 12" aria-hidden="true"><path d="M0 0h2v12h-2zM4 0h1v12h-1zM7 0h4v12h-4zM13 0h1v12h-1zM16 0h1v12h-1z" fill="#0F1416"/></svg>'
lab=lambda t:f'<div class="label">{GL}<div class="text-label">{t}</div></div>'
btn=lambda t,c='':f'<a href="#" class="button {c}"><span class="button_text">{t}</span><span class="button_icon">{ARW}</span></a>'
h2=lambda a,b,c='':f'<h2 class="heading-h2 {c}">{a}<br><span class="is-muted">{b}</span></h2>'
logo='<a href="#" class="logo"><svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="4" fill="#0F1416"/><path d="M7 8h4v16H7zM13 18h2v6h-2zM17 18h2v6h-2zM21 18h4v6h-4z" fill="#D6FF3D"/></svg><span class="logo_text">Linehaul</span></a>'
SV={x['slug']:x for x in CT.SERVICES}
MODE={'air-freight':(AIR,'Air'),'ocean-freight':(SEA,'Ocean'),'road-and-rail':(RD,'Road')}
LA={x['slug']:x for x in CT.LANES}
drow=lambda x:(x['origin'],x['destination'],x['origin_code'],x['destination_code'],*MODE[x['service']],x['cut_off'],x['arrives'],x['space_day_1'])
deps=[drow(x) for x in CT.LANES if x['featured']]
_=[('Sydney','Singapore','SYD','SIN',AIR,'Air','16:40','Thu 23:15',38),('Rotterdam','New York','RTM','JFK',SEA,'Ocean','18:00','Mon 4 Jan',62),('Singapore','Tokyo','SIN','NRT',AIR,'Air','19:25','Fri 05:50',14),('Melbourne','Brisbane','MEL','BNE',RD,'Road','20:00','Fri 17:30',71),('Dubai','Rotterdam','DXB','RTM',AIR,'Air','22:10','Fri 04:35',27)]
def dep(i,d):
    a,b,x,y,im,m,c,e,s=d
    return f'<a href="#" class="departure_row{" is-hover" if i==1 else ""}"><div class="departure_route">{a} <span class="departure_to">to</span> {b}</div><div class="departure_codes">{x}–{y}</div><div class="departure_mode">{im}<span>{m}</span></div><div class="departure_time">{c}</div><div class="departure_time is-eta">{e}</div><div class="departure_space"><div class="departure_track"><div class="departure_fill" style="width:{s}%"></div></div><span>{s}%</span></div>{ARW}</a>'
def mode(k,t,p,a,av,b,bv):
    return f'<a href="#" class="mode-card"><div class="mode-card_img img-{k}"></div><div class="mode-card_body"><div class="mode-card_copy"><h3 class="heading-h4">{t}</h3><p class="text-regular">{p}</p></div><div class="mode-card_data"><div class="data_row"><span>{a}</span><b>{av}</b></div><div class="data_row"><span>{b}</span><b>{bv}</b></div></div></div></a>'
wk=[62,70,66,74,80,71,77,84,79,88,82,90,85,78,86,91,88,94,89,83,92,95,90,96,93,87,94,97,92,96,98,91,95,97,94,98,96,93,97,99]
weeks='<svg class="record_bars" viewBox="0 0 627 150" preserveAspectRatio="none" aria-hidden="true">'+''.join(f'<rect x="{i*16}" y="{150-(v-50)*3}" width="{[4,8,3,10,6][i%5]}" height="{(v-50)*3}" fill="{"#D6FF3D" if i==39 else "#0F1416"}"/>' for i,v in enumerate(wk))+'</svg>'
import datetime
dt=lambda d:(lambda x:f'{x.day} {x:%b %Y}')(datetime.date.fromisoformat(d))
nrow=lambda x:(by_file[x['image']],x['category'],dt(x['publish_date']),x['name'])
news=[nrow(x) for x in CT.ARTICLES if not x['featured']][:3]
arts=''.join(f'<a href="#" class="news_row"><div class="news_img img-{k}"></div><div class="news_meta"><span>{c}</span><span>{d}</span></div><h3 class="heading-h4 news_title">{t}</h3>{ARW}</a>' for k,c,d,t in news)
words='Linehaul moves freight by air, sea, road and rail for companies that can’t plan around a maybe. You get one operator, one screen and |one number that follows every consignment from dock to door.'
w1,w2=words.split('|')
sp=lambda s,c='':' '.join(f'<span class="w {c}">{x}</span>' for x in s.split())
def page(js):
    st=(sp(w1)+' '+sp(w2,'is-unread')) if js else f'{w1}<span class="is-unread">{w2}</span>'
    return f'''
<header class="section_hero"><div class="hero_frame img-hero">
<nav class="navbar">{logo}<div class="navbar_menu"><a href="#" class="navbar_link">Services</a><a href="#" class="navbar_link">Network</a><a href="#" class="navbar_link">Platform</a><a href="#" class="navbar_link">Case studies</a><a href="#" class="navbar_link">Company</a></div><div class="navbar_actions"><a href="#" class="navbar_link is-track">Track</a>{btn('Get a quote','is-compact')}</div><div class="navbar_burger">{ic('<path d="M3 7h14M3 13h14"/>',n='Menu')}</div></nav>
<h1 class="heading-hero">Freight that<br>never goes<br>quiet.</h1><div class="hero_photo img-hero"><div class="hero_fade"></div><div class="hero_fade is-bottom"></div></div>
<div class="hero_bottom"><div class="hero_intro"><p class="text-large">Every consignment reports its position, temperature and next handover until someone signs for it.</p><div class="button_group">{btn('Get a quote')}{btn('See the network','is-secondary')}</div></div>
<div class="tracker"><div class="tracker_head"><div class="tracker_id">WB 4471-0926</div><div class="tag">In transit</div></div><div class="tracker_route"><div class="tracker_code">SYD</div><div class="tracker_line"><div class="tracker_track"><div class="tracker_done"></div></div></div><div class="tracker_code">RTM</div></div><div class="tracker_data"><div class="tracker_cell"><span>Now</span><b>Singapore</b></div><div class="tracker_cell"><span>Arrives</span><b>Fri 09:26</b></div><div class="tracker_cell"><span>Inside</span><b>4.1 °C</b></div></div>{bar('tracker_barcode')}</div></div></div></header>
<section class="section_statement"><div class="statement_panel"><p class="statement_text">{st}</p><div class="statement_code">{bar('statement_barcode')}<div class="statement_digits"><span>WB</span><span>4471</span><span>0926</span><span>SYD</span><span>RTM</span></div></div></div></section>
<section class="section_departures"><div class="padding-global"><div class="section_head"><div class="section_title">{lab('Departures')}{h2('Leaving today.','Space still open.')}</div><div class="section_aside"><p class="text-regular">Live cut-offs and remaining capacity on tonight’s services. Pick a lane and book straight onto it.</p><a href="#" class="text-link">All lanes {ARW}</a></div></div>
<div class="departures_table"><div class="departure_head"><span>Lane</span><span>Code</span><span>Mode</span><span>Cut-off</span><span>Arrives</span><span>Space left</span></div>{''.join(dep(i,d) for i,d in enumerate(deps))}</div></div></section>
<section class="section_modes"><div class="padding-global"><div class="modes_component"><div class="modes_sticky"><div class="section_title">{lab('Services')}{h2('Any mode.','Same number.')}</div><p class="text-regular modes_text">Freight changes vehicle four times on an average trip. Its number, its paperwork and the person looking after it stay the same.</p><div class="modes_list"><div class="modes_item is-active"><div class="modes_marker"></div>Air freight</div><div class="modes_item">Ocean freight</div><div class="modes_item">Road and rail</div></div></div>
<div class="modes_cards">{''.join(mode(by_file[x['image']],x['name'],x['summary'],x['fact_1_label'],x['fact_1_value'],x['fact_2_label'],x['fact_2_value']) for x in CT.SERVICES[:3])}</div></div></div></section>
<section class="section_platform"><div class="padding-global"><div class="section_head"><div class="section_title">{lab('Platform')}{h2('Every box,','on one screen.')}</div><div class="section_aside"><p class="text-regular">Search by number, customer or container. Share a link, and your customer sees the same live view you do.</p><a href="#" class="text-link">Tour the platform {ARW}</a></div></div>
<div class="platform_panel"><div class="platform_bar"><div class="platform_live"><div class="platform_dot"></div><span>214 consignments moving</span></div><div class="platform_filters"><span class="filter is-active">All</span><span class="filter">Air</span><span class="filter">Ocean</span><span class="filter">Road</span><span class="filter">Rail</span></div></div><div class="platform_stage">{mp}
<div class="platform_card is-list"><div class="platform_card-title">Following</div><div class="ship_row"><b>WB 4471-0926</b><span>On time</span></div><div class="ship_row"><b>WB 4468-1180</b><span class="is-watch">Held at customs</span></div><div class="ship_row"><b>WB 4465-0317</b><span>On time</span></div></div>
<div class="platform_card is-temp"><div class="platform_card-title">Cold chain</div><div class="temp_value">4.1 °C</div><svg class="temp_graph" viewBox="0 0 240 56" preserveAspectRatio="none" aria-hidden="true"><rect y="14" width="240" height="28" fill="#D6FF3D"/><path d="M0 30 24 27 48 32 72 25 96 29 120 34 144 27 168 24 192 30 216 26 240 28" fill="none" stroke="#0F1416" stroke-width="2"/></svg><div class="temp_note">Held between 2 and 8 °C</div></div></div></div></div></section>
<section class="section_record"><div class="padding-global"><div class="section_title">{h2('We publish our misses.','There aren’t many.')}</div><div class="record_grid"><div class="record_tile is-wide"><div class="record_top"><div class="record_label">Delivered on time, last 40 weeks</div><div class="record_number">98.7<span class="record_unit">%</span></div></div>{weeks}</div><div class="record_tile is-inverse"><div class="record_number">31<span class="record_unit">sec</span></div><div class="record_label">Median wait to speak to the person handling your freight, day or night</div></div><div class="record_tile is-image img-warehouse"></div><div class="record_tile is-wide is-row"><div class="record_cell"><div class="record_number">94</div><div class="record_label">Ports and airports with our own people on the ground</div></div><div class="record_cell"><div class="record_number">1.2<span class="record_unit">M</span></div><div class="record_label">Consignments tracked from dock to door in 2026</div></div></div></div></div></section>
<section class="section_case"><div class="padding-global"><div class="case_component"><div class="case_img img-case"></div><div class="case_body">{lab('Case study')}<blockquote class="heading-h3 case_quote">“Two hundred vaccine shipments, and I’ve never once had to ring someone to ask where one was.”</blockquote><div class="case_foot"><div class="case_person"><b>Ines Halloran</b><span>Supply chain director, Halden Biotech</span></div><div class="case_data"><div class="data_row"><span>Mode</span><b>Air, cold chain</b></div><div class="data_row"><span>Lanes</span><b>14</b></div><div class="data_row"><span>Customer since</span><b>2023</b></div></div>{btn('Read the case study','is-secondary')}</div></div></div></div></section>
<section class="section_news"><div class="padding-global"><div class="section_head"><div class="section_title">{h2('From the dock.','News and notes.')}</div><div class="section_aside"><a href="#" class="text-link">All articles {ARW}</a></div></div><div class="news_list">{arts}</div></div></section>
<section class="section_cta"><div class="cta_panel"><h2 class="heading-h1">Give us a route.<br><span class="is-muted">We’ll give you a number.</span></h2><div class="quote"><div class="quote_field"><span>From</span><b>Sydney</b></div><div class="quote_field"><span>To</span><b>Rotterdam</b></div><div class="quote_field"><span>Weight</span><b>1,200 kg</b></div><div class="quote_field"><span>Ready</span><b>12 January</b></div>{btn('Get a quote')}</div></div></section>
<footer class="footer"><div class="padding-global"><div class="footer_top"><div class="footer_brand">{logo}<p class="text-regular">Operations desk, 24 hours<br>+61 2 5550 0126<br>desk@linehaul.example</p></div><div class="footer_cols"><div class="footer_col"><div class="footer_heading">Services</div><a href="#">Air freight</a><a href="#">Ocean freight</a><a href="#">Road and rail</a><a href="#">Cold chain</a></div><div class="footer_col"><div class="footer_heading">Company</div><a href="#">About</a><a href="#">Network</a><a href="#">Case studies</a><a href="#">Articles</a><a href="#">Contact</a></div><div class="footer_col"><div class="footer_heading">Your freight</div><a href="#">Track a shipment</a><a href="#">Tonight’s lanes</a><a href="#">Get a quote</a></div></div></div>
<div class="footer_sign"><div class="footer_display">Delivered.</div><div class="footer_receipt"><div class="tracker_id">WB 4471-0926</div><span>Signed for in Rotterdam, Fri 09:26</span></div></div>
<div class="footer_bottom"><span>© 2026 Linehaul</span><div class="footer_legal"><a href="#">Licenses</a><a href="#">Style Guide</a><a href="#">Changelog</a><a href="#">Instructions</a><a href="#">All Pages</a></div><div class="footer_credits"><a href="https://lume.is/">Template by LUME {OUT}</a><a href="https://webflow.com/">Powered by Webflow {OUT}</a></div></div></div></footer>'''
css=open('style.css').read()
def imgs(): return ''.join(f".img-{k}{{background-image:url({thumb[k]})}}" for k in key)

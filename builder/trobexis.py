# Trobexis on the Linehaul system. One file builds the whole prototype.
# Run: python3 trobexis.py  ->  ../trobexis-prototype.html
import base64, json, re, datetime
from barcode.codex import Code128

INK, HV = '#001632', '#FFB607'
LIVE = 1   # 0 draws plain boxes for fields and buttons, for the Figma frames
REF = 'MOB 4471-0926'
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
PH = '../assets/photos/'
KEYS = ['hero', 'energy', 'mining', 'wind', 'camp', 'worker', 'boat', 'ops', 'ship']
F = 'node_modules/@fontsource-variable/'
font = ''.join(f"@font-face{{font-family:'{n}';font-weight:300 800;src:url(data:font/woff2;base64,{b64(F+p)}) format('woff2')}}" for n, p in [
    ('Funnel Display', 'funnel-display/files/funnel-display-latin-wght-normal.woff2'),
    ('Funnel Sans', 'funnel-sans/files/funnel-sans-latin-wght-normal.woff2'),
    ('Geist Mono', 'geist-mono/files/geist-mono-latin-wght-normal.woff2')])

# ---------- helpers taken from the Linehaul builder ----------
src = open('build.py').read()
exec(src[src.index('hexr='):src.index('C=dict(')])          # the dotted world map
def bar(cls, text='MOB44710926', h=100):
    bits = Code128(text).build()[0]; d = ''; i = 0
    while i < len(bits):
        if bits[i] == '1':
            j = i
            while j < len(bits) and bits[j] == '1': j += 1
            d += f'M{i} 0h{j-i}v{h}h-{j-i}z'; i = j
        else: i += 1
    return f'<svg class="{cls}" viewBox="0 0 {len(bits)} {h}" preserveAspectRatio="none" aria-hidden="true"><path d="{d}" fill="{INK}"/></svg>'
C = dict(MEL=[1150, 512], LON=[537, 104], HOU=[196, 214], ANC=[62, 92], PER=[1035, 470], SIN=[957, 336], DXB=[757, 226], ABZ=[527, 78], LOS=[548, 318])
def arc(a, b, lift):
    (x1, y1), (x2, y2) = C[a], C[b]
    return f'<path d="M{x1} {y1}Q{(x1+x2)/2} {min(y1,y2)-lift} {x2} {y2}" fill="none" stroke="{INK}" stroke-width="1.5"/>'
def pin(a, dx=12, dy=5, anchor='start', on=False):
    x, y = C[a]
    return f'<circle cx="{x}" cy="{y}" r="{9 if on else 6}" fill="{HV if on else "#fff"}" stroke="{INK}" stroke-width="2"/><text x="{x+dx}" y="{y+dy}" text-anchor="{anchor}" font-family="Geist Mono" font-size="14" font-weight="500" fill="{INK}">{a}</text>'
MAP = (f'<svg class="platform_map" viewBox="0 0 1280 564" aria-hidden="true"><path d="{dots}" fill="#BDCAD8" class="map_dots"/>'
       + arc('ANC', 'HOU', 40) + arc('HOU', 'LON', 70) + arc('LON', 'DXB', 50) + arc('DXB', 'SIN', 40) + arc('SIN', 'PER', 20) + arc('PER', 'MEL', 40)
       + pin('MEL', 16, 6, 'start', True) + pin('LON', 0, -18, 'middle', True) + pin('HOU', 0, 30, 'middle', True) + pin('ANC', 16, 6, 'start', True)
       + pin('PER', -14, 6, 'end') + pin('SIN', -14, 22, 'end') + pin('DXB', 0, 28, 'middle') + '</svg>')
ic = lambda p, c='icon', n='': f'<svg class="{c}" data-icon="{n}" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="{INK}" stroke-width="1.5" stroke-linecap="square" aria-hidden="true">{p}</svg>'
ARW = ic('<path d="M4 10h11M10.5 5.5 15 10l-4.5 4.5"/>', n='Arrow')
OUT = ic('<path d="M6 14 14 6M7.5 6H14v6.5"/>', 'icon is-small', n='Link')
AIR = ic('<path d="M10 2.5v15M10 7.5 2.5 12M10 7.5l7.5 4.5M7 17.5h6"/>', n='Air')
SEA = ic('<path d="M3 11h14l-2 5H5zM6 11V7h8v4M10 7V3.5"/>', n='Sea')
RD = ic('<path d="M2.5 5.5h9v8h-9zM11.5 8.5H15l2.5 2.5v2.5h-6"/><circle cx="6" cy="14.5" r="1.5"/><circle cx="14" cy="14.5" r="1.5"/>', n='Land')
GL = f'<svg class="label_bars" width="17" height="12" viewBox="0 0 17 12" aria-hidden="true"><path d="M0 0h2v12h-2zM4 0h1v12h-1zM7 0h4v12h-4zM13 0h1v12h-1zM16 0h1v12h-1z" fill="{INK}"/></svg>'
lab = lambda t: f'<div class="label">{GL}<div class="text-label">{t}</div></div>'
btn = lambda t, to='demo', c='': f'<a href="#/{to}" class="button {c}"><span class="button_text">{t}</span><span class="button_icon">{ARW}</span></a>'
h2 = lambda a, b='', c='': f'<h2 class="heading-h2 {c}">{a}' + (f'<br><span class="is-muted">{b}</span>' if b else '') + '</h2>'
H = lambda a, b='', t='h1', c='heading-h1': f'<{t} class="{c}">{a}' + (f'<br><span class="is-muted">{b}</span>' if b else '') + f'</{t}>'
P = lambda t, c='text-regular': f'<p class="{c}">{t}</p>'
sec = lambda n, inner, c='': f'<section class="section_{n} {c}"><div class="padding-global">{inner}</div></section>'
head2 = lambda a, b, aside='': f'<div class="section_head"><div class="section_title">{h2(a,b)}</div>' + (f'<div class="section_aside{"" if aside.startswith("<p") else " is-auto"}">{aside}</div>' if aside else '') + '</div>'
link = lambda t, to: f'<a href="#/{to}" class="text-link">{t} {ARW}</a>'
row = lambda a, b: f'<div class="data_row"><span>{a}</span><b>{b}</b></div>'
im = lambda k, c: f'<div class="{c} img-{k}"></div>'
doc = lambda a, b, w='': f'<div class="doc_row"><b>{a}</b><span class="{w}">{b}</span></div>'
sbtn = lambda t: (f'<button class="button" type="submit"><span class="button_text">{t}</span><span class="button_icon">{ARW}</span></button>' if LIVE else f'<div class="button"><span class="button_text">{t}</span><span class="button_icon">{ARW}</span></div>')
form = lambda cls, name, inner: f'<form class="{cls}" name="{name}">{inner}</form>' if LIVE else f'<div class="{cls}">{inner}</div>'
chips = lambda xs: '<div class="chips">' + ''.join(f'<span class="chip">{x}</span>' for x in xs) + '</div>'

# ---------- the brand ----------
def mark(s=32, tile='#004E89', line='#fff', dot=HV, r=7):
    return (f'<svg class="mark" width="{s}" height="{s}" viewBox="0 0 32 32" aria-hidden="true">' + (f'<rect width="32" height="32" rx="{r}" fill="{tile}"/>' if tile else '')
            + f'<path d="M8 21.5a8 8 0 0 1 16 0" fill="none" stroke="{line}" stroke-width="2.6" stroke-linecap="round"/><circle cx="8" cy="21.5" r="1.3" fill="{line}"/><circle cx="24" cy="21.5" r="3.6" fill="{dot}"/></svg>')
logo = f'<a href="#/home" class="logo">{mark()}<span class="logo_text">Trobexis</span></a>'

# ---------- content ----------
SIX = lambda **o: [(k, o[k]) for k in o]
SHARED = [('1', 'Source of truth for every mobilisation'), ('SaaS', 'Cloud based, with no IT overhead to carry'), ('Mobile', 'One itinerary in every worker’s pocket')]
IND = [
 dict(slug='energy', name='Energy', img='energy', h=('Onshore, offshore', 'and everywhere between.'), summary='Upstream to downstream, exploration to nuclear, moved door to deck.',
      intro='Manage, forecast, optimise and execute your energy transport logistics, with compliance and HSE built into every movement.',
      facts=[('Covers', 'Onshore and offshore'), ('Movements', 'Ground, marine and air')], first=('8', 'Segments covered, from exploration to nuclear'),
      lead=('Operational resilience', 'and security.'), about='Upstream, midstream or downstream, onshore or offshore, exploration, production or nuclear. Trobexis manages the people, resources and logistics behind complex movements from end to end.',
      site='the platform', hub='Karratha', last='On deck',
      pillars=[('Savings', 'Proactive transport logistics bring direct, measurable savings. Supply and demand sit together, resources work harder and OPEX comes down.'),
               ('Business productivity', 'Ground, marine, air, accommodation, competency and compliance are managed in one place, so crews arrive on time and spend more hours on the tools.'),
               ('Safety', 'Full line of sight over every door-to-deck mobilisation, tied into fleet and duty-of-care technology. Fewer wasted trips mean fewer exposure hours.'),
               ('Compliance', 'HSE and company rules are checked before anyone travels, so the right people are approved for the right job.'),
               ('Scale and access', 'Cloud based, with data flowing from planning to close-out and cost. Staff, contractors, suppliers and medical services share one source of truth.'),
               ('Workforce experience', 'Travellers follow trip requests, upcoming journeys and messages from the mobile app.')]),
 dict(slug='mining', name='Mining', img='mining', h=('Keep the mine moving.', 'DIDO to FIFO.'), summary='Zero downtime takes planning. People, camps and transport on one plan.',
      intro='Trobexis keeps your operation continuous by joining personnel, equipment, accommodation, transport, training and HSE in one place.',
      facts=[('Rosters', 'FIFO and DIDO'), ('Integrates', '3PL and 4PL procurement')], first=('FIFO', 'And DIDO, on one consolidated itinerary'),
      lead=('Connecting', 'the dots.'), about='Mining leaves no room for downtime, and it takes planning across personnel, resources, equipment, accommodation, transport, training and HSE. Trobexis joins them up so the operation keeps running.',
      site='site', hub='the airstrip', last='On site',
      pillars=[('Scale and access', 'Cloud based and built to grow. Data flows from planning and mobilisation through to close-out and cost, open to contractors, suppliers and medical services.'),
               ('Business productivity', 'Forecasting and planning sit together, and 3PL and 4PL procurement systems plug in for just-in-time delivery. On-time crews mean more hours on the tools.'),
               ('Savings', 'Demand and supply are planned as one, transport is optimised and OPEX and IT costs come down.'),
               ('Safety', 'Every mobilisation is visible, with near-real-time tracking tied to emergency response. Optimised trips cut exposure hours.'),
               ('Workforce experience', 'An ageing workforce makes recruiting and keeping people harder. One consolidated itinerary on a phone helps, whether they drive in or fly in.'),
               ('Compliance', 'HSE and company policy are tracked against your own systems, so the right people are in the right place and approved for the job.')]),
 dict(slug='renewables', name='Renewables', img='wind', h=('Building a', 'sustainable future.'), summary='Wind or solar, onshore or offshore, with crews mobilised safely.',
      intro='You’re changing how the world sees energy. Trobexis looks after the workforce logistics, so your people get there safely and on time.',
      facts=[('Covers', 'Wind and solar'), ('Sites', 'Onshore and offshore')], first=('Wind', 'And solar, onshore or offshore'),
      lead=('Promoting growth', 'in green.'), about='Wind or solar, onshore or offshore, renewables projects need planning, personnel mobilisation, safety, security and documentation. Trobexis digitises and automates the work behind them.',
      site='the wind farm', hub='the port', last='On site',
      pillars=[('Scale and access', 'A cloud platform that grows with the project pipeline, with data flowing from planning to close-out and cost.'),
               ('Business productivity', 'Integrated forecasting and planning let logistics teams answer service needs on time, with 3PL and 4PL systems plugged in.'),
               ('Savings', 'Proactive planning brings direct, measurable savings. Transport is optimised and OPEX comes down.'),
               ('Safety', 'Faster emergency response, full visibility of mobilisations and fewer non-productive trips.'),
               ('Workforce experience', 'Drive-in and fly-in crews get one consolidated itinerary on their phone.'),
               ('Compliance', 'HSE standards and company policy are tracked, with approvals confirmed before anyone travels.')]),
 dict(slug='marine', name='Marine', img='boat', h=('Door to deck,', '24/7/365.'), summary='One source of truth for seafarer mobilisation and the stay on board.',
      intro='Seas and schedules change. Answers and support should come quickly, through one platform, every day of the year.',
      facts=[('Support', '24/7/365'), ('Fares', 'Marine fares on commercial flights')], first=('24/7', 'Door-to-deck support, all 365 days'),
      lead=('One source of truth', 'for every seafarer.'), about='Seafarers need current training, certificates, port rules and schedule updates. A late port change means new meet and greet, ground logistics and travel. Trobexis holds it all in one place and lets you reach crew quickly.',
      site='the vessel', hub='the port', last='On board',
      pillars=[('One integrated solution', 'End-to-end visibility, validation, induction and qualification, journey management, scheduling and crew visibility on one platform.'),
               ('Compliance', 'Certificates and regulations never stop changing. Complete, reliable information confirms the right people are mobilised.'),
               ('Safety', 'One itinerary covers ground transport, commercial air, meet and greet, onboarding, muster station, lifeboat, billet and medical requirements.'),
               ('Automation', 'Custom manifests, boarding and cargo management, integrated with maritime solution providers.'),
               ('Savings', 'See the whole mobilisation before you change it, and book marine fares on commercial flights.'),
               ('Experience', 'A consolidated itinerary, wider duty of care, self-service and mobile access help you keep crew and attract new talent.')]),
]
INDS = {x['slug']: x for x in IND}
MODULES = [
 ('Workforce planning', 'See demand and supply in one place, and find the trips you never needed to book.', ['Demand capture', 'Supply planning', 'Project scheduling']),
 ('Profiling', 'Bring employees and contractors in from your ERP by upload or integration, with certificates tied to job title, site and country.', ['Employee profiles', 'Contractor profiles', 'Onboarding']),
 ('Validation and compliance', 'Approval groups, delegations and configurable rules decide who is cleared to travel, site by site and country by country.', ['Site and country rules', 'Workflow approval', 'Business rules', 'HSE']),
 ('Mobilisation and journey management', 'One request covers every leg and every bed, for one traveller or a whole crew, with templates for repeat trips.', ['Travel request', 'Accommodation', 'Ground transport', 'Marine transport', 'Heavy vehicles and equipment', 'Commercial travel']),
 ('POB management', 'Know who is on board, where they muster and how they get off. Location data from your tracking systems joins the POB record.', ['People tracking', 'Mustering', 'Planned evacuation', 'Meet and greet']),
 ('Finance and reporting', 'Report on utilisation, skills and certificates, man-days, transport modes, bookings, approvals and asset use.', ['KPI reporting', 'Dashboards and analytics']),
 ('Community platform', 'TrobexisOne brings employees, contractors and third-party vendors onto one platform, across companies and disciplines.', ['Employees', 'Contractors', 'Vendors']),
]
PARTNERS = [
 ('Commercial and charter', 'Alaska Airlines', 'Commercial and charter flights for crews, from an airline with more than 85 years in the air.'),
 ('Travel technology', 'Amadeus', 'Travel technology founded in 1987 by Air France, Iberia, Lufthansa and SAS, now working in more than 190 countries.'),
 ('Immigration compliance', 'Nomadic', 'Technology-led short-term immigration compliance that supports travellers through automation.'),
 ('Hosting', 'MDXi', 'A MainOne company and West African data centre. Trobexis chose MDXi to host a deployment for an oil and gas client in Nigeria.'),
]
VALUES = [('Get it right', 'We strive for excellence in every interaction.'), ('Embrace diverse perspectives', 'We seek out and value different viewpoints.'), ('Gather experts', 'We choose team members who add value.'),
          ('Challenge the status quo', 'We stay inquisitive to inspire innovation.'), ('Embody partnership', 'We build partnerships on integrity, respect, fairness and accountability.')]
TEAM = [('Francis Tilsley', 'Chief Executive Officer'), ('Jayson Bagnall', 'CIO and Product Manager'), ('Jonathon Tilsley', 'Director of Strategic Relationships, Head of Sales EMEA and Americas'), ('Brent Mathews', 'Senior Solution Architect'),
        ('Hubert Casse', 'Developer Team Leader'), ('Sarah Harris', 'Senior Business Analyst'), ('JingJing Liu', 'Senior Business Analyst and Consultant, Energy and Resources')]
OFFICES = [('Melbourne', 'Global HQ', 'Trobexis Ltd<br>PO Box 8251, Armadale VIC 3143', 'info@trobexis.com'), ('London', 'Europe', 'United Kingdom', 'london@trobexis.com'),
           ('Houston', 'United States', 'Texas', 'houston@trobexis.com'), ('Anchorage', 'United States', 'Alaska', 'anchorage@trobexis.com')]
ARTICLES = [
 dict(slug='amadeus', img='ops', cat='Technology', date='19 Oct 2020', read='4 min read', author='Jonathon Tilsley', role='Director of Strategic Relationships',
      name='Trobexis and Amadeus: mobilising the workforce across energy, resources and marine',
      excerpt='Shipping and energy companies feel every shift in the market. Here’s what joining workforce logistics to travel technology changes.',
      body='<p>Shipping and energy companies feel the effects of market trends at every scale. When conditions move, the first thing to change is who needs to be where, and when.</p><h2>Two systems, one journey</h2><p>Trobexis links workforce logistics demand to operational execution. Amadeus is a travel technology company founded in 1987 by Air France, Iberia, Lufthansa and SAS, and it works in more than 190 countries. Together they put the travel booking inside the mobilisation, not beside it.</p><ul><li>A travel request covers every leg and every bed</li><li>Compliance is checked before anything is booked</li><li>The traveller gets one itinerary, on their phone</li></ul><blockquote>The right people, in the right place, approved for the job.</blockquote><h2>What it means on the ground</h2><p>Fewer handovers between systems means fewer gaps for a crew change to fall into. Planners see the whole mobilisation before they change it, and travellers know what happens next.</p>'),
 dict(slug='safety-tips', img='worker', cat='Industry', date='5 Oct 2020', read='7 min read', author='Trobexis', role='', name='5 traveller safety tips to keep in mind in high-risk locations',
      excerpt='A follow-up to our earlier post, with tips for keeping travellers safe at each stage of a trip.', body=''),
 dict(slug='before-you-travel', img='camp', cat='Industry', date='2020', read='7 min read', author='Trobexis', role='', name='4 tips to consider before travelling to a high-risk location',
      excerpt='More people now work, live and travel in dangerous places. Four things to settle before anyone leaves.', body=''),
]
EV = [('Thu 07:05', 'Karratha', 'Boarded helicopter, seat 6'), ('Thu 06:50', 'Karratha', 'Safety briefing complete, bag weighed'), ('Thu 05:40', 'Perth', 'Departed on charter, checked in by phone'),
      ('Thu 04:55', 'Perth', 'Collected from home, coach 2'), ('Tue 11:05', 'Head office', 'Travel approved by supervisor'), ('Tue 10:42', 'Head office', 'Medical and tickets validated, 12 of 12'), ('Mon 09:12', 'Head office', 'Requested for the Thursday crew change')]
log = lambda n: '<div class="log">' + ''.join(f'<div class="log_row{" is-now" if i==0 else ""}"><div class="log_mark"></div><div class="log_time">{a}</div><div class="log_place">{b}</div><div class="log_event">{c}</div></div>' for i, (a, b, c) in enumerate(EV[:n])) + '</div>'
CLEAR = f'<div class="journal_block"><div class="platform_card-title">Cleared to travel</div><div class="temp_value">12 of 12</div>{doc("Offshore medical","Valid")}{doc("Safety and survival training","Valid")}{doc("Site induction","Complete")}<div class="temp_note">Checked against site and country rules</div></div>'
ITIN = f'<div class="journal_block"><div class="platform_card-title">Itinerary</div>{doc("Coach from home","04:55")}{doc("Charter to Karratha","05:40")}{doc("Helicopter to deck","07:05")}{doc("Cabin B214","14 nights")}</div>'

# ---------- shared page parts ----------
NAVL = [('Platform', 'platform'), ('Industries', 'industries'), ('Partners', 'partners'), ('Insights', 'insights'), ('About', 'about')]
NAV = f'<nav class="navbar">{logo}<div class="navbar_menu">' + ''.join(f'<a href="#/{k}" class="navbar_link">{t}</a>' for t, k in NAVL) + f'</div><div class="navbar_actions"><a href="#/contact" class="navbar_link is-track">Contact</a>{btn("Book a demo","demo","is-compact")}</div><div class="navbar_burger">{ic("<path d=%sM3 7h14M3 13h14%s/>" % (chr(34),chr(34)),n="Menu")}</div></nav>'
top = f'<div class="page-top">{NAV}</div>'
CTA = f'<section class="section_cta"><div class="cta_panel"><h2 class="heading-h1">Give us a roster.<br><span class="is-muted">We’ll show you the plan.</span></h2><a href="#/demo" class="quote"><div class="quote_field"><span>From</span><b>Perth</b></div><div class="quote_field"><span>To</span><b>Offshore</b></div><div class="quote_field"><span>Crew</span><b>48 people</b></div><div class="quote_field"><span>Swing</span><b>2 weeks on</b></div><span class="button"><span class="button_text">Book a demo</span><span class="button_icon">{ARW}</span></span></a></div></section>'
fc = lambda t, xs: f'<div class="footer_col"><div class="footer_heading">{t}</div>' + ''.join(f'<a href="#/{k}">{n}</a>' for n, k in xs) + '</div>'
FOOT = (f'<footer class="footer"><div class="padding-global"><div class="footer_top"><div class="footer_brand">{logo}<p class="text-regular">Trobexis Ltd<br>PO Box 8251, Armadale VIC 3143<br>info@trobexis.com</p>{chips(["SOC 2","GDPR","ISO 27001"])}</div><div class="footer_cols">'
        + fc('Platform', [('Tour', 'platform'), ('Partners', 'partners'), ('Book a demo', 'demo')]) + fc('Industries', [(x['name'], x['slug']) for x in IND]) + fc('Company', [('About', 'about'), ('Our experts', 'experts'), ('Insights', 'insights'), ('Contact', 'contact')])
        + f'</div></div><div class="footer_sign"><div class="footer_display">Home.</div><div class="footer_receipt"><div class="tracker_id">{REF}</div><span>Door to deck and back again. Signed off in Perth, two weeks later.</span></div></div>'
        + f'<div class="footer_bottom"><span>© 2026 Trobexis Ltd</span><div class="footer_legal"><a href="#/privacy">Privacy policy</a><a href="https://www.linkedin.com/company/trobexis" target="_blank" rel="noopener">LinkedIn</a><a href="#/brand">Brand</a></div><div class="footer_credits"><a href="https://lume.is/" target="_blank" rel="noopener">Site by LUME {OUT}</a></div></div></div></footer>')
END = CTA + FOOT
coverage = sec('coverage', head2('With you,', 'around the globe.', P('Four offices, and support that follows the roster.')) + '<div class="hub_grid">' + ''.join(f'<div class="hub {x}"><div class="hub_top"><div class="hub_name">{n}</div><div class="hub_time">{t}</div></div><div class="hub_code">{c}</div><div class="hub_modes">{m}</div></div>' for c, n, t, m, x in [
    ('Land', 'Ground transport', '01', 'Coaches, light vehicles and heavy equipment pools', ''), ('Air', 'Commercial and charter', '02', 'Check-in, boarding and manifests through airline integration', ''),
    ('Sea', 'Marine transport', '03', 'Crew boats and vessels, validated door to deck', ''), ('Home', 'And back again', '04', 'Every swing closed out when the worker is home', 'is-accent')]) + '</div>')

# ---------- pages ----------
WORDS = 'Trobexis moves people for energy, mining, renewables and marine operators who can’t afford a gap in the roster. You get one platform, one itinerary and |one mobilisation that follows every worker from door to deck, and home again.'
def home():
    w1, w2 = WORDS.split('|'); sp = lambda s, c='': ' '.join(f'<span class="w {c}">{x}</span>' for x in s.split())
    deps = [('Perth', 'North West Shelf', 'PER–KTA', AIR, 'Charter', 'Thu 05:40', 'Thu 08:15', 100), ('Aberdeen', 'North Sea', 'ABZ–NNS', AIR, 'Helicopter', 'Thu 07:30', 'Thu 09:05', 92), ('Brisbane', 'Bowen Basin', 'BNE–MOV', RD, 'Coach', 'Thu 14:00', 'Thu 21:30', 86),
            ('Esbjerg', 'Horns Rev', 'EBJ–HRW', SEA, 'Crew boat', 'Fri 06:15', 'Fri 08:00', 71), ('Houston', 'Gulf Coast', 'HOU–GOM', SEA, 'Vessel', 'Fri 18:00', 'Sat 05:20', 64)]
    dep = lambda d: f'<a href="#/platform" class="departure_row"><div class="departure_route">{d[0]} <span class="departure_to">to</span> {d[1]}</div><div class="departure_codes">{d[2]}</div><div class="departure_mode">{d[3]}<span>{d[4]}</span></div><div class="departure_time">{d[5]}</div><div class="departure_time is-eta">{d[6]}</div><div class="departure_space"><div class="departure_track"><div class="departure_fill" style="width:{d[7]}%"></div></div><span>{d[7]}%</span></div>{ARW}</a>'
    mode = lambda x: f'<a href="#/{x["slug"]}" class="mode-card"><div class="mode-card_img img-{x["img"]}"></div><div class="mode-card_body"><div class="mode-card_copy"><h3 class="heading-h4">{x["name"]}</h3><p class="text-regular">{x["summary"]}</p></div><div class="mode-card_data">{row(*x["facts"][0])}{row(*x["facts"][1])}</div></div></a>'
    arts = ''.join(f'<a href="#/insight" class="news_row"><div class="news_img img-{x["img"]}"></div><div class="news_meta"><span>{x["cat"]}</span><span>{x["date"]}</span></div><h3 class="heading-h4 news_title">{x["name"]}</h3>{ARW}</a>' for x in ARTICLES)
    return f'''
<header class="section_hero"><div class="hero_frame img-hero">{NAV}
<h1 class="heading-hero">Move your<br>workforce<br>forward.</h1><div class="hero_photo img-hero"><div class="hero_fade"></div><div class="hero_fade is-bottom"></div></div>
<div class="hero_bottom"><div class="hero_intro"><p class="text-large">Leave uncertainty behind. One global platform takes every worker from their front door to the deck, and home again.</p><div class="button_group">{btn('Book a demo')}{btn('Tour the platform','platform','is-secondary')}</div></div>
<div class="tracker"><div class="tracker_head"><div class="tracker_id">{REF}</div><div class="tag">In transit</div></div><div class="tracker_route"><div class="tracker_code">Door</div><div class="tracker_line"><div class="tracker_track"><div class="tracker_done"></div></div></div><div class="tracker_code">Deck</div></div><div class="tracker_data"><div class="tracker_cell"><span>Now</span><b>Karratha heliport</b></div><div class="tracker_cell"><span>On deck</span><b>Thu 08:15</b></div><div class="tracker_cell"><span>Cleared</span><b>12 of 12</b></div></div>{bar('tracker_barcode')}</div></div></div></header>
<section class="section_statement"><div class="statement_panel"><p class="statement_text">{(sp(w1)+' '+sp(w2,'is-unread')) if LIVE else w1+'<span class="is-unread">'+w2+'</span>'}</p><div class="statement_code">{bar('statement_barcode')}<div class="statement_digits"><span>MOB</span><span>4471</span><span>0926</span><span>DOOR</span><span>DECK</span></div></div></div></section>
<section class="section_departures"><div class="padding-global"><div class="section_head"><div class="section_title">{lab('Inside TrobexisOne')}{h2('Mobilising this week.','Cleared before they leave.')}</div><div class="section_aside"><p class="text-regular">Every crew change with its route, its mode and how many travellers have passed their checks. Sample data, shown as planners see it.</p>{link('Tour the platform','platform')}</div></div>
<div class="departures_table"><div class="departure_head"><span>Crew change</span><span>Route</span><span>Mode</span><span>Departs</span><span>On site</span><span>Cleared to travel</span></div>{''.join(dep(d) for d in deps)}</div></div></section>
<section class="section_modes"><div class="padding-global"><div class="modes_component"><div class="modes_sticky"><div class="section_title">{lab('Industries')}{h2('Any industry.','Same platform.')}</div><p class="text-regular modes_text">A door-to-deck SaaS solution, with an offering shaped for each sector. The roster changes. The source of truth doesn’t.</p><div class="modes_list">{''.join(f'<div class="modes_item{" is-active" if i==0 else ""}">{"<div class=%smodes_marker%s></div>" % (chr(34),chr(34)) if i==0 else ""}{x["name"]}</div>' for i,x in enumerate(IND))}</div></div>
<div class="modes_cards">{''.join(mode(x) for x in IND)}</div></div></div></section>
<section class="section_platform"><div class="padding-global"><div class="section_head"><div class="section_title">{lab('Platform')}{h2('Every worker,','on one screen.')}</div><div class="section_aside"><p class="text-regular">Managing a people supply chain across silos means limited visibility, stress and risk. TrobexisOne puts planning, compliance, travel and POB in one place.</p>{link('Tour the platform','platform')}</div></div>
<div class="platform_panel" aria-hidden="true"><div class="platform_bar"><div class="platform_live"><div class="platform_dot"></div><span>214 people moving</span></div><div class="platform_filters"><span class="filter is-active">All</span><span class="filter">Land</span><span class="filter">Air</span><span class="filter">Sea</span><span class="filter">Home</span></div></div><div class="platform_stage">{MAP}
<div class="platform_card is-list"><div class="platform_card-title">Following</div><div class="ship_row"><b>{REF}</b><span>Cleared</span></div><div class="ship_row"><b>MOB 4468-1180</b><span class="is-watch">Medical expiring</span></div><div class="ship_row"><b>MOB 4465-0317</b><span>Cleared</span></div></div>
<div class="platform_card is-temp"><div class="platform_card-title">Personnel on board</div><div class="temp_value">142 POB</div><div class="pob"><div class="pob_fill"></div></div><div class="temp_note">142 of 160 beds, all assigned a muster station</div></div></div></div></div></section>
<section class="section_record"><div class="padding-global"><div class="section_title">{h2('Built for the hard places.','And the long way home.')}</div><div class="record_grid"><div class="record_tile is-wide"><div class="record_top"><div class="record_label">Door-to-deck support, wherever the roster runs</div><div class="record_number">24/7</div></div><div class="modes4"><span>Land</span><span>Air</span><span>Sea</span><span class="is-on">Home</span></div></div><div class="record_tile is-inverse"><div class="record_number">1</div><div class="record_label">Itinerary for each worker, covering flights, transfers, vessels and a bed</div></div><div class="record_tile is-image img-camp"></div><div class="record_tile is-wide is-row"><div class="record_cell"><div class="record_number">4</div><div class="record_label">Industries with their own offering: energy, mining, renewables and marine</div></div><div class="record_cell"><div class="record_number">3</div><div class="record_label">Standards on the badge: SOC 2, GDPR and ISO 27001</div></div></div></div></div></section>
<section class="section_case"><div class="padding-global"><div class="case_component"><div class="case_img img-worker"></div><div class="case_body">{lab('Partners')}<h2 class="heading-h3 case_quote">Trobexis breaks down silos by creating partnerships and integrating solutions.</h2><div class="case_foot"><div class="case_data">{''.join(row(a,b) for a,b,c in PARTNERS)}</div>{btn('Meet our partners','partners','is-secondary')}</div></div></div></div></section>
<section class="section_news"><div class="padding-global"><div class="section_head"><div class="section_title">{h2('From the field.','Insights and news.')}</div><div class="section_aside">{link('All insights','insights')}</div></div><div class="news_list">{arts}</div></div></section>''' + END

def industries():
    sc = lambda x, c='': f'<a href="#/{x["slug"]}" class="service-card {c}">{im(x["img"],"service-card_img")}<div class="service-card_body"><h3 class="heading-h4">{x["name"]}</h3>{P(x["summary"])}</div></a>'
    pr = lambda t, p: f'<div class="promise_item"><h3 class="heading-h4">{t}</h3>{P(p)}</div>'
    return (top + sec('page-head', f'<div class="split-head">{H("Four industries.","One way to move people.")}<div class="split-head_aside">{P("A door-to-deck SaaS solution with an offering shaped for each sector, because a mine site and a drill ship don’t run the same roster.","text-large")}</div></div>', 'is-short')
            + sec('service-list', '<div class="service_grid">' + ''.join(sc(x, 'is-wide') for x in IND) + '</div>')
            + sec('promise', '<div class="section_head"><div class="section_title">' + h2('Whatever the industry,', 'you get these three.') + '</div></div><div class="promise_grid">' + pr('One source of truth', 'Staff, contractors, suppliers and medical services all work from the same mobilisation.') + pr('One itinerary', 'Every leg and every bed in one place, step by step on the traveller’s phone.') + pr('One platform', 'Planning, compliance, travel, POB and reporting, without the silos between them.') + '</div>') + END)

def industry(k):
    x = INDS[k]; spec = lambda b, a: f'<div class="spec_cell"><div class="spec_value">{b}</div><div class="spec_label">{a}</div></div>'
    st = [('Mon 09:12', 'Requested', 'A supervisor books the crew change. Flights, transfers and beds go in as one request.'), ('Tue 10:42', 'Cleared', 'Medicals, tickets and inductions are checked against site rules before anything is booked.'),
          ('Thu 05:40', 'Travelling', f'One itinerary on each phone, from the front door to {x["hub"]}.'), ('Thu 08:15', x['last'], f'POB is updated on arrival at {x["site"]}, with a bed and a muster station assigned.'), ('Two weeks on', 'Home', 'The swing is closed out and costed the day it ends.')]
    return (top + f'<header class="section_service-hero"><div class="service-hero"><div class="service-hero_body">{lab("Industry · "+x["name"])}<div class="service-hero_copy">{H(*x["h"],"h1","heading-h1 is-tight")}{P(x["intro"],"text-large")}<div class="button_group">{btn("Book a demo")}{btn("Tour the platform","platform","is-secondary is-line")}</div></div></div>{im(x["img"],"service-hero_img")}</div></header>'
            + sec('spec', '<div class="spec_grid">' + spec(*x['first']) + ''.join(spec(*s) for s in SHARED) + '</div>')
            + sec('story', f'<div class="story">{h2(*x["lead"])}<div class="years"><p class="text-large story_lead">{x["about"]}</p>' + ''.join(f'<div class="year_row"><div class="year">0{i+1}</div><h3 class="heading-h4">{a}</h3>{P(b)}</div>' for i, (a, b) in enumerate(x['pillars'])) + '</div></div>', 'is-white')
            + sec('steps', head2('Five handovers.', 'One mobilisation.', P('An example crew change, start to finish. Sample data.')) + '<div class="steps">' + ''.join(f'<div class="step"><div class="step_bar{"" if i<4 else " is-last"}"></div><div class="step_time">{a}</div><h3 class="heading-h4">{b}</h3>{P(c)}</div>' for i, (a, b, c) in enumerate(st)) + '</div>')
            + sec('next', f'<div class="other">{h2("Other industries.")}<div class="other_list">' + ''.join(f'<a href="#/{o["slug"]}" class="job_row"><div class="departure_route">{o["name"]}</div><div class="job_place">{o["summary"]}</div>{ARW}</a>' for o in IND if o is not x) + '</div></div>') + END)

def platform():
    rule = lambda a, b: f'<div class="rule"><div class="rule_if">{a}</div><div class="rule_then">{b}</div></div>'
    code = ['# reads from', 'erp       profiles, cost centres', 'airlines  check-in, boarding', 'fleet     ground and marine', 'tracking  location, POB, muster', 'response  emergency, duty of care']
    cd = '<div class="code">' + ''.join(f'<div class="code_line{" is-lead" if i==0 else ""}">{l.replace(" ",chr(160))}</div>' for i, l in enumerate(code)) + '</div>'
    return (top + f'<header class="section_platform-hero"><div class="padding-global"><div class="platform-hero_copy">{H("One platform.","Every movement.")}{P("TrobexisOne links workforce logistics demand to operational execution. Plan it, clear it, move it and report on it without leaving the screen.","text-large")}<div class="button_group">{btn("Book a demo")}{btn("Meet our partners","partners","is-secondary")}</div></div><div class="journal" aria-hidden="true"><div class="platform_bar"><div class="platform_live"><div class="tracker_id">{REF}</div><div class="tag">In transit</div></div><div class="platform_filters"><span class="filter is-active">Timeline</span><span class="filter">Itinerary</span><span class="filter">Documents</span></div></div><div class="journal_body">{log(7)}<div class="journal_side">{CLEAR}{ITIN}</div></div></div></div></header>'
            + sec('features', head2('Built by people', 'who’ve run the logistics.') + f'<div class="feature_grid"><div class="feature is-wide"><div class="feature_copy"><h3 class="heading-h4">Clear before you book</h3>{P("Set the rule once. If a ticket or a medical lapses, the trip stops and the right person hears about it.")}</div><div class="rules">{rule("Medical expires in 14 days","Email the supervisor")}{rule("Site induction missing","Hold the booking")}{rule("Flight delayed","Rebook the transfer")}</div></div><div class="feature is-accent"><div class="feature_stat"><div class="record_number">1</div></div><div class="feature_copy"><h3 class="heading-h4">Itinerary per worker</h3>{P("Flights, transfers, vessels and a bed, step by step on their phone.")}</div></div><div class="feature"><div class="feature_docs">{doc("Offshore medical","Valid")}{doc("Safety training","Valid")}{doc("Site induction","Due in 9 days","is-watch")}</div><div class="feature_copy"><h3 class="heading-h4">Tickets that track themselves</h3>{P("Certificates sit against the job title, the site and the country.")}</div></div><div class="feature is-wide is-inverse"><div class="feature_copy"><h3 class="heading-h4">Bring your own systems</h3>{P("Trobexis reads from the tools you already run, so nobody types a manifest twice.")}</div>{cd}</div></div>')
            + f'' + sec('story', f'<div class="story">{h2("Seven modules.","No silos.")}<div class="years">' + ''.join(f'<div class="year_row"><div class="year">0{i+1}</div><h3 class="heading-h4">{a}</h3><div class="year_body">{P(b)}{chips(c)}</div></div>' for i, (a, b, c) in enumerate(MODULES)) + '</div></div>', 'is-white') + coverage + END)

def partners():
    return (top + sec('page-head', f'<div class="split-head">{H("Break down","silos, together.","h1","heading-hero")}<div class="split-head_aside">{P("Trobexis partners with organisations around the world to offer end-to-end logistics technology, safety and security as one digitally integrated service.","text-large")}</div></div>', 'is-short')
            + f'<section class="section_case-image"><div class="case-image img-ship"></div></section>'
            + sec('story', f'<div class="story">{h2("Meet our","partners.")}<div class="years">' + ''.join(f'<div class="year_row is-partner"><div class="year">{a}</div><h3 class="heading-h4">{b}</h3>{P(c)}</div>' for a, b, c in PARTNERS) + '</div></div>')
            + sec('signup', f'<div class="signup"><div class="signup_copy">{H("Become a Trobexis partner.","","h2","heading-h3")}{P("Could a long-standing silo come down if our systems talked? Tell us what you do and we’ll find the join.")}</div><div class="signup_form">{btn("Become a partner","contact")}{btn("About Trobexis","about","is-secondary")}</div></div>') + FOOT)

def team_grid():
    ini = lambda n: ''.join(w[0] for w in n.split())[:2].upper()
    return '<div class="team_grid">' + ''.join(f'<div class="badge"><div class="badge_photo"><div class="badge_initials">{ini(n)}</div></div><div class="badge_body"><div class="badge_name">{n}</div><div class="badge_role">{r}</div></div><div class="badge_foot">{bar("badge_code","TX"+ini(n)+f"{i+1:03d}")}<div class="badge_shift">Trobexis</div></div></div>' for i, (n, r) in enumerate(TEAM)) + '</div>'
def about():
    return (top + sec('company-head', H('We bring order, simplicity and transparency to workforce logistics.', '', 'h1', 'heading-h1 company_statement'))
            + f'<section class="section_case-image"><div class="case-image img-worker"></div></section>'
            + sec('story', f'<div class="story">{h2("Our mission","and purpose.")}<div class="years"><p class="text-large story_lead">Trobexis is a global logistics platform for workforce planning, built to give you an end-to-end process for moving your people. We define solutions for resilience and security, and we hold ourselves to five values.</p>' + ''.join(f'<div class="year_row"><div class="year">0{i+1}</div><h3 class="heading-h4">{a}</h3>{P(b)}</div>' for i, (a, b) in enumerate(VALUES)) + '</div></div>')
            + sec('team', head2('Our experts.', 'Supply chain, travel and technology.', link('Meet our experts', 'experts')) + team_grid(), 'is-white') + coverage + END)
def experts():
    return (top + sec('page-head', f'<div class="split-head">{H("Meet our","experts.")}<div class="split-head_aside">{P("People management and logistics experts, available for media requests, speaking engagements, panels and consulting.","text-large")}</div></div>', 'is-short')
            + sec('team', team_grid(), 'is-white is-flush')
            + sec('signup', f'<div class="signup"><div class="signup_copy">{H("Connect with our experts.","","h2","heading-h3")}{P("Need a speaker, a panellist or a second opinion on a mobilisation? Get in touch.")}</div><div class="signup_form">{btn("Contact us","contact")}</div></div>') + FOOT)

def fld(label, n, val, kind='text', opts=None):
    if not LIVE: return f'<div class="field"><div class="field_label">{label}</div><div class="field_input{" is-area" if kind=="area" else ""}">{val or (opts[0] if opts else "")}</div></div>'
    a = f'id="{n}" name="{label}" class="field_input{" is-area" if kind=="area" else ""}"'
    i = f'<textarea {a} placeholder="{val}"></textarea>' if kind == 'area' else f'<select {a}>' + ''.join(f'<option>{o}</option>' for o in opts) + '</select>' if kind == 'select' else f'<input {a} type="{kind}" placeholder="{val}">'
    return f'<div class="field"><label class="field_label" for="{n}">{label}</label>{i}</div>'
arow = lambda xs: '<div class="news_list">' + ''.join(f'<a href="#/insight" class="news_row">{im(x["img"],"news_img")}<div class="news_meta"><span>{x["cat"]}</span><span>{x["date"]}</span></div><h3 class="heading-h4 news_title">{x["name"]}</h3>{ARW}</a>' for x in xs) + '</div>'
def insights():
    L = ARTICLES[0]
    return (top + sec('page-head', H('From the field.', '', 'h1', 'heading-hero'), 'is-short')
            + f'<section class="section_lead"><div class="padding-global"><a href="#/insight" class="lead">{im(L["img"],"lead_img")}<div class="lead_body"><div class="lead_meta"><span>{L["cat"]}</span><span>{L["date"]}</span></div><h2 class="heading-h3">{L["name"]}</h2>{P(L["excerpt"])}<div class="lead_foot"><div class="text-link">Read the article {ARW}</div></div></div></a></div></section>'
            + sec('article-list', arow(ARTICLES[1:]))
            + sec('signup', f'<div class="signup"><div class="signup_copy">{H("Get Trobexis insights.","","h2","heading-h3")}{P("The latest in logistics technology and company news. Unsubscribe whenever you like.")}</div>{form("signup_form","Insights Signup",fld("Work email","signup-email","you@company.com","email")+sbtn("Subscribe"))}</div>') + FOOT)
def rich(h):
    h = h.replace('<h2>', '<h2 class="heading-h4">').replace('<ul>', '<ul class="rt_list">').replace('<blockquote>', '<blockquote class="rt_quote">')
    return '<div class="text-rich-text">' + re.sub(r'<li>(.*?)</li>', r'<li><div class="li_mark"></div><div>\1</div></li>', h) + '</div>'
def insight():
    L = ARTICLES[0]; body = rich(L['body']).replace('<p>', '<p class="rt_lead">', 1)
    return (top + sec('article-head', f'<div class="article-head"><div class="lead_meta"><span>{L["cat"]}</span><span>{L["date"]}</span><span>{L["read"]}</span></div>{H(L["name"],"","h1","heading-h2")}</div>')
            + f'<section class="section_article-image"><div class="padding-global"><div class="article_img img-{L["img"]}"></div></div></section>'
            + sec('article-body', f'<div class="article-body">{body}<div class="author"><div class="author_mark">JT</div><div class="case_person"><b>{L["author"]}</b><span>{L["role"]}</span></div></div></div>')
            + sec('related', head2('Keep reading.', 'More from the field.', link('All insights', 'insights')) + arow(ARTICLES[1:]), 'is-white') + FOOT)
def contact():
    body = f'<div class="form_row">{fld("Name","name","Your full name")}{fld("Work email","email","you@company.com","email")}</div><div class="form_row">{fld("Company","company","Where you work")}{fld("Industry","industry","","select",["Energy","Mining","Renewables","Marine","Something else"])}</div>{fld("Message","message","Tell us about your roster, your sites and what’s not working.","area")}<div class="form_foot">{sbtn("Send message")}<p class="form_note">Media, speaking and partner enquiries welcome.</p></div>'
    of = lambda a, b, c, d: f'<div class="office"><div class="office_city">{a}</div><div class="office_time">{b}</div><p class="text-regular">{c}</p><a class="office_phone" href="mailto:{d}">{d}</a></div>'
    return (top + f'<section class="section_contact"><div class="padding-global"><div class="contact"><div class="contact_side"><div class="contact_copy">{H("Talk to","Trobexis.")}{P("One global platform linking workforce logistics demand to operational execution. Tell us what you’re moving and we’ll take it from there.","text-large")}</div><div class="contact_lines">{row("Email","info@trobexis.com")}{row("Global HQ","Melbourne, Australia")}{row("Also in","London, Houston, Anchorage")}</div></div>{form("form","Contact",body)}</div></div></section>'
            + sec('offices', head2('Four offices.', 'One platform.') + '<div class="office_grid">' + ''.join(of(*o) for o in OFFICES) + '</div>', 'is-white') + FOOT)
def demo():
    return (top + f'<section class="section_track"><div class="track_panel">{H("See it move.","","h1","heading-hero")}{form("track_bar","Book A Demo",('<input class="track_input" id="demo-email" name="Work email" type="email" aria-label="Work email" placeholder="you@company.com">' if LIVE else '<div class="track_input">you@company.com</div>')+sbtn("Book a demo"))}{bar("statement_barcode")}</div></section>'
            + sec('result', f'<div class="result-head">{h2("What you’ll see:","one worker, door to deck.")}<div class="tracker_data"><div class="tracker_cell"><span>From</span><b>Perth</b></div><div class="tracker_cell"><span>To</span><b>Offshore, North West Shelf</b></div><div class="tracker_cell"><span>On deck</span><b>Thu 08:15</b></div></div></div><div class="result-grid" aria-hidden="true"><div class="result_main">{log(7)}</div><div class="result_side">{CLEAR}<div class="journal_block is-accent"><div class="platform_card-title">Sample data</div><div class="handler">{REF}</div><div class="handler_line">A made-up mobilisation, shown the way planners and travellers see it.</div></div></div></div>') + FOOT)
def e404():
    return top + f'<section class="section_lost"><div class="lost"><div class="lost_copy">{H("Lost in","transit.","h1","heading-hero")}{P("This page missed its connection. Your crew, on the other hand, is fine.","text-large")}<div class="button_group">{btn("Back to home","home")}{btn("Book a demo","demo","is-secondary")}</div></div><div class="lost_code">' + ''.join(f'<div class="lost_bar" style="width:{w}px;height:{h}px;margin-top:{m}px"></div>' for w, h, m in [(28,300,0),(10,300,24),(10,300,0),(42,300,60),(18,300,10),(10,300,110),(28,300,40),(42,300,150),(10,300,70),(18,300,190),(28,300,120),(10,300,230),(42,300,170),(10,300,260),(18,300,210)]) + '</div></div></section>' + FOOT
def privacy():
    return top + f'<section class="section_utility"><div class="padding-global"><div class="utility_head">{H("Privacy policy")}{P("The current policy carries over unchanged from gettrobexis.com. It isn’t rewritten in this prototype.","text-large")}</div></div></section>' + FOOT

def brand():
    sw = lambda n, h, t='', dark=0: f'<div class="sw" style="background:{h};color:{"#fff" if dark else INK}"><b>{n}</b><span>{h}</span><em>{t}</em></div>'
    lock = lambda bg, tile, line, dot, txt: f'<div class="lock" style="background:{bg};color:{txt}">{mark(56,tile,line,dot)}<span class="lock_text">Trobexis</span></div>'
    return ((top if LIVE else '') + sec('page-head', f'<div class="split-head">{H("Trobexis,","sharpened.")}<div class="split-head_aside">{P("An evolution, not a new brand. The blue and the amber stay. The cloud and plane become one arc from door to deck.","text-large")}</div></div>', 'is-short')
            + sec('brand', '<div class="brand_grid">'
                  + f'<div class="brand_tile is-wide"><div class="brand_cap">Mark</div><div class="mark_big">{mark(220)}</div><p class="text-regular">The old mark was a plane inside a cloud. The new one keeps the dome of the cloud and the line of flight, and says what Trobexis does: a journey that starts at a front door and ends, in amber, where the worker needs to be.</p></div>'
                  + f'<div class="brand_tile"><div class="brand_cap">Small sizes</div><div class="fav_row">{mark(64)}{mark(32)}{mark(16,r=6)}</div><p class="text-regular">Favicon and app icon. Holds at 16px.</p></div>'
                  + f'<div class="brand_tile is-wide"><div class="brand_cap">Lockups</div><div class="lock_grid">{lock("#fff","#004E89","#fff",HV,INK)}{lock(INK,"","#fff",HV,"#fff")}{lock("#004E89","","#fff",HV,"#fff")}{lock(HV,"",INK,INK,INK)}</div></div>'
                  + f'<div class="brand_tile"><div class="brand_cap">Type</div><div class="type_big">Aa</div><p class="text-regular"><b>Funnel Display</b> for headings, <b>Funnel Sans</b> for text and <b>Geist Mono</b> for references and times. They replace Barlow.</p></div>'
                  + f'<div class="brand_tile is-full"><div class="brand_cap">Colour</div><div class="sw_grid">{sw("Deck navy",INK,"Text, inverse panels",1)}{sw("Trobexis blue","#004E89","Mark, kept from today",1)}{sw("Beacon amber",HV,"The one loud colour, kept from today")}{sw("Amber deep","#E89C00","Markers and fills")}{sw("Steel","#586B84","Quiet text",1)}{sw("Line","#C9D4E0","Rules")}{sw("Fog","#EDF1F5","Page")}{sw("White","#FFFFFF","Cards")}</div></div>'
                  + f'<div class="brand_tile is-full"><div class="brand_cap">Photography</div><div class="ph_grid">{im("hero","ph")}{im("energy","ph")}{im("mining","ph")}{im("wind","ph")}{im("boat","ph")}{im("camp","ph")}</div><p class="text-regular">Pale, quiet and real places, with amber as the only colour in frame. These are AI-generated stand-ins for the direction. Trobexis’ own site and crew photography should replace them.</p></div>'
                  + '</div>') + (FOOT if LIVE else ''))

PAGES = [('home', 'Home', home), ('platform', 'Platform tour', platform), ('industries', 'Industries', industries)] + [(x['slug'], x['name'], (lambda k: lambda: industry(k))(x['slug'])) for x in IND] + [
    ('partners', 'Partners', partners), ('about', 'About', about), ('experts', 'Our experts', experts), ('insights', 'Insights', insights), ('insight', 'Insight', insight), ('contact', 'Contact', contact), ('demo', 'Book a demo', demo), ('privacy', 'Privacy policy', privacy), ('brand', 'Brand', brand), ('404', 'Page not found', e404)]
MENU = f'<div class="menu"><div class="menu_top">{logo}<div class="navbar_burger">{ic("<path d=%sM5 5 15 15M15 5 5 15%s/>" % (chr(34),chr(34)),n="Close")}</div></div><div class="menu_links">' + ''.join(f'<a href="#/{k}" class="menu_link">{t}</a>' for t, k in NAVL + [('Contact', 'contact')]) + f'</div><div class="menu_foot">{btn("Book a demo")}{btn("Tour the platform","platform","is-secondary")}</div></div>'


# ---------- static frames for Figma ----------
FRAMES = [('home', 'Home', 'Core pages'), ('platform', 'Platform', 'Core pages'), ('industries', 'Industries', 'Core pages'), ('partners', 'Partners', 'Core pages'), ('about', 'About', 'Core pages'), ('experts', 'Our Experts', 'Core pages'),
          ('insights', 'Insights', 'Core pages'), ('contact', 'Contact', 'Core pages'), ('demo', 'Book a Demo', 'Core pages'), ('energy', 'Industry (CMS template)', 'CMS templates'), ('insight', 'Insight (CMS template)', 'CMS templates'),
          ('404', '404', 'Utility pages'), ('privacy', 'Privacy Policy', 'Utility pages')]
T_ = 'Plain text'
CMS = {
 'Industries': ('/industry/[slug]', 'Industry template, Home, Industries, footer', len(IND), [('Name', T_), ('Slug', 'Slug'), ('Order', 'Number'), ('Summary', T_), ('Image', 'Image'), ('Heading', T_), ('Heading muted', T_), ('Intro', T_), ('Fact 1 to 2 label', T_), ('Fact 1 to 2 value', T_), ('Stat value', T_), ('Stat label', T_), ('Lead heading', T_), ('Lead heading muted', T_), ('About', T_), ('Pillar 1 to 6 title', T_), ('Pillar 1 to 6 text', T_), ('Arrival place', T_), ('Arrival label', T_), ('Other industries', 'Multi-reference to Industries'), ('Meta description', T_)]),
 'Insights': ('/insight/[slug]', 'Insight template, Home, Insights', len(ARTICLES), [('Name', T_), ('Slug', 'Slug'), ('Category', 'Option'), ('Publish date', 'Date'), ('Read time', T_), ('Excerpt', T_), ('Image', 'Image'), ('Author', 'Reference to Team'), ('Body', 'Rich text'), ('Featured', 'Switch'), ('Related', 'Multi-reference to Insights'), ('Meta description', T_)]),
 'Team': ('No page', 'About, Our Experts, Insight', len(TEAM), [('Name', T_), ('Slug', 'Slug'), ('Role', T_), ('Initials', T_), ('Portrait', 'Image, optional'), ('LinkedIn', 'Link'), ('Order', 'Number')]),
 'Partners': ('No page', 'Partners, Home', len(PARTNERS), [('Name', T_), ('Slug', 'Slug'), ('Category', T_), ('Description', T_), ('Website', 'Link'), ('Order', 'Number')]),
 'Offices': ('No page', 'Contact', len(OFFICES), [('Name', T_), ('Slug', 'Slug'), ('Region', T_), ('Address', T_), ('Email', 'Email'), ('Order', 'Number')]),
 'Modules': ('No page', 'Platform', len(MODULES), [('Name', T_), ('Slug', 'Slug'), ('Order', 'Number'), ('Description', T_), ('Feature 1 to 6', T_)]),
}
def cms(): return '<div class="spec-sheet"><h2 class="heading-h2">CMS Collections</h2><div class="cms_grid">' + ''.join(f'<div class="cms"><div class="cms_head"><h3 class="heading-h4">{n}</h3><div class="cms_route">{r}</div><div class="cms_tpl">Used on: {u}. {c} items, {len(f)} fields.</div></div>' + ''.join(f'<div class="cms_row"><b>{a}</b><span>{b}</span></div>' for a, b in f) + '</div>' for n, (r, u, c, f) in CMS.items()) + '</div></div>'
def cover(): return f'<div class="cover"><div class="cover_top">{logo}<div class="tracker_id">Website and brand by LUME</div></div><div class="cover_title">Trobexis</div>{bar("cover_code")}</div>'
def og(): return f'<div class="og">{logo}<div class="og_title">Move your workforce forward.</div><div class="og_foot">{bar("og_code")}<div class="tracker_id">Workforce logistics, door to deck</div></div></div>'
EXTRA = [('Mobile Menu', 'comp', 390, lambda: MENU), ('Brand', 'start', 1440, brand), ('CMS Collections', 'start', 1440, cms), ('Cover', 'start', 1920, cover), ('og_image — Card', 'start', 1200, og),
         ('favicon — 32', 'start', 32, lambda: f'<div class="fav">{mark(32)}</div>'), ('webclip — 256', 'start', 256, lambda: f'<div class="clip">{mark(256, "", "#fff", HV)}</div>')]
def frames_html():
    global LIVE
    LIVE = 0; fn = {k: f for k, t, f in PAGES}; fr = []
    for k, t, sct in FRAMES:
        fr.append(f'<div class="frame" data-name="{t} - Desktop 1440" data-to="{sct}" style="width:1440px">{fn[k]()}</div>')
        if sct != 'Utility pages': fr.append(f'<div class="frame" data-name="{t} - Mobile 390" data-to="{sct}" style="width:390px">{fn[k]()}</div>')
    for n, to, w, f in EXTRA: fr.append(f'<div class="frame" data-name="{n}" data-to="{to}" style="width:{w}px">{f()}</div>')
    LIVE = 1
    css = open('style.css').read() + open('pages.css').read() + open('trobexis.css').read()
    imgs = ''.join(f".img-{k}{{background-image:url(data:image/webp;base64,{b64(PH+k+'.webp')})}}" for k in KEYS)
    h = f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Trobexis frames</title><style>{font}{css}{imgs}.clip{{background:#004E89}}body{{background:#888}}.frame{{margin-bottom:40px}}</style></head><body>' + ''.join(fr) + '</body></html>'
    open('figma/frames.html', 'w').write(h.replace('#0F1416', INK).replace('#D6FF3D', HV)); print(len(fr), 'frames')

if __name__ == '__main__':
    css = open('style.css').read() + open('pages.css').read() + open('live.css').read() + open('trobexis.css').read()
    imgs = ''.join(f".img-{k}{{background-image:url(data:image/webp;base64,{b64(PH+k+'.webp')})}}" for k in KEYS)
    pages = ''.join(f'<main class="page" data-page="{k}" data-title="{t}" hidden>{f()}</main>' for k, t, f in PAGES)
    html = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Trobexis</title>'
            f'<link rel="icon" href="data:image/svg+xml;base64,{base64.b64encode(mark().replace("<svg","<svg xmlns=%shttp://www.w3.org/2000/svg%s" % (chr(34),chr(34))).encode()).decode()}">'
            f'<style>{font}{css}{imgs}</style></head><body class="is-live"><div class="frame">{pages}<div class="menu-layer" hidden>{MENU}</div></div><script>{open("trobexis.js").read()}</script></body></html>')
    html = html.replace('#0F1416', INK).replace('#D6FF3D', HV)
    open('../trobexis-prototype.html', 'w').write(html)
    print(len(PAGES), 'pages', len(html) // 1024, 'KB')
    frames_html()

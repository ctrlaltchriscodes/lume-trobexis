# Builds the Figma plugin from frames.html. Run from builder/: python3 figma/make.py
import json, io, base64, os, re, sys
from PIL import Image
from playwright.sync_api import sync_playwright
D = os.path.dirname(os.path.abspath(__file__)); VER = '1.0'
SWAP = {'#0F1416': '#001632', '#CFD6D9': '#C9D4E0', '#E1E7E9': '#DEE6EE', '#EEF1F2': '#EDF1F5', '#525D62': '#44566E', '#D6FF3D': '#FFB607', '#E4E7E9': '#E2E7EC', '#C3CCD0': '#BDCAD8'}
def swap(s):
    for a, b in SWAP.items(): s = s.replace(a, b)
    return s

# ---------- tokens ----------
PRIM = [('Neutral/100', '#FFFFFF'), ('Neutral/200', '#EDF1F5'), ('Neutral/300', '#E2E7EC'), ('Neutral/400', '#DEE6EE'), ('Neutral/500', '#C9D4E0'), ('Neutral/600', '#BDCAD8'), ('Neutral/700', '#9DAEC2'),
        ('Ink/500', '#586B84'), ('Ink/600', '#44566E'), ('Ink/800', '#0B2745'), ('Ink/900', '#001632'), ('Blue/700', '#004E89'),
        ('Amber/500', '#FFB607'), ('Amber/600', '#E89C00'), ('Amber/700', '#8F5400'), ('Amber/800', '#6B4500'), ('Green/700', '#157347'), ('Red/700', '#B3261E')]
F, T, B = ['FRAME_FILL', 'SHAPE_FILL'], ['TEXT_FILL', 'SHAPE_FILL', 'STROKE_COLOR'], ['STROKE_COLOR']
COLOR = [('Background/Primary', 'Neutral/200', F), ('Background/Surface', 'Neutral/100', F), ('Background/Alternate', 'Neutral/400', F), ('Background/Studio', 'Neutral/300', F), ('Background/Inverse', 'Ink/900', F), ('Background/Inverse Raised', 'Ink/800', F),
         ('Background/Track', 'Neutral/500', F), ('Background/Map Dot', 'Neutral/600', F), ('Background/Brand', 'Blue/700', F),
         ('Text/Primary', 'Ink/900', T), ('Text/Secondary', 'Ink/600', T), ('Text/Tertiary', 'Ink/500', T), ('Text/Inverse', 'Neutral/200', T), ('Text/Inverse Muted', 'Neutral/700', T), ('Text/On Brand', 'Neutral/100', T),
         ('Text/On Time', 'Green/700', T), ('Text/Watch', 'Amber/700', T), ('Text/Error', 'Red/700', T),
         ('Border/Primary', 'Neutral/500', B), ('Border/Secondary', 'Neutral/600', B), ('Border/Strong', 'Ink/900', B), ('Border/Field', 'Ink/500', B), ('Border/Error', 'Red/700', B)]
MODES = {'beacon': ('Beacon', 'Amber')}
ACCENT = [('Accent/Main', '500'), ('Accent/Deep', '600'), ('Accent/Muted Text', '800')]
SPACE = [('Spacing/None', 0), ('Spacing/Tiny', 4), ('Spacing/Tiny Plus', 6), ('Spacing/XX Small', 8), ('Spacing/XX Small Plus', 10), ('Spacing/X Small', 12), ('Spacing/X Small Plus', 14), ('Spacing/Small', 16), ('Spacing/Small Plus', 20), ('Spacing/Medium', 24), ('Spacing/Medium Plus', 28),
         ('Spacing/Large', 32), ('Spacing/Large Plus', 36), ('Spacing/X Large', 48), ('Spacing/X Large Plus', 56), ('Spacing/XX Large', 64), ('Spacing/XX Large Plus', 80), ('Spacing/Huge', 96), ('Spacing/Huge Plus', 120), ('Padding/Global', 40), ('Padding/Section Small', 104), ('Padding/Section Medium', 112), ('Padding/Section Large', 136)]
RAD = [('Radius/None', 0), ('Radius/Tiny', 2), ('Radius/Small', 4), ('Radius/Medium', 8), ('Radius/Large', 16)]
FD, FS, GM = 'Funnel Display', 'Funnel Sans', 'Geist Mono'
TS = [['Display', FD, 400, 330, 310, -16], ['Display/Type', FD, 400, 200, 180, -8], ['Heading/Stat', FD, 400, 120, 108, -5], ['Heading/Hero', FD, 400, 116, 108, -4.6], ['Heading/H1', FD, 400, 88, 88, -3], ['Heading/H1 Tight', FD, 400, 72, 74, -2.4], ['Heading/Statement', FD, 400, 64, 74, -1.9], ['Heading/H2', FD, 400, 60, 62, -1.8],
      ['Heading/Case Quote', FD, 400, 48, 54, -1.2], ['Heading/Menu', FD, 400, 46, 52, -1.2], ['Heading/H3', FD, 400, 40, 46, -.8], ['Heading/Data', FD, 400, 40, 44, -.8], ['Heading/Lockup', FD, 500, 40, 44, -.9], ['Heading/Quote', FD, 400, 30, 36, -.4], ['Heading/Lane', FD, 400, 28, 34, -.5], ['Heading/H4', FD, 500, 26, 32, -.3], ['Heading/H5', FD, 500, 22, 28, -.3], ['Heading/Logo', FD, 500, 22, 28, -.4],
      ['Text/Rich Lead', FS, 400, 24, 36, 0], ['Text/Large', FS, 400, 20, 30, 0], ['Text/Large Medium', FS, 500, 20, 28, 0], ['Text/Rich', FS, 400, 18, 30, 0], ['Text/Medium', FS, 400, 18, 26, 0], ['Text/Medium Strong', FS, 500, 18, 26, 0], ['Text/List', FS, 400, 17, 24, 0], ['Text/List Active', FS, 500, 17, 24, 0],
      ['Text/Regular', FS, 400, 16, 24, 0], ['Text/Regular Medium', FS, 500, 16, 24, 0], ['Text/Button', FS, 500, 15, 20, 0], ['Text/Detail', FS, 400, 15, 22, 0], ['Text/Detail Medium', FS, 500, 15, 22, 0], ['Text/Small', FS, 400, 14, 20, 0], ['Text/Small Medium', FS, 500, 14, 20, 0], ['Text/Tiny', FS, 400, 13, 18, 0], ['Text/Tiny Medium', FS, 500, 13, 18, 0],
      ['Label/Code', GM, 500, 14, 28, 0], ['Label/Data', GM, 500, 14, 20, 0], ['Label/Data Small', GM, 500, 12, 20, 0], ['Label/Default', GM, 500, 12, 16, .24, 1],
      ['Mobile/Display', FD, 400, 84, 84, -4], ['Mobile/Stat', FD, 400, 84, 80, -3], ['Mobile/Hero', FD, 400, 58, 56, -2], ['Mobile/H1', FD, 400, 46, 48, -1.2], ['Mobile/H2', FD, 400, 38, 41, -.9], ['Mobile/Data', FD, 400, 34, 44, -.8], ['Mobile/Statement', FD, 400, 32, 39, -.6], ['Mobile/H3', FD, 400, 30, 36, -.4], ['Mobile/Lane', FD, 400, 24, 30, -.4], ['Mobile/Text Large', FS, 400, 17, 26, 0]]
SIZE = {330: 'Display', 200: 'Type', 120: 'Stat', 116: 'Hero', 88: 'H1', 84: 'Mobile Display', 72: 'H1 Tight', 64: 'Statement', 60: 'H2', 58: 'Mobile Hero', 48: 'Case Quote', 46: 'Menu', 40: 'H3', 38: 'Mobile H2', 34: 'Mobile Data', 32: 'Mobile Statement', 30: 'Quote', 28: 'Lane', 26: 'H4', 24: 'Rich Lead', 22: 'H5',
        20: 'Text Large', 18: 'Text Medium', 17: 'Text List', 16: 'Text Regular', 15: 'Text Detail', 14: 'Text Small', 13: 'Text Tiny', 12: 'Label'}
FAM = {FD: 'Font Family/Heading', FS: 'Font Family/Body', GM: 'Font Family/Mono'}
LH = {}
for s in TS: LH.setdefault(s[3], round(s[4] / s[3], 3))
PLUG = dict(prim=PRIM, color=COLOR, accent=ACCENT, modes=MODES, space=SPACE, rad=RAD, ts=TS, size=SIZE, fam=FAM, lh=LH, scopes=['ALL_FILLS', 'STROKE_COLOR'])
css = lambda n: '--' + re.sub(r'[^a-z0-9]+', '-', n.lower())
def tokens():
    V = [dict(name=n, css=css(n), collection='Primitives', value=v) for n, v in PRIM] + [dict(name=n, css=css(n), collection='Color', alias=a) for n, a, _ in COLOR]
    V += [dict(name=n, css=css(n), collection='Accent', alias='Amber/' + k) for n, k in ACCENT] + [dict(name=n, css=css(n), collection='Spacing', value=v) for n, v in SPACE] + [dict(name=n, css=css(n), collection='Radius', value=v) for n, v in RAD]
    V += [dict(name=v, css=css(v), collection='Typography', value=k + ' Local') for k, v in FAM.items()] + [dict(name='Font Size/' + n, css=css('Font Size/' + n), collection='Typography', value=z) for z, n in SIZE.items()]
    st = [dict(name=s[0], font=s[1], weight=s[2], size=s[3], lineHeight=round(s[4] / s[3], 3), letterSpacing=f'{round(s[5]/s[3],4)}em', **({'case': 'uppercase'} if len(s) > 6 else {})) for s in TS]
    return dict(note='Sizes are px here and rem (divide by 16) in Webflow. Line heights are unitless. Never put white text on Accent/Main.', variables=V, textStyles=st)

if __name__ == '__main__':
    # ---------- read the frames ----------
    ex = swap(open(f'{D}/extract.js').read()).replace('r.width/1536,r.height/864),iw=1536*sc,ih=864*sc', 'r.width/1917,r.height/1171),iw=1917*sc,ih=1171*sc')
    assert '1917' in ex
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page(viewport={'width': 1500, 'height': 1000})
        pg.goto(f'file://{D}/frames.html'); pg.wait_for_timeout(900); tree = pg.evaluate(ex); b.close()
    json.dump(tree, open(f'{D}/tree.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    n = 0
    def w(x):
        global n; n += 1
        for k in x.get('kids', []): w(k)
    for x in tree: w(x)
    print(len(tree), 'frames', n, 'nodes')
    # ---------- photos ----------
    P = {}
    for k in ['hero', 'energy', 'mining', 'wind', 'camp', 'worker', 'boat', 'ops', 'ship']:
        o = io.BytesIO(); Image.open(f'{D}/../../assets/photos/{k}.webp').convert('RGB').save(o, 'JPEG', quality=84); P[k] = base64.b64encode(o.getvalue()).decode()
    # ---------- plugin ----------
    J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
    s = swap(open(f'{D}/plugin_src.js').read())
    def rep(a, b):
        global s
        assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    s = s.replace('Lime/', 'Amber/').replace("'hi-vis'", "'beacon'")
    rep("const IMG = { hero: '1:2', air: '1:3', sea: '1:4', road: '1:5', warehouse: '1:6', case: '1:7', turbine: '2:2', port: '2:3', dock: '2:4', ops: '2:5', wine: '2:6' };", "const IMG = { energy: '1:3', mining: '1:4', wind: '1:5', camp: '1:6', worker: '1:7', boat: '1:8' };")
    rep("const fillX = inFlow && ps.lay !== 'WRAP' && (", "const fillX = inFlow && ps.lay !== 'WRAP' && ((ps.lay === 'VERTICAL' && /^field_input/.test(s.n)) || ")
    rep("const NS = 'linehaul';", "const NS = 'trobexis';")
    a = s.index("    faq_item: {"); b = s.index("  };\n  const setOf"); s = s[:a] + s[b:]
    rep("if (start.children.some(c => c.name === 'Accent options')) return 'skip';", "return 'skip';")
    rep("if (start.children.some(c => c.name === 'listing_thumbnail — Home')) return 'skip';", "return 'skip';")
    rep("f.appendChild(await say('Linehaul', 'Heading/Hero'));", "f.appendChild(await say('Trobexis', 'Heading/Hero'));")
    rep("Logistics and transportation template. One consignment number runs through the whole page: in transit in the hero, scanned in the statement, delivered in the footer.", "Trobexis on the Linehaul system. One mobilisation runs through the whole page: in transit in the hero, scanned in the statement, home in the footer.")
    rep("'WB 4471-0926 SYD–RTM' : 'Freight that never goes quiet'", "'MOB 4471-0926 DOOR–DECK' : 'Move your workforce forward'")
    rep("for (const n of ['Cover', 'Foundations', 'Accent options'])", "for (const n of ['Cover', 'Foundations'])")
    rep("[['Template details'], ['CMS Collections'], ['listing_thumbnail — Home', 'listing_thumbnail-2 — Lane', 'og_image — Card', 'webclip — 256', 'favicon — 32']]", "[['Brand'], ['CMS Collections'], ['og_image — Card', 'webclip — 256', 'favicon — 32']]")
    rep("for (const id of ['2:7', '2:8', '2:9', '2:10']) { const n = await figma.getNodeByIdAsync(id); if (n && n.parent && n.parent === start) n.remove(); } ", "")
    s = s.replace("'Linehaul: '", "'Trobexis: '").replace('`Linehaul: built', '`Trobexis: built').replace("'Linehaul stopped: '", "'Trobexis stopped: '").replace('// Linehaul builder.', '// Trobexis builder.')
    MOTION = ['Rise hero in on load: the headline rises 24px and fades in, and the tracker card follows 150ms later.', 'Run tracker progress on load: the bar grows from the left to its set width.', 'Light statement words on scroll: words go from 30% to full opacity one after another.',
              'Scan barcode on scroll: an amber cover slides off to the right and uncovers the barcode.', 'Swap active industry on scroll: the marker moves down the sticky list as each card passes the middle of the screen. Desktop only.',
              'Uncover home on scroll: a page-coloured cover slides off the closing word in the footer.', 'Open mobile menu on click: the amber panel fades in and drops 12px.']
    for a, b in (('__TREE__', open(f'{D}/tree.json').read()), ('__TOKENS__', J(PLUG)), ('__PICS__', J(P)), ('__RECOLOUR__', json.dumps('function recolour(d){return d}')), ('__MOTION__', J(MOTION))): rep(a, b)
    out = f'{D}/trobexis-builder-v{VER}'; os.makedirs(out, exist_ok=True)
    open(f'{D}/marked.js', 'w').write(s)
    for m in ('/*T*/', '/*N*/', '/*S*/', '/*O*/', '/*P*/'): s = s.replace(m, '')
    open(f'{out}/code.js', 'w').write(s)
    json.dump({'name': f'Trobexis Builder v{VER}', 'id': 'trobexis-builder-v1-local-dev', 'api': '1.0.0', 'main': 'code.js', 'editorType': ['figma'], 'documentAccess': 'dynamic-page', 'networkAccess': {'allowedDomains': ['none']}}, open(f'{out}/manifest.json', 'w'), indent=2)
    json.dump(tokens(), open(f'{D}/../../tokens.json', 'w'), indent=2, ensure_ascii=False)
    print(len(s) // 1024, 'KB plugin')

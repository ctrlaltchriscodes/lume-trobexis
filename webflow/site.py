# Builds every page for Webflow with one shared class registry, so a combo name means the same thing on every page.
# Run from builder/: python3 ../webflow/site.py
import json, re, os, hashlib, sys
sys.path.insert(0, '../webflow'); sys.path.insert(0, '.')
import flatten as F
OUT = F.OUT; PG = os.path.join(OUT, 'pages'); os.makedirs(PG, exist_ok=True)
S3 = 'https://s3.amazonaws.com/webflow-prod-assets/6b2db2c7d719e4772efd18b5/'
URL = {k: S3 + v for k, v in {'hero': '6b2db9f57a308afa5fc15c56_hero-helideck.webp', 'ops': '6b2db9f5feb4e151e9e06299_operations-room.webp', 'ship': '6b2db9f57790490853165aec_container-ship.webp', 'energy': '6b2db9ee3a2649214c1b3ea1_5453aad4-1798-447e-9bc3-7ceef15ff0c3.avif', 'mining': '6b2db9f04d4bd269b7b648c7_878cf8e1-6f37-4d10-9eff-17c583715dbb.avif', 'wind': '6b2db9f1ff5663f9d6e1864b_0766f182-4d97-49db-9937-5c49773e344e.avif', 'camp': '6b2db9f22332a0680fdb56f2_bee21268-ef83-4b46-8e39-feb398d770b6.avif', 'worker': '6b2db9f32332a0680fdb5712_b3c0c456-ad3f-4183-8523-2895805a67ce.avif', 'boat': '6b2db9f4ff5663f9d6e1867b_1070213f-9d9e-441d-88db-794b7760a0f0.avif'}.items()}
ORDER = ['home', 'platform', 'industries', 'energy', 'mining', 'renewables', 'marine', 'partners', 'about', 'experts', 'insights', 'insight', 'contact', 'demo', 'privacy']
def cut(h, cls):
    m = re.search(r'<(\w+)[^>]*class="' + re.escape(cls) + r'[" ]', h)
    if not m: return h, ''
    tag = m.group(1); depth = 0
    for t in re.finditer(r'<(/?)' + tag + r'\b[^>]*>', h[m.start():]):
        depth += -1 if t.group(1) else 1
        if depth == 0: end = m.start() + t.end(); return h[:m.start()] + h[end:], h[m.start():end]
def css_text(d, names):
    o = ''
    for bp in ('main', 'medium', 'small', 'tiny'):
        r = ''.join('.' + '.'.join(n.split()) + '{' + ';'.join(f'{p}:{v}' for p, v in sorted(d[n][bp].items())) + '}' for n in names if d[n][bp])
        if r: o += r if bp == 'main' else f'{F.MEDIA[bp]}{{{r}}}'
    return o.replace('cqw', 'vw')
def F_emit(T2):
    out = {}; prev = {}
    for bp, _ in F.WIDTHS:
        out[bp] = {p: v for p, v in T2[bp].items() if prev.get(p) != v}; prev = T2[bp]
    return out
reg = {'variants': {}, 'full': {}}; sent = set(); slots = {}; report = []
for k in ORDER:
    warn = F.run(k, reg); d = json.load(open(f'{OUT}/{k}.json')); h = d['html'].strip().replace('\n', ' ')
    if k == 'home':
        sent |= set(d['css']); json.dump(d, open(f'{OUT}/home.new.json', 'w'), ensure_ascii=False)
        for c in ('navbar', 'section_cta', 'footer'): slots[c] = cut(h, c)[1]
        continue
    parts = {}
    for c in ('navbar', 'section_cta', 'footer'):
        h, parts[c] = cut(h, c)
        if parts[c] and parts[c] != slots[c]: report.append(f'{k}: {c} differs from Home')
    h = '<div class="page-wrapper">' + h + '</div>'
    h = re.sub(r'data-photo="(\w+)" src="[^"]*"', lambda m: f'data-photo="{m.group(1)}" src="{URL[m.group(1)]}"', h)
    used = []
    for c in re.findall(r'class="([^"]*)"', h):
        t = c.split()
        for n in dict.fromkeys([t[0], c]):
            if n in d['css'] and n not in sent and n not in used: used.append(n)
    # a base class first seen only as a combo parent would be created empty, and its real CSS would then land on a "-1" copy
    for n in list(used):
        b = n.split()[0]
        if ' ' in n and b not in sent and b not in used and b in reg['full']:
            d['css'][b] = F_emit(reg['full'][b]); used.insert(used.index(n), b)
    sent |= set(used); css = css_text(d['css'], used)
    open(f'{PG}/{k}.html', 'w').write(h.ljust(2100)); open(f'{PG}/{k}.css', 'w').write(css)
    imgs = re.findall(r'<img[^>]*data-(?:photo|svg)="([\w-]+)"', h)
    report.append(f'{k}: html {len(h)} css {len(css)} new classes {len(used)} cta {bool(parts["section_cta"])} imgs {imgs} sha {hashlib.sha256(h.ljust(2100).encode()).hexdigest()} {len(warn)} unreset')
    report += ['   ' + w for w in warn if ' at main' in w]
json.dump(reg, open(f'{OUT}/registry.json', 'w')); json.dump(sorted(sent), open(f'{OUT}/sent.json', 'w')); json.dump(slots, open(f'{OUT}/slots.json', 'w'))
print('\n'.join(report))

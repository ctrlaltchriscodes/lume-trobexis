# Turns a prototype page into Webflow-ready pieces: HTML per section plus CSS that uses
# single-class selectors and is-* combos only, at Webflow's four breakpoints.
# Run from builder/: python3 ../webflow/flatten.py home
import json, re, sys, os
sys.path.insert(0, '.')
import trobexis as T
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); os.makedirs(OUT, exist_ok=True)
ROUTES = {'home': '/', 'platform': '/platform', 'industries': '/industries', 'energy': '/industry/energy', 'mining': '/industry/mining', 'renewables': '/industry/renewables', 'marine': '/industry/marine', 'partners': '/partners', 'about': '/about',
          'experts': '/experts', 'insights': '/insights', 'insight': '/insight/trobexis-and-amadeus', 'contact': '/contact', 'demo': '/book-a-demo', 'privacy': '/privacy-policy', 'brand': '/', '404': '/404'}
WIDTHS = [('main', 1280), ('medium', 900), ('small', 700), ('tiny', 390)]
MEDIA = {'medium': '@media screen and (max-width: 991px)', 'small': '@media screen and (max-width: 767px)', 'tiny': '@media screen and (max-width: 479px)'}

JS = r'''
(W) => {
  const cond = t => { let ok = true; for (const m of t.matchAll(/\((min|max)-width:\s*(\d+)px\)/g)) { const n = +m[2]; if (m[1] === 'max' ? W > n : W < n) ok = false; } return ok; };
  const rules = []; let order = 0;
  const walk = list => { for (const r of list) { if (r.style && r.selectorText) rules.push([r, order++]); else if (r.cssRules) { const c = r.conditionText || r.containerQuery || (r.media && r.media.mediaText) || ''; if (!c || cond(c)) walk(r.cssRules); } } };
  for (const s of document.styleSheets) walk(s.cssRules);
  const spec = s => { const t = s.replace(/:is\(|:where\(|:not\(/g, ' ('); return (t.match(/#/g) || []).length * 10000 + ((t.match(/\./g) || []).length + (t.match(/\[/g) || []).length + (t.match(/:(?!:)[a-z-]+/g) || []).length) * 100 + (t.match(/(^|[\s>+~(,])[a-z][a-z0-9]*/g) || []).length; };
  const split = s => { const o = []; let d = 0, c = ''; for (const ch of s) { if (ch === '(') d++; if (ch === ')') d--; if (ch === ',' && !d) { o.push(c.trim()); c = ''; } else c += ch; } o.push(c.trim()); return o; };
  const R = rules.map(([r, o]) => ({ sels: split(r.selectorText).filter(s => !/:hover|:focus|::|is-live|:active|\.js\b|\.off\b|\.in\b/.test(s)), st: r.style, o })).filter(r => r.sels.length);
  const out = [];
  const root = document.querySelector('#wf');
  root.querySelectorAll('*').forEach((el, i) => {
    if (el.closest('svg') && el.tagName !== 'svg') return;
    const hits = [];
    for (const r of R) { let best = -1; for (const s of r.sels) { try { if (el.matches(s)) best = Math.max(best, spec(s)); } catch (e) {} } if (best >= 0) hits.push([best, r.o, r.st, r.sels.join(',')]); }
    hits.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const d = {}, imp = {};
    const SIDES = ['top', 'right', 'bottom', 'left'];
    for (const [sp, o, st, sel] of hits) {
      if (sel === '*' && !/^(H\d|P|UL|OL|BLOCKQUOTE|FIGURE|BUTTON|INPUT|SELECT|TEXTAREA)$/.test(el.tagName)) continue;
      for (let k = 0; k < st.length; k++) { const p = st[k], v = st.getPropertyValue(p), im = st.getPropertyPriority(p); if (imp[p] && !im) continue; if (v !== '') d[p] = v; if (im) imp[p] = 1; }
      // shorthands that hold a variable come back empty above, so read them as written
      for (const m of st.cssText.matchAll(/(?:^|;)\s*([a-z-]+):\s*([^;]*var\([^;]*)/g)) { const p = m[1], v = m[2].replace(/\s*!important/, '').trim(); const t = v.match(/var\([^)]*\)|\S+/g);
        if (p === 'background') d['background-color'] = v;
        else if (p === 'border-color') SIDES.forEach(x => d[`border-${x}-color`] = v);
        else if (/^border(-(top|right|bottom|left))?$/.test(p)) { const sides = p === 'border' ? SIDES : [p.slice(7)]; for (const x of sides) for (const q of t) { if (/^var\(|^#|^rgb|^transparent/.test(q)) d[`border-${x}-color`] = q; else if (/^\d/.test(q)) d[`border-${x}-width`] = q; else d[`border-${x}-style`] = q; } }
        else if (p === 'text-decoration') for (const q of t) { if (/^var\(|^#|^transparent/.test(q)) d['text-decoration-color'] = q; else if (/^\d/.test(q)) d['text-decoration-thickness'] = q; else d['text-decoration-line'] = q; }
      }
    }
    out.push([el.dataset.wf, d]);
  });
  return out;
}
'''
VARMAP = {'--ink': ('text--primary', 'background--inverse', 'border--strong'), '--graphite': ('text--primary', 'background--inverse-raised', 'border--strong'), '--slate': ('text--secondary', 'background--inverse', 'border--field'), '--steel': ('text--tertiary', 'background--inverse', 'border--field'),
          '--silver': ('text--inverse-muted', 'background--track', 'border--secondary'), '--line': ('text--inverse-muted', 'background--track', 'border--primary'), '--mist': ('text--inverse', 'background--alternate', 'border--primary'), '--fog': ('text--inverse', 'background--primary', 'border--primary'),
          '--white': ('text--on-brand', 'background--surface', 'border--primary'), '--rule': ('text--inverse-muted', 'background--map-dot', 'border--secondary'), '--studio': ('text--inverse', 'background--studio', 'border--primary'), '--blue': ('text--primary', 'background--brand', 'border--strong')}
ACC = {'--hv': 'accent--main', '--hvd': 'accent--deep', '--olive': 'accent--muted-text'}
KEEPFONT = {'font-family', 'font-size', 'font-weight', 'line-height', 'font-style'}
DROP = re.compile(r'^(box-sizing|container-|border-image|background-(position|size|repeat|attachment|origin|clip)|font-(variant|stretch|size-adjust|kerning|optical|feature|variation|synthesis)|transition|appearance|-webkit-|text-decoration-skip|text-decoration-style|cursor|outline|overflow-clip|text-size-adjust|font-palette|font-language)')
RESET = {'text-decoration-line': 'none', 'text-decoration-color': 'currentcolor', 'text-decoration-thickness': 'auto', 'text-underline-offset': 'auto', 'display': 'block', 'margin-top': '0px', 'margin-bottom': '0px', 'margin-left': '0px', 'margin-right': '0px', 'padding-top': '0px', 'padding-bottom': '0px', 'padding-left': '0px', 'padding-right': '0px', 'width': 'auto', 'height': 'auto', 'max-width': 'none', 'min-width': '0px', 'min-height': '0px', 'position': 'static', 'flex-grow': '0', 'flex-shrink': '1', 'flex-basis': 'auto', 'aspect-ratio': 'auto', 'top': 'auto', 'left': 'auto', 'right': 'auto', 'bottom': 'auto', 'grid-column-start': 'auto', 'grid-column-end': 'auto',
         'row-gap': '0px', 'column-gap': '0px', 'justify-content': 'flex-start', 'align-items': 'stretch', 'flex-direction': 'row', 'flex-wrap': 'nowrap', 'white-space': 'normal', 'order': '0', 'border-top-left-radius': '0px', 'border-top-right-radius': '0px', 'border-bottom-left-radius': '0px', 'border-bottom-right-radius': '0px',
         'background-color': 'transparent', 'overflow-x': 'visible', 'overflow-y': 'visible', 'letter-spacing': '0px', 'text-align': 'left', 'grid-template-columns': 'none', 'align-self': 'auto', 'z-index': 'auto', 'max-height': 'none', 'object-position': '50% 50%'}
def fix(p, v):
    if DROP.match(p) or v in ('initial', '') or 'data:' in v: return None
    if p == 'background-image' and 'gradient' not in v: return None
    def var(m):
        n = m.group(1)
        if n in ACC: return f'var(--_accent---{ACC[n]})'
        if n in VARMAP: return f'var(--_color---{VARMAP[n][1 if p.startswith("background") else 2 if p.startswith("border") else 0]})'
        return m.group(0)
    v = re.sub(r'var\((--[a-z]+)\)', var, v)
    if p == 'font-family': v = {'Funnel Display': '"Funnel Display Local", Arial, sans-serif', 'Funnel Sans': '"Funnel Sans Local", Arial, sans-serif', 'Geist Mono': '"Geist Mono Local", Verdana, monospace'}.get(v.split(',')[0].strip('\'" '), v)
    if p in ('overflow-x', 'overflow-y') and v == 'clip': v = 'hidden'
    if p == 'white-space-collapse': return None
    v = v.replace('228, 231, 233', '226, 231, 236')
    if p in ('margin-top', 'margin-bottom', 'margin-left', 'margin-right', 'padding-top', 'padding-bottom', 'padding-left', 'padding-right') and v in ('0', '0px'): v = '0px'
    return v

def page_html(key):
    T.LIVE = 1; fn = {k: f for k, t, f in T.PAGES}; h = fn[key]()
    h = re.sub(r'<p class="statement_text">.*?</p>', lambda m: '<p class="statement_text">' + T.WORDS.split('|')[0] + '<span class="is-unread">' + T.WORDS.split('|')[1] + '</span></p>', h, flags=re.S)
    h = re.sub(r'href="#/([\w-]+)"', lambda m: f'href="{ROUTES[m.group(1)]}"', h)
    return h.replace('#0F1416', T.INK).replace('#D6FF3D', T.HV)

def run(key, reg=None):
    css = open('style.css').read() + open('pages.css').read() + open('trobexis.css').read()
    body = page_html(key)
    doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{T.font}{css}</style></head><body><div class="frame"><main id="wf" class="page">{body}</main></div></body></html>'.replace('#0F1416', T.INK).replace('#D6FF3D', T.HV)
    per = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page(viewport={'width': 1280, 'height': 900}); pg.set_content(doc); pg.wait_for_timeout(500)
        # tag every element, name the unclassed ones, swap photo boxes for images
        tree = pg.evaluate(r'''() => { let n = 0; const root = document.querySelector('#wf');
          root.querySelectorAll('*').forEach(el => { if (el.closest('svg') && el.tagName !== 'svg') return; el.dataset.wf = 'e' + (n++);
            if (el.tagName === 'SPAN' && !el.closest('p')) { el.dataset.div = '1'; if (getComputedStyle(el).display === 'inline') el.dataset.inl = '1'; }
            if (!el.getAttribute('class') && el.tagName !== 'BR') { const par = el.parentElement.closest('[class]'); const base = (par.getAttribute('class') || 'x').split(' ').filter(c => !c.startsWith('is-') && !c.startsWith('img-'))[0]; el.dataset.auto = base + '-' + ({ SPAN: 'label', B: 'value', P: 'text', A: 'link', DIV: 'item', LI: 'item', UL: 'list' }[el.tagName] || el.tagName.toLowerCase()); } });
          return n; }''')
        for bp, w in WIDTHS:
            pg.set_viewport_size({'width': w, 'height': 900}); pg.wait_for_timeout(120)
            for wid, d in pg.evaluate(JS, w): per.setdefault(wid, {})[bp] = d
        info = pg.evaluate(r'''() => [...document.querySelectorAll('#wf [data-wf]')].map(el => [el.dataset.wf, el.tagName.toLowerCase(), el.getAttribute('class') || '', el.dataset.auto || '', el.dataset.inl || ''])''')
        pg.evaluate(r'''() => document.querySelectorAll('#wf span[data-div]').forEach(el => { const d = document.createElement('div'); for (const a of el.attributes) d.setAttribute(a.name, a.value); while (el.firstChild) d.appendChild(el.firstChild); el.replaceWith(d); })''')
        outer = pg.evaluate("document.querySelector('#wf').innerHTML"); b.close()
    # ---- classes ----
    sig = {}; names = {}
    for wid, tag, cls, auto, inl in info:
        if tag == 'br': continue
        cs = [c for c in cls.split() if not c.startswith('img-')] or [auto]
        img = next((c[4:] for c in cls.split() if c.startswith('img-')), None)
        base = [c for c in cs if not c.startswith('is-')][:1] or [cs[0]]; combos = [c for c in cs if c.startswith('is-') and c not in base]
        extra = [c for c in cs if not c.startswith('is-') and c not in base]      # second base class: fold into a combo
        combos += ['is-' + c for c in extra]
        d = {}
        for bp, _ in WIDTHS:
            d[bp] = {p: v for p, v in ((p, fix(p, v)) for p, v in per[wid][bp].items()) if v is not None}
            if 'text-wrap-mode' in d[bp]: d[bp]['white-space'] = 'nowrap' if d[bp].pop('text-wrap-mode') == 'nowrap' else 'normal'
            if inl: d[bp].setdefault('display', 'inline')
        names[wid] = (base[0], tuple(combos), img, tag, d)
    # same class list but different styles in different places -> a numbered combo, numbered the same on every page
    REG = reg if reg is not None else {'variants': {}, 'full': {}}
    groups = {}
    for wid, (b0, co, img, tag, d) in names.items(): groups.setdefault((b0, co), []).append(wid)
    final = {}; notes = []; rules = {}
    for (b0, co), wids in groups.items():
        gk = ' '.join((b0,) + co); known = REG['variants'].setdefault(gk, []); fresh = {}
        for wid in wids:
            d = names[wid][4]
            if names[wid][2]:
                for bp in d: d[bp].setdefault('object-fit', 'cover')
            j = json.dumps(d, sort_keys=True)
            if j not in known: fresh.setdefault(j, []).append(wid)
        for j, ws in sorted(fresh.items(), key=lambda x: -len(x[1])): known.append(j)
        for wid in wids:
            i = known.index(json.dumps(names[wid][4], sort_keys=True)); c2 = co + ((f'is-v{i+1}',) if i else ())
            final[wid] = (b0, c2); nm = ' '.join((b0,) + c2)
            if nm not in REG['full']: REG['full'][nm] = names[wid][4]
            rules[(b0, c2)] = names[wid][4]
            if i: notes.append(f'{gk} -> is-v{i+1}')
    INH = {'color', 'font-size', 'font-family', 'font-weight', 'line-height', 'letter-spacing', 'text-align', 'white-space', 'text-transform', 'font-style'}
    css_by = {}
    for (b0, c2), T2 in rules.items():
        B = REG['full'].get(b0) if c2 else None; have = {}; parts = {}
        for bp, _ in WIDTHS:
            e = {}
            for p in sorted(set(T2[bp]) | set(have) | (set(B[bp]) if B else set())):
                want = T2[bp].get(p); cur = have[p] if p in have else (B[bp].get(p) if B else None)
                if want is None:
                    if cur is None: continue
                    want = RESET.get(p) or ('inherit' if p in INH else None)
                    if want is None: notes.append(f'no reset for {p} on {b0} {" ".join(c2)} at {bp}'); continue
                if cur != want: e[p] = want; have[p] = want
            parts[bp] = e
        css_by[(b0, c2)] = parts
    # ---- html: rewrite classes, photos become images ----
    def tidy(h):
        h = re.sub(r'(<[^>]*? class="[^"]*"[^>]*?) class="[^"]*"', r'\1', h)
        return re.sub(r' data-(auto|icon|wf|div|inl)="[^"]*"', '', h)
    def cls_attr(m):
        wid = m.group(2)
        if wid not in final: return m.group(0)
        b0, c2 = final[wid]; return f' class="{" ".join((b0,) + c2)}"' + (f' data-photo="{names[wid][2]}"' if names[wid][2] else '')
    html = re.sub(r'( class="[^"]*")?( data-auto="[^"]*")? data-wf="(e\d+)"( data-auto="[^"]*")?', lambda m: cls_attr(type('M', (), {'group': lambda s, i: {0: m.group(0), 2: m.group(3)}[i]})()), outer)
    html = tidy(html)
    svgs = {}
    def big(m):
        g = m.group(0)
        if len(g) < 1500: return g
        c = re.search(r'class="([^"]*)"', g).group(1); n = f'{c.split()[0]}-{len(svgs)+1}'; g = g if ' width=' in g.split('>')[0] else re.sub(r'viewBox="0 0 (\d+) (\d+)"', r'width="\1" height="\2" viewBox="0 0 \1 \2"', g, count=1); svgs[n] = re.sub(r' (class|data-photo)="[^"]*"', '', g, count=1).replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"', 1)
        return f'<img class="{c}" data-svg="{n}" src="https://d3e54v103j8qbb.cloudfront.net/plugins/Basic/assets/placeholder.60f9b1840c.svg" alt="" loading="lazy">'
    html = re.sub(r'<svg[^>]*>.*?</svg>', big, html, flags=re.S)
    html = re.sub(r'<div class="([^"]*)" data-photo="(\w+)"></div>', r'<img class="\1" data-photo="\2" src="https://d3e54v103j8qbb.cloudfront.net/plugins/Basic/assets/placeholder.60f9b1840c.svg" alt="" loading="lazy">', html)
    PH = 'src="https://d3e54v103j8qbb.cloudfront.net/plugins/Basic/assets/placeholder.60f9b1840c.svg" alt="" loading="eager"'
    html = html.replace('<div class="hero_frame" data-photo="hero">', f'<div class="hero_frame"><img class="hero_bg" data-photo="hero" {PH}>').replace('<div class="hero_photo" data-photo="hero">', f'<div class="hero_photo"><img class="hero_photo-img" data-photo="hero" {PH}>')
    if 'hero_bg' in html:
        Z = {'position': 'relative', 'z-index': '1'}
        full = {'position': 'absolute', 'top': '0px', 'left': '0px', 'width': '100%', 'height': '100%', 'object-fit': 'cover'}
        css_by[('hero_bg', ())] = {'main': dict(full, **{'object-position': '100% 100%', 'border-top-left-radius': '16px', 'border-top-right-radius': '16px', 'border-bottom-left-radius': '16px', 'border-bottom-right-radius': '16px'}), 'medium': {'display': 'none'}, 'small': {}, 'tiny': {}}
        css_by[('hero_photo-img', ())] = {'main': dict(full, **{'object-position': '82% 100%'}), 'medium': {}, 'small': {}, 'tiny': {}}
        for k in (('navbar', ()), ('heading-hero', ()), ('hero_bottom', ())): css_by[k]['main'].update(Z)
        css_by[('hero_photo', ())]['main'].update({'position': 'relative'})
    css_by[('page-wrapper', ())] = {'main': {'background-color': 'var(--_color---background--primary)', 'color': 'var(--_color---text--primary)', 'font-family': '"Funnel Sans Local", Arial, sans-serif', 'font-size': '16px', 'line-height': '24px', 'overflow-x': 'hidden'}, 'medium': {}, 'small': {}, 'tiny': {}}
    json.dump(dict(html=html, svgs=svgs, css={' '.join((k[0],) + k[1]): v for k, v in css_by.items()}, notes=notes), open(f'{OUT}/{key}.json', 'w'), ensure_ascii=False)
    print(key, len(html) // 1024, 'KB html', len(css_by), 'classes', len(set(notes)), 'notes')
    return [n for n in dict.fromkeys(notes) if n.startswith('no reset')]

if __name__ == '__main__': run(sys.argv[1])

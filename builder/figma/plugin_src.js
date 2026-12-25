// Linehaul builder. Creates the foundations, components and every page frame as auto layout,
// bound to variables and text styles. Safe to re-run: anything that already exists by name is skipped.
const TREE = __TREE__;
const TK = __TOKENS__;
// Photos and page thumbnails, so the build works in any file.
const PICS = __PICS__;
const IMG = { hero: '1:2', air: '1:3', sea: '1:4', road: '1:5', warehouse: '1:6', case: '1:7', turbine: '2:2', port: '2:3', dock: '2:4', ops: '2:5', wine: '2:6' };
const R = { built: [], skipped: [], errors: [], notes: [] };
const RECOLOUR = __RECOLOUR__;
// Photos are recoloured in a hidden window, because only that side of a plugin can decode images.
let uiReady = false;
const recolourBytes = (bytes, c) => new Promise((ok, no) => {
  if (!uiReady) { figma.showUI(`<script>${RECOLOUR};onmessage=async e=>{const m=e.data.pluginMessage;try{const b=await createImageBitmap(new Blob([m.bytes]));const c=document.createElement('canvas');c.width=b.width;c.height=b.height;const x=c.getContext('2d');x.drawImage(b,0,0);const d=x.getImageData(0,0,c.width,c.height);recolour(d.data,m.to);x.putImageData(d,0,0);const o=new Uint8Array(await(await new Promise(r=>c.toBlob(r,'image/png'))).arrayBuffer());parent.postMessage({pluginMessage:{out:o}},'*')}catch(err){parent.postMessage({pluginMessage:{error:String(err)}},'*')}}</script>`, { visible: false }); uiReady = true; }
  figma.ui.onmessage = m => m.error ? no(new Error('Photo recolour failed: ' + m.error)) : ok(m.out);
  figma.ui.postMessage({ bytes, to: [c.r, c.g, c.b].map(v => Math.round(v * 255)) });
});
async function main() {
  await figma.loadAllPagesAsync();
  const norm = s => s.toLowerCase().replace(/[^a-z0-9 ]/g, '').trim();
  const byName = (...n) => figma.root.children.find(p => n.includes(norm(p.name)));
  const NS = 'linehaul';
  let start = byName('start here'), compPage = byName('components'), out = byName('pages');
  if (!start) { start = figma.root.children.find(p => /^page \d+$/.test(norm(p.name))) || figma.createPage(); start.name = '✨ Start here'; }
  if (!compPage) { compPage = figma.createPage(); compPage.name = '🌐 Components'; }
  if (!out) { out = figma.createPage(); out.name = '📝 Pages'; }

  for (const p of [start, compPage, out]) await p.loadAsync();
  if (figma.root.children[0] !== start) figma.root.insertChild(0, start);

  // ---------- fonts ----------
  const avail = {};
  for (const f of await figma.listAvailableFontsAsync()) (avail[f.fontName.family] = avail[f.fontName.family] || []).push(f.fontName.style);
  const font = (family, w) => {
    const want = w >= 500 ? ['Medium'] : ['Regular'];
    if (!avail[family]) { const n = `${family} isn't available in this Figma. Used Inter instead; install it from Google Fonts, delete the page and re-run.`; if (!R.notes.includes(n)) R.notes.push(n); return { family: 'Inter', style: want[0] }; }
    return { family, style: avail[family].includes(want[0]) ? want[0] : avail[family][0] };
  };
  await figma.loadFontAsync({ family: 'Inter', style: 'Regular' }); await figma.loadFontAsync({ family: 'Inter', style: 'Medium' });
  for (const f of ['Funnel Display', 'Funnel Sans', 'Geist Mono']) for (const w of [400, 500]) await figma.loadFontAsync(font(f, w));

  // ---------- variables ----------
  const rgb = h => { const n = parseInt(h.slice(1), 16); return { r: (n >> 16 & 255) / 255, g: (n >> 8 & 255) / 255, b: (n & 255) / 255 }; };
  const V = Object.fromEntries((await figma.variables.getLocalVariablesAsync()).map(v => [v.name, v]));
  const cols = await figma.variables.getLocalVariableCollectionsAsync();
  // Anything built by the earlier Waybill plugin is kept, renamed and moved aside. Nothing is deleted.
  const OLD = ' (previous)';
  if (V['palette/ink'] && !V['Ink/900']) {
    for (const c of cols) c.name += OLD;
    for (const c of compPage.children) c.name += OLD;
    for (const c of out.children) c.name += OLD;
    for (const c of start.children) if (!/^image\//.test(c.name) && !(Array.isArray(c.fills) && c.fills.some(f => f.type === 'IMAGE') && !(c.children || []).length)) c.name += OLD;
    R.notes.push('Frames, components and variables from the earlier Waybill builder are kept, marked "(previous)". Delete them once you are happy with this version.');
  }
  const coll = n => { let c = cols.find(x => x.name === n); if (!c) { c = figma.variables.createVariableCollection(n); cols.push(c); } return c; };
  let made = 0;
  const cssName = n => n.toLowerCase().replace(/[^a-z0-9]+/g, '-');
  const mk = (c, n, t, val, sc) => { if (V[n]) return; const v = figma.variables.createVariable(n, c, t); v.setValueForMode(c.modes[0].modeId, val); v.scopes = sc; v.setVariableCodeSyntax('WEB', `var(--${cssName(n)})`); V[n] = v; made++; };
  const prim = coll('Primitives'), color = coll('Color'), accent = coll('Accent'), space = coll('Spacing'), rad = coll('Radius'), typo = coll('Typography');
  const P = Object.fromEntries(TK.prim), SEM = TK.color, ACCENTS = TK.modes;
  for (const [n, h] of TK.prim) mk(prim, n, 'COLOR', Object.assign({ a: 1 }, rgb(h)), []);
  for (const [n, k, sc] of SEM) mk(color, n, 'COLOR', figma.variables.createVariableAlias(V[k]), sc);
  for (const [n, k] of TK.accent) mk(accent, n, 'COLOR', figma.variables.createVariableAlias(V[`Lime/${k}`]), TK.scopes);
  for (const [n, v] of TK.space) mk(space, n, 'FLOAT', v, ['GAP', 'WIDTH_HEIGHT']);
  for (const [n, v] of TK.rad) mk(rad, n, 'FLOAT', v, ['CORNER_RADIUS']);
  for (const [f, n] of Object.entries(TK.fam)) mk(typo, n, 'STRING', f, ['FONT_FAMILY']);
  for (const [z, n] of Object.entries(TK.size)) mk(typo, `Font Size/${n}`, 'FLOAT', +z, ['FONT_SIZE']);
  for (const [z, n] of Object.entries(TK.size)) mk(typo, `Line Height/${n}`, 'FLOAT', TK.lh[z], ['LINE_HEIGHT']);
  (made ? R.built : R.skipped).push(`Variables (${TK.prim.length + SEM.length + TK.accent.length + TK.space.length + TK.rad.length + 3 + 2 * Object.keys(TK.size).length})`);
  const SP = {}, RA = {};
  for (const [n, v] of TK.space) SP[v] = V[n];
  for (const [n, v] of TK.rad) RA[v] = V[n];
  const ACC = Object.fromEntries(TK.accent.map(([n, k]) => [P[`Lime/${k}`], V[n]]));
  const FROM = kind => { const m = {}; for (const [n, k] of SEM) if (n.startsWith(kind + '/') && !m[P[k]]) m[P[k]] = V[n]; return Object.assign(m, ACC); };
  const M = { bg: FROM('Background'), text: FROM('Text'), border: FROM('Border') };
  // The Preview Bar uses LUME's own colours, so they stay fixed.
  const LUME = ['#121212', '#3A3A37', '#ECEBE6', '#8F8E89', '#C0EC45'];
  const paint = (h, kind) => { const v = M[kind][h] || M.text[h] || M.bg[h]; const p = { type: 'SOLID', color: rgb(h) }; if (!v) { if (!LUME.includes(h)) R.notes.push(`No variable for ${h}`); return p; } return figma.variables.setBoundVariableForPaint(p, 'color', v); };

  // ---------- images ----------
  // Photos already in this file are used first, at full size. The built-in copies fill any gaps.
  const HASH = {};
  for (const k of Object.keys(PICS)) {
    const n = IMG[k] ? await figma.getNodeByIdAsync(IMG[k]) : null, f = n && Array.isArray(n.fills) && n.fills.find(x => x.type === 'IMAGE');
    HASH[k] = f ? f.imageHash : figma.createImage(figma.base64Decode(PICS[k])).hash;
  }
  const imgFill = k => HASH[k] ? [{ type: 'IMAGE', scaleMode: 'FILL', imageHash: HASH[k] }] : [paint('#E1E7E9', 'bg')];

  // ---------- accent switcher ----------
  // Points the accent variables at one of four palettes, then recolours the lime in the photos to match.
  const useAccent = async key => {
    if (!ACCENTS[key]) key = 'hi-vis';
    const [label, hue] = ACCENTS[key], mode = accent.modes[0].modeId;
    for (const [n, k] of TK.accent) V[n].setValueForMode(mode, figma.variables.createVariableAlias(V[`${hue}/${k}`]));
    const store = JSON.parse(figma.root.getSharedPluginData(NS, 'images') || '{}'), library = new Set(Object.values(IMG));
    for (const k of Object.keys(IMG)) {
      store[k] = store[k] || {}; store[k]['hi-vis'] = HASH[k];
      if (!store[k][key]) store[k][key] = figma.createImage(await recolourBytes(await figma.getImageByHash(HASH[k]).getBytesAsync(), rgb(P[`${hue}/500`]))).hash;
    }
    const target = {}; for (const set of Object.values(store)) for (const h of Object.values(set)) target[h] = set[key];
    let photos = 0;
    // Components first, so page instances pick the change up from their main component.
    for (const pg of [compPage, out]) for (const n of pg.findAll(x => 'fills' in x && Array.isArray(x.fills) && x.fills.some(f => f.type === 'IMAGE'))) {
      if (library.has(n.id) || !n.fills.some(f => f.type === 'IMAGE' && target[f.imageHash] && target[f.imageHash] !== f.imageHash)) continue;
      n.fills = n.fills.map(f => f.type === 'IMAGE' && target[f.imageHash] ? Object.assign({}, f, { imageHash: target[f.imageHash] }) : f); photos++;
    }
    figma.root.setSharedPluginData(NS, 'images', JSON.stringify(store)); figma.root.setSharedPluginData(NS, 'accent', key);
    return `${label} accent applied, ${photos} photo${photos === 1 ? '' : 's'} recoloured`;
  };
  if (/^accent:/.test(figma.command || '')) return { message: 'Linehaul: ' + await useAccent(figma.command.slice(7)) };

  // ---------- text styles ----------
  const TS = TK.ts;
  const have = Object.fromEntries((await figma.getLocalTextStylesAsync()).map(s => [s.name, s.id])); const STY = {}; let ts = 0;
  for (const [n, f, w, z, lh, ls, up] of TS) {
    if (!have[n]) { const s = figma.createTextStyle(); s.name = n; s.fontName = font(f, w); s.fontSize = z; s.lineHeight = { unit: 'PIXELS', value: lh }; s.letterSpacing = { unit: 'PIXELS', value: ls }; if (up) s.textCase = 'UPPER'; have[n] = s.id; ts++; try { s.setBoundVariable('fontSize', V[`Font Size/${TK.size[z]}`]); s.setBoundVariable('fontFamily', V[TK.fam[f]]); } catch (e) { const m = `Text styles couldn't take variables: ${e.message}`; if (!R.notes.includes(m)) R.notes.push(m); } }
    STY[[f, w, z, lh, ls].join('|')] = have[n];
  }
  (ts ? R.built : R.skipped).push(`Text styles (${TS.length})`);

  // ---------- builder ----------
  const near = (a, b, t = 1.2) => Math.abs(a - b) <= t;
  const bind = (n, f, v) => { v = Math.round(v * 100) / 100; if (SP[v]) n.setBoundVariable(f, SP[v]); else n[f] = v; };
  const flow = s => (s.kids || []).filter(k => !k.abs);
  const hugW = s => {
    if (s.t !== 'f' || !s.p || s.lay === 'NONE' || s.lay === 'WRAP') return false; const ks = flow(s); if (ks.some(k => k.grow)) return false; const pw = s.p[1] + s.p[3];
    const nat = k => k.t === 't' ? (k.lines === 1 ? k.nat : Infinity) : k.t === 's' ? k.w : hugW(k) ? k.w : Infinity;
    const sum = s.lay === 'HORIZONTAL' ? ks.reduce((a, k) => a + nat(k), 0) + s.cg * (ks.length - 1) : Math.max(...ks.map(nat)); return near(sum + pw, s.w, 1.6);
  };
  const hugH = s => { if (s.t !== 'f' || !s.p || s.lay === 'NONE') return false; if (s.lay === 'WRAP') return true; const ks = flow(s); if (s.lay === 'HORIZONTAL') return near(Math.max(...ks.map(k => k.h)) + s.p[0] + s.p[2], s.h); if (s.sb) return false; const l = ks[ks.length - 1]; return near(l.y + l.h, s.h - s.p[2]); };
  const holder = {};
  const group = (title) => {
    if (holder[title]) return holder[title];
    let g = compPage.children.find(c => c.name === title);
    if (!g) { g = figma.createFrame(); g.name = title; compPage.appendChild(g); g.layoutMode = 'HORIZONTAL'; g.primaryAxisSizingMode = 'AUTO'; g.counterAxisSizingMode = 'AUTO'; g.itemSpacing = 48; g.paddingTop = g.paddingBottom = g.paddingLeft = g.paddingRight = 64; g.fills = [paint('#CFD6D9', 'bg')]; g.clipsContent = false; }
    return holder[title] = g;
  };
  const isTop = x => x.type === 'COMPONENT_SET' || (x.type === 'COMPONENT' && !(x.parent && x.parent.type === 'COMPONENT_SET'));
  const findC = n => { for (const g of compPage.children) { if (g.name.endsWith(OLD)) continue; if (isTop(g) && g.name === n) return g; const c = g.findOne(x => isTop(x) && x.name === n); if (c) return c; } return null; };
  // Variant sets. Each reads its variant from the layer, and is built from the first example of it in the design.
  const has = (s, c) => s.n.split(' ').includes(c);
  const SETS = {
    button: { name: 'Button', group: 'Primitives', props: ['Label'], desc: 'Webflow: .button with is-secondary, is-line, is-compact or is-full. Link and Label are properties. Hover: .button_icon scales to 1.08, 200ms.', v: s => `Style=${has(s, 'is-compact') ? 'Compact' : has(s, 'is-line') ? 'Subtle' : has(s, 'is-secondary') ? 'Secondary' : 'Primary'}, Width=${hugW(s) ? 'Auto' : 'Full'}, State=${s.state || 'Default'}` },
    navbar_link: { name: 'Nav Link', group: 'Globals', props: ['Label'], desc: 'Webflow: .navbar_link with w--current. Hover and current: 4px accent underline, 1px under the text, 200ms.', v: s => `State=${has(s, 'is-over') ? 'Hover' : 'Default'}` },
    field: { name: 'Field', group: 'Primitives', props: ['Label', 'Value'], desc: 'Webflow: .field with .field_label and .field_input. Names, ids and label links are in the handoff spec.', v: s => `Type=${(s.kids || []).some(k => has(k, 'is-area')) ? 'Text Area' : 'Input'}, State=${has(s, 'is-focus') ? 'Focus' : has(s, 'is-error') ? 'Error' : 'Default'}` },
    faq_item: { name: 'Accordion Item', group: 'Modules', props: ['Question', 'Answer'], desc: 'Webflow: native details.faq_item and summary.faq_q', v: s => `State=${s.kids.length > 1 ? 'Open' : 'Closed'}` },
    'preview-bar': { name: 'Preview Bar', group: 'LUME', props: [], desc: 'LUME preview page only. Never on the template: Webflow blocks floating bars, Buy buttons and offers of help.', v: s => `State=${has(s, 'is-lit') ? 'Help Hover' : 'Default'}` },
  };
  const setOf = s => s.t === 'f' && !s.raw && SETS[s.n.split(' ')[0]];
  const COMP = { label: ['Section Label', 'Primitives'], navbar: ['Navbar', 'Globals', 1], footer: ['Footer', 'Globals', 1], cta_panel: ['CTA', 'Globals', 1], quote: ['Quote Bar', 'Modules', 1], tracker: ['Tracker', 'Modules', 1], 'mode-card': ['Mode Card', 'Cards', 1], 'page-tile': ['Page Tile', 'Cards'], job_row: ['Role Row', 'Cards', 1], office: ['Office Card', 'Cards', 1], 'case-card': ['Case Card', 'Cards', 1], news_row: ['News Row', 'Cards', 1], data_row: ['Data Row', 'Primitives'], logo: ['Logo', 'Primitives'] };
  const texts = s => s.t === 't' ? [s] : (s.kids || []).flatMap(texts);
  const imgs = s => (s.img ? [s] : []).concat((s.kids || []).flatMap(imgs));
  const segStyle = (t, s) => STY[[s.f, s.w, s.z, t.lh, s.ls].join('|')];
  const applyText = async (n, s) => {
    const str = s.segs.map(x => x.s).join(''); const base = s.segs[0];
    if (n.characters !== str) n.characters = str;
    n.fills = [paint(base.c, 'text')];
    let i = 0; for (const x of s.segs) { const e = i + x.s.length; if (x !== base && e > i) { if (x.c !== base.c) n.setRangeFills(i, e, [paint(x.c, 'text')]); if (x.z !== base.z) n.setRangeFontSize(i, e, x.z); if (x.w !== base.w || x.f !== base.f) n.setRangeFontName(i, e, font(x.f, x.w)); if (x.ls !== base.ls) n.setRangeLetterSpacing(i, e, { unit: 'PIXELS', value: x.ls }); } i = e; }
  };
  const mkText = async s => {
    const n = figma.createText(), b = s.segs[0], id = segStyle(s, b);
    if (id) await n.setTextStyleIdAsync(id);
    else { await n.setTextStyleIdAsync(have['Label/Data']); n.fontName = font(b.f, b.w); n.fontSize = b.z; n.lineHeight = { unit: 'PIXELS', value: s.lh }; n.letterSpacing = { unit: 'PIXELS', value: b.ls }; if (s.n !== 'platform_city') R.notes.push(`No text style for ${s.n} ${b.z}/${s.lh}`); }
    if (s.ta) n.textAlignHorizontal = 'CENTER'; await applyText(n, s); n.name = s.n;
    if (s.ul) { n.textDecoration = 'UNDERLINE'; try { n.textDecorationStyle = 'SOLID'; n.textDecorationThickness = { unit: 'PIXELS', value: s.ul.w }; n.textDecorationOffset = { unit: 'PIXELS', value: s.ul.o }; n.textDecorationSkipInk = false; n.textDecorationColor = { value: paint(s.ul.c, 'bg') }; } catch (e) { R.notes.push(`Underline on ${s.n}: ${e.message}`); } } /*T*/ return n;
  };
  const bindVectors = f => { for (const v of f.findAll(x => 'fills' in x)) for (const pr of ['fills', 'strokes']) if (Array.isArray(v[pr]) && v[pr].length) v[pr] = v[pr].map(p => { if (p.type !== 'SOLID') return p; const h = '#' + ['r', 'g', 'b'].map(c => Math.round(p.color[c] * 255).toString(16).padStart(2, '0')).join('').toUpperCase(); const x = (h === '#C3CCD0' ? M.bg : pr === 'fills' && h !== '#0F1416' ? M.bg : M.text)[h]; return x ? figma.variables.setBoundVariableForPaint({ type: 'SOLID', color: p.color }, 'color', x) : p; }); };
  const mkSvg = async s => {
    if (s.icon) {
      const name = `Icon ${s.icon}`; let c = findC(name);
      if (!c) { const f = figma.createNodeFromSvg(s.svg); bindVectors(f); c = figma.createComponent(); c.name = name; c.resize(s.w, s.h); c.fills = []; group('Icons').appendChild(c); for (const k of [...f.children]) c.appendChild(k); f.remove(); }
      const i = c.createInstance(); i.name = s.n; return i;
    }
    const f = figma.createNodeFromSvg(s.svg); bindVectors(f); f.name = s.n; f.fills = []; return f;
  };
  const size = (n, s, ps, parent) => {
    // n is already appended to parent (auto layout) or sits absolutely
    if (s.abs && parent.layoutMode !== 'NONE') n.layoutPositioning = 'ABSOLUTE';
    if (s.abs || !ps || ps.lay === 'NONE') { n.x = s.x || 0; n.y = s.y || 0; }
    const inFlow = ps && !s.abs && ps.lay !== 'NONE'; const cw = ps && ps.p ? ps.w - ps.p[1] - ps.p[3] : 0; const pHug = ps && hugW(ps) && ps._fill !== true;
    const fillX = inFlow && ps.lay !== 'WRAP' && ((ps.lay === 'VERTICAL' && !pHug && near(s.w, cw)) || (ps.lay === 'HORIZONTAL' && s.grow));
    if (s.t === 't') {
      if (s.mh && inFlow) n.minHeight = s.mh;
      if (fillX) { n.textAutoResize = 'HEIGHT'; n.layoutSizingHorizontal = 'FILL'; }
      else if (s.lines === 1 && s.nat >= s.w - 2) n.textAutoResize = 'WIDTH_AND_HEIGHT';
      else { n.resize(Math.ceil(s.w - (ps && ps.lay === 'WRAP' ? 1 : 0)), s.h); n.textAutoResize = 'HEIGHT'; }
      return;
    }
    if (s.t === 's') return;
    s._fill = fillX;
    if (fillX) n.layoutSizingHorizontal = 'FILL';
    else if (hugW(s) && n.layoutMode !== 'NONE') n.layoutSizingHorizontal = 'HUG';
    if (n.layoutMode !== 'NONE' && hugH(s)) n.layoutSizingVertical = 'HUG';
  };
  const fillFrame = async (n, s, mob) => {
    n.name = s.n; if (s.op) n.opacity = s.op; n.fills = s.fill ? [paint(s.fill, 'bg')] : []; n.clipsContent = !!s.clip;
    const w = s.trim ? s.w - .5 : s.w; n.resize(Math.max(w, .01), Math.max(s.h, .01));
    if (s.img) n.fills = imgFill(s.img);
    if (s.grad) { const c = rgb('#E4E7E9'), a = Object.assign({ a: 1 }, c), z = Object.assign({ a: 0 }, c); n.fills = [{ type: 'GRADIENT_LINEAR', gradientTransform: [[0, 1, 0], [-1, 0, 1]], gradientStops: [{ position: 0, color: s.grad === 'down' ? a : z }, { position: 1, color: s.grad === 'down' ? z : a }] }]; }
    if (s.bd) { n.strokes = [paint(s.bc, 'border')]; n.strokeAlign = 'INSIDE'; n.strokeTopWeight = s.bd[0]; n.strokeRightWeight = s.bd[1]; n.strokeBottomWeight = s.bd[2]; n.strokeLeftWeight = s.bd[3]; }
    if (s.r) for (const c of ['topLeftRadius', 'topRightRadius', 'bottomLeftRadius', 'bottomRightRadius']) { if (RA[s.r]) n.setBoundVariable(c, RA[s.r]); else n[c] = s.r; }
    const kids = s.kids || []; const fl = flow(s);
    const col = s.lay === 'VERTICAL', wrap = s.lay === 'WRAP'; let gaps = null;
    if (s.lay !== 'NONE') {
      n.layoutMode = col ? 'VERTICAL' : 'HORIZONTAL'; n.primaryAxisSizingMode = 'FIXED'; n.counterAxisSizingMode = 'FIXED';
      bind(n, 'paddingTop', s.p[0]); bind(n, 'paddingRight', s.p[1]); bind(n, 'paddingBottom', s.p[2]); bind(n, 'paddingLeft', s.p[3]);
      n.counterAxisAlignItems = s.align || 'MIN';
      if (wrap) { n.layoutWrap = 'WRAP'; bind(n, 'itemSpacing', s.cg); n.counterAxisSpacing = s.rg; if (s.jc) n.primaryAxisAlignItems = 'CENTER'; for (const k of fl) if (k.w > 100) k.trim = 1; }
      else if (s.sb && !hugW(s)) n.primaryAxisAlignItems = 'SPACE_BETWEEN';
      else if (s.jc) { n.primaryAxisAlignItems = 'CENTER'; bind(n, 'itemSpacing', col ? s.rg : s.cg); }
      else {
        const a = col ? 'y' : 'x', d = col ? 'h' : 'w'; const start = col ? s.p[0] : s.p[3]; gaps = fl.map((k, i) => Math.max(0, k[a] - (i ? fl[i - 1][a] + fl[i - 1][d] : start)));
        const inner = gaps.slice(1); if (gaps[0] < 1.2 && (inner.length === 0 || inner.every(g => near(g, inner[0], .8)))) { if (inner.length) bind(n, 'itemSpacing', Math.round(inner[0])); gaps = null; } else n.itemSpacing = 0;
      }
    }
    for (const k of kids) {
      const i = fl.indexOf(k);
      if (gaps && i >= 0 && gaps[i] > .5) { const sp = figma.createFrame(); sp.name = 'spacer'; sp.fills = []; n.appendChild(sp); sp.resize(col ? 1 : gaps[i], col ? gaps[i] : 1); /*S*/ }
      const drop = s.lay === 'HORIZONTAL' && i >= 0 && (s.align || 'MIN') === 'MIN' ? k.y - s.p[0] : 0;
      if (drop > 1) { await put({ t: 'f', n: `${k.n.split(' ')[0]}_wrap`, lay: 'VERTICAL', w: k.w, h: k.h + drop, x: k.x, y: s.p[0], p: [drop, 0, 0, 0], cg: 0, rg: 0, kids: [Object.assign({}, k, { x: 0, y: drop })] }, n, s, mob); continue; }
      const ind = col && i >= 0 && s.align !== 'CENTER' && s.align !== 'MAX' ? k.x - s.p[3] : 0;
      if (ind > 1) { const cw = s.w - s.p[1] - s.p[3]; const w = { t: 'f', n: `${k.n.split(' ')[0]}_wrap`, lay: 'VERTICAL', w: cw, h: k.h, x: s.p[3], y: k.y, p: [0, Math.max(0, near(k.w, cw - ind * 2) ? ind : 0), 0, ind], cg: 0, rg: 0, kids: [Object.assign({}, k, { x: ind, y: 0 })] }; await put(w, n, s, mob); }
      else await put(k, n, s, mob);
    }
  };
  const override = async (i, s) => {
    const tn = i.findAll(x => x.type === 'TEXT'), tl = texts(s); if (tn.length !== tl.length) throw new Error(`${s.n}: ${tn.length} text layers, expected ${tl.length}`);
    for (let k = 0; k < tl.length; k++) { const str = tl[k].segs.map(x => x.s).join(''); if (tn[k].characters !== str) await applyText(tn[k], tl[k]); /*O*/ }
    const im = i.findAll(x => x.name.endsWith('(drop image fill)')), il = imgs(s); il.forEach((x, k) => { if (im[k]) im[k].fills = imgFill(x.img); });
    if (s.bd && s.bc) i.strokes = [paint(s.bc, 'border')];
  };
  async function put(s, parent, ps, mob) {
    const base = s.n.split(' ')[0]; let n;
    if (s.t === 't') n = await mkText(s);
    else if (s.t === 's') n = await mkSvg(s);
    else if (setOf(s)) {
      const d = SETS[base], set = findC(d.name), want = d.v(s), v = set && set.children.find(c => c.name === want); if (!v) throw new Error(`${d.name} has no variant ${want}`);
      n = v.createInstance(); const tl = texts(s), keys = Object.keys(n.componentProperties), tn = n.findAll(x => x.type === 'TEXT');
      for (let i = 0; i < d.props.length && i < tl.length; i++) { const str = tl[i].segs.map(x => x.s).join(''), key = keys.find(k => k.startsWith(d.props[i] + '#')); if (key) n.setProperties({ [key]: str }); /*P*/ }
    }
    else if (COMP[base] && !s.raw && !(mob && base === 'job_row')) {
      const [cn, grp, per] = COMP[base]; const name = per && mob ? `${cn} Mobile` : cn; let c = findC(name);
      if (!c) { c = figma.createComponent(); group(grp).appendChild(c); await fillFrame(c, Object.assign({}, s, { raw: 1 }), mob); c.name = name; c.description = `Webflow: .${base}`; if (hugW(s)) c.layoutSizingHorizontal = 'HUG'; if (hugH(s)) c.layoutSizingVertical = 'HUG'; }
      n = c.createInstance(); await override(n, s);
    } else { n = figma.createFrame(); parent.appendChild(n); await fillFrame(n, s, mob); }
    if (n.parent !== parent) parent.appendChild(n);
    if (n.type === 'INSTANCE' && s.t === 'f') n.name = s.n;
    size(n, s, ps, parent); /*N*/
    if (n.type === 'INSTANCE' && s.t === 'f' && n.layoutSizingHorizontal === 'FIXED' && !hugW(s) && Math.abs(n.width - s.w) > .5) n.resize(s.w, n.layoutSizingVertical === 'HUG' ? n.height : s.h);
    return n;
  }
  const step = async (label, fn) => { try { const r = await fn(); (r === 'skip' ? R.skipped : R.built).push(label); } catch (e) { R.errors.push(`${label}: ${e.message}`); } };

  // Nav links are plain text in the page, and get a frame here so they can be instances.
  const wrap = s => { for (const k of s.kids || []) if (k.t === 't' && k.n.split(' ')[0] === 'navbar_link') { const t = Object.assign({}, k, { n: 'navbar_link-text', x: 0, y: 0 }); delete t.grow; delete t.abs; Object.assign(k, { t: 'f', lay: 'HORIZONTAL', w: k.nat, p: [0, 0, 0, 0], cg: 0, rg: 0, align: 'CENTER', kids: [t] }); delete k.segs; } else wrap(k); };
  TREE.forEach(wrap);
  for (const [base, d] of Object.entries(SETS)) await step(`${d.name} component`, async () => {
    if (findC(d.name)) return 'skip';
    const all = new Map(); const walk = s => { if (s.t !== 'f') return; if (s.n.split(' ')[0] === base) { const v = d.v(s); if (!all.has(v)) all.set(v, s); } (s.kids || []).forEach(walk); }; TREE.forEach(walk);
    const cs = [];
    for (const [v, s] of [...all].sort((a, b) => (a[0].includes('State=Default') ? 0 : 1) - (b[0].includes('State=Default') ? 0 : 1))) { const c = figma.createComponent(); group(d.group).appendChild(c); await fillFrame(c, Object.assign({}, s, { raw: 1 }), false); c.name = v; if (hugW(s)) c.layoutSizingHorizontal = 'HUG'; if (hugH(s)) c.layoutSizingVertical = 'HUG'; cs.push(c); }
    const set = figma.combineAsVariants(cs, group(d.group)); set.name = d.name; set.description = d.desc; set.layoutMode = 'HORIZONTAL'; set.layoutWrap = 'WRAP'; set.primaryAxisSizingMode = 'FIXED'; set.counterAxisSizingMode = 'AUTO'; set.itemSpacing = 32; set.counterAxisSpacing = 32; set.paddingTop = set.paddingBottom = set.paddingLeft = set.paddingRight = 24; set.fills = [];
    const widest = Math.max(...cs.map(c => c.width)), sum = cs.reduce((a, c) => a + c.width + 32, 16); set.resize(Math.min(sum, Math.max(widest + 48, 1200)), Math.max(set.height, 10)); set.counterAxisSizingMode = 'AUTO';
    d.props.forEach((p, i) => { const tx = set.children.map(v => v.findAll(x => x.type === 'TEXT')[i]).filter(Boolean); if (!tx.length) return; const key = set.addComponentProperty(p, 'TEXT', tx[0].characters); for (const t of tx) t.componentPropertyReferences = { characters: key }; });
  });

  // ---------- pages, states and specs ----------
  await figma.setCurrentPageAsync(out);
  const SECTIONS = ['Core pages', 'CMS templates', 'Utility pages'], secs = {};
  for (const n of SECTIONS) secs[n] = out.children.find(c => c.type === 'SECTION' && c.name === n) || (() => { const s = figma.createSection(); s.name = n; out.appendChild(s); return s; })();
  const EXPORT = { 'og_image — Card': 'JPG', 'favicon — 32': 'PNG', 'webclip — 256': 'PNG' };
  // v5.1 adds the mobile link hovers, so an older states sheet moves aside and is redrawn.
  const states = compPage.children.find(c => c.name === 'Component States');
  if (states && !states.findOne(x => x.type === 'TEXT' && x.characters === 'Mobile link, hover')) states.name += OLD;
  const homeFor = t => secs[t.to] || (t.to === 'comp' ? compPage : start);
  for (const t of TREE) await step(t.n, async () => {
    const parent = homeFor(t); if (parent.children.some(c => c.name === t.n)) return 'skip';
    for (const c of parent.children.filter(c => c.name === `${t.n} (incomplete)`)) c.remove();
    const f = figma.createFrame(); parent.appendChild(f);
    try { await fillFrame(f, t, t.w < 600); f.name = t.n; f.clipsContent = true; if (hugH(t)) f.layoutSizingVertical = 'HUG'; if (EXPORT[t.n]) f.exportSettings = [{ format: EXPORT[t.n], constraint: { type: 'SCALE', value: 1 } }]; } catch (e) { f.name = `${t.n} (incomplete)`; throw e; }
  });
  let sy = 0;
  for (const n of SECTIONS) {
    let x = 120, h = 0; for (const t of TREE.filter(t => t.to === n)) { const f = secs[n].children.find(c => c.name === t.n || c.name === `${t.n} (incomplete)`); if (f) { f.x = x; f.y = 120; x += f.width + 200; h = Math.max(h, f.height); } }
    secs[n].resizeWithoutConstraints(Math.max(x - 80, 400), h + 240); secs[n].x = 0; secs[n].y = sy; sy += secs[n].height + 200;
  }
  const aside = pg => { let x = -1600; for (const c of pg.children.filter(c => c.name.endsWith(OLD))) { x -= c.width + 200; c.x = x; c.y = 0; } };
  for (const pg of [start, compPage, out]) aside(pg);
  let gy = 0; for (const n of ['Icons', 'Primitives', 'Modules', 'Cards', 'Globals', 'Component States', 'Mobile Menu', 'LUME', 'Preview Bar']) { const g = compPage.children.find(c => c.name === n); if (g) { g.x = 0; g.y = gy; gy += g.height + 120; } }

  // ---------- ✨ Start here ----------
  const box = (dir, name, gap, pad) => { const f = figma.createFrame(); f.name = name; f.layoutMode = dir; f.primaryAxisSizingMode = 'AUTO'; f.counterAxisSizingMode = 'AUTO'; f.fills = []; f.itemSpacing = gap; f.paddingTop = f.paddingBottom = f.paddingLeft = f.paddingRight = pad || 0; f.clipsContent = false; return f; };
  const say = async (str, style, c = '#0F1416', w) => { const t = figma.createText(); await t.setTextStyleIdAsync(have[style]); t.characters = str; t.fills = [paint(c, 'text')]; if (w) { t.resize(w, 30); t.textAutoResize = 'HEIGHT'; } return t; };
  await step('Foundations', async () => {
    if (start.children.some(c => c.name === 'Foundations')) return 'skip';
    const f = box('VERTICAL', 'Foundations', 64, 80); start.appendChild(f); f.fills = [paint('#EEF1F2', 'bg')];
    f.appendChild(await say('Linehaul', 'Heading/Hero')); f.appendChild(await say('Logistics and transportation template. One consignment number runs through the whole page: in transit in the hero, scanned in the statement, delivered in the footer.', 'Text/Large', '#525D62', 760));
    const sw = box('HORIZONTAL', 'Colour', 12); f.appendChild(sw); sw.layoutWrap = 'WRAP'; sw.primaryAxisSizingMode = 'FIXED'; sw.resize(1280, 100); sw.counterAxisSizingMode = 'AUTO'; sw.counterAxisSpacing = 24;
    for (const [k, hx] of TK.prim) { const c = box('VERTICAL', k, 8); sw.appendChild(c); const r = figma.createFrame(); r.name = 'swatch'; r.resize(145, 96); r.fills = [figma.variables.setBoundVariableForPaint({ type: 'SOLID', color: rgb(hx) }, 'color', V[k])]; r.setBoundVariable('topLeftRadius', V['Radius/Small']); c.appendChild(r); c.appendChild(await say(k, 'Text/Regular Medium')); c.appendChild(await say(hx, 'Label/Data Small', '#525D62')); }
    const ty = box('VERTICAL', 'Type', 28); f.appendChild(ty); for (const s of ['Heading/Hero', 'Heading/H1', 'Heading/H2', 'Heading/H3', 'Heading/H4', 'Text/Large', 'Text/Regular', 'Label/Data', 'Label/Default']) { const r = box('VERTICAL', s, 6); ty.appendChild(r); r.appendChild(await say(s, 'Text/Small', '#525D62')); r.appendChild(await say(s.startsWith('Label') ? 'WB 4471-0926 SYD–RTM' : 'Freight that never goes quiet', s)); }
    const mo = box('VERTICAL', 'Motion', 12); f.appendChild(mo); mo.appendChild(await say('Motion', 'Heading/H4'));
    for (const l of __MOTION__) mo.appendChild(await say(l, 'Text/Regular', '#525D62', 760));
  });
  const fd = start.children.find(c => c.name === 'Foundations'); if (fd) { fd.x = 0; fd.y = 0; }
  await step('Accent options', async () => {
    if (start.children.some(c => c.name === 'Accent options')) return 'skip';
    const f = box('VERTICAL', 'Accent options', 40, 80); start.appendChild(f); f.fills = [paint('#EEF1F2', 'bg')];
    f.appendChild(await say('Accent options', 'Heading/H2')); f.appendChild(await say('Switch with Plugins > Development > Linehaul Builder. In Webflow these become four modes on the Accent collection.', 'Text/Large', '#525D62', 760));
    const row = box('HORIZONTAL', 'Accents', 24); f.appendChild(row);
    for (const [label, hue] of Object.values(ACCENTS)) {
      const [a, d, t] = ['500', '600', '800'].map(k => `${hue}/${k}`);
      const own = k => figma.variables.setBoundVariableForPaint({ type: 'SOLID', color: rgb(P[k]) }, 'color', V[k]);
      const c = box('VERTICAL', label, 12, 28); row.appendChild(c); c.fills = [own(a)]; c.setBoundVariable('topLeftRadius', V['Radius/Medium']); c.setBoundVariable('topRightRadius', V['Radius/Medium']); c.setBoundVariable('bottomLeftRadius', V['Radius/Medium']); c.setBoundVariable('bottomRightRadius', V['Radius/Medium']);
      c.appendChild(await say(label, 'Heading/H4')); const m = await say('Muted text on accent', 'Text/Regular Medium'); m.fills = [own(t)]; c.appendChild(m);
      const b = figma.createFrame(); b.name = 'deep'; c.appendChild(b); b.resize(240, 40); b.fills = [own(d)]; c.appendChild(await say([a, d, t].map(k => P[k]).join('  '), 'Label/Data Small'));
    }
  });
  await step('Listing thumbnails', async () => {
    if (start.children.some(c => c.name === 'listing_thumbnail — Home')) return 'skip';
    for (const [n, src] of [['listing_thumbnail — Home', 'Home - Desktop 1440'], ['listing_thumbnail-2 — Lane', 'Lane (CMS template) - Desktop 1440']]) {
      const page = [...secs['Core pages'].children, ...secs['CMS templates'].children].find(c => c.name === src); if (!page) continue;
      const f = figma.createFrame(); f.name = n; f.resize(1600, 1200); f.clipsContent = true; start.appendChild(f); const c = page.clone(); f.appendChild(c); c.rescale(1600 / 1440); c.x = 0; c.y = 0; f.exportSettings = [{ format: 'PNG', constraint: { type: 'SCALE', value: 1 } }];
    }
  });
  const at = n => start.children.find(c => c.name === n);
  await step('File thumbnail', async () => { const c = at('Cover'); if (!c) return 'skip'; await figma.setFileThumbnailNodeAsync(c); });
  let ay = 0;
  for (const n of ['Cover', 'Foundations', 'Accent options']) { const f = at(n); if (f) { f.x = 0; f.y = ay; ay += f.height + 120; } }
  let bx = 2120; for (const col of [['Template details'], ['CMS Collections'], ['listing_thumbnail — Home', 'listing_thumbnail-2 — Lane', 'og_image — Card', 'webclip — 256', 'favicon — 32']]) { let cy = 0, w = 0; for (const n of col) { const f = at(n); if (f) { f.x = bx; f.y = cy; cy += f.height + 120; w = Math.max(w, f.width); } } bx += w + 200; }
  await step('Image library', async () => { let ix = bx, iy = 0, c = 0; for (const id of ['2:7', '2:8', '2:9', '2:10']) { const n = await figma.getNodeByIdAsync(id); if (n && n.parent && n.parent === start) n.remove(); } for (const [k, id] of Object.entries(IMG)) { const n = await figma.getNodeByIdAsync(id); if (!n || !n.parent || n.parent.type !== 'PAGE') continue; n.name = `image/${k}`; n.x = ix; n.y = iy; iy += n.height + 60; c++; } return c ? undefined : 'skip'; });
  const active = figma.root.getSharedPluginData(NS, 'accent'); if (active && active !== 'hi-vis' && ACCENTS[active]) await step(`Accent: ${active}`, async () => { await useAccent(active); });
  const old = start.children.find(c => c.name === 'Build report'); if (old) old.remove();
  const rep = box('VERTICAL', 'Build report', 12, 40); start.appendChild(rep); rep.x = -1000; rep.y = 0; rep.fills = [paint(R.errors.length ? '#E1E7E9' : '#D6FF3D', 'bg')];
  rep.appendChild(await say(`Build report: ${R.built.length} built, ${R.skipped.length} skipped, ${R.errors.length} errors`, 'Heading/H4'));
  for (const l of [...R.errors.map(e => 'Error: ' + e), ...new Set(R.notes)].slice(0, 40)) rep.appendChild(await say(l, 'Text/Regular', '#0F1416', 760));
  rep.appendChild(await say('Built: ' + (R.built.join(', ') || 'nothing new'), 'Text/Regular', '#0F1416', 760));
  await figma.setCurrentPageAsync(out);
  const home = secs['Core pages'].children.find(c => c.name === TREE[0].n); if (home) figma.viewport.scrollAndZoomIntoView([home]);
  return R;
}
main().then(r => figma.closePlugin(r.message || `Linehaul: built ${r.built.length}, skipped ${r.skipped.length}, errors ${r.errors.length}${r.errors.length ? '. See the build report on ✨ Start here' : ''}`)).catch(e => figma.closePlugin('Linehaul stopped: ' + (e && e.message ? e.message : e)));

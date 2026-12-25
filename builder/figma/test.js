const fs=require('fs');const K='/root/.claude/skills/synced/5057b637-55b5-40af-93da-14c8780c2dd5_974db1e3-eaf7-4d34-ae20-8d09be509ba6/webflow-template-figma/scripts/figma-mock-blank.js';
let m=fs.readFileSync(K,'utf8');const cut=m.indexOf('(async () => {\n  for (const f of process.argv');m=m.slice(0,cut);
m=m.replace(/const FONTS = .*\n/,"const FONTS=[['Inter','Regular'],['Inter','Medium'],...['Funnel Display','Funnel Sans','Geist Mono'].flatMap(f=>[[f,'Regular'],[f,'Medium']])];\n");
m=m.replace(/createNodeFromSvg\(svg\) \{[\s\S]*?return f; \},/,`createNodeFromSvg(svg){const w=+svg.match(/width="([\\d.]+)"/)[1],h=+svg.match(/height="([\\d.]+)"/)[1];const f=new Node('FRAME',{width:w,height:h});const n=(svg.match(/<(path|circle|rect)/g)||[]).length;if(!n)throw new Error('empty svg');for(let i=0;i<n;i++)f.appendChild(new Node('VECTOR',{fills:[{type:'SOLID',color:{r:15/255,g:20/255,b:22/255}}]}));this.currentPage.appendChild(f);return f;},viewport:{scrollAndZoomIntoView(){}},command:'build',showUI(h){if(!/recolour/.test(h))throw new Error('ui');},ui:{postMessage(m){setTimeout(()=>figma.ui.onmessage({out:'px'+m.bytes+m.to.join()}),1)}},base64Decode(b){return 'b'+b.length+b.slice(-40,-20)},async setFileThumbnailNodeAsync(n){if(!n||n.type!=='FRAME')throw new Error('thumb');this._thumb=n.name},getImageByHash(h){return{async getBytesAsync(){return h}}},createImage(b){return{hash:'R:'+b}},async getNodeByIdAsync(id){return IMGS[id]||null},`);
m=m.replace("setRangeFontName(a, b, f)","setRangeFills(a,b){if(!(b>a)||b>this._chars.length)throw new Error('range')} setRangeFontSize(a,b){if(!(b>a)||b>this._chars.length)throw new Error('range')} setRangeLetterSpacing(a,b){if(!(b>a)||b>this._chars.length)throw new Error('range')}\n  setRangeFontName(a, b, f)");
eval(m+`
{const PD={};root.setPluginData=(k,v)=>PD[k]=v;root.getPluginData=k=>PD[k]||'';root.setSharedPluginData=(ns,k,v)=>PD[ns+k]=v;root.getSharedPluginData=(ns,k)=>PD[ns+k]||''}
page1._loaded=true;const IMGS={};for(const id of ['1:2','1:3','1:4','1:5','1:6','1:7','1:8']){const n=new Node('FRAME',{fills:[{type:'IMAGE',imageHash:'h'+id}],width:1536,height:1024});page1.appendChild(n);IMGS[id]=n;}page1._loaded=false;
global.__m=[];
(async()=>{let code=fs.readFileSync('trobexis-builder-v1.0/code.js','utf8');
 const tc=fs.readFileSync('marked.js','utf8').replace('/*T*/','n.__s=s;').replace('/*N*/','n.__s=s;').replace('/*O*/','tn[k].__s=tl[k];').replace('/*P*/','tn[i].__s=tl[i];').replace('/*S*/','sp.__sp=[sp.width,sp.height];');
 for(const c of process.env.UPG?[fs.readFileSync(process.env.UPG,'utf8'),tc,tc]:[tc,tc]){await (new Function('figma','return (async()=>{'+c+'})()'))(global.figma);for(let i=0;i<400&&!figma._closed;i++)await new Promise(r=>setTimeout(r,20));console.log(figma._closed);figma._closed=null}
 const hs=()=>JSON.stringify([...new Set(root.children.slice(1).flatMap(p=>p.findAll(n=>Array.isArray(n.fills)&&n.fills.some(f=>f.type==='IMAGE'))).map(n=>n.fills[0].imageHash.replace(/pxh/,'')))]);
 const al=n=>{const v=vars.find(v=>v.name===n)._value;return vars.find(x=>x.id===v.id).name};
 for(const cmd of ['build']){figma.command=cmd;await (new Function('figma','return (async()=>{'+tc+'})()'))(global.figma);for(let i=0;i<400&&!figma._closed;i++)await new Promise(r=>setTimeout(r,20));figma._closed=null;console.log(cmd,al('Accent/Main'),al('Accent/Muted Text'),hs())}
 console.log('thumb',figma._thumb,'pages',root.children.map(p=>p.name));
 const rep=root.children[0].children.find(c=>c.name==='Build report');console.log(rep.children.map(c=>c.characters).join('\\n'));
 // ---- layout engine ----
 const val=(n,f)=>{const b=n.boundVariables[f];return b?vars.find(v=>v.id===b.id)._value:(n[f]||0)};
 const flowK=n=>n.children.filter(c=>c.layoutPositioning!=='ABSOLUTE');
 function W(n,avail){ // resolve width
  if(n.type==='TEXT'){const s=n.__s;if(!s)return n.width;return n._lsh==='FILL'?avail:n.textAutoResize==='WIDTH_AND_HEIGHT'?s.nat:n.width}
  if(n._lsh==='FILL')return avail;if(n._lsh!=='HUG')return n.width;
  const p=val(n,'paddingLeft')+val(n,'paddingRight'),k=flowK(n);const ws=k.map(c=>W(c,0));return p+(n.layoutMode==='VERTICAL'?Math.max(...ws):ws.reduce((a,b)=>a+b,0)+val(n,'itemSpacing')*(k.length-1))}
 function lay(n,w,forceH){n.W=w;if(n.type==='TEXT'){const s=n.__s;n.H=s?s.lh*s.lines:n.height;return}
  if(!AUTO(n)){n.H=n.height;n.children.forEach(c=>{c.X=c.x;c.Y=c.y;lay(c,W(c,c.width))});return}
  const pl=val(n,'paddingLeft'),pr=val(n,'paddingRight'),pt=val(n,'paddingTop'),pb=val(n,'paddingBottom'),g=val(n,'itemSpacing');const cw=w-pl-pr,k=flowK(n);const v=n.layoutMode==='VERTICAL';
  n.children.filter(c=>!k.includes(c)).forEach(c=>{c.X=c.x;c.Y=c.y;lay(c,W(c,c.width))});
  if(n.layoutWrap==='WRAP'){let x=0,y=0,rh=0;let row=[];const fin=()=>{row.forEach(c=>{const d=rh-c.H;c.Y=pt+y+(n.counterAxisAlignItems==='CENTER'?d/2:0);if(n.primaryAxisAlignItems==='CENTER')c.X+=(cw-(x-g))/2});};for(const c of k){lay(c,W(c,cw));if(row.length&&x+c.W>cw+.01){fin();y+=rh+(n.counterAxisSpacing||0);x=0;rh=0;row=[]}c.X=pl+x;x+=c.W+g;rh=Math.max(rh,c.H);row.push(c)}fin();n.H=n._lsv==='HUG'?pt+pb+y+rh:n.height;return}
  if(!v){const f=k.filter(c=>c._lsh==='FILL');const used=k.filter(c=>!f.includes(c)).reduce((a,c)=>a+W(c,0),0)+g*(k.length-1);k.forEach(c=>lay(c,f.includes(c)?(cw-used)/f.length:W(c,0)))}else k.forEach(c=>lay(c,W(c,cw)));
  const main=k.reduce((a,c)=>a+(v?c.H:c.W),0);n.H=n._lsv==='HUG'?pt+pb+(v?main+g*(k.length-1):Math.max(...k.map(c=>c.H))):n.height;
  const avail=(v?n.H-pt-pb:cw);const sb=n.primaryAxisAlignItems==='SPACE_BETWEEN'&&k.length>1;const gap=sb?(avail-main)/(k.length-1):g;let o=(v?pt:pl)+(n.primaryAxisAlignItems==='CENTER'?(avail-main-g*(k.length-1))/2:0);
  for(const c of k){const cross=v?cw-c.W:n.H-pt-pb-c.H;const off=n.counterAxisAlignItems==='CENTER'?cross/2:n.counterAxisAlignItems==='MAX'?cross:0;if(v){c.Y=o;c.X=pl+off;o+=c.H+gap}else{c.X=o;c.Y=pt+off;o+=c.W+gap}}}
 let bad=[],cnt=0;const names=new Set(JSON.parse(fs.readFileSync('tree.json','utf8')).map(t=>t.n));
 for(const f of [...root.children[2].children.filter(s=>!s.name.endsWith('(previous)')).flatMap(s=>s.children),...root.children[0].children,...root.children[1].children].filter(f=>names.has(f.name))){lay(f,f.width);const t=TREE_.find(t=>t.n===f.name);if(Math.abs(f.H-t.h)>2)console.log(f.name,'height',f.H,'browser',t.h);
  const chk=(n,path)=>{for(const c of n.children){if(c.__s){cnt++;const s=c.__s,dx=c.X-s.x,dy=c.Y-s.y,dw=c.W-(s.t==='t'&&c.textAutoResize==='WIDTH_AND_HEIGHT'?s.nat:s.w),dh=c.H-s.h;if([dx,dy,dw,dh].some(d=>Math.abs(d)>1.6))bad.push([path+'/'+c.name,dx,dy,dw,dh].map(q=>typeof q==='number'?+q.toFixed(1):q).join(' '))}chk(c,path+'/'+c.name)}};chk(f,f.name.slice(0,12)+f.name.slice(-4))}
 for(const g of root.children[1].children.filter(g=>!names.has(g.name)))for(const c of g.children.flatMap(c=>c.type==='COMPONENT_SET'?c.children:[c])){lay(c,W(c,c.width));const a=bad.length;const ck=(n,p)=>{for(const q of n.children){if(q.__s&&q.__s.x!=null){cnt++;const s=q.__s;if(Math.abs(q.X-s.x)>1.6||Math.abs(q.Y-s.y)>1.6||Math.abs(q.H-s.h)>1.6)bad.push([p+'/'+q.name,q.X-s.x,q.Y-s.y,q.H-s.h].join(' '))}if(q.type!=='INSTANCE')ck(q,p+'/'+q.name)}};ck(c,c.name)}
 console.log(cnt,'checked',bad.length,'off');console.log(bad.filter(b=>!/tracker_id 0 0 0 -4/.test(b)).slice(0,60).join('\\n'));
 console.log(root.children[1].children.map(g=>g.name+': '+g.children.map(c=>c.name).join(', ')).join('\\n'));
})();`.replace('TREE_.find','JSON.parse(fs.readFileSync("tree.json","utf8")).find'));

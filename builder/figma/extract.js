()=>{
const hex=c=>{const m=c.match(/[\d.]+/g).map(Number);if(m.length>3&&m[3]===0)return null;return '#'+m.slice(0,3).map(v=>Math.round(v).toString(16).padStart(2,'0')).join('').toUpperCase()};
const px=v=>parseFloat(v)||0, rd=v=>Math.round(v*100)/100;
const INL=new Set(['SPAN','B','BR','A']);
const nm=e=>{const c=(e.getAttribute('class')||'').split(' ').filter(x=>x&&!x.startsWith('is-')&&!x.startsWith('img-'));const o=(e.getAttribute('class')||'').split(' ').filter(x=>x.startsWith('is-'));return (c[0]||e.tagName.toLowerCase())+(o.length?' '+o.join(' '):'')};
const inlineOnly=e=>[...e.childNodes].every(n=>n.nodeType===3||(n.nodeType===1&&INL.has(n.tagName)&&getComputedStyle(n).display==='inline'&&inlineOnly(n)));
const segs=(e,out=[],root=e)=>{for(const n of e.childNodes){if(n.nodeType===3){let s=n.data.replace(/[ \t\n\r]+/g,' ');if(!s)continue;const c=getComputedStyle(n.parentElement);if(n.parentElement.classList.contains('record_unit'))s='\u2009'+s;out.push({s,c:hex(c.color),z:px(c.fontSize),w:+c.fontWeight,f:c.fontFamily.split(',')[0].replace(/["']/g,''),ls:px(c.letterSpacing)})}else if(n.tagName==='BR')out.push({br:1});else segs(n,out,root)}return out};
const text=(segsA,cs,w,lines,r)=>{const ta=cs.textAlign==='center'?1:undefined;const o=[];for(const s of segsA){if(s.br){if(o.length)o[o.length-1].s=o[o.length-1].s.replace(/ $/,'')+'\n'}else o.push(s)}o[0].s=o[0].s.replace(/^ /,'');o[o.length-1].s=o[o.length-1].s.replace(/ $/,'');return {t:'t',n:'',segs:o,lh:px(cs.lineHeight),up:cs.textTransform==='uppercase',ta,ul:cs.textDecorationLine.includes('underline')&&hex(cs.textDecorationColor)?{c:hex(cs.textDecorationColor),w:px(cs.textDecorationThickness),o:px(cs.textUnderlineOffset)}:undefined,w:rd(r.width),h:rd(r.height),lines}};
const natural=(e)=>{const g=document.createRange();g.selectNodeContents(e);const rs=[...g.getClientRects()].filter(r=>r.width>0);const ys=new Set(rs.map(r=>Math.round((r.top+r.bottom)/2/6)));return {w:rs.length?Math.max(...rs.map(r=>r.right))-Math.min(...rs.map(r=>r.left)):0}};
const img=e=>{const m=(e.getAttribute('class')||'').match(/img-(\w+)/);return m&&m[1]};
function svg(e){const r=e.getBoundingClientRect(),vb=e.getAttribute('viewBox').split(' ').map(Number);const c=e.cloneNode(true);const labels=[];const sx=r.width/vb[2],sy=r.height/vb[3];
 c.querySelectorAll('text').forEach(t=>{const ex=+t.getAttribute('x'),ey=+t.getAttribute('y'),a=t.getAttribute('text-anchor')||'start';const z=px(getComputedStyle([...e.querySelectorAll('text')].find(q=>q.textContent===t.textContent)).fontSize)*sx,w=z*.6*3;labels.push({t:'t',n:'platform_city',segs:[{s:t.textContent,c:'#0F1416',z:rd(z),w:500,f:'Geist Mono',ls:0}],lh:rd(z*1.3),up:false,w:rd(w),h:rd(z*1.3),lines:1,x:rd(ex*sx-(a==='middle'?w/2:a==='end'?w:0)),y:rd(ey*sy-z)});t.remove()});
 let inner=c.innerHTML;const kids=[...e.children].filter(k=>k.tagName!=='text');
 const st=['fill','stroke','stroke-width','stroke-linecap'].map(a=>e.getAttribute(a)?`${a}="${e.getAttribute(a)}"`:'').join(' ');
 const W=rd(r.width),H=rd(r.height);
 const s=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" fill="none"><g transform="scale(${sx.toFixed(5)} ${sy.toFixed(5)})" ${st}>${inner.replace(/ class="[^"]*"/g,'').replace(/ xmlns="[^"]*"/g,'')}</g></svg>`;
 const base={t:'s',n:nm(e),svg:s,w:W,h:H,icon:e.dataset.icon||undefined};
 if(!labels.length)return base;return {t:'f',n:nm(e),lay:'NONE',w:W,h:H,kids:[{...base,n:'map_vectors',x:0,y:0},...labels]};}
function node(e){const cs=getComputedStyle(e);if(cs.display==='none')return null;if(e.tagName==='svg'){const k=svg(e);return k}
 const r=e.getBoundingClientRect();const hasBox=hex(cs.backgroundColor)||cs.backgroundImage!=='none'||['Top','Right','Bottom','Left'].some(s=>px(cs['border'+s+'Width'])>0||px(cs['padding'+s])>0);
 const isText=e.childNodes.length&&e.textContent.trim()&&inlineOnly(e)&&!cs.display.includes('flex');
 let T=null;if(isText){const nw=natural(e).w;const ph=px(cs.paddingTop)+px(cs.paddingBottom)+px(cs.borderTopWidth)+px(cs.borderBottomWidth);T=text(segs(e),cs,0,Math.round((r.height-ph)/px(cs.lineHeight)),r);T.nat=rd(nw);const mh=px(cs.minHeight);if(mh>1){T.mh=mh;}T.n=nm(e);if(!hasBox)return T;}
 const o={t:'f',n:nm(e),w:rd(r.width),h:rd(r.height)};const f=hex(cs.backgroundColor);if(f)o.fill=f;const bd=['Top','Right','Bottom','Left'].map(s=>px(cs['border'+s+'Width']));if(bd.some(Boolean)){o.bd=bd;o.bc=hex(cs['border'+['Top','Right','Bottom','Left'][bd.findIndex(Boolean)]+'Color'])}
 const rad=px(cs.borderTopLeftRadius);if(rad)o.r=rad;if(cs.overflow!=='visible')o.clip=1;
 const g=cs.backgroundImage;const im=g==='none'?null:img(e);if(+cs.opacity<1)o.op=+cs.opacity;if(e.dataset&&e.dataset.state)o.state=e.dataset.state;if(/(^| )raw( |$)/.test(e.getAttribute('class')||''))o.nr=1;if(g.startsWith('linear-gradient')){o.grad=g.includes('(0deg')?'up':'down';delete o.fill}
 let kids=[];
 if(isText){const pl=px(cs.paddingLeft)+px(cs.borderLeftWidth),pt=px(cs.paddingTop)+px(cs.borderTopWidth);T.w=T.nat;T.h=px(cs.lineHeight)*T.lines;T.x=pl;T.y=pt;kids=[T];}
 else for(const n of e.childNodes){
  if(n.nodeType===3){if(!n.data.trim())continue;const g=document.createRange();g.selectNodeContents(n);const q=g.getBoundingClientRect(),lh=px(cs.lineHeight);const t=text([{s:n.data.trim(),c:hex(cs.color),z:px(cs.fontSize),w:+cs.fontWeight,f:cs.fontFamily.split(',')[0].replace(/["']/g,''),ls:px(cs.letterSpacing)}],cs,0,1,{width:q.width,height:lh});t.nat=rd(q.width);t.n=nm(e)+'-text';t.x=rd(q.left-r.left);t.y=rd((q.top+q.bottom)/2-lh/2-r.top);kids.push(t);continue}
  if(n.nodeType!==1)continue;const k=node(n);if(!k)continue;const q=n.getBoundingClientRect();k.x=rd(q.left-r.left);k.y=rd(q.top-r.top);if(getComputedStyle(n).position==='absolute')k.abs=1;if(+getComputedStyle(n).flexGrow>0&&cs.display.includes('flex'))k.grow=1;kids.push(k)}
 if(im){if(im==='hero'){const sc=Math.max(r.width/1536,r.height/864),iw=1536*sc,ih=864*sc,pc=v=>v.includes('%')?parseFloat(v)/100:v==='center'?.5:0;kids.unshift({t:'f',n:'hero_img (drop image fill)',img:'hero',abs:1,w:rd(iw),h:rd(ih),x:rd((r.width-iw)*pc(cs.backgroundPositionX)),y:rd((r.height-ih)*pc(cs.backgroundPositionY)),kids:[],lay:'NONE'})}else{o.img=im;o.n+=' (drop image fill)'}}
 o.kids=kids;const flow=kids.filter(k=>!k.abs);
 const grid=cs.display==='grid';const multi=grid&&flow.some(k=>k.y>=flow[0].y+flow[0].h-1);
 const one=multi&&flow.every(k=>Math.abs(k.x-flow[0].x)<1);const col=one||!(cs.display.includes('flex')&&cs.flexDirection.startsWith('row'))&&!(grid&&!multi)&&!(multi&&!one);
 if(!flow.length){o.lay='NONE';return o}
 const wrap=(cs.flexWrap==='wrap'&&new Set(flow.map(k=>Math.round((k.y+k.h/2)/12))).size>1)||(multi&&!one);
 o.p=['Top','Right','Bottom','Left'].map(s=>px(cs['padding'+s])+px(cs['border'+s+'Width']));o.cg=px(cs.columnGap);o.rg=px(cs.rowGap);if(cs.justifyContent==='space-between'&&flow.length>1&&!flow.some(k=>k.grow))o.sb=1;if(cs.justifyContent==='center')o.jc=1;
 o.lay=wrap?'WRAP':col?'VERTICAL':'HORIZONTAL';
 if(isText)o.lay='HORIZONTAL';
 const A=o.lay==='VERTICAL'?['y','h','x','w']:['x','w','y','h'];if(wrap)flow.sort((a,b)=>Math.abs((a.y+a.h/2)-(b.y+b.h/2))>12&&(a.y>=b.y+b.h-1||b.y>=a.y+a.h-1)?a.y-b.y:a.x-b.x);else flow.sort((a,b)=>a[A[0]]-b[A[0]]);
 // elements pushed outside their parent get a plain wrapper
 const pl0=px(cs.paddingLeft)+px(cs.borderLeftWidth);for(const k of flow)if(k.x<-1||(o.lay==='VERTICAL'&&k.x<pl0-1&&!(cs.alignItems.includes('center')))){const cw=o.w-pl0-px(cs.paddingRight)-px(cs.borderRightWidth);const kk={...k};const w={t:'f',n:k.n+'_wrap',lay:'NONE',w:rd(cw),h:k.h,x:pl0,y:k.y,kids:[{...kk,x:rd(kk.x-pl0),y:0}]};Object.keys(k).forEach(q=>delete k[q]);Object.assign(k,w)}
 o.align=(cs.alignItems.includes('center')?'CENTER':cs.alignItems.includes('end')?'MAX':'MIN');if(isText)o.align=kids[0].h+o.p[0]+o.p[2]<o.h-3?'MIN':'CENTER';
 const bg=k=>/^hero_(img|fade)/.test(k.n);o.kids=[...kids.filter(k=>k.abs&&bg(k)),...flow,...kids.filter(k=>k.abs&&!bg(k))];return o}
return [...document.querySelectorAll('.frame')].map(f=>{const n=node(f);n.n=f.dataset.name;n.to=f.dataset.to;return n})}

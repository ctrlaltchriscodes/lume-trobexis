(()=>{const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;document.documentElement.classList.add('js');
const clamp=v=>Math.max(0,Math.min(1,v)),$=(s,r=document)=>[...r.querySelectorAll(s)],layer=document.querySelector('.menu-layer');
$('.record_bars').forEach(b=>$('rect',b).forEach((r,i)=>r.style.transitionDelay=i*14+'ms'));
const cover=e=>{if(!e.parentNode.classList.contains('code_wrap')){const w=document.createElement('div');w.className='code_wrap';e.replaceWith(w);w.append(e,Object.assign(document.createElement('div'),{className:'cover-slide'}))}return e.nextSibling};
let cur=null;
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.2});
$('.record_bars,.speed,.week,.steps').forEach(e=>io.observe(e));
$('a[href="#"]').forEach(a=>{a.addEventListener('click',e=>e.preventDefault())});
$('form').forEach(f=>f.addEventListener('submit',e=>e.preventDefault()));
function go(){const k=(location.hash.match(/^#\/([\w-]+)/)||[])[1]||'home';const p=document.querySelector(`.page[data-page="${k}"]`)||document.querySelector('.page[data-page="404"]');$('.page').forEach(x=>x.hidden=x!==p);layer.hidden=true;cur=p;document.title=p.dataset.title+' | Trobexis';$('.navbar_link',p).forEach(a=>a.classList.toggle('is-current',a.getAttribute('href')==='#/'+k));scrollTo(0,0);tick()}
$('.navbar_burger').forEach(b=>{b.setAttribute('role','button');b.tabIndex=0;b.setAttribute('aria-label',b.closest('.menu')?'Close menu':'Open menu');const t=()=>{layer.hidden=!layer.hidden};b.addEventListener('click',t);b.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();t()}})});
function tick(){if(!cur)return;const h=innerHeight,q=s=>cur.querySelector(s);
 if(!calm){const panel=q('.statement_panel');if(panel){const r=panel.getBoundingClientRect(),w=$('.w',panel),p=clamp((h*.75-r.top)/(h*.62));w.forEach((x,i)=>x.classList.toggle('off',i/w.length>p));const c=cover(q('.statement_barcode')),b=c.parentNode.getBoundingClientRect();c.style.transform=`translateX(${clamp((h-b.top)/(h*.45))*101}%)`}
 const d=q('.footer_display');if(d){const c=cover(d),b=d.getBoundingClientRect();c.style.transform=`translateX(${clamp((h-b.top)/(b.height*.9))*101}%)`}}
 const cards=$('.modes_cards .mode-card',cur);if(cards.length){let a=0;cards.forEach((c,i)=>{if(c.getBoundingClientRect().top<h*.5)a=i});const mk=q('.modes_marker');$('.modes_item',cur).forEach((it,i)=>{it.classList.toggle('is-active',i===a);if(i===a&&mk.parentNode!==it)it.prepend(mk)})}}
let f=0;addEventListener('scroll',()=>{if(!f){f=1;requestAnimationFrame(()=>{f=0;tick()})}},{passive:true});addEventListener('resize',tick);addEventListener('hashchange',go);go()})();

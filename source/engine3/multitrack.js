/* ===== multi-track layer: tracks and prerequisites, hints, error reasons, spaced review, lesson flow, drawers, shortcuts =====
   Loaded last. Every piece wraps an existing function, so the rest of the engine is unchanged. */
(function(){
if(!P.tracks||typeof AX==='undefined')return;
var MIS=P.mistakes||{},TR=P.tracks,GAP={conceptual:2,reading:3,execution:4},WEEK=7,MAXERR=300;
S.err=S.err||{};
QS.forEach(function(q){var tp=TOP[q.t]||{track:'algebra2',prerequisites:[]};if(!q.track)q.track=tp.track;if(!q.prerequisites)q.prerequisites=tp.prerequisites});   /* simulator and builder questions are added after core.js runs */
function el(id){return document.getElementById(id)}
function curStep(){return Z&&Z.steps&&Z.steps[Z.i]}
function trk(q){return q.track||(TOP[q.t]&&TOP[q.t].track)||'geometry'}

/* ---------- 1. hints: two per question, concept first, then the first step. Never the final answer ---------- */
function nz(s){return String(s).toLowerCase().replace(/\u2212/g,'-').replace(/[\s,]/g,'')}
function rx(s){return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')}
function leaks(h,q){var a=nz(ansText(q)||''),t=nz(h);if(!a)return false;
 if(a.length>=4)return t.indexOf(a)>-1;
 return new RegExp('(=|:|is|equals|\u2192)'+rx(a)+'(?![0-9.])').test(t)}
var GEN={short:'Write what you know and what you must find. Then pick the rule or formula that links them.',mcq:'Say in your own words what the question asks. Then test each choice against that.',proof:'Start from the given. Every new line needs a reason you can name.',order:'Think about what must happen first, before anything else depends on it.',match:'Start with the pair you are most sure about.'};
function bestCard(q){var cs=(STUDY&&STUDY.cards&&STUDY.cards[q.t])||[],qw=W3(q.q+' '+(q.o?q.o.join(' '):'')),best=null,bs=0;
 cs.forEach(function(c){var s=overlap(qw,W3(c[0]+' '+c[1]));if(s>bs){bs=s;best=c}});return best}
function conceptHint(q){var c=bestCard(q),h=c?c[0]+': '+c[1]+(c[2]?' ('+c[2]+')':''):'';
 if(!h||leaks(h,q))h=(STUDY&&STUDY.stuck&&STUDY.stuck[0])||GEN[q.type]||'Draw it and mark what you know.';return h}
function maskStep(s,q){s=s.replace(/\*\*/g,'');if(!leaks(s,q))return s;
 var i=Math.max(s.lastIndexOf('='),s.lastIndexOf(':'));if(i>8){var t=s.slice(0,i+1)+' \u2026';if(!leaks(t,q))return t}return ''}
function hsh(id){var n=0;for(var i=0;i<id.length;i++)n=(n*31+id.charCodeAt(i))>>>0;return n}
function cut(t,n){t=String(t).replace(/\*\*/g,'');return t.length>n?t.slice(0,n-1).replace(/\s+\S*$/,'')+'\u2026':t}
/* Second hint for questions whose worked solution is a single line (so there is no "first step" to show): each kind gets a hint that narrows the problem without giving the answer */
function tailor(q){var h='',id=q.id||'',k=hsh(id);
 if(q.type==='mcq'&&q.o&&q.o.length>=3){for(var j=0;j<q.o.length-1;j++){var w=1+(k+j)%(q.o.length-1),t='Cross one out: \u201c'+cut(q.o[w],80)+'\u201d is not the answer.';if(!leaks(t,q)){h=t;break}}}
 else if(q.type==='multi'&&q.o&&q.a){var no=[];q.o.forEach(function(x,i){if(q.a.indexOf(i)<0)no.push(i)});if(no.length)h='\u201c'+cut(q.o[no[k%no.length]],80)+'\u201d is NOT one of the correct choices.'}
 else if(q.type==='match'&&q.pairs&&q.pairs.length>=3){var p=q.pairs[k%q.pairs.length];h='One pair to start you off: \u201c'+cut(p[0],60)+'\u201d goes with \u201c'+cut(p[1],60)+'\u201d.'}
 else if(q.type==='order'&&q.items&&q.items.length>=3)h='The first step is \u201c'+cut(q.items[0],80)+'\u201d.'
 else if(q.type==='short'&&q.num&&typeof q.num.v==='number'&&isFinite(q.num.v)&&q.num.v!==0){var v=Math.abs(q.num.v),e=Math.floor(Math.log10(v)+1e-12),lo=Math.pow(10,e),hi=lo*10,fx=function(x){return String(+x.toPrecision(12))};
  h='The answer is a '+(q.num.v<0?'negative':'positive')+' number with size between '+fx(lo)+' and '+fx(hi)+'.'}
 else if(q.type==='short'&&!q.num){var a=String(shortAnswer(q)||'').replace(/\*\*/g,'').trim();if(a&&/[A-Za-z]/.test(a)){var wc=a.split(/\s+/).length,l=a.charAt(0);h='The answer is '+(wc===1?'one word':wc+' words')+' long and starts with \u201c'+l+'\u201d.'}}
 return h&&!leaks(h,q)?h:''}
function hintsFor(q){if(q.hints&&q.hints.length>=2)return q.hints.slice(0,3);
 var h1=conceptHint(q),h2='';if(q.sol&&q.sol.length>=2)h2=maskStep(q.sol[0],q);
 if(h2)return [h1,'First step: '+h2];var t=tailor(q);return [h1,t||GEN[q.type]||GEN.short]}
window.__hintsFor=hintsFor;window.__leaks=leaks;

function hintHTML(it){var hs=hintsFor(it.q),n=it.hn||0,h='';
 hs.slice(0,n).forEach(function(t,i){h+='<p class="hintp"><b>Hint '+(i+1)+'.</b> '+esc(t)+'</p>'});
 if(n<hs.length)h+='<button type="button" class="btn sec sm" id="hintnext">'+(n?'Show hint '+(n+1):'Show hint 1')+'</button>';
 else h+='<p class="small mute">That is every hint. Use the menu (\u22ef) to see a worked example.</p>';
 return h}
function revealHint(){var st=curStep();if(!st||st.k!=='try'||st.it.done||Z.nofb)return false;var it=st.it,hs=hintsFor(it.q);
 if((it.hn||0)<hs.length){it.hn=(it.hn||0)+1;it.help=Math.max(it.help||0,1)}
 var d=el('hintd');if(d){d.open=true;el('hintbody').innerHTML=hintHTML(it)}return true}

/* ---------- 2. error reasons: conceptual, reading or execution ---------- */
function classify(it){var q=it.q,exp=AX.priorSec(q.type,AX.diffOf(q))*1000,fast=it.ms&&it.ms<exp*.3,r={cause:'conceptual',tag:null,close:false};
 function set(tag){var m=MIS[tag];r.tag=tag;if(m){r.cause=m[0];r.close=!!m[2]}return r}
 if(q.type==='mcq'){var m=q.mis&&q.mis[it.sel[0]];if(m&&MIS[m])return set(m);if(fast){r.cause='reading';return r}return r}
 if(q.type==='short'&&q.num&&q.num.v!==undefined){var p=parseNum(it.val||''),v=q.num.v;
  if(p&&isFinite(p.v)){var g=p.v,close=function(a,b){return b!==0&&Math.abs(a-b)/Math.abs(b)<=.02};
   if(v!==0&&close(g,-v))return set('sign');
   if(v!==0&&(close(g,v*Math.PI/180)||close(g,v*180/Math.PI)))return set('unit');
   if(v!==0&&g!==0&&close(g,1/v))return set('invert');
   var nums=(String(q.q).replace(/\u2212/g,'-').match(/-?\d+(?:\.\d+)?/g)||[]).map(Number);
   if(nums.some(function(n){return Math.abs(n-g)<1e-9}))return set('misread');
   if(v!==0&&Math.abs(g-v)/Math.abs(v)<=.1)return set('arith')}}
 if(fast){r.cause='reading';r.tag='misread'}
 return r}
window.__classify=classify;
var _ri3=resolveIt;resolveIt=function(it){var first=!it.done;_ri3.apply(this,arguments);
 if(first&&it.done&&Z&&Z.kind!=='diag'&&!it.skipped){if(it.ok){reviewOk(it)}else{it.cls=classify(it);logErr(it)}}};
function logErr(it){var q=it.q,c=it.cls,d=dayN(),e=S.err[q.id]||(S.err[q.id]={t:q.t,k:0,n:0,d:0});
 e.c=c.cause;e.g=c.tag||'';e.n++;e.ts=Date.now();e.tr=trk(q);
 if(!e.d||d>=e.d){e.k=0;e.d=d+GAP[c.cause]}      /* a retry on the same day does not move the date */
 var m=S.mem[q.id];if(m)m[1]=e.d;
 var ks=Object.keys(S.err);if(ks.length>MAXERR){ks.sort(function(a,b){return S.err[a].ts-S.err[b].ts});for(var i=0;i<ks.length-MAXERR;i++)delete S.err[ks[i]]}}
function reviewOk(it){var e=S.err[it.q.id];if(!e||it.help>0)return;var d=dayN();if(d<e.d)return;    /* only counts once the review date has come */
 e.k++;if(e.k>=2){delete S.err[it.q.id];return}
 e.d=d+WEEK;var m=S.mem[it.q.id];if(m)m[1]=e.d}
function errDue(){var d=dayN(),o=[];for(var id in S.err){var e=S.err[id];if(QI[id]===undefined)continue;if(e.d<=d)o.push(id)}
 return o.sort(function(a,b){return S.err[a].d-S.err[b].d})}
function weak(){var by={};for(var id in S.err){var e=S.err[id],k=e.t+'|'+(e.g||e.c);by[k]=by[k]||{t:e.t,g:e.g,c:e.c,n:0};by[k].n++}
 return Object.keys(by).map(function(k){return by[k]}).sort(function(a,b){return b.n-a.n}).slice(0,4)}
window.__errDue=errDue;window.__weakSkills=weak;

/* ---------- 3. feedback: correct, close, needs review, and always a next step ---------- */
var CAUSE={conceptual:['The idea needs another look.','Read the key idea, then try a twin.'],reading:['A detail in the question was missed.','Re-read the question and underline the numbers, then try a twin.'],execution:['The idea is right; a small slip got in.','Redo the last step slowly, then try a twin.']};
function trapText(q,cls){if(cls&&cls.tag&&MIS[cls.tag])return MIS[cls.tag][1];if(q.trap)return q.trap.replace(/^Watch out for:\s*/i,'');
 var dd=window.topicDD&&topicDD({unit:{id:q.t}});return dd&&dd.trap?dd.trap:''}
function decorate(){var z=Z,st=curStep();if(!z||z.fin||!st)return;var s=el('sess');if(!s)return;var body=s.querySelector('.s-body');if(!body)return;
 var q=st.it&&st.it.q;
 if(st.k==='try'&&q){var pre='<div class="trrow">'+badge(trk(q))+(st.ph?'<span class="phase">'+esc(st.ph)+'</span>':'')+'</div>';body.insertAdjacentHTML('afterbegin',pre);
  var it=st.it;
  if(!it.done&&!z.nofb){var card=body.querySelector('.card')||body;
   body.insertAdjacentHTML('beforeend','<details class="drawer" id="hintd"'+(it.hn?' open':'')+'><summary>Hints <kbd>H</kbd></summary><div class="dbody" id="hintbody" role="status" aria-live="polite">'+hintHTML(it)+'</div></details>'+
    '<details class="drawer" id="refd"><summary>Reference <span class="small mute">formulas, unit circle</span></summary><div class="dbody" id="refbody"></div></details>')}
  var sh=s.querySelector('.sheet.bad');
  if(sh&&it.done&&!it.ok&&!z.nofb){var c=it.cls||classify(it),h3=sh.querySelector('h3');if(h3)h3.textContent=c.close?'Close':'Needs review';
   var t=trapText(q,c),cz=CAUSE[c.cause],box=sh.querySelector('h3').parentNode;
   var fb='<div class="small fbx"><b>What happened:</b> '+esc(cz[0])+(c.close?' Your answer is close.':'')+'</div>'+(t?'<div class="small fbx"><b>Watch out for:</b> '+esc(t)+'</div>':'')+'<div class="small fbx"><b>Next:</b> '+esc(cz[1])+'</div>',ch=box.children,at=null;
   for(var ci=0;ci<ch.length;ci++)if(ch[ci].querySelector&&(ch[ci].tagName==='BUTTON'||ch[ci].querySelector('button'))){at=ch[ci];break}
   if(at)at.insertAdjacentHTML('beforebegin',fb);else box.insertAdjacentHTML('beforeend',fb)}}
 else if(st.k==='explain'&&st.it){var q2=st.it.q,tt=trapText(q2,st.it.cls),ex=body.querySelector('.card.explain');
  if(ex&&tt&&!ex.querySelector('.trapx'))ex.insertAdjacentHTML('beforeend','<div class="step trapx"><b>Watch out for:</b> '+esc(tt)+'</div>')}
 else if(st.k==='card'){body.insertAdjacentHTML('afterbegin','<div class="trrow">'+badge(st.tr||(z.unit&&z.unit.track)||'geometry')+(st.ph?'<span class="phase">'+esc(st.ph)+'</span>':'')+'</div>')}}
var TI={geometry:'<path d="M3 13 L8 3 L13 13 Z"/>',algebra2:'<path d="M4 13 C4 4 8 3 9 8 C10 13 12 12 13 3"/>',trig:'<path d="M2 8 C4 1 6 1 8 8 C10 15 12 15 14 8"/>'};
function badge(t){var n=TR[t]||{name:t,short:t};return '<span class="tbadge t-'+t+'"><svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+(TI[t]||'')+'</svg>'+esc(n.name)+'</span>'}
window.__trackBadge=badge;
/* track badge on every unit of the Course list (matched by title, so it follows whatever order the list uses) */
var _route=route;route=function(){_route.apply(this,arguments);
 [].forEach.call(document.querySelectorAll('.cunit .chead b'),function(h){if(h.parentNode.querySelector('.tbadge'))return;
  var u=(P.units||[]).filter(function(x){return x.title===h.textContent})[0];if(u&&u.track)h.insertAdjacentHTML('afterend','<span class="tbadge-row">'+badge(u.track)+'</span>')})};
var _ds2=drawSess;drawSess=function(){var r=_ds2.apply(this,arguments);try{decorate()}catch(e){}return r};

/* ---------- 4. lesson flow: goal + prerequisite check, worked example, guided practice, mastery check ---------- */
function autoGoal(L){var p=String(L.title||'').split(/\s*[\u00b7:]\s*/).filter(Boolean).map(function(x){return x.toLowerCase()});return 'By the end you can handle: '+p.join(', ')+'.'}
function preQuestion(u){var ps=(TOP[u.id]&&TOP[u.id].prerequisites)||[],pool=[];
 QS.forEach(function(q){if(ps.indexOf(q.t)>-1&&q.l===1&&(q.type==='mcq'||q.type==='short')&&(!window.__taught||__taught(q.t)))pool.push(q.id)});
 if(!pool.length)return null;var fresh=pool.filter(function(id){return !S.seen[id]});pool=fresh.length?fresh:pool;return pool[Math.floor(Math.random()*pool.length)]}
var _ls2=lessonSteps;lessonSteps=function(u,L,mode){var st=_ls2.apply(this,arguments),m=mode||lessonMode(u,L),tr=u.track||(TOP[u.id]&&TOP[u.id].track);
 st.forEach(function(s){s.tr=tr;s.ph=s.k==='card'?'Learn':s.k==='explain'?'Worked example':'Guided practice'});
 if(m==='review')return st;
 var head=[];
 if(!L.bridge){head.push({k:'card',c:{h:'Goal',t:L.goal||autoGoal(L),f:(TOP[u.id]&&TOP[u.id].prerequisites&&TOP[u.id].prerequisites.length)?'First, a quick check of what this builds on.':''},ut:u.title+' \u00b7 Goal',tr:tr,ph:'Goal and prerequisite check'});
  var pq=preQuestion(u);if(pq)head.push({k:'try',it:mkItem(pq),tr:tr,ph:'Prerequisite check'})}
 else st.forEach(function(s,i){if(s.k==='try'&&s.it&&s.it.id===L.pre){s.ph='Prerequisite check'}});
 var have={};st.forEach(function(s){if(s.it)have[s.it.id]=1});
 var ids=(L.check||[]).filter(function(id){return QI[id]!==undefined&&!have[id]});
 if(!ids.length)ids=pickPool([u.id],6,[2]).filter(function(id){return !have[id]}).slice(0,2);
 var tail=ids.slice(0,2).map(function(id){return {k:'try',it:mkItem(id),tr:tr,ph:'Mastery check'}});
 return head.concat(st,tail)};

/* ---------- 5. interleaving: 20-30% of a topic practice set comes from earlier skills it builds on ---------- */
function preTopics(tops){var out={},add=function(t,d){((TOP[t]&&TOP[t].prerequisites)||[]).forEach(function(p){if(!out[p]){out[p]=1;if(d>1)add(p,d-1)}})};tops.forEach(function(t){add(t,2)});
 tops.forEach(function(t){delete out[t]});return Object.keys(out).filter(function(t){return !window.__taught||__taught(t)})}
var _cp3=coachPick;coachPick=function(o){
 if(!Z||!o||!o.topics||o.topics.length>3||!(Z.kind==='quick'||Z.kind==='adaptive'))return _cp3.call(this,o);
 var il=Z.il||(Z.il={n:0,t:0}),ratio=il.t?il.n/il.t:0,want=il.t>=2&&(ratio<.2||(ratio<.3&&Math.random()<.5)),pre=want?preTopics(o.topics):[],id=null;
 if(pre.length){id=_cp3.call(this,Object.assign({},o,{topics:pre}));if(id){il.n++;il.t++;return id}}
 id=_cp3.call(this,o);if(id)il.t++;return id};

/* ---------- 6. review queue on the Today screen ---------- */
var _vl2=viewLearn;viewLearn=function(){var h=_vl2.apply(this,arguments),n=Object.keys(S.err).length;if(!n&&!(S.total>=10))return h;
 var due=errDue(),wk=weak(),c='<section class="card revq" aria-labelledby="revh"><h3 id="revh">Review queue</h3>';
 if(!n)c+='<p class="small mute">No missed questions waiting. Anything you miss comes back here 2 to 7 days later.</p>';
 else{c+='<p>'+(due.length?'<b>'+due.length+'</b> missed question'+(due.length>1?'s are':' is')+' ready to revisit.':'Nothing is due yet. <span class="mute">'+n+' missed question'+(n>1?'s':'')+' scheduled.</span>')+'</p>';
  if(wk.length)c+='<ul class="wk">'+wk.map(function(w){var nm=w.g&&MIS[w.g]?MIS[w.g][1]:(w.c+' misses');return '<li><span class="cz cz-'+w.c+'">'+esc(w.c)+'</span> '+esc((TOP[w.t]||{}).name||w.t)+': '+esc(nm)+' <span class="mute">('+w.n+')</span></li>'}).join('')+'</ul>';
  if(due.length)c+='<button type="button" class="btn block" id="errrev">Review now</button>'}
 c+='</section>';
 var i=h.indexOf('<button class="card prc"');if(i<0)i=h.indexOf('<div class="cont">');return i<0?h+c:h.slice(0,i)+c+h.slice(i)};

/* ---------- 7. drawers (reference loads on first open), keyboard, batched saves ---------- */
function loadRef(cb,fail){if(window.__ref)return cb();var s=document.createElement('script');s.src=__REFSRC;s.onload=cb;s.onerror=fail;document.head.appendChild(s)}
function fillRef(tab){var b=el('refbody');if(!b)return;var st=curStep(),t=st&&st.it?trk(st.it.q):'geometry';b.setAttribute('aria-busy','true');b.innerHTML='<p class="small mute">Loading\u2026</p>';
 loadRef(function(){var bb=el('refbody');if(!bb)return;bb.removeAttribute('aria-busy');
  var tabs=[['sheet',(TR[t]||{}).name+' formulas'],['circle','Unit circle']];
  bb.innerHTML='<div class="reftabs" role="tablist">'+tabs.map(function(x){return '<button type="button" role="tab" class="btn sec sm" data-reftab="'+x[0]+'" aria-selected="'+(x[0]===tab)+'">'+esc(x[1])+'</button>'}).join('')+'</div><div class="refpane">'+__ref.html(t,tab==='circle'?'circle':'sheet')+'</div>';bb.dataset.tab=tab},
  function(){var bb=el('refbody');if(bb){bb.removeAttribute('aria-busy');bb.innerHTML='<p class="small">The reference could not load. Check your connection. <button type="button" class="btn sec sm" id="refretry">Try again</button></p>'}})}
document.addEventListener('toggle',function(e){var d=e.target;if(d&&d.id==='refd'&&d.open&&!el('refbody').dataset.tab)fillRef('sheet')},true);
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;
 if(t.closest('#hintnext')){revealHint();return}
 if(t.closest('#refretry')){fillRef('sheet');return}
 var rt=t.closest('[data-reftab]');if(rt){fillRef(rt.dataset.reftab);return}
 if(t.closest('#errrev')){var ids=errDue().slice(0,10);if(ids.length)startFromIds(ids,'Spaced review')}});
function typing(e){var t=e.target,n=t&&t.tagName;return n==='INPUT'||n==='TEXTAREA'||n==='SELECT'||(t&&t.isContentEditable)}
document.addEventListener('keydown',function(e){if(!Z||Z.fin||e.ctrlKey||e.metaKey)return;var st=curStep();if(!st)return;
 var k=e.key;
 if((k==='h'||k==='H')&&(e.altKey||!typing(e))&&st.k==='try'){if(revealHint())e.preventDefault();return}
 if(typing(e)||e.altKey)return;
 if(k>='1'&&k<='9'&&st.k==='try'&&!st.it.done&&st.it.q.type==='mcq'){var o=document.querySelectorAll('#sess .opt')[+k-1];if(o){o.click();e.preventDefault()}return}
 if(k==='Enter'&&!(e.target.closest&&e.target.closest('button,a,summary'))){var b=el('nx')||el('go')||el('chk');if(b&&!b.disabled){b.click();e.preventDefault()}}});
var _sv2=save,pend=0,tm=0;
function flush(){if(tm){clearTimeout(tm);tm=0}if(pend){pend=0;_sv2()}}
save=function(){pend=1;if(!tm)tm=setTimeout(flush,700)};      /* batch: many answers in a row make one write */
window.__flushSave=flush;
document.addEventListener('visibilitychange',function(){if(document.hidden)flush()});window.addEventListener('pagehide',flush);
var _cs=closeSess;closeSess=function(){var r=_cs.apply(this,arguments);flush();return r};
var _fs=finishSess;finishSess=function(){var r=_fs.apply(this,arguments);flush();return r};
})();

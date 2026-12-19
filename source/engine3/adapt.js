/* ===== Axiom Adaptive Engine: glue between adapt_core.js (pure math) and the app =====
   Times every question, updates per-topic ability/fluency/streaks, ranks the next question,
   runs the staircase placement check, and shows Math Validation readiness. */
(function(){
if(typeof AX==='undefined')return;
S.ax=S.ax||{tops:{},tm:{}};if(!S.ax.tops)S.ax.tops={};if(!S.ax.tm)S.ax.tm={};
var GEO=['bas','log','par','tri','quad','sim','rt','cir','con','area','sol','crd','trn'].filter(function(t){return TOP[t]}),
    ALG=['eq','lin','sys','exp','fac','rad','qdr'].filter(function(t){return TOP[t]}),
    IS_APEX=GEO.length>=10&&ALG.length>=5;
function T(t){var a=S.ax.tops[t];if(!a){a=AX.newTopic();var st=S.stat[t]||[0,0];a.th=S.th[t]||0;a.n=st[1]||0;a.ema=S.ema&&S.ema[t]!==undefined?S.ema[t]:.5;a.sd=a.n?Math.max(.45,1.2-.05*a.n):1.2;a.last=a.n?dayN()-1:0;S.ax.tops[t]=a}return a}
window.__axTopic=T;
/* ---- time on a question, not counting time the tab was hidden ---- */
var hid=0,hidAt=0;
document.addEventListener('visibilitychange',function(){if(document.hidden)hidAt=Date.now();else if(hidAt){hid+=Date.now()-hidAt;hidAt=0}});
var AXMS={};
function elapsed(it){if(!it.ax0)return null;var e=Date.now()-it.ax0-(hid-it.axh)-(hidAt?Date.now()-hidAt:0);return Math.max(500,Math.min(6e5,e))}
var _ds=drawSess;drawSess=function(){var r=_ds.apply(this,arguments);try{var st=Z&&Z.steps[Z.i];if(st&&st.k==='try'&&st.it&&!st.it.done&&!st.it.ax0){st.it.ax0=Date.now();st.it.axh=hid}}catch(e){}return r};
/* ---- update the model after every graded answer ---- */
var _cu=coachUpdate;coachUpdate=function(q,ok,helped){
 var t=T(q.t),prev=S.ls&&S.ls[q.id];_cu.apply(this,arguments);
 var b=AX.diffOf(q),ms=AXMS[q.id];delete AXMS[q.id];if(ms==null)ms=AX.priorSec(q.type,b)*1000;
 var r=AX.update(t,S.ax.tm,{type:q.type,b:b,ok:ok,helped:!!helped,ms:ms,day:dayN(),gap:prev?(Date.now()-prev)/864e5:0});
 S.th[q.t]=Math.round(t.th*1000)/1000;S.ema[q.t]=Math.round(t.ema*1000)/1000;S.rn[q.t]=t.s;
 if(r.rush)S.ax.rush=(S.ax.rush||0)+1};
var _ri=resolveIt;resolveIt=function(it){var first=!it.done,st=null;
 if(first){var e=elapsed(it);if(e!=null){it.ms=e;AXMS[it.id]=e}st=Z&&Z.steps.filter(function(s){return s.it===it})[0]}
 var r=_ri.apply(this,arguments);if(first&&st&&st.dx&&Z&&Z.kind==='diag')diagStep(st,it);return r};
/* ---- choose the next question ---- */
function modeW(){var k=Z&&Z.kind;return k==='review'?{due:2,nw:.3,weak:.6}:k==='lesson'?{due:.6,nw:1.2,weak:.8}:(k==='quick'||k==='adaptive')?{due:.9,nw:.5,weak:1.5}:k==='mock'?{due:.3,nw:.6,weak:1}:{due:1,nw:.5,weak:1}}
coachPick=function(o){
 var ex=o.exclude||[],d=dayN(),now=Date.now(),W=modeW(),dueOn=(o.dueLeft===undefined||o.dueLeft>0),tops={},due={},recent={},seen={},fps=S.rf||[],last=[],best=null,bs=-1e9;
 W.due=W.due*(dueOn?1:.1);
 (o.last||[]).forEach(function(t,i){last.push({t:t,type:null})});
 if(Z&&Z.seenQ)Z.seenQ.slice(-3).forEach(function(id,i,a){var q=QS[QI[id]];if(q){var x=last[last.length-a.length+i];if(x)x.type=q.type;else last.push({t:q.t,type:q.type})}});
 for(var id in S.mem){var m=S.mem[id];seen[id]=1;if(m[1]<=d)due[id]=d-m[1]}
 for(var id2 in S.ls)if(now-S.ls[id2]<20*6e4)recent[id2]=1;
 for(var i=0;i<QS.length;i++){var q=QS[i];
  if(o.topics&&o.topics.indexOf(q.t)<0)continue;if(ex.indexOf(q.id)>-1)continue;if(o.types&&o.types.indexOf(q.type)<0)continue;
  if(!tops[q.t])tops[q.t]=T(q.t);
  var s=AX.rank(q,{tops:tops,target:o.target,due:due,seen:seen,recent:recent,fps:fps,last:last,W:W,rand:Math.random});
  if(s>bs){bs=s;best=q}}
 return best&&best.id};
/* ---- teach first: never test a topic the student has not been taught ----
   A topic counts as taught when a lesson in it is finished, the placement check showed it is known,
   or the student has already shown mastery. Otherwise questions from it are held back and the lesson comes first. */
function unitOf(t){for(var i=0;i<UN.length;i++)if(UN[i].id===t)return UN[i];return null}
function taught(t){var u=unitOf(t);if(!u||!u.lessons||!u.lessons.length)return true;
 var us=S.un&&S.un[t];if(us&&us.d)for(var k in us.d)if(us.d[k])return true;
 if(S.dgr&&S.dgr[t]===1)return true;
 var m=mastery(t);return m.n>=8&&m.acc>=.75}
window.__taught=taught;
function firstLesson(t){var u=unitOf(t);if(!u)return null;var us=(S.un&&S.un[t]&&S.un[t].d)||{};return{u:u,L:u.lessons.filter(function(l){return !us[l.id]})[0]||u.lessons[0]}}
var _cp0=coachPick;coachPick=function(o){var tp=(o.topics||ALL).filter(taught);if(!tp.length)return null;var o2={};for(var k in o)o2[k]=o[k];o2.topics=tp;return _cp0.call(this,o2)};
var _di=dueIds;dueIds=function(topics){return _di.apply(this,arguments).filter(function(x){return taught(QS[QI[x[0]]].t)})};
var _sp=startPractice;startPractice=function(topics,n){var all=topics&&topics.length?topics:ALL,tg=all.filter(taught);
 if(!tg.length){var f=null;for(var i=0;i<all.length&&!f;i++)f=firstLesson(all[i]);
  if(f){toast('Learn this first: '+f.u.title);return startLesson(f.u.id,f.L.id)}}
 return _sp.call(this,tg.length?tg:all,n)};
var _sb=startBlitz,gateOn=false,_pp=pickPool;pickPool=function(ids,n,lv){return _pp.call(this,gateOn?ids.filter(taught):ids,n,lv)};
startBlitz=function(){var any=ALL.some(taught);if(!any){var nl=nextLesson();if(nl){toast('Learn something first: '+nl.u.title);return startLesson(nl.u.id,nl.L.id)}}
 gateOn=true;try{return _sb.apply(this,arguments)}finally{gateOn=false}};
/* ---- mastery loop: a miss keeps the same kind of question coming until it sticks ----
   A "skill" is topic + question type + generator family. After a miss, fresh questions of the SAME skill are
   scheduled (3, then 4 steps later) until the student gets LOCK in a row right on fresh questions.
   Easier siblings are preferred after a second miss. After 5 failed tries the loop pauses for the session
   and stays open, so the next sessions start with that skill first. Mock tests and the placement check are exempt. */
var LOCK=2,LTRY=5,LCAP=14;
function loops(){S.ax=S.ax||{};return S.ax.loop||(S.ax.loop={})}
function ot(q){var o=QS[QI[q.id]];return o?o.type:q.type}   /* the pack's question type: some questions are shown as other widgets (e.g. tune) */
function lkey(q){return q.t+'|'+ot(q)+'|'+(q.fp||'')}
function loopOn(){return Z&&!Z.nofb&&Z.kind!=='mock'&&Z.kind!=='diag'}
function sibling(q,easier,avoid){var best=null,bs=-1e9,qw=W3(q.q);
 QS.forEach(function(c){if(c.id===q.id||c.t!==q.t||c.type!==ot(q)||avoid.indexOf(c.id)>-1)return;
  var s=(c.fp===q.fp?6:0)+overlap(qw,W3(c.q))*.5+(S.seen[c.id]?-2:1)+(easier?(c.l<q.l?3:c.l===q.l?0:-4):(c.l<=q.l?1:-3))+Math.random();
  if(s>bs){bs=s;best=c}});return best&&best.id}
function loopAvoid(){var a=(Z.seenQ||[]).slice();Z.steps.forEach(function(st){if(st.it)a.push(st.it.id)});return a}
function loopResult(it){if(!loopOn()||!it.q||it.scaf)return;var L=loops(),k=lkey(it.q),e=L[k];
 if(it.ok){if(e&&e.open){e.ok++;e.last=Date.now();if(e.ok>=LOCK){e.open=0;e.stuck=0;e.done=Date.now();Z.loopLocked=(Z.loopLocked||0)+1;toast('Locked in: '+((TOP[it.q.t]||{}).name||'that skill'))}}return}
 if(!e)e=L[k]={t:it.q.t,ty:ot(it.q),fp:it.q.fp||'',ok:0,miss:0,tries:0};
 e.miss++;e.ok=0;e.last=Date.now();if(e.open)e.tries++;e.open=1;e.stuck=0}
window.loopNext=function(it){if(!loopOn()||!it.done||!it.q||it.scaf)return false;var L=loops(),k=lkey(it.q),e=L[k];if(!e||!e.open)return false;
 if(e.tries>=LTRY){e.stuck=1;Z.loopStop=Z.loopStop||{};if(!Z.loopStop[k]){Z.loopStop[k]=1;toast('This one needs more practice. We will start with it next time.')}return false}
 if((Z.loopN||0)>=LCAP)return false;
 for(var i=Z.i+1;i<Z.steps.length;i++)if(Z.steps[i].loopk===k)return true;
 var sid=sibling(it.q,e.miss>=2,loopAvoid());if(!sid)return false;
 var need=Math.max(1,LOCK-e.ok),at=Math.min(Z.steps.length,Z.i+1+(e.tries?3:2)+(e.ok?1:0));
 Z.seenQ&&Z.seenQ.push(sid);Z.loopN=(Z.loopN||0)+1;
 Z.steps.splice(at,0,{k:'try',it:mkItem(sid),follow:true,loopk:k,loopn:need});return true};
var _ri2=resolveIt;resolveIt=function(it){var first=!it.done;_ri2.call(this,it);if(first&&it.done)loopResult(it)};
function openLoopPick(o){if(!Z||!loopOn()||(Z.loopPick||0)>=3)return null;var L=loops(),ex=(o&&o.exclude)||[],best=null,bt=-1;
 for(var k in L){var e=L[k];if(!e.open||!taught(e.t)||(o&&o.topics&&o.topics.indexOf(e.t)<0))continue;
  var q=null;for(var i=0;i<QS.length;i++){if(QS[i].t===e.t&&QS[i].type===e.ty&&QS[i].fp===e.fp){q=QS[i];break}}
  if(!q)continue;var sid=sibling(q,e.miss>=2,ex.concat(loopAvoid()));if(sid&&e.last>bt){bt=e.last;best=sid}}
 if(best)Z.loopPick=(Z.loopPick||0)+1;return best}
var _cp1=coachPick;coachPick=function(o){return openLoopPick(o)||_cp1.call(this,o)};
/* ---- placement check: short staircase per topic; geometry gets up to 3 items, algebra prerequisites 1 (2 if missed) ---- */
function pickDiag(t,b,used,lastTypes){
 var c=QS.filter(function(q){return q.t===t&&used.indexOf(q.id)<0&&q.type!=='multi'&&q.type!=='proof'&&AX.diffOf(q)<=2});if(!c.length)return null;
 c.forEach(function(q){q._d=Math.abs(AX.diffOf(q)-b)+(lastTypes.indexOf(q.type)>-1?.5:0)+Math.random()*.25});
 c.sort(function(a,b2){return a._d-b2._d});return c[0].id}
function startDiag(){
 var focus=IS_APEX?GEO:[],probe=IS_APEX?ALG:ALL.slice(),steps=[],used=[],lt=[];
 focus.concat(probe).forEach(function(t,i){var id=pickDiag(t,0,used,lt);if(!id)return;used.push(id);lt.push(QS[QI[id]].type);if(lt.length>2)lt.shift();
  steps.push({k:'try',it:mkItem(id),dx:{t:t,d:AX.diagStart(),probe:focus.indexOf(t)<0,used:used}})});
 for(var i=steps.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),x=steps[i];steps[i]=steps[j];steps[j]=x}
 startSess({kind:'diag',title:'Placement check',steps:steps,nofb:true});Z.dres={};Z.dlog=[]}
window.__startDiag=startDiag;
function diagStep(st,it){
 var dx=st.dx,q=it.q,b=AX.diffOf(q),r={b:b,type:q.type,ok:!!it.ok};Z.dlog.push({t:dx.t,type:q.type,b:b,ok:r.ok,ms:it.dk?null:it.ms});
 if(it.dk){Z.dres[dx.t]={done:true,th:-1.4,sd:.8,dk:1};return}   /* said 'I have not learned this': no easier follow-ups needed */
 var res=dx.probe&&dx.d.resp.length===0&&r.ok?(dx.d.resp.push(r),{done:true,th:AX.map(dx.d.resp),sd:1}):AX.diagNext(dx.d,r,dx.probe?2:3);
 if(res.done){Z.dres[dx.t]=res;return}
 var nid=pickDiag(dx.t,res.nextB,dx.used,[q.type]);if(!nid){Z.dres[dx.t]={done:true,th:AX.map(dx.d.resp),sd:1};return}
 dx.used.push(nid);var at=Math.min(Z.steps.length,Z.i+1+Math.floor(Math.random()*5));
 Z.steps.splice(at,0,{k:'try',it:mkItem(nid),dx:dx});Z.mains++}
var _fs=finishSess;finishSess=function(){var z=Z,was=z&&z.fin;_fs.apply(this,arguments);
 if(z&&!was&&z.fin&&z.kind==='diag'&&z.dres){S.dgr=S.dgr||{};
  for(var t in z.dres){var r=z.dres[t],tp=T(t);AX.diagApply(tp,r);S.th[t]=tp.th;S.ema[t]=Math.round(tp.ema*1000)/1000;S.rn[t]=0;S.dgr[t]=tp.th>=-.2?1:0;S.mem=S.mem||{}}
  (z.dlog||[]).forEach(function(l){if(l.ms)AX.timingUpdate(S.ax.tm,l.type,l.b,l.ms,l.ok)});
  S.dg=today();save()}};
/* ---- Math Validation readiness card on the Learn screen (Apex only) ---- */
function nameList(a){return a.map(function(t){return esc(TOP[t].name)}).join(', ')}
function readinessCard(){
 if(!IS_APEX||!S.dg||S.dg==='skip')return '';
 var w={};GEO.forEach(function(t){w[t]=1});ALG.forEach(function(t){w[t]=.5});
 var tops={};for(var k in w)tops[k]=T(k);var r=AX.readiness(tops,w);
 var weak=GEO.concat(ALG).filter(function(t){return tops[t].n>=3}).sort(function(a,b){return AX.pMaster(tops[a])-AX.pMaster(tops[b])}).slice(0,3);
 var fl=0,n=0;GEO.forEach(function(t){if(tops[t].n>=3){fl+=tops[t].flu;n++}});fl=n?fl/n:0;
 var pace=!n?'Answer a few more questions to measure your speed.':fl>=.6?'Your speed is on track for a timed test.':fl>=.4?'Speed is building. Short questions in a row will help.':'Accuracy first, then speed. Keep each answer calm and steady.';
 var label=r.ready?'Ready':r.score>=60?'Getting close':'Building up';
 return '<section class="rdy" aria-labelledby="rdyh"><div class="rdy-top"><h3 id="rdyh">Math Validation readiness</h3><p class="rdy-n"><b>'+r.score+'%</b> <span>'+label+'</span></p></div>'
  +'<div class="rdy-bar" role="img" aria-label="'+r.score+' percent ready, '+label+'"><i style="transform:scaleX('+(r.score/100)+')"></i></div>'
  +'<p class="small mute">'+(weak.length?'Next focus: '+nameList(weak)+'. ':'')+pace+'</p></section>'}
window.__axReadiness=readinessCard;
})();

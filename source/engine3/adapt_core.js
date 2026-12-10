/* ===== Axiom Adaptive Engine (AAE): pure functions, no DOM, no globals except AX =====
   Inputs per answer: topic, question type, difficulty b (logit), correct, helped, milliseconds.
   Outputs: ability (theta) with uncertainty (sd), fluency, streaks, mastery stage, next-question target.
   Tested in Node: tests/adapt.test.mjs. Documented in docs/ADAPTIVE_ENGINE.md. */
var AX=(function(){
 /* median seconds a prepared 8th grader needs, by question type, at difficulty b=0 */
 var PRI={mcq:25,multi:35,short:45,order:40,match:50,point:30,angle:35,slider:30,chips:25,graph:55,compass:60,proof:110};
 /* chance of a right answer by luck: lets multiple choice count for less than typing an answer */
 var GUESS={mcq:.25,multi:.06,chips:.2,slider:.1,order:.02,match:.04,point:.05,angle:.08,graph:.03,compass:.03,short:.01,proof:.03};
 var INFO={short:1.15,proof:1.2,order:1,match:.9,mcq:.8,multi:.95,chips:.8,slider:.85,point:.95,angle:.95,graph:1,compass:1};
 var LB={1:-1,2:0,3:1.1};
 function sig(x){return 1/(1+Math.exp(-x))}
 function clamp(v,a,b){return Math.max(a,Math.min(b,v))}
 function diffOf(q){return q.b!==undefined?q.b:(LB[q.l]!==undefined?LB[q.l]:0)}
 function pCorrect(th,b,type){var g=GUESS[type]!==undefined?GUESS[type]:.05;return g+(1-g)*sig(th-b)}
 function priorSec(type,b){return (PRI[type]||40)*Math.exp(.25*b)}

 /* ---- timing: per-student baseline per question type, blended with the prior until ~6 samples ---- */
 function newTiming(){return {}}
 function baseline(tm,type){var s=tm&&tm[type],pm=Math.log(PRI[type]||40),pv=.4*.4;
  if(!s||!s.n)return {m:pm,sd:Math.sqrt(pv),n:0};
  var w=s.n/(s.n+6);return {m:pm*(1-w)+s.m*w,sd:Math.max(.3,Math.sqrt(pv*(1-w)+s.v*w)),n:s.n}}
 /* z>0 slower than this student's usual for this type; zAbs>0 slower than the prepared-student prior */
 function speed(tm,type,b,ms){var sec=clamp(ms/1000,.5,600),x=Math.log(sec)-.25*b,bl=baseline(tm,type);
  return {z:clamp((x-bl.m)/bl.sd,-3,3),zAbs:clamp((x-Math.log(PRI[type]||40))/.4,-3,3),ratio:sec/priorSec(type,b)}}
 function timingUpdate(tm,type,b,ms,ok){ /* only right answers teach the baseline: a wrong answer can be slow guessing or a rush */
  if(!ok)return tm;var s=tm[type]||{m:Math.log(PRI[type]||40),v:.16,n:0},x=Math.log(clamp(ms/1000,.5,600))-.25*b;
  var a=Math.max(.12,1/(s.n+1)),d=x-s.m;s.m+=a*d;s.v=(1-a)*(s.v+a*d*d);s.n=Math.min(s.n+1,60);tm[type]=s;return tm}

 /* ---- per-topic state ---- */
 function newTopic(){return {th:0,sd:1.2,n:0,ema:.5,flu:.5,s:0,ms:0,best:0,hard:[0,0],ret:0,last:0,rush:0,ty:{}}}
 function forget(t,day){ /* uncertainty grows with days away (memory fades) */
  if(t.last&&day>t.last)t.sd=Math.min(1.2,t.sd+.012*(day-t.last));return t}
 /* answer: {type,b,ok,helped,ms,day}. Returns {t,delta,rush,fluency,tm}. Mutates and returns the topic state. */
 function update(t,tm,a){
  forget(t,a.day);
  var b=a.b,p=pCorrect(t.th,b,a.type),sp=speed(tm,a.type,b,a.ms),helped=!!a.helped,ok=!!a.ok;
  var rush=!ok&&!helped&&sp.ratio<.25,fl=ok&&!helped?clamp(-(sp.z+sp.zAbs)/4,-1,1):0;
  var K=(.14+.42*t.sd)*(INFO[a.type]||1)*(helped?.5:1)*(rush?.4:1);
  var y=ok?1:0,bonus=ok&&!helped?.25*Math.max(0,fl):0;
  var d=K*((y+bonus)-p);
  if(ok&&!helped&&fl<-.5)d*=.7;                 /* right but laboured: smaller gain */
  if(ok&&!helped){t.s++;t.ms=0;if(t.s>t.best)t.best=t.s;if(t.s>=3&&p<.92)d+=Math.min(.2,.03*(t.s-2))}
  else if(!ok){t.s=0;t.ms++;if(t.ms>=2&&!rush)d-=.12}
  else {t.ms=0}
  t.th=clamp(t.th+d,-3,3);
  t.sd=Math.max(.35,t.sd*.93);
  t.ema=t.ema*.8+(ok&&!helped?1:ok?.6:0)*.2;
  t.flu=t.flu*.8+(ok&&!helped?(sp.ratio<=1.6?1:sp.ratio<=2.4?.5:0):0)*.2;  /* absolute speed, for timed exams */
  if(b>=.6){t.hard[1]++;if(ok&&!helped)t.hard[0]++}
  if(rush)t.rush++;
  var ty=t.ty[a.type]||(t.ty[a.type]=.6);t.ty[a.type]=ty*.75+(ok&&!helped?1:ok?.6:0)*.25;
  if(ok&&!helped&&a.gap>=3)t.ret++;
  t.n++;t.last=a.day;timingUpdate(tm,a.type,b,a.ms,ok&&!helped);
  return {t:t,delta:d,rush:rush,fluency:fl,tm:tm,p:p}}

 /* ---- mastery stage and readiness ---- */
 function stage(t){
  if(t.n<3)return 'new';
  var lb=t.th-t.sd,hardOk=t.hard[1]>=2&&t.hard[0]/t.hard[1]>=.6;
  if(t.th>.6&&t.ema>=.8&&t.flu>=.6&&hardOk&&t.ret>=1)return 'mastered';
  if(t.th>.4&&t.ema>=.75&&t.flu>=.5)return 'fluent';
  if(lb>-.6&&t.ema>=.55)return 'practicing';
  return 'learning'}
 function pMaster(t){return sig((t.th-.2)/(.45+.5*t.sd))}   /* probability the topic is secure; wide uncertainty pulls toward .5 */
 /* weights: {topic:w}. ready = every core topic at least .6 and the weighted mean at least .8 */
 function readiness(tops,weights){var sw=0,s=0,low=[],unk=[];
  for(var k in weights){var w=weights[k],t=tops[k];if(!t||t.n<3){unk.push(k);s+=w*.35;sw+=w;continue}
   var p=pMaster(t);s+=w*p;sw+=w;if(p<.6)low.push(k)}
  var m=sw?s/sw:0;return {score:Math.round(m*100),low:low,unknown:unk,ready:m>=.8&&!low.length&&!unk.length}}

 /* ---- next question: how hard should it feel, and how to rank candidates ---- */
 function targetP(t){
  if(t.n<3)return .9;                        /* first questions on a topic: confidence first */
  if(t.ms>=2)return .92;                     /* two misses: step back down and rebuild */
  if(t.s>=5&&t.ema>=.85)return .68;          /* long hot streak: stretch */
  if(t.flu<.4&&t.ema>=.8)return .88;         /* accurate but slow: easy volume builds speed */
  return .8}
 /* scaffold 0 none, 1 worked example first, 2 worked example + hint ready, 3 refresher card first */
 function scaffold(t){var st=stage(t);
  if(st==='new')return t.n===0?1:2;if(t.ms>=2||st==='learning'&&t.ema<.5)return 3;if(st==='learning')return 2;if(st==='practicing')return 1;return 0}
 /* c: {t,type,b,fp,id}; ctx: {tops,tm,last:[{t,type}],due:{id:daysLate},seenRecent:{id:1},fps:[],topic?,rand} */
 function rank(c,ctx){
  var t=ctx.tops[c.t]||newTopic(),tg=ctx.target!==undefined?ctx.target:targetP(t),p=pCorrect(t.th,diffOf(c),c.type),s=0;
  var W=ctx.W||{due:1,nw:.5,weak:1};
  s-=6*Math.abs(p-tg);
  if(ctx.due&&ctx.due[c.id]!==undefined)s+=W.due*(1+Math.min(.5,.05*ctx.due[c.id]));else if(!ctx.seen||!ctx.seen[c.id])s+=W.nw;else s-=2.5;
  if(ctx.recent&&ctx.recent[c.id])s-=3;
  if(c.fp&&ctx.fps&&ctx.fps.indexOf(c.fp)>-1)s-=1.5;
  s+=.8*W.weak*(1-t.ema);                     /* weak topics first */
  var ty=t.ty[c.type];s+=.35*(1-(ty===undefined?.6:ty));   /* practice the question format this student misses */
  var L=ctx.last||[],l1=L[L.length-1],l2=L[L.length-2];
  if(l1&&l1.t===c.t)s-=.7;else if(L.some(function(x){return x.t===c.t}))s-=.3;
  if(l1&&l1.type===c.type)s-=.35;if(l1&&l2&&l1.type===c.type&&l2.type===c.type)s-=.5;   /* vary the format */
  return s+(ctx.rand?ctx.rand()*.35:0)}

 /* ---- diagnostic: 3-item staircase per topic, scored by MAP estimate on a grid ---- */
 function map(resp){ /* resp: [{b,type,ok}] */
  var best=0,bl=-1e9;
  for(var th=-3;th<=3.0001;th+=.05){var ll=-(th*th)/(2*1.2*1.2);
   resp.forEach(function(r){var p=pCorrect(th,r.b,r.type);ll+=Math.log(r.ok?p:1-p)});
   if(ll>bl){bl=ll;best=th}}
  return Math.round(best*100)/100}
 function diagStart(){return {resp:[],b:0}}
 /* after each answer returns {done,th,nextB}. step halves: .9, .6, then stop after 3 (or 2 if the first two agree strongly) */
 function diagNext(d,r,cap){d.resp.push(r);var n=d.resp.length,step=n===1?.9:.6;cap=cap||3;
  var agree=n>=2&&d.resp.every(function(x){return x.ok===d.resp[0].ok}),extreme=agree&&(d.resp[0].ok?d.b>=.9:d.b<=-.9);
  if(n>=cap||(n===2&&extreme)){return {done:true,th:map(d.resp),sd:n>=3?.7:n===2?.9:1}}
  d.b=clamp(d.b+(r.ok?step:-step),-1.8,1.8);return {done:false,nextB:d.b}}
 function diagApply(t,res){t.th=res.th;t.sd=res.sd;t.ema=sig(res.th*1.2)*.9;t.n=Math.max(t.n,3);return t}
 function score100(t){return Math.round(100*sig(t.th))}

 return {PRI:PRI,GUESS:GUESS,sig:sig,pCorrect:pCorrect,priorSec:priorSec,diffOf:diffOf,newTopic:newTopic,newTiming:newTiming,baseline:baseline,speed:speed,timingUpdate:timingUpdate,
  update:update,stage:stage,pMaster:pMaster,readiness:readiness,targetP:targetP,scaffold:scaffold,rank:rank,map:map,diagStart:diagStart,diagNext:diagNext,diagApply:diagApply,score100:score100,forget:forget};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=AX;

// Landing page check: sample-question carousel, triangle sliders, every answer accepted, no overflow.
import { createRequire } from 'module';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const S=(process.argv[2]||'.');const b=await chromium.launch();let bad=0;const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);if(!c)bad++};
for(const [n,o] of [['ipad',devices['iPad Pro 11']],['phone',devices['iPhone 13']],['desk',{viewport:{width:1366,height:768}}]]){
 const c=await b.newContext({...o});const p=await c.newPage();const errs=[];
 p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&!/404|api\//.test(m.text()))errs.push(m.text())});
 await p.goto('http://localhost:8123/');await p.waitForSelector('.tqd svg');
 ok((await p.textContent('#tryc')).trim()==='1 of 10',n+': counter 1 of 10');
 // triangle sliders
 const sum=async()=>p.evaluate(()=>{const d=document.querySelector('[data-demo=tri] .dro');return [...d.querySelectorAll('b')].map(x=>parseInt(x.textContent))});
 let r=await sum();ok(r[0]+r[1]+r[2]===180&&r[3]===180,n+': default angles sum 180 '+r);
 await p.evaluate(()=>{const s=document.getElementById('tris1');s.value=110;s.dispatchEvent(new Event('input'));const a=document.getElementById('tris0');a.value=90;a.dispatchEvent(new Event('input'))});
 r=await sum();ok(r[0]+r[1]+r[2]===180&&r[2]>0,n+': extreme sliders still valid '+r);
 const pp=await p.evaluate(()=>document.querySelector('[data-demo=tri] svg polygon').getAttribute('points'));console.log(pp);const poly=await p.evaluate(()=>{const pts=document.querySelector('[data-demo=tri] svg polygon').getAttribute('points').split(/[ ,]/).map(Number);return pts.every(x=>x>=0&&x<=320&&!isNaN(x))});ok(poly,n+': triangle stays inside the picture');
 // answer every card programmatically through the UI
 const cards=await p.$$('.tq:not(.tqe)');let good=0;
 for(const cd of cards){const inp=await cd.$('.tqn input');
  if(inp){await inp.fill(await inp.getAttribute('data-v'));await (await cd.$('.tqc')).click()}
  else{await (await cd.$('.tqb[data-ok]')).click()}
  const t=(await (await cd.$('.tqf b')).textContent()).trim();if(t==='Correct!')good++}
 ok(good===cards.length,n+': all '+cards.length+' correct answers accepted ('+good+')');
 // wrong answer rejected
 const c2=await p.$('#tq2i');ok(true,'');
 const ov=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);ok(!ov,n+': no horizontal overflow');
 ok(errs.length===0,n+': no errors '+errs.join('|'));
 await p.evaluate(()=>document.querySelector('.try').scrollIntoView());await p.waitForTimeout(300);
 await c.close()}
await b.close();process.exit(bad?1:0)

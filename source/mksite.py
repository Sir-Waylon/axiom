#!/usr/bin/env python3
"""mksite.py <site: skyvolt|axiom> <app_build_dir> <final_out_dir>
Wraps a built app (build_open.py output) in a full website: landing, account, privacy, terms, accessibility,
science, resources, 404, shared css/js, root headers and a cleanup service worker."""
import sys,os,json,shutil,html,re
site,appdir,out=sys.argv[1:4]
K=os.path.dirname(os.path.abspath(__file__))+'/'
CFG=json.load(open(K+'site.config.json'))
DATE=CFG['effective']
CONTACT=CFG['contact']
def lum(h):
    h=h.lstrip('#');r,g,b=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    f=lambda c:c/12.92 if c<=.03928 else ((c+.055)/1.055)**2.4
    return .2126*f(r)+.7152*f(g)+.0722*f(b)
def cr(a,b):
    x,y=sorted([lum(a),lum(b)],reverse=True);return (x+.05)/(y+.05)
PK={'skyvolt':['circuit-lab-b','meteorology-b'],'axiom':['apex-merged','quanta-physics']}[site]
packs=[json.load(open(K+f'events/{p}/pack.json')) for p in PK]
nq=sum(len(p['questions']) for p in packs);nt=sum(len(p['topics']) for p in packs)
nl=sum(sum(len(u['lessons']) for u in p['units']) for p in packs);npf=sum(len(p.get('proofs',[])) for p in packs)
def fmt(n):return f"{n//100*100:,}+"
if site=='skyvolt':
    B=dict(name='Skyvolt',**{k:v for k,v in json.load(open(K+'src/brand.json'))['sites'][site.capitalize()].items() if k!='tint'},
        h1='Circuits and weather, one small win at a time.',
        sub='Short interactive lessons start with ideas a 5th grader already knows and climb to high-school exam level. Built for Science Olympiad Circuit Lab and Meteorology.',
        tracks=[('Voltaic','Circuit Lab B','#2D6A4F',[t['name'] for t in packs[0]['topics']]),('Stratus','Meteorology B','#0077B6',[t['name'] for t in packs[1]['topics']])],
        what='circuits, Ohm’s law, Kirchhoff, capacitors, logic, fronts, soundings, severe storms and more',stations=True,
        exam='a high-school physics or Earth-science exam written by an electrical engineer or a meteorologist')
else:
    B=dict(name='Axiom',**{k:v for k,v in json.load(open(K+'src/brand.json'))['sites'][site.capitalize()].items() if k!='tint'},
        h1='Math, engineering and physics, one small win at a time.',
        sub='Short interactive lessons start with ideas a 5th grader already knows and climb to high-school exam level. Two tracks: Apex, from Algebra 1 through Calculus III, and Quanta, from 8th-grade physics through electrical engineering.',
        tracks=[('Apex','Algebra 1 → Calculus III','#BC4749',[t['name'] for t in packs[0]['topics']]),('Quanta','Physics and electrical engineering','#0F4C5C',[t['name'] for t in packs[1]['topics']])],
        what='equations, proofs, similarity, polynomials, logarithms, trigonometry, limits, derivatives, circuits, motion, energy and waves',stations=False,
        exam='a high-school math or physics exam written by a mathematician, physicist or electrical engineer')
for a,b_,m in [(B['pri'],'#ffffff',4.5),('#14213d','#fbfbf8',7),('#46506b','#fbfbf8',4.5),(B['acc'],'#fbfbf8',4.5),('#eef0fb','#10142b',7),(B['pri_d'],'#10142b',4.5),(B['acc_d'],'#10142b',4.5)]:
    assert cr(a,b_)>=m,(site,a,b_,cr(a,b_))
N=B['name']
SIS,SISD=(('Axiom','Math &amp; Physics trainers (Apex, Quanta)') if N=='Skyvolt' else ('Skyvolt','Circuit Lab &amp; Meteorology trainers'))
CSS='''
:root{--bg:#fbfbf8;--tx:#14213d;--mut:#46506b;--card:#fff;--line:#d8dbe8;--pri:%(pri)s;--onpri:#fff;--acc:%(acc)s;--gold:%(gold)s;--soft:#eef0fb;--r:18px;--ring:#1a62c8}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#10142b;--tx:#eef0fb;--mut:#b4b9d6;--card:#1a1f3f;--line:#2f3566;--pri:%(pri_d)s;--onpri:#10142b;--acc:%(acc_d)s;--soft:#222850;--ring:#ffd23f}}
:root[data-theme=dark]{--bg:#10142b;--tx:#eef0fb;--mut:#b4b9d6;--card:#1a1f3f;--line:#2f3566;--pri:%(pri_d)s;--onpri:#10142b;--acc:%(acc_d)s;--soft:#222850;--ring:#ffd23f}
[hidden]{display:none!important}*{box-sizing:border-box}html{-webkit-text-size-adjust:100%%;text-size-adjust:100%%;scroll-behavior:smooth}
@font-face{font-family:'Inter';font-style:normal;font-weight:400;font-display:swap;src:url(/fonts/inter-400.woff) format('woff')}
@font-face{font-family:'Inter';font-style:normal;font-weight:500;font-display:swap;src:url(/fonts/inter-500.woff) format('woff')}
@font-face{font-family:'Inter';font-style:normal;font-weight:600;font-display:swap;src:url(/fonts/inter-600.woff) format('woff')}
@font-face{font-family:'Inter';font-style:normal;font-weight:700;font-display:swap;src:url(/fonts/inter-700.woff) format('woff')}
@font-face{font-family:'Inter Display';font-style:normal;font-weight:600;font-display:swap;src:url(/fonts/interd-600.woff) format('woff')}
@font-face{font-family:'Inter Display';font-style:normal;font-weight:700;font-display:swap;src:url(/fonts/interd-700.woff) format('woff')}
h1,h2,h3,.brand b{font-family:'Inter Display','Inter',system-ui,sans-serif;letter-spacing:-.012em}
body{margin:0;background:var(--bg);color:var(--tx);font:1rem/1.6 "Inter","Open Sans","Ubuntu",system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--acc);text-underline-offset:3px}a:hover{text-decoration-thickness:2px}
:focus-visible{outline:3px solid var(--ring);outline-offset:3px;border-radius:6px}
.skip{position:absolute;left:12px;top:-60px;background:var(--pri);color:var(--onpri);padding:10px 16px;border-radius:10px;z-index:99;font-weight:700}.skip:focus{top:12px}
.wrap{width:min(1080px,100%%);margin:0 auto;padding:0 max(16px,env(safe-area-inset-left))}
header.top{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 92%%,transparent);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
header .in{display:flex;align-items:center;gap:10px 12px;flex-wrap:wrap;padding-block:10px}
.logo{display:flex;align-items:center;gap:10px;color:var(--tx);text-decoration:none;font-weight:800;font-size:1.25rem}
.logo svg{width:34px;height:34px}
nav ul{display:flex;gap:4px 16px;flex-wrap:wrap;list-style:none;margin:0;padding:0}nav a{color:var(--tx);text-decoration:none;font-weight:600;padding:10px 4px;display:inline-block;min-height:44px}nav a:hover,nav a[aria-current]{color:var(--acc);text-decoration:underline}
.sp{flex:1}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 22px;border-radius:14px;border:2px solid var(--pri);background:var(--pri);color:var(--onpri);font:700 1rem/1 inherit;text-decoration:none;cursor:pointer;box-shadow:0 4px 0 color-mix(in srgb,var(--pri) 55%%,var(--tx));transition:transform .12s cubic-bezier(.16,1,.3,1)}
.btn:hover{transform:translateY(1px);box-shadow:0 3px 0 color-mix(in srgb,var(--pri) 55%%,var(--tx))}.btn:active{transform:translateY(4px);box-shadow:none}
.btn.sec{background:transparent;color:var(--tx);border-color:var(--line);box-shadow:none}.btn.sec:hover{border-color:var(--pri)}
.btn[disabled]{opacity:.55;cursor:not-allowed}
.hero{padding-block:56px 40px;display:grid;gap:32px;grid-template-columns:1.1fr .9fr;align-items:center}
h1{font-size:clamp(2rem,5.5vw,3.4rem);line-height:1.1;margin:0 0 16px;letter-spacing:-.02em}h2{font-size:clamp(1.5rem,3.6vw,2.1rem);line-height:1.2;margin:0 0 12px}h3{font-size:1.15rem;margin:0 0 6px}
.lead{font-size:1.2rem;color:var(--mut);max-width:34em}.cta{display:flex;gap:12px;flex-wrap:wrap;margin:24px 0 8px}
.pill{display:inline-block;background:var(--soft);color:var(--tx);border:1px solid var(--line);border-radius:999px;padding:4px 12px;font-size:.9rem;font-weight:600}
.art{background:var(--card);border:2px solid var(--line);border-radius:24px;padding:18px;box-shadow:0 8px 0 var(--line)}.art svg{width:100%%;height:auto;display:block}
section.s{padding:44px 0}section.alt{background:var(--soft)}
.grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
a.trk{display:block;color:var(--tx);text-decoration:none}a.trk:hover{border-color:var(--pri)}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:20px}.card p{margin:0;color:var(--mut)}
.num{display:inline-grid;place-items:center;width:34px;height:34px;border-radius:50%%;background:var(--pri);color:var(--onpri);font-weight:800;margin-bottom:8px}
.stats{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));margin-top:20px}.stats div{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:14px;text-align:center}.stats b{display:block;font-size:1.8rem;line-height:1.1}.stats span{color:var(--mut);font-size:.9rem}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0;padding:0;list-style:none}
footer{border-top:1px solid var(--line);padding:28px 0 40px;color:var(--mut);font-size:.95rem}footer ul{display:flex;flex-wrap:wrap;gap:4px 20px;list-style:none;padding:0;margin:0 0 10px}footer a{color:var(--tx);display:inline-block;padding:8px 0}
.doc{max-width:760px;margin:0 auto;padding-block:36px 56px}.doc h2{margin-top:32px;font-size:1.45rem}.doc li{margin:6px 0}.doc table{border-collapse:collapse;width:100%%;font-size:.95rem}.doc th,.doc td{border:1px solid var(--line);padding:10px;text-align:left;vertical-align:top}.doc th{background:var(--soft)}
input[type=checkbox]{width:22px;height:22px;accent-color:var(--acc)}.note a{color:var(--tx);font-weight:700}.note{background:var(--soft);border-left:5px solid var(--pri);border-radius:10px;padding:12px 16px;margin:16px 0}
form.acc{background:var(--card);border:2px solid var(--line);border-radius:24px;padding:24px;max-width:460px;margin:0 auto}
.fld{display:block;margin:0 0 14px}.fld span{display:block;font-weight:700;margin-bottom:4px}.fld small{color:var(--mut)}
input[type=text],input[type=email],input[type=password]{width:100%%;min-height:48px;border:2px solid var(--line);border-radius:12px;padding:0 14px;font:inherit;background:var(--bg);color:var(--tx)}
input:focus{border-color:var(--pri)}input[aria-invalid=true]{border-color:#c4302b}
.chk{display:flex;gap:10px;align-items:flex-start;margin:0 0 14px}.chk input{width:22px;height:22px;margin-top:3px;accent-color:var(--pri)}
.seg{display:grid;grid-template-columns:1fr 1fr;gap:6px;background:var(--soft);padding:6px;border-radius:14px;margin-bottom:18px}.seg button{min-height:44px;border:0;border-radius:10px;background:transparent;color:var(--tx);font:700 1rem inherit;cursor:pointer}.seg button[aria-pressed=true]{background:var(--card);box-shadow:0 1px 4px rgba(0,0,0,.25)}
.msg{min-height:1.5em;margin:10px 0;font-weight:600}.msg.bad{color:#c4302b}@media(prefers-color-scheme:dark){.msg.bad{color:#ff8f8a}input[aria-invalid=true]{border-color:#ff8f8a}}
.or{display:flex;align-items:center;gap:12px;color:var(--mut);margin:16px 0}.or:before,.or:after{content:"";flex:1;height:1px;background:var(--line)}
@media(max-width:700px){header.top{position:static}header .in nav{order:3;width:100%%}header .in .btn{min-height:44px;padding:0 14px}nav a{padding:6px 2px;min-height:32px}}
header .sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}input[type=search]{font:inherit;color:var(--tx);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:0 14px;min-height:44px;width:190px;box-sizing:border-box}input[type=search]:focus{outline:3px solid var(--pri);outline-offset:1px}
.srch{position:relative;margin:0}.srch ul{position:absolute;right:0;top:calc(100%% + 6px);width:min(320px,86vw);margin:0;padding:6px;list-style:none;background:var(--card);border:1px solid var(--line);border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,.15);z-index:30}.srch li a{display:block;padding:10px 12px;border-radius:8px;color:var(--tx);text-decoration:none;min-height:24px}.srch li a:hover,.srch li a:focus{background:var(--soft)}.srch li small{display:block;color:var(--mut)}
.crumbs{width:min(1080px,100%%);margin:0 auto;padding:14px max(16px,env(safe-area-inset-left)) 0;box-sizing:border-box}.crumbs ol{display:flex;flex-wrap:wrap;gap:6px;list-style:none;margin:0;padding:0;font-size:.9rem;color:var(--mut)}.crumbs li+li:before{content:"/";margin-right:6px}.crumbs a{color:var(--mut)}
@media(max-width:520px){header .in>.btn:not(.sec){display:none}}@media(max-width:700px){.srch{order:4;flex:1 1 100%%}.srch input{width:100%%}.srch ul{left:0;right:auto;width:100%%}}
@media(max-width:820px){.hero{grid-template-columns:1fr;padding-top:32px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;scroll-behavior:auto!important}}
@media print{header.top,.cta,.skip{display:none}}
'''%B
BOLT=open(appdir+'/icon.svg',encoding='utf8').read().replace('<svg ','<svg aria-hidden="true" focusable="false" ',1).replace('<rect width="64" height="64" rx="16" fill="'+B['pri']+'"','<rect width="64" height="64" rx="16" fill="var(--pri)"')  # header logo is the same artwork as the browser-tab icon
NAV=[('/#try','Try a question'),('/#how','How it works'),('/#topics','Topics'),('/#features','Features'),('/app/','Trainers')]
def page(path,title,body,desc='',cur='',head='',tail=''):
    nav=''.join(f'<li><a href="{h}"{" aria-current=page" if h==cur else ""}>{t}</a></li>' for h,t in NAV)
    d=html.escape(desc or B['sub'],quote=True)
    ct=html.escape(title.split(' · ')[0])
    crumb='' if path in('index','hub','404') else f'<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li aria-current="page">{ct}</li></ol></nav>'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="color-scheme" content="light dark"><meta name="theme-color" content="{B['pri']}">
<title>{html.escape(title)}</title><meta name="description" content="{d}"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{d}"><meta property="og:type" content="website">
<link rel="icon" href="/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><script src="/cs.js"></script><link rel="stylesheet" href="/site.css">{head}</head><body>
<a class="skip" href="#main">Skip to main content</a>
<header class="top"><div class="wrap in"><a class="logo" href="/" aria-label="{N} home">{BOLT}<span>{N}</span></a><nav aria-label="Main"><ul>{nav}</ul></nav><span class="sp"></span><form class="srch" role="search"><label class="sr" for="sq">Search {N}</label><input id="sq" type="search" placeholder="Search" autocomplete="off" aria-controls="sres" maxlength="60"><ul id="sres" hidden></ul></form><a class="btn" href="/account/">Sign in</a></div></header>
<main id="main" tabindex="-1">{crumb}{body}</main>
<footer><div class="wrap"><nav aria-label="Footer"><ul><li><a href="/voltaxis/">Voltaxis</a></li><li><a href="/privacy/">Privacy</a></li><li><a href="/terms/">Terms</a></li><li><a href="/accessibility/">Accessibility</a></li><li><a href="/ai-disclosure/">AI disclosure</a></li><li><a href="/account/">Account</a></li>{'<li><a href="/guides/hovercraft/">Hovercraft guide</a></li><li><a href="/guides/crash-course/">Crash course</a></li>' if N=='Skyvolt' else ''}<li><a href="mailto:skyvolt.axiom@gmail.com">Contact</a></li></ul></nav>
<p>{N} is part of <strong>Voltaxis</strong>, a family of free study trainers (Skyvolt and Axiom). <span data-sister-wrap hidden>Also try <a data-sister href="#">{SIS}: {SISD}</a>.</span></p><p>{N} was created with AI assistance. <a href="/ai-disclosure/">Read the AI disclosure</a>.</p><p class="small">Science Olympiad&reg; is a registered trademark of Science Olympiad, Inc. {N} is an independent study aid and is not affiliated with or endorsed by Science Olympiad, Inc.</p></div></footer>
{'<script src="/account.js" defer></script>' if path=='account' else ''}<script src="/nav.js" defer></script>{tail}
</body></html>'''
def chips(l):return '<ul class="chips">'+''.join(f'<li><span class="pill">{html.escape(x)}</span></li>' for x in l)+'</ul>'
ART='''<svg viewBox="0 0 320 220" role="img" aria-label="Example of an interactive question: drag the ray to make a 50 degree angle"><rect x="0" y="0" width="320" height="220" rx="14" fill="none"/><text x="16" y="28" font-size="15" font-weight="700" fill="var(--tx)">Drag the ray to make a 50° angle</text><path d="M50 170H260" stroke="var(--tx)" stroke-width="3" stroke-linecap="round"/><path d="M50 170 200 83" stroke="var(--pri)" stroke-width="6" stroke-linecap="round"/><circle cx="200" cy="83" r="12" fill="var(--pri)"/><path d="M110 170A60 60 0 0 0 98 134" fill="none" stroke="var(--gold)" stroke-width="4" stroke-linecap="round"/><text x="116" y="158" font-size="15" font-weight="800" fill="var(--tx)">50°</text><rect x="16" y="188" width="288" height="16" rx="8" fill="var(--soft)"/><rect x="16" y="188" width="170" height="16" rx="8" fill="var(--pri)"/></svg>'''
REPO=CFG.get('repo',{}).get(site,'')
REPOLINK=f' · <a href="{REPO}" rel="noopener">View the source code on GitHub</a>' if REPO else ''

import random as _rnd
TRYCSS='''
.art{padding:14px;min-width:0}.trynav .btn{font:inherit;font-weight:700}.hero>*{min-width:0}.try{min-width:0}.tryhd{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:0 0 10px}
.trylist{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;overscroll-behavior-x:contain;-webkit-overflow-scrolling:touch;padding:2px 2px 10px;scrollbar-width:thin}
.tq{flex:0 0 100%;min-width:0;scroll-snap-align:start;background:var(--bg);border:1px solid var(--line);border-top:6px solid var(--pri);border-radius:14px;padding:14px 16px;min-height:300px;display:flex;flex-direction:column}
.tqh{margin:.2em 0;font:700 1.25rem 'Inter Display','Inter',system-ui,sans-serif}.tqm{margin:0 0 8px}.tqm .pill{font-size:.8rem}.tqq{font-weight:700;font-size:1.05rem;line-height:1.45;margin:0 0 10px;max-width:60ch}
.tqb{display:block;width:100%;text-align:left;min-height:44px;margin:6px 0;padding:10px 14px;border:2px solid var(--line);border-radius:12px;background:var(--card);color:var(--tx);font:inherit;cursor:pointer}
.tqb:hover:not(:disabled){border-color:var(--pri)}.tqb:disabled{cursor:default;opacity:1}
.tqb.ok{border-color:#1a7f4b;background:color-mix(in srgb,#1a7f4b 16%,var(--card));font-weight:700}.tqb.ok::before{content:"\\2713  "}
.tqb.no{border-color:#b3261e;background:color-mix(in srgb,#b3261e 14%,var(--card))}.tqb.no::before{content:"\\2717  "}
.tqn{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.tqn input{flex:1 1 130px;min-height:44px;padding:8px 12px;border:2px solid var(--line);border-radius:12px;background:var(--card);color:var(--tx);font:inherit;min-width:0}
.tqu{font-weight:600;color:var(--mut)}.tqf{margin-top:auto;padding-top:10px;font-size:.95rem;line-height:1.5}.tqf b{display:block}
.tqe{justify-content:center;text-align:center;align-items:center}
.trynav{display:flex;justify-content:space-between;gap:8px;margin-top:6px}.trynav .btn{min-width:96px}
.tr1{border-color:var(--acc)}.trk .ti{float:right;border-radius:12px}.trk h2{margin-top:0}@media(min-width:701px){.srch input{width:150px}}
'''
TRYJS='''(function(){"use strict";var m=/(?:^|; )vx_pg=([^;]*)/.exec(document.cookie),h=document.querySelector(".try .tryhd");if(m&&h){try{var o=JSON.parse(decodeURIComponent(m[1]));if(/^[a-z0-9-]+$/.test(o.s||"")){var p=document.createElement("p"),a=document.createElement("a");p.className="small wb";p.appendChild(document.createTextNode("Welcome back. You are level "+(+o.l||1)+" with "+(+o.x||0)+" XP. "));a.href="/app/"+o.s+"/";a.textContent="Continue practicing";p.appendChild(a);h.parentNode.insertBefore(p,h)}}catch(e){}}})();
(function(){"use strict";var L=document.querySelector(".trylist");if(!L)return;var C=[].slice.call(L.querySelectorAll(".tq")),ct=document.getElementById("tryc"),rm=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
function idx(){var w=C[0].offsetWidth+12;return Math.max(0,Math.min(C.length-1,Math.round(L.scrollLeft/w)))}
function upd(){if(ct)ct.textContent=(idx()+1)+" of "+C.length}
function go(d){var i=Math.max(0,Math.min(C.length-1,idx()+d));L.scrollTo({left:C[i].offsetLeft-C[0].offsetLeft,behavior:rm?"auto":"smooth"})}
document.getElementById("tryp").addEventListener("click",function(){go(-1)});document.getElementById("tryn").addEventListener("click",function(){go(1)});
L.addEventListener("scroll",function(){clearTimeout(L._t);L._t=setTimeout(upd,60)});
function say(c,ok,t){var f=c.querySelector(".tqf");f.querySelector("b").textContent=t;f.hidden=false}
C.forEach(function(c){
 [].forEach.call(c.querySelectorAll(".tqb"),function(b){b.addEventListener("click",function(){var all=c.querySelectorAll(".tqb");if(c.dataset.done)return;c.dataset.done=1;
  var good=b.hasAttribute("data-ok");[].forEach.call(all,function(x){x.disabled=true;if(x.hasAttribute("data-ok"))x.classList.add("ok")});if(!good)b.classList.add("no");say(c,good,good?"Correct!":"Not quite. The right answer is marked.")})});
 var k=c.querySelector(".tqc");if(k){var inp=c.querySelector("input"),run=function(){if(c.dataset.done)return;var raw=inp.value.replace(/[\\s,]/g,"").replace(/\u2212/g,"-");if(!raw||isNaN(Number(raw))){say(c,0,"Type a number first.");return}
  var v=Number(inp.dataset.v),x=Number(raw),tol=Number(inp.dataset.tol),ok=Math.abs(x-v)<=Math.max(Math.abs(v)*tol,1e-9);c.dataset.done=1;inp.disabled=true;k.disabled=true;say(c,ok,ok?"Correct!":"Not quite.")};
  k.addEventListener("click",run);inp.addEventListener("keydown",function(e){if(e.key==="Enter"){e.preventDefault();run()}})}
});upd()})();
'''
def tryq():
    BAD=re.compile(r'[$\\^]|diagram|figure|shown|below|above|table|graph|picture|image|map|chart',re.I)
    cards=[];per=[]
    for pi,pk in enumerate(packs):
        tn={t['id']:t['name'] for t in pk['topics']};lst=[]
        for t in [x for x in pk['topics'] if x['id']!='hist']:
            qs=[q for q in pk['questions'] if q.get('t')==t['id'] and len(q['q'])<=170 and not BAD.search(q['q']) and str(q.get('l')) in('1','2','3')]
            m=[q for q in qs if q['type']=='mcq' and 3<=len(q['o'])<=5 and all(len(o)<=70 and not BAD.search(o) for o in q['o']) and q.get('w')]
            n=[]
            for q in qs:
                nm=q.get('num') if q['type']=='short' else None
                if not nm or 'pi' in nm or ('u' in nm and 'show' not in nm):continue
                sh=str(nm.get('show',nm['v']));mt=re.match(r'^(-?[\d.]+)\s*(.*)$',sh)
                if not mt or not q.get('sol'):continue
                n.append((q,float(mt.group(1)),mt.group(2),nm.get('tol',.01)))
            if m or n:lst.append((t,m,n))
        k=min(6,len(lst));idx=sorted({round(i*(len(lst)-1)/max(k-1,1)) for i in range(k)})
        pick=[]
        for j,i in enumerate(idx):
            t,m,n=lst[i];r=_rnd.Random(f'{site}{t["id"]}')
            if (j%2==0 and m) or not n:pick.append(('m',pi,t,r.choice(m)))
            else:pick.append(('n',pi,t,r.choice(n)))
        per.append(pick)
    order=[x for grp in zip(*per) for x in grp]+[x for pk in per for x in pk[min(map(len,per)):]]
    for ci,(kind,pi,t,q) in enumerate(order):
        tr=B['tracks'][pi][0];cid=f'tq{ci}'
        head=f'<p class="tqm"><span class="pill tr{pi}">{html.escape(tr)} · {html.escape(t["name"][:48])}</span></p>'
        if kind=='m':
            o=list(q['o']);_rnd.Random(f'{site}{q["id"]}').shuffle(o)
            bt=''.join(f'<button type="button" class="tqb"{" data-ok=1" if x==q["o"][0] else ""}>{html.escape(x)}</button>' for x in o)
            body=f'<div class="tqo" role="group" aria-label="Answer choices">{bt}</div>'
            why=html.escape(q['w'])
        else:
            qq,v,u,tol=q
            body=f'<div class="tqn"><label class="sr" for="{cid}i">Your answer</label><input id="{cid}i" inputmode="decimal" autocomplete="off" data-v="{v}" data-tol="{max(tol,.01)}" placeholder="Type a number"><span class="tqu">{html.escape(u)}</span><button class="btn tqc" type="button">Check</button></div>'
            why=html.escape('Answer: '+(str(qq['num'].get('show',v)))+'. '+' '.join(str(x) for x in qq['sol'][-2:])[:230])
            q=qq
        cards.append(f'<article class="tq" aria-label="Question {ci+1}">{head}<p class="tqq">{html.escape(q["q"])}</p>{body}<div class="tqf" role="status" aria-live="polite" hidden><b></b> <span>{why}</span></div></article>')
    import sys as _s2;_s2.path.insert(0,K+'src');import demos as _dm
    _ds=[c for _p,c in _dm.demo_cards(N)];_new=[];_di=0
    for _i,_c in enumerate(cards):
        _new.append(_c)
        if (_i+1)%3==0 and _di<len(_ds):_new.append(_ds[_di]);_di+=1
    _new+=_ds[_di:]
    if N=='Axiom':_new+=_dm.proof_cards()
    cards=_new
    cards.append(f'<article class="tq tqe" aria-label="Start practicing"><p class="tqh">Like these?</p><p>{fmt(nq)} questions, with worked steps after every miss.</p><p><a class="btn" href="/app/">Start learning</a></p></article>')
    return f'<div class="try" id="try"><div class="tryhd"><span class="pill">Try real questions</span><span class="small mute" id="tryc" aria-live="polite">1 of {len(cards)}</span></div><div class="trylist" role="region" aria-label="Sample questions from {N}. Scroll sideways or use the arrows." tabindex="0">{"".join(cards)}</div><div class="trynav"><button class="btn sec" type="button" id="tryp" aria-label="Previous question">&larr; Back</button><button class="btn sec" type="button" id="tryn" aria-label="Next question">Next &rarr;</button></div><noscript><p class="small mute">Turn on JavaScript to check your answers.</p></noscript></div>'
def landing():
    tr=''.join(f'<div class="card" style="border-top:6px solid {c}"><h3>{html.escape(n)}</h3><p>{html.escape(s)}</p>{chips(t)}</div>' for n,s,c,t in B['tracks'])
    st=''
    if B['stations']:st='<div class="card"><h3>Practice stations</h3><p>Simulations that recreate the event tasks, with real-equipment instructions for each one.</p></div>'
    feats=[('Starts where you are','Every topic opens with ideas from 5th and 6th grade, then builds one step at a time.'),
     ('Practice by doing','Drag angles, tap points, adjust values, build proofs and type answers. Multiple choice is the exception.'),
     ('Explains why','A wrong answer shows the steps and points you to the exact notes.'),
     ('No repeated questions','A question appears once until you have seen the whole bank. After that, only for scheduled review.'),
     ('Read-aloud support','A voice reads questions, hints and explanations aloud. You choose the voice and speed.'),
     ('Friends and leagues','Add friends by username and compare XP in a weekly league.'),('Private and free','No ads, no trackers, no purchases. Coins are only for fun.')]
    fh=''.join(f'<div class="card"><h3>{a}</h3><p>{b}</p></div>' for a,b in feats)+st
    body=f'''<div class="wrap"><section class="hero"><div><p><span class="pill">Free · No ads · Any device</span></p><h1>{B['h1']}</h1><p class="lead">{B['sub']}</p>
<div class="cta"><a class="btn" href="/app/">Start learning</a><a class="btn sec" href="/account/">Sign in</a></div><p class="lead" style="font-size:1rem">Sign in each time you open {N}. Free accounts save your progress on every device and unlock friends.</p></div>
<div class="art">{tryq()}</div></section></div>
<section class="s alt" id="how"><div class="wrap"><h2>How a lesson works</h2><div class="grid">
<div class="card"><span class="num">1</span><h3>Learn it</h3><p>A short idea with a diagram you can manipulate.</p></div>
<div class="card"><span class="num">2</span><h3>Try it</h3><p>Answer right away. Questions get harder as you get them right.</p></div>
<div class="card"><span class="num">3</span><h3>Understand it</h3><p>After a miss, study the worked steps, then try a fresh version.</p></div>
<div class="card"><span class="num">4</span><h3>Retain it</h3><p>Earlier topics return on a spaced schedule, just before they fade.</p></div></div></div></section>
<section class="s"><div class="wrap"><div class="stats"><div><b>{fmt(nq)}</b><span>questions</span></div><div><b>{nt}</b><span>topics</span></div><div><b>{nl}</b><span>lessons</span></div>{f'<div><b>{npf}</b><span>proofs</span></div>' if npf else ''}</div></div></section>
<section class="s alt" id="topics"><div class="wrap"><h2>What you will learn</h2><p class="lead">{B['what'][0].upper()+B['what'][1:]}.</p><div class="grid">{tr}</div></div></section>
<section class="s" id="features"><div class="wrap"><h2>Features</h2><div class="grid">{fh}</div></div></section>
<section class="s"><div class="wrap"><div class="note" role="note"><b>Created with AI assistance.</b> The lessons, questions, explanations and code were produced with an AI model (Claude, by Anthropic) under the direction of a Science Olympiad coach, and checked with automated tests. Errors are still possible, so confirm important facts with your textbook or teacher. <a href="/ai-disclosure/">Read the full disclosure</a>{REPOLINK}.</div></div></section>
<section class="s" data-sister-wrap hidden><div class="wrap" style="text-align:center"><h2>Also from Voltaxis</h2><p class="lead" style="font-size:1rem">{SISD}, with the same account.</p><div class="cta" style="justify-content:center"><a class="btn sec" data-sister href="#">Visit {SIS}</a></div></div></section>
<section class="s alt"><div class="wrap" style="text-align:center"><h2>Start practicing today.</h2><div class="cta" style="justify-content:center"><a class="btn" href="/app/">Start learning</a><a class="btn sec" href="/account/">Sign in</a></div></div></section>'''
    body=body.replace('{REPOLINK}',REPOLINK)
    return page('index',f'{N}: {B["h1"]}',body,cur='/',tail='<script src="/demo.js" defer></script><script src="/try.js" defer></script>')
def legal(kind):
    P=CONTACT
    if kind=='privacy':
        b=f'''<div class="wrap doc"><h1>Privacy Policy</h1><p><b>Effective {DATE}.</b> This policy explains what {N} collects, why, and the choices you have. It is written in plain language.</p>
<div class="note"><b>Short version:</b> you sign in to use {N}. We store only what is needed to save your progress and connect you with friends, and the sign-in ends when you close your browser. If the server cannot be reached, the trainers still open and keep your progress on your device. We show no ads, use no trackers and never sell data.</div>
<h2>Who runs this</h2><p>{N} is a free educational project. {P}</p>
<h2>Signing in</h2><p>You sign in each time you open {N}, and your progress is saved to your account so it follows you between devices. If the server cannot be reached, the trainers still open and keep your progress on your own device until you can sign in again. That on-device copy lives in your browser’s local storage; we do not receive it, clearing site data erases it, and you can export a backup in Settings.</p><h2>Skyvolt and Axiom share one account</h2><p>Skyvolt (Voltaic, Stratus) and Axiom (Apex, Quanta) are sister sites from the same project. They use one account database, so one email and password works on both. Your XP from each trainer is added together to show a combined Voltaxis level. Each site keeps its own sign-in cookie, so you sign in on each. Nothing else is shared between them.</p><h2>Shop and coins</h2><p>Coins are earned by studying and only unlock cosmetic looks. There is no real-money purchase, no loot box you can pay for, and the odds of every chest are published in the app. Your coin balance and what you own are saved with your progress.</p><h2>Online games (class and versus)</h2><p>Online games need you to be signed in. When you join a game we store, for up to 3 hours: the nickname you typed, your chosen avatar, and for each question whether you answered correctly and how long it took. Nicknames are shown to the other players in that game. We do not collect real names, chat or location. Bots are always labelled “bot”. Games are deleted automatically. Questions are checked in your browser, so online games are for fun and class use, not exams.</p><h2>Reminder emails (optional)</h2><p>Off by default. If you turn it on in Friends, we store the hour and time zone you choose and a random unsubscribe code, and send at most one email a day to your account address, only when you have a streak and have not studied yet. Every email has a one-click unsubscribe link. Deleting your account removes these settings.</p><h2>Study times</h2><p>The study-window coin bonus uses your accuracy by hour of day. That tally is kept only on your device and is not uploaded.</p><h2>What we collect if you make an account</h2><table><tr><th>Data</th><th>Why</th></tr>
<tr><td>Email address</td><td>To sign you in and recover your account. Never shown to other users.</td></tr>
<tr><td>Username</td><td>So friends can find you. Shown to your friends and in your league.</td></tr>
<tr><td>Password</td><td>We never see or store it. We store a salted, slow hash (PBKDF2-SHA-256 with a server-side secret) so it cannot be read back.</td></tr>
<tr><td>Google account ID and email (only if you choose “Continue with Google”)</td><td>To recognise you. We do not receive your Google password, contacts or files.</td></tr>
<tr><td>Learning progress: XP, level, streak, avatar, answers history, settings</td><td>So your progress follows you between devices and powers your lessons.</td></tr>
<tr><td>Friend links and weekly XP</td><td>To run friend lists and the weekly league.</td></tr>
<tr><td>Letters typed into &ldquo;Add a friend&rdquo;</td><td>After 3 or more letters, they are sent to suggest matching usernames (&ldquo;Did you mean&rdquo;). They are not stored. While you are signed in and the page is open, the app also checks about every 10 seconds for new friend requests.</td></tr>
<tr><td>Anti-abuse counters</td><td>To slow password guessing and spam. They hold only a one-way hash of your network address or login name with a count, never the address, email or name itself. We cannot read them back.</td></tr>
<tr><td>One-time email codes (only when email verification or sign-in codes are on)</td><td>To confirm your email and, if you opt in, to add a second step at sign-in. We store only a one-way hash of the 6-digit code, for 10 minutes or until used, plus a count of tries. We keep whether your email is confirmed and whether sign-in codes are on.</td></tr>
<tr><td>Bot-check result (only when the CAPTCHA is on)</td><td>When you sign up or sign in, Cloudflare Turnstile checks that you are a person. Your browser sends Cloudflare standard browser and network data; we receive only a pass or fail. We store nothing from it.</td></tr>
<tr><td>Browser security reports</td><td>If your browser reports that it blocked something on our pages, the report (page address and the blocked item) goes to our server and is written to a short-lived log. It carries no account data.</td></tr>
<tr><td>Progress cookie and device report (only if you turn them on in Settings)</td><td>To greet you on return and to help fix bugs on slow devices. See Cookies below. Both are optional and off by default.</td></tr>
<tr><td>Session cookie and anti-forgery cookie</td><td>To keep you signed in securely. The session ends when you close your browser, or after 8 hours, and you sign in again next time.</td></tr></table>
<h2>What we do not do</h2><ul><li>No advertising, no ad networks, no analytics or tracking scripts, no fingerprinting.</li><li>We never sell, rent or share your data for marketing.</li><li>We do not ask for your real name, phone number, address, school or photo.</li><li>We do not use your answers to train AI models.</li><li>Your data is not end-to-end encrypted: it is protected in transit (HTTPS) and at rest by our host, and the people who run the service could technically read it. Please do not put anything sensitive in a username or nickname.</li></ul>
<h2>Cookies and local storage</h2><p>Essential: a sign-in session cookie (<code>__Host-sid</code>, HttpOnly, Secure, SameSite=Strict), an anti-forgery cookie (<code>__Host-csrf</code>) and local storage for your progress and settings. These are needed to run the service, so they are set without asking.</p><p><b>Optional, off by default, in Me → Settings → Cookies and diagnostics:</b></p><ul><li><b>Progress cookie</b> (<code>vx_pg</code>, first-party, Secure, SameSite=Lax, 180 days): a small summary (trainer, level, XP, number of answers, date) so the home page can say “Welcome back”. It is never sent to our server by us; your browser attaches it to ordinary page requests to this site. Turning the option off deletes it.</li><li><b>Device check and error details</b>: if you turn this on, the app reads standard browser values (number of processor cores, approximate memory, screen size, network type, graphics renderer name if your browser shares it) and runs a one-second speed test, and it keeps the last few error messages in local storage on your device. Nothing is sent unless you press “Send to developer”. A report contains that device information and error text, never your answers, name or email. We log it briefly to fix bugs and do not store it in the account database; it is limited to 6 reports an hour. Clear removes the saved errors.</li></ul>
<h2>Voice assistant</h2><p>Reading aloud uses the speech voices built into your browser or device. The text is not sent to us. Some browsers use online voices run by the browser or device maker; their policies then apply. You can turn the voice off in Settings.</p>
<h2>Other companies involved</h2><ul><li><b>Cloudflare</b> hosts the site and database. Like any host it processes technical data such as your IP address to deliver pages and block abuse. <a href="https://www.cloudflare.com/privacypolicy/">Cloudflare privacy policy</a>.</li><li><b>Email delivery service (Mailtrap)</b>, only when email verification or sign-in codes are switched on: we send your email address and the code message to it so it can deliver the email. It acts for us as a processor. Accounts made before this was switched on are treated as confirmed.</li><li><b>Cloudflare Turnstile</b> (bot check), only on the sign-up and sign-in screens when turned on. It runs in a Cloudflare frame and may set a short-lived token in your browser.</li><li><b>Have I Been Pwned</b>: when you choose a password, the first 5 characters of its SHA-1 hash are sent to this service to check whether the password appears in known breaches. The password itself and your account details are never sent. If the service is down, sign-up continues.</li><li><b>Google</b>, only if you press the Google button: the sign-in button loads from Google, which then receives standard browser data. <a href="https://policies.google.com/privacy">Google privacy policy</a>.</li></ul>
<h2>Children and students</h2><p>{N} is designed for students aged 13 and up. If you are under 13, please ask a parent or teacher for permission before creating an account. We do not knowingly collect personal information from children under 13 without verifiable parental consent; if you believe we have, contact us and we will delete it. {N} is not a school record and is not run by a school.</p>
<h2>How long we keep data</h2><p>Account data is kept until you delete your account. Sign-in sessions end when you close your browser or after 8 hours, whichever comes first. One-time email codes last 10 minutes. Accounts whose email is never confirmed are deleted after 7 days. Anti-abuse counters hold only hashes and are reset every time their short window ends. Online game data is deleted within hours of the game ending. Deleted data may remain in the host’s protected backups for a short time before it is overwritten.</p>
<h2>Your choices and rights</h2><ul><li><b>Delete:</b> Me → Friends → “Delete my account” erases your account, saved progress and friend links.</li><li><b>Access or correct:</b> ask us and we will send or fix what we hold.</li><li><b>Teachers and parents:</b> a coach can ask us to delete a student’s account, and a parent can ask for the same for their child.</li><li><b>Export:</b> Settings has a backup you can download at any time.</li><li><b>If you are in the UK or European Economic Area (GDPR):</b> you have the right to access, correct, erase and export your data, to restrict or object to how we use it, to withdraw consent at any time (for example by turning off reminder emails or deleting your account), and to complain to your local data-protection authority. We use your data to run the account you asked for (contract), to keep the service secure (legitimate interests), and, for optional reminder emails, because you agreed (consent). We make no automated decisions with legal effect. Ask using the contact below; we aim to answer within one month. Our hosting providers may process data outside your country; they use standard contractual clauses or similar safeguards.</li><li>If you live in California or another region with privacy laws, you have the rights those laws give you. We do not sell or share personal information.</li></ul>
<h2>Security</h2><p>All traffic uses HTTPS (TLS). We use strict browser protections (content security policy, HttpOnly SameSite cookies, anti-forgery tokens), long unique passwords checked against known breaches and stored only as slow salted hashes, email confirmation, optional sign-in codes, a bot check, rate limits, and parameterised database queries. We do not handle payment-card data, because nothing on {N} can be bought. No system is perfectly secure, so please use a unique password.</p>
<h2>If something goes wrong</h2><p>If we learn that account data was exposed, we will tell affected people and explain what to do, as the law requires, and where GDPR applies we will notify the supervisory authority within 72 hours when required. See also our <a href="/ai-disclosure/">AI disclosure</a> for how AI was used to build the trainers.</p><h2>Changes</h2><p>If we change this policy we will update the date above and, for significant changes, show a notice in the app.</p>
<h2>Contact</h2><p>{P}</p></div>'''
        return page('privacy',f'Privacy Policy · {N}',b,'What {N} collects, why, and your choices.'.replace('{N}',N))
    b=f'''<div class="wrap doc"><h1>Terms of Service</h1><p><b>Effective {DATE}.</b> By using {N} you agree to these terms. If you do not agree, please do not use it.</p>
<h2>1. Who can use {N}</h2><p>You must be 13 or older to create an account. If you are younger, you need a parent or teacher’s permission. If you are under 18, please make sure a parent or guardian is comfortable with you using the site.</p>
<h2>2. What {N} is</h2><p>{N} is a free practice tool. It is independent and is <b>not</b> affiliated with or endorsed by Science Olympiad, Inc., any school or district, or any textbook publisher. Names such as “Science Olympiad” belong to their owners. Lessons and questions are original study material written for practice. They are not official event questions.</p>
<h2>3. No guarantees</h2><p>{N} was created with AI assistance (see the <a href="/ai-disclosure/">AI disclosure</a>). We work hard to make content correct and check it carefully, but errors can happen. Always check important facts against your textbook, your teacher or the official rules. {N} does not promise any grade, score or competition result. The service is provided “as is” and “as available”.</p>
<h2>4. Your account</h2><ul><li>Use an email address you can read, because we may send a code to confirm it. Unconfirmed accounts are deleted after 7 days.</li><li>Give accurate information and keep your password private. You are responsible for activity on your account.</li><li>Pick an appropriate username. We may change or remove names that are not.</li><li>One person per account. Do not impersonate others.</li></ul>
<h2>5. Fair play and acceptable use</h2><ul><li>Do not cheat the XP or league system with scripts, edited data or automated tools. We may reset impossible progress.</li><li>Do not attack, overload, scan or try to break the service or other users’ accounts.</li><li>Do not scrape the question bank, or copy it to sell it.</li><li>Be kind to friends. Harassment, hate or sharing personal information is not allowed and can lead to removal.</li></ul>
<h2>6. Coins, avatars and rewards</h2><p>Coins, XP, streaks and avatars are cosmetic and for fun. They have no cash value, cannot be bought, sold or transferred, and can be reset if we find abuse.</p>
<h2>7. Content and licence</h2><p>The site’s code and original lessons and questions are provided for personal, non-commercial educational use unless the project’s repository states a different licence. Your progress data belongs to you.</p>
<h2>8. Third-party links</h2><p>We link to outside learning resources such as Khan Academy, universities and NOAA. We do not control them and are not responsible for their content.</p>
<h2>9. Ending your use</h2><p>You can stop at any time and delete your account in the app. We may suspend accounts that break these terms or end the service, with notice where possible.</p>
<h2>10. Limits of liability</h2><p>To the fullest extent the law allows, the people who run {N} are not liable for indirect or consequential losses from using the site. Nothing here limits rights you have under law that cannot be limited.</p>
<h2>11. Changes and law</h2><p>We may update these terms and will change the date above; continued use means you accept the update. These terms are governed by the laws of the State of California, USA.</p>
<h2>12. Contact</h2><p>{P}</p></div>'''
    return page('terms',f'Terms of Service · {N}',b,f'The rules for using {N}.')
def access():
    b=f'''<div class="wrap doc"><h1>Accessibility</h1><p>{N} is for every learner. We aim to meet the <a href="https://www.w3.org/TR/WCAG22/">Web Content Accessibility Guidelines (WCAG) 2.2, level AA</a> on every page and in the learning app.</p>
<h2>What we do</h2><ul><li><b>Keyboard:</b> everything works without a mouse. Drag questions have arrow-key versions; grid questions use arrow keys and Enter.</li><li><b>Screen readers:</b> landmarks, labelled controls, live announcements for right and wrong answers, and text descriptions for pictures and simulations.</li><li><b>Voice:</b> a built-in voice reads questions, hints and explanations. Choose the voice and speed in Settings.</li><li><b>Vision:</b> text meets contrast ratios of 4.5:1 or better, works at 200% zoom and in light and dark themes, and never uses colour alone to show right or wrong.</li><li><b>Motion and sound:</b> animations turn off if your device asks for reduced motion. Sounds can be switched off.</li><li><b>Touch:</b> large tap targets, no required gestures or timing (timed tests are optional and say so).</li><li><b>Reading level:</b> short sentences and plain words; every topic starts at a 5th–6th grade level.</li></ul>
<h2>Known gaps</h2><ul><li>Some interactive simulations are visual by nature. Each has a written description and a keyboard or typed alternative, but the experience is not identical.</li><li>Maths is written in plain text (for example “x² + 3x”) rather than MathML, so some screen readers may read symbols differently.</li></ul>
<h2>Tell us</h2><p>If something is hard to use, tell us and we will fix it. {CONTACT}</p></div>'''
    return page('accessibility',f'Accessibility · {N}',b,f'How {N} supports all learners.')
REFS=[
('Retrieval practice','Quick answers, not re-reading. Every question asks you to recall or produce an answer.','Roediger &amp; Karpicke (2006), <i>Psychological Science</i> 17(3), 249–255','10.1111/j.1467-9280.2006.01693.x'),
('Retrieval beats note-making','Short-answer practice beats copying or mapping notes, even for later concept questions.','Karpicke &amp; Blunt (2011), <i>Science</i> 331, 772–775','10.1126/science.1199327'),
('Spaced review','Old topics return on a growing schedule, just before you would forget.','Cepeda, Pashler, Vul, Wixted &amp; Rohrer (2006), <i>Psychological Bulletin</i> 132(3), 354–380','10.1037/0033-2909.132.3.354'),
('Interleaving','Practice mixes topics so you learn to choose the right method, not just run one.','Rohrer &amp; Taylor (2007), <i>Instructional Science</i> 35, 481–498','10.1007/s11251-007-9015-8'),
('The 85% rule','Difficulty adapts to keep you getting most answers right but not all, the zone where learning is fastest.','Wilson, Shenhav, Straccia &amp; Cohen (2019), <i>Nature Communications</i> 10, 4646','10.1038/s41467-019-12552-4'),
('Worked examples first','New ideas start with a solved example, then fade to your own attempts.','Sweller &amp; Cooper (1985), <i>Cognition and Instruction</i> 2(1), 59–89','10.1207/s1532690xci0201_3'),
('Adapting to your level','Beginners get more guidance; stronger students get less, because extra help can slow experts.','Kalyuga, Ayres, Chandler &amp; Sweller (2003), <i>Educational Psychologist</i> 38(1), 23–31','10.1207/S15326985EP3801_4'),
('Feedback that teaches','Wrong answers show where you are, where you are going, and the next step.','Hattie &amp; Timperley (2007), <i>Review of Educational Research</i> 77(1), 81–112','10.3102/003465430298487'),
('Active, then constructive','Dragging, building and explaining beats watching or reading.','Chi &amp; Wylie (2014), <i>Educational Psychologist</i> 49(4), 219–243','10.1080/00461520.2014.965823'),
('Try first, then learn','Labs let you explore an idea before the formal rule is shown.','Kapur (2008), <i>Cognition and Instruction</i> 26(3), 379–424','10.1080/07370000802212669'),
('Pictures and words together','Diagrams sit next to the words that explain them and avoid clutter.','Mayer &amp; Moreno (2003), <i>Educational Psychologist</i> 38(1), 43–52','10.1207/S15326985EP3801_6'),
('Effective study methods','Overview of which techniques work: practice testing and spacing are high-utility.','Dunlosky, Rawson, Marsh, Nathan &amp; Willingham (2013), <i>Psychological Science in the Public Interest</i> 14(1), 4–58','10.1177/1529100612453266'),
('Honest gamification','Game elements help motivation when they support the learning task. We keep rewards cosmetic.','Hamari, Koivisto &amp; Sarsa (2014), <i>HICSS</i>, 3025–3034','10.1109/HICSS.2014.377')]
def science():
    rows=''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c} · <a href="https://doi.org/{d}">doi:{d}</a></td></tr>' for a,b,c,d in REFS)
    b=f'''<div class="wrap doc" style="max-width:960px"><h1>The science behind {N}</h1><p>Every feature below is chosen because research on how people learn supports it. This page lists the papers so you can check us.</p>
<div class="note"><b>What we avoid on purpose:</b> paid loot boxes, paid power-ups, guilt-trip streak penalties, ads and endless-scroll tricks. Coins are earned only by studying, can never be bought with money, and only buy cosmetics (looks, no advantages). The cosmetic packs are random, so their drop rates are published in the shop, a rare character is guaranteed within a set number of packs, and limited-time seasonal packs say plainly when they leave the shop. Research on gamification shows mixed results, so we use game ideas only to support practice.</div>
<table><thead><tr><th scope="col">Idea</th><th scope="col">What you see in {N}</th><th scope="col">Source</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Content quality</h2><p>Topics follow public curricula and the event rules, and lessons are cross-checked against open university and Khan Academy material listed on the <a href="/resources/">resources page</a>. Every numeric question is generated from a formula and checked by a program that solves it independently. Hardest-tier questions are written at the level of the toughest items on high-school sophomore exams.</p></div>'''
    return page('science',f'The science · {N}',b,f'Research that shaped {N}.',cur='/science/')
RES={'skyvolt':[('Circuits and electricity',[('Khan Academy: Electrical engineering','https://www.khanacademy.org/science/electrical-engineering','Free video lessons and exercises.'),('PhET Circuit Construction Kit (University of Colorado Boulder)','https://phet.colorado.edu/en/simulations/circuit-construction-kit-dc','Build and measure circuits in a simulator.'),('HyperPhysics (Georgia State University)','https://hyperphysics.phy-astr.gsu.edu/hbase/electric/elecon.html','Concise concept maps for electricity.'),('MIT OpenCourseWare','https://ocw.mit.edu/','Free university course materials, including circuits.'),('All About Circuits textbook','https://www.allaboutcircuits.com/textbook/','Free online electronics textbook.')]),
('Meteorology',[('NOAA National Weather Service JetStream','https://www.weather.gov/jetstream/','An online school for weather from the NWS.'),('UCAR COMET MetEd','https://www.meted.ucar.edu/','Free professional meteorology training modules.'),('UCAR Center for Science Education','https://scied.ucar.edu/','Student-friendly atmosphere explainers.'),('NOAA Storm Prediction Center','https://www.spc.noaa.gov/','Real forecasts, outlooks and storm reports.'),('Penn State Department of Meteorology','https://www.e-education.psu.edu/meteo3/','Free introductory course notes.')]),
('Competition',[('Science Olympiad','https://www.soinc.org/','Official rules and event information.')])],
'axiom':[('Algebra and geometry',[('Khan Academy: Algebra 1','https://www.khanacademy.org/math/algebra','Free lessons and practice.'),('Khan Academy: High school geometry','https://www.khanacademy.org/math/geometry','Free lessons and practice.'),('Desmos graphing calculator','https://www.desmos.com/calculator','Plot equations and see them move.'),('Paul’s Online Math Notes (Lamar University)','https://tutorial.math.lamar.edu/','Clear worked notes for algebra.'),('MIT OpenCourseWare','https://ocw.mit.edu/','Free university course materials.'),('Art of Problem Solving','https://artofproblemsolving.com/','Challenge problems and AMC contest archives.'),('Geometry (Jurgensen, Brown &amp; King) on the Internet Archive','https://archive.org/details/geometry00brow','The textbook this course follows, free to borrow.')])]}[site]
def resources():
    s=''.join(f'<h2>{a}</h2><ul>'+''.join(f'<li><a href="{u}" rel="noopener">{t}</a> — {d}</li>' for t,u,d in L)+'</ul>' for a,L in RES)
    b=f'<div class="wrap doc"><h1>Resources</h1><p>Trusted places to go deeper. These are run by universities, government science agencies and non-profits.</p>{s}<p class="note">Links open other websites that {N} does not control.</p></div>'
    return page('resources',f'Resources · {N}',b,f'Free, reliable learning resources for {N} topics.',cur='/resources/')
def account():
    b=f'''<div class="wrap" style="padding:40px 0 56px"><div style="text-align:center;margin-bottom:20px"><h1 style="font-size:2rem">Your {N} account</h1><p class="lead" style="margin:0 auto">Sign in to learn. Your progress saves on every device, and you can add friends.</p></div>
<div id="signed" hidden class="card" style="max-width:460px;margin:0 auto;text-align:center"><p>Signed in as <b id="who"></b>.</p><a class="btn" href="/app/">Continue learning</a></div>
<form class="acc" id="f" novalidate aria-describedby="msg"><div class="seg" role="group" aria-label="Choose"><button type="button" id="mIn" aria-pressed="true">Sign in</button><button type="button" id="mUp" aria-pressed="false">Create account</button></div>
<div id="gw" hidden><div id="gbtn" style="display:flex;justify-content:center;min-height:44px"></div><p class="gnote" id="gnote" style="font-size:.85rem;text-align:center;margin:8px 0 0">By continuing with Google you confirm you are 13 or older, or have a parent or teacher’s permission, and agree to the <a href="/terms/">Terms</a> and <a href="/privacy/">Privacy Policy</a>.</p><div class="or">or use email</div></div>
<label class="fld" id="wId"><span id="lId">Email or username</span><input id="id" type="text" autocomplete="username" autocapitalize="none" spellcheck="false" required></label>
<label class="fld" id="wEm" hidden><span>Email</span><input id="em" type="email" autocomplete="email" autocapitalize="none" spellcheck="false"><small>Used only to sign in. Never shown to others.</small></label>
<label class="fld" id="wUn" hidden><span>Username</span><input id="un" type="text" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="16" aria-describedby="uh"><small id="uh">3 to 16 letters, numbers or _</small></label>
<label class="fld"><span>Password</span><input id="pw" type="password" autocomplete="current-password" required aria-describedby="ph"><small id="ph" hidden>At least 10 characters.</small></label>
<div class="chk"><input type="checkbox" id="sh"><label for="sh">Show password</label></div>
<div class="chk" id="wCo" hidden><input type="checkbox" id="co"><label for="co">I am 13 or older, or I have a parent or teacher’s permission. I agree to the <a href="/terms/">Terms</a> and <a href="/privacy/">Privacy Policy</a>.</label></div>
<button class="btn" id="go" type="submit" style="width:100%">Sign in</button>
<p class="msg" id="msg" role="alert" aria-live="assertive"></p>
</form>
<form class="acc" id="uf" hidden novalidate><h2 style="font-size:1.3rem">Pick a username</h2><label class="fld"><span>Username</span><input id="un2" type="text" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="16"></label><button class="btn" type="submit" style="width:100%">Save and continue</button><p class="msg" id="msg2" role="alert"></p></form>
</div>'''
    return page('account',f'Sign in · {N}',b,f'Sign in to {N}, or create a free account.')
NAVJS=r'''(function(){"use strict";
(function(){var i=document.getElementById("sq"),l=document.getElementById("sres"),ix=null,sel=-1;if(!i||!l)return;
function load(c){if(ix)return c();fetch("/search.json").then(function(r){return r.json()}).then(function(j){ix=j;c()}).catch(function(){ix=[];c()})}
function show(q){q=q.trim().toLowerCase();l.innerHTML="";sel=-1;if(q.length<2){l.hidden=true;return}
var r=ix.map(function(e){var t=e.t.toLowerCase(),d=(e.d||"").toLowerCase(),s=t.indexOf(q)===0?3:t.indexOf(q)>=0?2:d.indexOf(q)>=0?1:0;return[s,e]}).filter(function(x){return x[0]}).sort(function(a,b){return b[0]-a[0]}).slice(0,6);
if(!r.length){var n=document.createElement("li");n.textContent="No matches. Try a topic name.";n.style.padding="10px 12px";l.appendChild(n)}
r.forEach(function(x){var li=document.createElement("li"),a=document.createElement("a"),sm=document.createElement("small");a.href=x[1].u;a.textContent=x[1].t;sm.textContent=x[1].d||"";a.appendChild(sm);li.appendChild(a);l.appendChild(li)});l.hidden=false}
i.addEventListener("input",function(){load(function(){show(i.value)})});
i.addEventListener("keydown",function(e){var a=[].slice.call(l.querySelectorAll("a"));if(e.key==="Escape"){l.hidden=true;return}if(e.key==="ArrowDown"&&a.length){e.preventDefault();sel=Math.min(sel+1,a.length-1);a[sel].focus()}if(e.key==="Enter"&&a.length){location.href=a[0].href}});
l.addEventListener("keydown",function(e){var a=[].slice.call(l.querySelectorAll("a"));if(e.key==="ArrowDown"){e.preventDefault();sel=Math.min(sel+1,a.length-1);a[sel].focus()}if(e.key==="ArrowUp"){e.preventDefault();sel--;if(sel<0){i.focus()}else a[sel].focus()}if(e.key==="Escape"){l.hidden=true;i.focus()}});
document.addEventListener("click",function(e){if(!e.target.closest(".srch"))l.hidden=true})})();
(function(){var h=location.hostname.toLowerCase(),me="__ME__",ot="__OT__";if(h.indexOf(me)<0)return;var u=location.protocol+"//"+h.replace(me,ot)+(location.port?":"+location.port:"")+"/";[].forEach.call(document.querySelectorAll("[data-sister]"),function(a){a.href=u;a.rel="noopener"});[].forEach.call(document.querySelectorAll("[data-sister-wrap]"),function(w){w.hidden=false})})();
function ck(){var m=document.cookie.split("; ").filter(function(c){return c.indexOf("__Host-csrf=")===0})[0];return m?m.slice(12):""}
fetch("/api/me",{credentials:"same-origin"}).then(function(r){if(!r.ok||!/json/.test(r.headers.get("content-type")||""))throw 0;return r.json()}).then(function(j){if(!j||!j.username)return;
function lo(){fetch("/api/logout",{method:"POST",credentials:"same-origin",headers:{"content-type":"application/json","x-csrf":ck()},body:"{}"}).then(function(){location.reload()})}
var a=document.querySelectorAll('a[href="/account/"]'),first=true;for(var i=0;i<a.length;i++){if(a[i].closest("footer"))continue;
 if(!first){var so=document.createElement("button");so.type="button";so.className=a[i].className;so.textContent="Sign out";so.addEventListener("click",lo);a[i].parentNode.replaceChild(so,a[i]);continue}first=false;
 var w=document.createElement("span");w.className="um";var b=document.createElement("button");b.type="button";b.className="btn sec";b.setAttribute("aria-haspopup","menu");b.setAttribute("aria-expanded","false");b.textContent="Signed in ▾";
 var m=document.createElement("div");m.className="umm";m.setAttribute("role","menu");m.hidden=true;m.innerHTML='<div class="umh">'+String(j.username).replace(/[<>&"]/g,"")+'</div><a role="menuitem" href="/app/#me">Profile</a><a role="menuitem" href="/app/#practice">Practice</a><a role="menuitem" href="/app/">All trainers</a><button role="menuitem" type="button" id="umo">Sign out</button>';
 w.appendChild(b);w.appendChild(m);a[i].parentNode.replaceChild(w,a[i]);
 function close(){m.hidden=true;b.setAttribute("aria-expanded","false")}
 b.addEventListener("click",function(e){e.stopPropagation();var o=m.hidden;m.hidden=!o;b.setAttribute("aria-expanded",String(o));if(o){var f=m.querySelector("a");f&&f.focus()}});
 document.addEventListener("click",function(e){if(!w.contains(e.target))close()});
 w.addEventListener("keydown",function(e){if(e.key==="Escape"){close();b.focus()}if(e.key==="ArrowDown"||e.key==="ArrowUp"){var it=[].slice.call(m.querySelectorAll("[role=menuitem]")),k=it.indexOf(document.activeElement);if(!m.hidden){e.preventDefault();it[(k+(e.key==="ArrowDown"?1:it.length-1))%it.length].focus()}}});
 m.querySelector("#umo").addEventListener("click",function(){fetch("/api/logout",{method:"POST",credentials:"same-origin",headers:{"content-type":"application/json","x-csrf":ck()},body:"{}"}).then(function(){location.reload()})});
 }}).catch(function(){})})();'''
ACCJS=r'''(function(){"use strict";
var $=function(i){return document.getElementById(i)},up=false,csrf="";
function ck(){var m=document.cookie.split("; ").filter(function(c){return c.indexOf("__Host-csrf=")===0})[0];return m?m.slice(12):""}
function api(m,p,b){return fetch("/api"+p,{method:m,credentials:"same-origin",headers:{"content-type":"application/json","x-csrf":csrf||ck()},body:m==="POST"?JSON.stringify(b||{}):undefined}).then(function(r){return r.json().catch(function(){return{error:"The server is not reachable. You can still learn as a guest."}}).then(function(j){j.__s=r.status;return j})})}
function say(t,id){var e=$(id||"msg");e.textContent=t||"";e.className="msg"+(t?" bad":"")}
function mark(el,bad){el.setAttribute("aria-invalid",bad?"true":"false")}
function mode(u){up=u;$("mIn").setAttribute("aria-pressed",!u);$("mUp").setAttribute("aria-pressed",u);$("wId").hidden=u;$("wEm").hidden=!u;$("wUn").hidden=!u;$("wCo").hidden=!u;$("ph").hidden=!u;$("pw").autocomplete=u?"new-password":"current-password";$("go").textContent=u?"Create account":"Sign in";say("");drawG()}
function next(){var q=/[?&]next=([^&]+)/.exec(location.search),n=q?decodeURIComponent(q[1]):"";return/^\/app\/[a-z0-9\/_-]*$/.test(n)?n:"/app/"}
function done(j){if(j.error){say(j.error);$("go").disabled=false;return}csrf=j.csrf||csrf;if(j.needUsername){$("f").hidden=true;$("uf").hidden=false;$("un2").focus();return}location.href=next()}
$("mIn").onclick=function(){mode(false)};$("mUp").onclick=function(){mode(true)};
$("sh").onchange=function(){$("pw").type=this.checked?"text":"password"};
$("f").onsubmit=function(e){e.preventDefault();say("");var pw=$("pw").value,bad=0;
 if(up){var em=$("em").value.trim(),un=$("un").value.trim().toLowerCase();
  if(!/^[^\s@<>"']+@[^\s@<>"']+\.[^\s@<>"']{2,}$/.test(em)){mark($("em"),1);say("Enter a valid email.");$("em").focus();return}mark($("em"),0);
  if(!/^[a-z0-9_]{3,16}$/.test(un)){mark($("un"),1);say("Username: 3 to 16 letters, numbers or _.");$("un").focus();return}mark($("un"),0);
  if(pw.length<10){mark($("pw"),1);say("Use at least 10 characters.");$("pw").focus();return}mark($("pw"),0);
  if(!$("co").checked){say("Please confirm the age and agreement box.");$("co").focus();return}
  $("go").disabled=true;api("POST","/signup",{email:em,username:un,password:pw}).then(done)}
 else{var id=$("id").value.trim();if(!id||!pw){say("Enter your email or username and password.");return}$("go").disabled=true;api("POST","/login",{id:id,password:pw}).then(done)}};
$("uf").onsubmit=function(e){e.preventDefault();var u=$("un2").value.trim().toLowerCase();if(!/^[a-z0-9_]{3,16}$/.test(u)){say("Username: 3 to 16 letters, numbers or _.","msg2");return}api("POST","/username",{username:u}).then(function(j){if(j.error)say(j.error,"msg2");else location.href=next()})};
var gok=false;function drawG(){if(!gok)return;$("gbtn").textContent="";google.accounts.id.renderButton($("gbtn"),{theme:"outline",size:"large",text:up?"signup_with":"signin_with",shape:"pill",width:320})}
function loadG(cid){var s=document.createElement("script");s.src="https://accounts.google.com/gsi/client";s.async=true;s.onload=function(){try{google.accounts.id.initialize({client_id:cid,callback:function(r){say("");api("POST","/google",{credential:r.credential}).then(done)},auto_select:false});gok=true;drawG();$("gw").hidden=false}catch(x){}};document.head.appendChild(s)}
fetch("/api/config",{credentials:"same-origin"}).then(function(r){if(!r.ok||!/json/.test(r.headers.get("content-type")||""))throw 0;return r.json()}).then(function(c){if(c.google)loadG(c.google);return api("GET","/me")}).then(function(j){
 if(j.__s===200){csrf=j.csrf||"";if(j.needUsername){$("f").hidden=true;$("uf").hidden=false}else{$("f").hidden=true;$("signed").hidden=false;$("who").textContent=j.username}}}).catch(function(){say("Accounts are not available on this copy of the site. You can still learn as a guest.");$("go").disabled=true});
})();'''

SLUGS=['circuit','meteorology'] if site=='skyvolt' else ['apex','quanta']
def hub():
    def _ar(pk):
        seen=[]
        for t in pk['topics']:
            x=t.get('area')
            if x and x not in seen:seen.append(x)
        return seen
    cl=[]
    for (n,s_,c,t),slug,pk in zip(B['tracks'],SLUGS,packs):
        ar=[x for x in _ar(pk) if x!='Bridge']
        ch=chips(ar) if len(ar)>1 else chips(t[:6])
        cl.append(f'<a class="card trk" href="/app/{slug}/" style="border-top:6px solid {c}"><img class="ti" src="/app/{slug}/icon.svg" width="48" height="48" alt=""><h2>{n}</h2><p><b>{html.escape(s_)}</b></p>{ch}<p class="small mute">{len(pk["topics"])} topics · {fmt(len(pk["questions"]))} questions</p><p style="margin-top:12px;color:{c};font-weight:700">Open {n} →</p></a>')
    cards=''.join(cl)
    b=f'''<div class="wrap" style="padding:40px 0 56px"><h1 style="font-size:2.2rem">Choose a track</h1><p class="lead">Both tracks share one account, so you can switch at any time. Your progress in each track is saved separately.</p><div class="grid" style="margin-top:24px">{cards}</div><p style="margin-top:24px"><a href="/">Back to the {N} home page</a> · <a href="/account/">Account and friends</a>{' · <a href="/guides/hovercraft/">Hovercraft B guide</a>' if N=='Skyvolt' else ''}</p></div>'''
    return page('hub',f'Choose a track · {N}',b,'Choose a track to open.',head='<link rel="manifest" href="/app/manifest.webmanifest">',tail='<script src="/app/reg.js"></script>')

def aidisc():
    rl=f'<li>Source code, issue tracker and documentation: <a href="{REPO}" rel="noopener">{REPO}</a>.</li>' if REPO else '<li>Source code, issue tracker and documentation are published in the project’s public GitHub repository.</li>'
    b=f'''<div class="wrap doc"><h1>AI disclosure</h1><p>{N} was built with generative AI. This page explains what that means, how the material is checked, and how you can help us correct mistakes.</p>
<h2>What was made with AI</h2><ul><li>The lessons, practice questions, hints and worked explanations.</li><li>The diagrams, avatars and other illustrations, which are original vector graphics produced with code.</li><li>The website, the learning app and the account system code.</li></ul>
<p>The AI model used was Claude, made by Anthropic. A human directed the scope, topics and design goals.</p>
<h2>What is not AI</h2><ul><li>No AI model runs while you use {N}. The app is static code in your browser plus a small accounts service.</li><li>Your answers, progress and messages are never sent to an AI service.</li><li>The read-aloud voice is your device’s built-in text-to-speech.</li></ul>
<h2>How the content is checked</h2><ul><li>Numeric and algebraic questions are generated from formulas, and an independent program re-solves every one to confirm the stored answer.</li><li>Automated tests confirm that every question can be answered correctly in the app and that explanations are present.</li><li>Content follows public curricula, the event rules and open university and Khan Academy material.</li></ul>
<div class="note"><b>Limits.</b> Not every item has been reviewed line by line by a subject-matter expert. AI systems can state incorrect facts with confidence. Treat {N} as practice, and confirm anything important with your textbook, teacher or the official event rules.</div>
<h2>Report a problem</h2><ul>{rl}<li>Include the question text or a screenshot and the correct answer you expect. Errors are fixed and the question bank is rebuilt.</li></ul>
<p>See also the <a href="/terms/">Terms of Service</a>, and <a href="/privacy/">Privacy Policy</a>.</p></div>'''
    return page('ai-disclosure',f'AI disclosure · {N}',b,f'How {N} was created with AI and how it is checked.')
def notfound():
    return page('404',f'Page not found · {N}',f'<div class="wrap doc" style="text-align:center"><h1>Page not found</h1><p>The address may be mistyped or the page may have moved.</p><p><a class="btn" href="/">Go home</a> <a class="btn sec" href="/app/">Open the trainer</a></p></div>')
if os.path.exists(out):shutil.rmtree(out)
shutil.copytree(appdir,out+'/app',ignore=shutil.ignore_patterns('_headers'))
import hashlib as _hl
SX={}
_TAG=re.compile(r"""<[a-zA-Z][^\s>/]*(?:"[^"]*"|'[^']*'|[^>"'])*>""")
_ST=re.compile(r"""\sstyle\s*=\s*(?:"([^"]*)"|'([^']*)')""",re.I)
def _fixtag(t):
    m=_ST.search(t)
    if not m:return t
    v=html.unescape(m.group(1) if m.group(1) is not None else m.group(2)).strip().rstrip(';')
    cn='sx'+_hl.sha1(v.encode()).hexdigest()[:7];SX[cn]=v
    t=t[:m.start()]+t[m.end():]
    cm=re.search(r'\sclass\s*=\s*"([^"]*)"',t)
    return t[:cm.start()]+' class="'+cm.group(1)+' '+cn+'"'+t[cm.end():] if cm else re.sub(r'^(<[^\s>/]+)',r'\1 class="'+cn+'"',t,count=1)
def deinline(h):
    if '<head>' not in h:return h
    h=_TAG.sub(lambda m:_fixtag(m.group(0)) if 'style' in m.group(0) else m.group(0),h)
    return h.replace('</head>','<link rel="stylesheet" href="/s.css"></head>',1)
def W(p,s):
    os.makedirs(os.path.dirname(out+'/'+p),exist_ok=True)
    if p.endswith('.html'):s=deinline(s)
    open(out+'/'+p,'w',encoding='utf8').write(s)
W('index.html',landing());W('privacy/index.html',legal('privacy'));W('terms/index.html',legal('terms'));W('accessibility/index.html',access())
W('ai-disclosure/index.html',aidisc());W('account/index.html',account());W('404.html',notfound())
W('app/index.html',hub())
if N=='Skyvolt':
    import sys as _sy;_sy.path.insert(0,K+'src');import hovercraft as _hc
    CSS+=_hc.CSS
    W('guides/hovercraft/index.html',page('guides/hovercraft','Hovercraft B guide · '+N,_hc.BODY,'Hovercraft B guide: rules in brief, score, lift, battery and relay-timing calculators, and build notes.',tail='<script src="/hc.js"></script>'));W('hc.js',_hc.JS)
    import crash as _cr
    CSS+=_cr.CSS
    W('guides/crash-course/index.html',page('guides/crash-course','Crash course: Circuit Lab, Meteorology, Hovercraft · '+N,_cr.BODY,'Simplified 2027 rules, formulas, hands-on tips and printable binder sheets for Circuit Lab, Meteorology and Hovercraft.',tail='<script src="/binder.js"></script>'))
    W('guides/crash-course/binder/index.html',page('guides/crash-course/binder','Binder sheets · '+N,_cr.BINDER,'Printable binder sheets for Circuit Lab, Meteorology and Hovercraft.',tail='<script src="/binder.js"></script>'));W('binder.js',_cr.JS)
    import deep as _dp, os as _os
    HUB=f'''<div class="wrap hc cc"><h1>Voltaxis</h1><p class="lead">Free, no-ads study trainers for Science Olympiad Division B, built for short sessions and for students who focus best in small steps.</p>
<div class="grid">
<section class="card"><h2>Skyvolt</h2><p>Electricity and weather.</p><ul><li><strong>Voltaic</strong>: Circuit Lab B practice, from basics to near Division C level.</li><li><strong>Stratus</strong>: Meteorology B practice on severe weather and storms.</li><li>Hovercraft calculators and a crash course with printable binder sheets.</li></ul><p><a class="btn" href="{'/app/' if N=='Skyvolt' else '#'}" {'data-sister' if N!='Skyvolt' else ''}>Open Skyvolt</a></p></section>
<section class="card"><h2>Axiom</h2><p>Math and physics.</p><ul><li><strong>Apex</strong>: algebra, geometry with hundreds of proofs, trigonometry.</li><li><strong>Quanta</strong>: physics from mechanics to E and M, with interactive labs.</li></ul><p><a class="btn" href="{'/app/' if N=='Axiom' else '#'}" {'data-sister' if N!='Axiom' else ''}>Open Axiom</a></p></section></div>
<h2>Competition guides</h2><ul class="chips"><li><a class="pill" href="/guides/crash-course/">Crash course</a></li><li><a class="pill" href="/guides/crash-course/deep-dive/">Deep-dive sheets (29 pages)</a></li><li><a class="pill" href="/guides/binders/">Binders: covers, tabs, spine labels</a></li><li><a class="pill" href="/guides/crash-course/binder/">Binder sheets</a></li><li><a class="pill" href="/guides/hovercraft/">Hovercraft calculators</a></li></ul>
<h2>What every trainer shares</h2><ul><li>One account (Google sign-in) across Skyvolt and Axiom, with friends.</li><li>Worked solutions, two-level hints and a short explanation of each common trap.</li><li>A cosmetics-only shop with published odds. Nothing is ever locked behind a purchase.</li><li>Accessible design (WCAG 2.2 AA) and an <a href="/ai-disclosure/">AI disclosure</a>.</li></ul></div>'''
    W('voltaxis/index.html',page('voltaxis','Voltaxis: study trainers · '+N,HUB,'Voltaxis is a family of free Science Olympiad study trainers: Skyvolt (Circuit Lab, Meteorology) and Axiom (math and physics).'))

    W('guides/crash-course/deep-dive/index.html',page('guides/crash-course/deep-dive','Deep-dive sheets · '+N,_dp.INTRO,'Sixteen printable pages: Circuit Lab and Meteorology formulas, methods and facts.',tail='<script src="/binder.js"></script>'))
    if _os.path.exists(K+'src/deep-dive.pdf'):shutil.copy(K+'src/deep-dive.pdf',out+'/guides/crash-course/deep-dive.pdf')

    from pypdf import PdfReader as _PR
    _bn={}
    for _k,_t in (('cl','Circuit Lab B'),('met','Meteorology B')):
        _p=K+'src/binder_%s.pdf'%_k
        if _os.path.exists(_p):
            shutil.copy(_p,out+'/guides/binders/%s-binder.pdf'%_k) if _os.path.isdir(out+'/guides/binders') else (_os.makedirs(out+'/guides/binders',exist_ok=True),shutil.copy(_p,out+'/guides/binders/%s-binder.pdf'%_k))
            _bn[_k]=len(_PR(_p).pages)
    if _bn:
        _h='<div class="wrap hc cc"><h1>Printable binders</h1><p>Two complete binders for the 2027 Division B season. Each has a cover, spine labels for 0.5, 1, 1.5, 2 and 3 inch binders, a contents list, colour tab dividers and a notes page at the end of every tab. There are no page numbers: you find things by tab. Print in colour on Letter paper with a 1 inch left margin for a three-hole punch, and print the dividers on card stock.</p><div class="grid">'
        for _k,_t,_d in (('cl','Circuit Lab B','Eight tabs: rules, units and formulas, circuit solving with worked examples, components and logic, hands-on station, history, advanced, past tests and practice.'),('met','Meteorology B','Ten tabs: rules, tools and radar, maps and METAR, storms and tornadoes, windstorms, hurricanes and winter, historic events and safety, calculations, past tests, and the team notes in full.')):
            if _k in _bn:_h+='<section class="card"><h2>%s</h2><p>%s</p><p><a class="btn" href="/guides/binders/%s-binder.pdf">Download the PDF</a></p></section>'%(_t,_d,_k)
        _h+='</div><p class="note">Built from the team notes, the scio.ly Circuit Lab guide, the Meteorology 2027 Starter Pack, the 2027 sample test and past invitational tests. Check numbers against your own notes.</p></div>'
        W('guides/binders/index.html',page('guides/binders','Printable binders · '+N,_h,'Printable Circuit Lab B and Meteorology B binders with covers, spine labels for five binder sizes and tab dividers.'))
    import os as _os
    if _os.path.exists(K+'src/binder.pdf'):shutil.copy(K+'src/binder.pdf',out+'/guides/crash-course/binder.pdf')
CSS+='''.um{position:relative;display:inline-block}.umm{position:absolute;right:0;top:calc(100% + 6px);min-width:190px;background:var(--card);border:1px solid var(--line);border-radius:12px;box-shadow:0 12px 32px rgba(0,0,0,.18);padding:6px;z-index:60}.umm a,.umm button{display:block;width:100%;text-align:left;padding:10px 12px;border-radius:8px;color:var(--tx);background:none;border:0;font:inherit;text-decoration:none;cursor:pointer}.umm a:hover,.umm button:hover,.umm a:focus-visible,.umm button:focus-visible{background:var(--soft)}.umh{padding:8px 12px;font-weight:800;border-bottom:1px solid var(--line);margin-bottom:4px;overflow:hidden;text-overflow:ellipsis}'''
CSS+=TRYCSS
import sys as _s3;_s3.path.insert(0,K+'src');import demos as _dm2
CSS+=_dm2.CSS;W('demo.js',_dm2.JS)
W('site.css',CSS);W('cs.js',open(K+'engine3/cspstyle.js',encoding='utf8').read());W('try.js',TRYJS);W('account.js',ACCJS);W('nav.js',NAVJS.replace('__ME__',N.lower()).replace('__OT__',SIS.lower()));shutil.copy(appdir+'/icon.svg',out+'/icon.svg');shutil.copy(appdir+'/apple-touch-icon.png',out+'/apple-touch-icon.png');shutil.copytree(appdir+'/fonts',out+'/fonts',dirs_exist_ok=True)
import json as _j
_ix=[{'t':'Sign in','u':'/account/','d':'Account and progress sync'},{'t':'Privacy policy','u':'/privacy/','d':'What we collect and your choices'},{'t':'Terms of service','u':'/terms/','d':'The rules for using '+N},{'t':'Accessibility','u':'/accessibility/','d':'How '+N+' supports all learners'},{'t':'AI disclosure','u':'/ai-disclosure/','d':'How AI was used and checked'}]
for _n,_s,_c,_t in B['tracks']:
    _ix.append({'t':_n,'u':'/app/','d':_s})
    for _x in _t:_ix.append({'t':_x,'u':'/app/','d':'Topic in '+_n})
if N=='Skyvolt':_ix.append({'t':'Crash course: Circuit Lab, Meteorology, Hovercraft','u':'/guides/crash-course/','d':'Two-day plan, formulas, traps and quick checks for the Mira Loma Invitational'})
if N=='Skyvolt':_ix.append({'t':'Hovercraft B guide','u':'/guides/hovercraft/','d':'Rules, score calculator, lift, battery and relay timing'})
W('search.json',_j.dumps(_ix,ensure_ascii=False))
W('.well-known/security.txt','Contact: mailto:skyvolt.axiom@gmail.com\nExpires: 2027-11-24T00:00:00.000Z\nPreferred-Languages: en\n')
W('robots.txt','User-agent: *\nAllow: /\nDisallow: /api/\n')
W('sw.js',"/* retires the old root service worker (the app now lives in /app/) */\nself.addEventListener('install',function(){self.skipWaiting()});\nself.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.map(function(x){return caches.delete(x)}))}).then(function(){return self.registration.unregister()}).then(function(){return self.clients.matchAll()}).then(function(c){c.forEach(function(w){w.navigate(w.url)})}))});\n")
CSP_STYLE="https://accounts.google.com/gsi/style"
CSP="default-src 'none'; script-src 'self' https://accounts.google.com/gsi/client https://challenges.cloudflare.com; style-src 'self' "+CSP_STYLE+"; img-src 'self' data:; font-src 'self'; connect-src 'self' https://accounts.google.com/gsi/; frame-src https://accounts.google.com/gsi/ https://challenges.cloudflare.com; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests; report-uri /api/csp-report; report-to csp"
# Report-Only trial of a stricter policy: no inline style attributes and Trusted Types for DOM sinks. Violations are reported to /api/csp-report, nothing is blocked.
CSP_RO=CSP.replace("; upgrade-insecure-requests","")+"; require-trusted-types-for 'script'"
W('s.css','/* inline style attributes from page markup, moved here so the Content-Security-Policy can forbid inline styles */\n'+''.join(f'.{k}.{k}.{k}{{{v}}}\n' for k,v in sorted(SX.items())))
W('_headers',f"""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Strict-Transport-Security: max-age=63072000; includeSubDomains
  Cross-Origin-Opener-Policy: same-origin-allow-popups
  Cross-Origin-Resource-Policy: same-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=(), serial=(), bluetooth=(), accelerometer=(), gyroscope=(), magnetometer=(), browsing-topics=(), interest-cohort=()
  Content-Security-Policy: {CSP}
  Content-Security-Policy-Report-Only: {CSP_RO}
  Reporting-Endpoints: csp="/api/csp-report"
  X-Permitted-Cross-Domain-Policies: none
  Origin-Agent-Cluster: ?1
/
  Cache-Control: no-cache
/*/
  Cache-Control: no-cache
/*.html
  Cache-Control: no-cache
/sw.js
  Cache-Control: no-cache
/app/sw.js
  Cache-Control: no-cache
/site.css
  Cache-Control: public, max-age=3600
/s.css
  Cache-Control: public, max-age=3600
/cs.js
  Cache-Control: public, max-age=3600
/try.js
  Cache-Control: public, max-age=3600
/demo.js
  Cache-Control: public, max-age=3600
/fonts/*
  Cache-Control: public, max-age=31536000, immutable
/app/fonts/*
  Cache-Control: public, max-age=31536000, immutable
/app/app.*
  Cache-Control: public, max-age=31536000, immutable
/app/*/app.*
  Cache-Control: public, max-age=31536000, immutable
""")
print('site',site,out,sum(len(files) for _,_,files in os.walk(out)),'files')

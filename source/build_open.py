#!/usr/bin/env python3
"""build_open.py <outdir> <slug>=<pack.json> [...]  -> static site (hub + per-event dirs + SW)"""
import json,sys,os,hashlib,shutil
d=os.path.dirname(os.path.abspath(__file__))+'/engine3/'
out=sys.argv[1];packs=[a.split('=',1) for a in sys.argv[2:]]
shutil.rmtree(out,ignore_errors=True);os.makedirs(out)
css=open(d+'app.css',encoding='utf8').read()+open(d+'roster.css',encoding='utf8').read()+open(d+'widgets.css',encoding='utf8').read()+open(d+'pop.css',encoding='utf8').read()
rd=lambda f:open(d+f,encoding='utf8').read()
ver=hashlib.sha1((css+''.join(rd(f) for f in os.listdir(d) if os.path.isfile(d+f))).encode()).hexdigest()[:8]
BR=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/src/brand.json'))['sites'].get(os.environ.get('HUBNAME','Skyvolt'),{'pri':'#2D6A4F','tint':'#D8F3DC','gold':'#FFB703'});HP=BR['pri']
files=['sw.js','manifest.webmanifest','icon.svg','hub.css','index.html']
ICON=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="'+HP+'"/><path d="M34 8 18 36h12l-4 20 20-30H33z" fill="'+BR['gold']+'"/></svg>' if os.environ.get('HUBNAME')!='Axiom' else '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="'+HP+'"/><path d="M32 10 52 52H12z" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/><circle cx="32" cy="34" r="4" fill="'+BR['gold']+'"/></svg>')
open(out+'/icon.svg','w').write(ICON)
shutil.rmtree(out+'/katex',ignore_errors=True);shutil.copytree(os.path.dirname(os.path.abspath(__file__))+'/vendor/katex',out+'/katex')
open(out+'/manifest.webmanifest','w').write(json.dumps({"name":os.environ.get("APPNAME","Trainers"),"short_name":os.environ.get("APPNAME","Trainers"),"start_url":"./","display":"standalone","background_color":"#ffffff","theme_color":HP,"icons":[{"src":"icon.svg","sizes":"any","type":"image/svg+xml","purpose":"any"},{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any"}]}))
GL={'circuit':'<path d="M34 8 18 36h12l-4 20 20-30H33z" fill="{G}"/>','meteorology':'<path d="M20 44a10 10 0 0 1 2-19 14 14 0 0 1 27 4 8 8 0 0 1-1 15z" fill="#fff"/><path d="M33 38 27 49h6l-2 8 9-12h-6l3-7z" fill="{G}"/>','apex':'<path d="M32 10 52 52H12z" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/><circle cx="32" cy="34" r="4" fill="{G}"/>','quanta':'<circle cx="32" cy="32" r="5" fill="{G}"/><ellipse cx="32" cy="32" rx="22" ry="9" fill="none" stroke="#fff" stroke-width="3.5"/><ellipse cx="32" cy="32" rx="22" ry="9" fill="none" stroke="#fff" stroke-width="3.5" transform="rotate(60 32 32)"/><ellipse cx="32" cy="32" rx="22" ry="9" fill="none" stroke="#fff" stroke-width="3.5" transform="rotate(120 32 32)"/>'}
def tabicon(slug,col):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="'+col+'"/>'+GL.get(slug,GL['circuit']).replace('{G}',BR['gold'])+'</svg>'
allf=[]
cards=''
for slug,pp in packs:
    pack=json.load(open(pp,encoding='utf8'));m=pack['meta']
    ROOT=os.environ.get('ROOT')=='1'
    D=out if ROOT else f'{out}/{slug}';P_='' if ROOT else '../';S_='' if ROOT else slug+'/'
    os.makedirs(D,exist_ok=True)
    SIB=[] if os.environ.get('ROOT')=='1' else [dict(slug=s_,brand=json.load(open(p_,encoding='utf8'))['meta'].get('brand',s_),tag=json.load(open(p_,encoding='utf8'))['meta'].get('tagline','').split(' · ')[0],acc=json.load(open(p_,encoding='utf8'))['meta'].get('accent',[BR['pri']])[0]) for s_,p_ in packs]
    js=rd('cspstyle.js')+'\n'+'var __SIB='+json.dumps(SIB)+';\n'+rd('sec_open.js').replace('__PACK_ID__',json.dumps(m['id']))+'\n'+''.join(rd(f)+'\n' for f in ['core.js','fig.js','char.js','roster1.js','people.js','session.js','brain.js','app.js','roster2.js','labs.js','audio.js','itypes.js','itypes2.js','interact.js','rewards.js','window.js','online.js','arcade.js','widgets.js','tools.js','sims.js','builders.js','builders2.js','goals.js','physdemo.js','games.js','rw.js','personal.js','adapt_core.js','adapt.js','style.js','accounts.js','refs.js','stn_core.js','stn_circ1.js','stn_circ2.js','stn_met1.js','stn_met2.js','extras.js','tracks.js','shorts.js','metacog.js','curric.js','today.js','lock.js','icons.js','course.js','a11y.js','print.js','ctl.js','dive.js','order.js','ui2.js','flash.js','play.js','sandbox.js','labs2.js','labs3.js','labs4.js','labbox.js','whydata.js','why.js','math.js','primer.js','graph.js','dev.js','consent.js','pop.js','adapt_ui.js','multitrack.js'])
    TP={t['id']:(t.get('track'),t.get('prerequisites')) for t in pack.get('topics',[])}   # track and prerequisites equal to the topic's are rebuilt at boot (core.js)
    def slim(q):
        d={k:v for k,v in q.items() if k!='tier' and not (k=='w' and q.get('sol') and v==q['sol'][-1])}
        tp=TP.get(q.get('t'))
        if tp and q.get('track')==tp[0]: d.pop('track',None)
        if tp and q.get('prerequisites')==tp[1]: d.pop('prerequisites',None)
        return d
    pk=dict(pack);pk['questions']=[slim(q) for q in pack.get('questions',[])]   # tier is unused; w is rebuilt from sol[-1] at boot (core.js)
    txt=json.dumps(pk,ensure_ascii=False,separators=(',',':'))
    packjs=txt.replace('</','<\\/')   # (JSON.parse of a string was measured: no faster, and it holds twice the heap)
    refjs=rd('lazy_ref.js');hr=hashlib.sha1(refjs.encode()).hexdigest()[:8];REFN=f'app.{hr}.ref.js'
    js=js.replace('__REFSRC',json.dumps(REFN))
    calcjs=rd('calc2.js');hq=hashlib.sha1(calcjs.encode()).hexdigest()[:8];CALCN=f'app.{hq}.calc.js'
    js=js.replace('__CALCSRC',json.dumps(CALCN))
    js=js.replace('__VER__',ver).replace('__PACK__',packjs)
    js='(function(){"use strict";\n'+js+'\n})();' if os.environ.get('WRAP') else js
    hj=hashlib.sha1(js.encode()).hexdigest()[:8];hc=ver
    open(f'{D}/app.{hj}.js','w',encoding='utf8').write(js)
    open(f'{D}/{REFN}','w',encoding='utf8').write(refjs)
    open(f'{D}/{CALCN}','w',encoding='utf8').write(calcjs)
    open(f'{D}/icon.svg','w').write(tabicon(slug,m.get('accent',[BR['pri']])[0]))
    open(f'{D}/app.{hc}.css','w',encoding='utf8').write(css.replace('__FONT__',P_+'fonts/' if not ROOT else 'fonts/'))
    shutil.copytree(d+'fonts',out+'/fonts',dirs_exist_ok=True)
    open(f'{D}/app.{hc}.theme.css','w').write(":root{--pri:%s;--pri2:%s;--gold:%s}"%(m.get('accent',[BR['pri']])[0],(BR['pri'] if m.get('accent',[BR['pri']])[0].lower()==BR['acc'].lower() else BR['acc']),BR['gold']))
    open(f'{D}/index.html','w',encoding='utf8').write(f'<!doctype html><html lang="en" data-theme="auto"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="{m.get('accent',[BR['pri']])[0]}"><link rel="stylesheet" href="app.{hc}.theme.css"><link rel="manifest" href="{P_}manifest.webmanifest"><link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png"><title>{m["title"]} trainer · {str(m.get("site","")).capitalize() or "Voltaxis"}</title><meta name="description" content="{m["title"]} trainer: adaptive practice, lessons and proofs that follow your pace. Progress saves on this device."><link rel="preload" href="{P_}fonts/inter-400.woff" as="font" type="font/woff" crossorigin><link rel="preload" href="{P_}fonts/interd-700.woff" as="font" type="font/woff" crossorigin><link rel="stylesheet" href="app.{hc}.css"></head><body class="ok"><h1 class="sr">{m["title"]} trainer</h1><div id="boot" class="boot" role="status"><div class="boot-bar"></div><div class="boot-in"><p class="boot-t">Loading {m["title"]}…</p><div class="boot-card"></div><div class="boot-card"></div><div class="boot-card s"></div></div></div><noscript><p class="boot-t nojs">{m["title"]} needs JavaScript to run. Please turn it on and reload.</p></noscript><script defer src="app.{hj}.js"></script><script defer src="{P_}reg.js"></script></body></html>')
    allf+= [S_ or './',f'{S_}app.{hj}.js',f'{S_}{REFN}',f'{S_}{CALCN}',f'{S_}app.{hc}.css',f'{S_}app.{hc}.theme.css']
    acc=m.get('accent',[BR['pri'],'#eceaff']);cards+=f'<a class="c" href="{slug}/" style="--b:{acc[0]};--s:{acc[1]}"><i></i><div><b>{m.get("brand",m["title"])}</b><span>{m.get("tagline","")}</span></div></a>'
open(out+'/reg.js','w').write("if('serviceWorker' in navigator&&location.protocol.indexOf('http')==0)navigator.serviceWorker.register((document.currentScript.src.replace(/reg\\.js.*/,''))+'sw.js').catch(function(){});try{var h=location.hash,l=localStorage.getItem('vx:last');if((h==='#me'||h==='#practice')&&/^\\/app\\/?(index\\.html)?$/.test(location.pathname)&&l&&/^\\/app\\/[a-z0-9-]+\\/$/.test(l))location.replace(l+h)}catch(e){}")
open(out+'/sw.js','w').write(f"""const V='tr-{ver}-{hashlib.sha1(''.join(allf).encode()).hexdigest()[:6]}';
const PRE={json.dumps(list(dict.fromkeys(['./','icon.svg','manifest.webmanifest','hub.css','reg.js']+['fonts/inter-400.woff','fonts/inter-600.woff','fonts/inter-700.woff','fonts/interd-700.woff']+allf)))};
self.addEventListener('install',e=>{{e.waitUntil(caches.open(V).then(c=>c.addAll(PRE)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin||new URL(r.url).pathname.startsWith('/api/'))return;
if(r.mode==='navigate'){{e.respondWith(fetch(r).then(x=>{{if(x.ok){{const y=x.clone();caches.open(V).then(c=>c.put(r,y))}}return x}}).catch(()=>caches.match(r)));return}}
if(/\\/app\\.[0-9a-f]{{8}}\\./.test(r.url)||/\\/fonts\\//.test(r.url)){{e.respondWith(caches.match(r).then(h=>h||fetch(r).then(x=>{{if(x.ok){{const y=x.clone();caches.open(V).then(c=>c.put(r,y))}}return x}})));return}}
e.respondWith(caches.match(r).then(h=>{{const n=fetch(r).then(x=>{{if(x.ok){{const y=x.clone();caches.open(V).then(c=>c.put(r,y))}}return x}}).catch(()=>h);return h||n}}))}});""")
open(out+'/hub.css','w').write(":root{--bg:#fff;--tx:#1b1b3a;--c:#f4f3ff;--b:"+HP+"}@media(prefers-color-scheme:dark){:root{--bg:#14132b;--tx:#f1f0ff;--c:#201f45}}*{box-sizing:border-box}body{margin:0;font:16px/1.4 system-ui,sans-serif;background:var(--bg);color:var(--tx);min-height:100vh;display:grid;place-items:center;padding:16px}main{max-width:520px;width:100%}h1{font-size:34px;margin:0 0 6px;letter-spacing:-.02em}.c{display:flex;gap:14px;align-items:center;background:var(--c);border:2px solid var(--b);border-bottom-width:5px;border-radius:22px;padding:18px;margin:12px 0;text-decoration:none;color:inherit;transition:transform .15s,box-shadow .15s}.c i{width:46px;height:46px;border-radius:14px;background:var(--b);flex:none}.sub{opacity:.7;margin:0 0 12px}.c:hover{box-shadow:0 10px 30px -12px var(--b)}.c:hover{transform:translateY(-2px)}.c:active{transform:translateY(2px)}.c b{display:block;font-size:20px}.c span{opacity:.75}")
if os.environ.get('ROOT')!='1':open(out+'/index.html','w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="{HP}"><link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon.svg"><link rel="apple-touch-icon" href="apple-touch-icon.png"><title>{os.environ.get('HUBNAME','Trainers')}</title><link rel="stylesheet" href="hub.css"></head><body><main><h1>{os.environ.get('HUBNAME','Trainers')}</h1><p class="sub">Pick a trainer. Your progress saves on this device.</p>{cards}</main><script src="reg.js"></script></body></html>')
open(out+'/_headers','w').write("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  X-Frame-Options: DENY
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'none'; script-src 'self' https://accounts.google.com/gsi/client; style-src 'self' 'unsafe-inline' https://accounts.google.com/gsi/style; img-src 'self' data:; font-src 'self'; connect-src 'self' https://accounts.google.com/gsi/; frame-src https://accounts.google.com/gsi/; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'
/sw.js
  Cache-Control: no-cache
/index.html
  Cache-Control: no-cache
/*/index.html
  Cache-Control: no-cache
/*/app.*
  Cache-Control: public, max-age=31536000, immutable
/fonts/*
  Cache-Control: public, max-age=31536000, immutable
""")
print('built',out,ver)

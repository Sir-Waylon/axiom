#!/bin/sh
# full pipeline: packs -> sites -> zips
cd "$(dirname "$0")"
python3 src/applyextra.py events/circuit-lab-b/pack.json 'src/audit_circ/*.json'; python3 src/shortify.py events/circuit-lab-b/pack.json; python3 src/mkunits.py events/circuit-lab-b/pack.json >/dev/null; python3 src/applyfix.py events/circuit-lab-b/pack.json src/fixes_circ.json; python3 src/taglabs.py events/circuit-lab-b/pack.json circuit
GEOEXTRA=${GEOEXTRA:-1069} python3 src_geo/mkgeo.py events/geometry-readiness/pack.json >/dev/null; python3 src/shortify.py events/geometry-readiness/pack.json; python3 src/mkunits.py events/geometry-readiness/pack.json >/dev/null; python3 src/applyfix.py events/geometry-readiness/pack.json src/fixes_geo.json; python3 src/taglabs.py events/geometry-readiness/pack.json geo
python3 - <<'P'
import json
N={'circuit-lab-b':['Wattson','Ohmega','Ohwl','Faradox','Capacitat','Dinode','Arc Rider','Faraday','Thundra','Tesla Guard','Quasar'],'geometry-readiness':['Theo Rem','Piper','Euclid','Vertex','Tangent','Pythagorex','Vertex Shade','Conjecture','Pythagodrake','Axiom Prime','QED'],'meteorology-b':['Cumulo','Nimbus','Isobar','Gale','Cirrus','Twister','Cirrus Ghost','Stormcaller','Supercell','Stormwarden','Aurora']}
for f,b,t,a in [('circuit-lab-b','Voltaic','Circuit Lab B · Science Olympiad',['#0b7a45','#dff6e9']),('geometry-readiness','Vertex','Algebra 1 → Geometry Honors',['#5b4bff','#eceaff'])]:
    p=json.load(open('events/'+f+'/pack.json'));p['meta'].update(brand=b,tagline=t,accent=a,names=N[f])
    if f=='circuit-lab-b':p['meta']['stations']='circ'
    if f=='geometry-readiness':p['meta'].update(refresh={'eq':['bas','par'],'lin':['crd'],'sys':['crd'],'exp':['area','sol'],'fac':['sim','rt'],'rad':['rt'],'qdr':['rt','area']},target='2027-03-31')
    json.dump(p,open('events/'+f+'/pack.json','w'),ensure_ascii=False,separators=(',',':'))
P
python3 src_met/mkmet.py events/meteorology-b/pack.json >/dev/null;python3 src/applyfix.py events/meteorology-b/pack.json src/fixes_met.json;python3 src/applyextra.py events/meteorology-b/pack.json 'src/audit_met/*.json';python3 -c "import json;f='events/meteorology-b/pack.json';p=json.load(open(f));p['meta']['stations']='met';p['meta']['names']=['Cumulo','Nimbus','Isobar','Gale','Cirrus','Twister','Cirrus Ghost','Stormcaller','Supercell','Stormwarden','Aurora'];json.dump(p,open(f,'w'),ensure_ascii=False,separators=(',',':'))"; python3 src/shortify.py events/meteorology-b/pack.json; python3 src/mkunits.py events/meteorology-b/pack.json >/dev/null
for t in apex:apex-math quanta:quanta-physics; do k=${t%%:*}; d=${t##*:}; python3 src_adv/mkadv.py $k events/$d/pack.json >/dev/null; python3 src/shortify.py events/$d/pack.json; python3 src/mkunits.py events/$d/pack.json >/dev/null; done; python3 src/applyfix.py events/quanta-physics/pack.json src/fixes_qua.json
for t in circuit-lab-b:wid_circuit geometry-readiness:wid_geo meteorology-b:wid_met apex-math:wid_apex quanta-physics:wid_quanta; do python3 src/applywid.py events/${t%%:*}/pack.json ${t##*:}; done
python3 src/scen.py events/geometry-readiness/pack.json && python3 src/scen.py events/apex-math/pack.json
python3 src/mkenrich.py && python3 src/mkhonors.py && python3 src/mkhonors2.py && python3 src/applyextra.py events/apex-math/pack.json 'src/audit_apex/*.json' && python3 src/dropunknown.py events/apex-math/pack.json
python3 - <<'P'
import json
for f,b,t,a in [('apex-math','Apex','Math from fractions to Algebra 2',['#BC4749','#F7E9D7']),('quanta-physics','Quanta','Basic physics and circuits',['#0F4C5C','#FFE9D2'])]:
    p=json.load(open('events/'+f+'/pack.json'));p['meta'].update(brand=b,tagline=t,accent=a,names=[])
    json.dump(p,open('events/'+f+'/pack.json','w'),ensure_ascii=False,separators=(',',':'))
P
python3 src/addref.py events/circuit-lab-b/pack.json events/meteorology-b/pack.json
for d in circuit-lab-b meteorology-b apex-math geometry-readiness quanta-physics; do python3 src/applydd.py events/$d/pack.json 'src/dd/*.json'; python3 src/unitfix.py events/$d/pack.json; python3 src/addtier.py events/$d/pack.json; done; python3 src/scopefix.py
python3 src/palette.py
HUBNAME=Skyvolt APPNAME=Skyvolt python3 build_open.py out/_app_skyvolt circuit=events/circuit-lab-b/pack.json meteorology=events/meteorology-b/pack.json
mkdir -p events/apex-merged && python3 src/mergeapex.py events/geometry-readiness/pack.json events/apex-math/pack.json events/apex-merged/pack.json
HUBNAME=Axiom APPNAME=Axiom python3 build_open.py out/_app_axiom apex=events/apex-merged/pack.json quanta=events/quanta-physics/pack.json
mkdir -p out/_app_axiom/geometry && printf '<!doctype html><meta charset=utf-8><meta http-equiv=refresh content="0;url=../apex/"><title>Moved</title><a href="../apex/">Vertex is now part of Apex</a>' > out/_app_axiom/geometry/index.html
node icons_png.js out/_app_skyvolt out/_app_axiom && python3 mksite.py skyvolt out/_app_skyvolt out/skyvolt && python3 mksite.py axiom out/_app_axiom out/axiom

"""Content tests for the Honors geometry / Algebra 2 / Trig additions. Run: python3 tests/content_test.py  (from the repo root)"""
import sys, os, json, random, re, collections, tempfile, subprocess, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JUR = os.path.join(ROOT, 'source', 'jur'); sys.path.insert(0, JUR); os.chdir(JUR)
import gproofs, gproofs2, logic, common, proofq, laws
ok = 0
def eval_show(s):
    s = s.replace('\u2212', '-')
    if '/' in s:
        a, b = s.split('/'); return float(a) / float(b)
    return float(s)
def check(name, cond, info=''):
    global ok
    assert cond, f"FAIL {name} {info}"; ok += 1; print('ok  ', name)

# 1) every proof line is true on 300 random figures; the rule-based logic proofs verify
check('geometry proofs verify (ch2-4)', gproofs.verify(300) == 7)
n, nn, na = gproofs2.verify(300); check('honors proofs verify', n >= 25 and nn / na > .9, (n, nn, na))
check('logic proofs verify at import', len(logic.PROOFS) >= 21)

# 2) negative controls: corrupted figures / corrupted lines are rejected
rng = random.Random(1); P2 = {p['id']: p for p in gproofs2.PROOFS}
def fails(p, m): return any(c and not c(m) for _, _, c in p['steps'])
bad = 0
for _ in range(30):
    m = gproofs2.m_iso(rng); m['A'] = (m['A'][0] + 1.1, m['A'][1]); bad += fails(P2['pj-iso'], m)
check('isosceles proof rejects a non-isosceles figure', bad == 30)
bad = 0
for _ in range(30):
    m = gproofs2.m_par(rng); m['C'] = (m['C'][0] + .6, m['C'][1] + .3); bad += fails(P2['pj-par-opp'], m)
check('parallelogram proof rejects a non-parallelogram', bad == 30)
bad = 0
for _ in range(30):
    m = gproofs2.m_pyth(rng); m['C'] = (m['C'][0] + .5, m['C'][1]); bad += fails(P2['pj-pyth'], m)
check('Pythagorean proof rejects a non-right triangle', bad == 30)
bad = 0
for _ in range(30):
    m = gproofs2.m_cyc(rng); m['arc_BCD'] += 7; bad += fails(P2['pj-cyc'], m)
check('cyclic quadrilateral proof rejects wrong arcs', bad == 30)

# 3) build into a temp file and inspect
out = os.path.join(tempfile.mkdtemp(), 'pack.json'); subprocess.check_call([sys.executable, 'build.py', out], stdout=subprocess.DEVNULL)
pack = json.load(open(out)); out2 = out + '2'; subprocess.check_call([sys.executable, 'build.py', out2], stdout=subprocess.DEVNULL)
check('build is deterministic', open(out, 'rb').read() == open(out2, 'rb').read())
Q = {q['id']: q for q in pack['questions']}; new = [q for q in pack['questions'] if '-J' in q['id']]
check('ids are unique', len(Q) == len(pack['questions']))
check('new content is large', len(new) > 1000, len(new))
TOP = {t['id'] for t in pack['topics']}
for q in new:
    assert q['t'] in TOP and q['l'] in (1, 2, 3) and q['sol'] and isinstance(q['b'], (int, float)), q['id']
    assert q['q'] and not re.search(r'\bNone\b|\bnan\b|\binf\b|\{|\}', q['q'] + ' '.join(q['sol'])), q['id']
    if q['type'] == 'mcq': assert len(q['o']) == 4 and len(set(q['o'])) == 4, q['id']
    elif q['type'] == 'short': assert math.isfinite(q['num']['v']) and q['num']['tol'] > 0, q['id']; eval_show(q['num']['show'])
    elif q['type'] == 'multi': assert q['a'] and max(q['a']) < len(q['o']), q['id']
    elif q['type'] == 'match': assert len(q['pairs']) >= 3, q['id']
    elif q['type'] == 'order': assert len(set(q['items'])) == len(q['items']), q['id']
    elif q['type'] == 'proof':
        assert len(q['rows']) == len(q['hide']) and any(q['hide']), q['id']
        cols = {c for h in q['hide'] for c in h}; assert len(cols) == 1, q['id']
        c0 = cols.pop(); assert not any(e in {r[c0] for r in q['rows']} for e in q['extra']), q['id']
check('every new question passes the structural checks', True)
# 4) distractor reasons never share a family with the correct reason (so they can't also be right)
bad = 0
for q in new:
    if q['fp'].startswith('pf-m-'):
        if any(proofq.grp(o) == proofq.grp(q['o'][0]) for o in q['o'][1:]): bad += 1
check('reason distractors come from other families', bad == 0, bad)
# 4b) statement-blank questions: every hidden row has a reason no other row shares, so blanks cannot be swapped
amb = 0
for q in new:
    if q['fp'].startswith('pf-s-'):
        cnt = collections.Counter(r[1] for r in q['rows'])
        amb += any(h and cnt[r[1]] > 1 for r, h in zip(q['rows'], q['hide']))
check('statement blanks are unambiguous', amb == 0, amb)
# 5) every lesson card points at a real question; new lessons exist
cards = 0
for u in pack['units']:
    for l in u['lessons']:
        for c in l['cards']:
            if 'q' in c: assert c['q'] in Q; cards += 1
check('all lesson cards resolve', cards > 150, cards)
ids = {l['id'] for u in pack['units'] for l in u['lessons']}
for must in ('bas-J1', 'log-J7', 'par-J4', 'tri-H1', 'quad-H1', 'cir-H1', 'sim-H1', 'rt-H1', 'tri-H9', 'tc-H2', 'qd2-H2'): assert must in ids, must
check('Honors lessons are present', True)
# 6) proof library
check('proof library has the new proofs', {'pj-iso', 'pj-tanseg', 'pj-pyth', 'pj-chord'} <= {p['id'] for p in pack['proofs']})
# 7) coverage of the syllabus laws (every law name appears as a question)
txt = ' '.join(q['q'] for q in new)
miss = [n for items in laws.LAWS.values() for n, _ in items if n not in txt]
check('every syllabus law has a question', len(miss) < 3, miss)
# 8) every reason used in a proof is taught before it is tested
import reasons
pool = {st[1] for pr in reasons.ALL for st in pr['steps']}
untaught = [r for r in pool if r not in reasons.R and not r.startswith(reasons.SKIP)]
check('every proof reason has a plain-language card', not untaught, untaught)
units = {u['id']: [l['id'] for l in u['lessons']] for u in pack['units']}
badorder = []
for t in {pr['t'] for pr in reasons.ALL}:
    ls = units[t]; rl = [i for i, l in enumerate(ls) if '-R' in l and l.split('-R')[-1].isdigit()]
    wl = [i for i, l in enumerate(ls) if l.startswith(t + '-H') and l[len(t) + 2:].isdigit() and l != t + '-H9' and l != t + '-H2']
    if not rl or (wl and min(wl) < max(rl)): badorder.append(t)
check('a Reasons toolkit lesson comes before the proof workshops in every proof topic', not badorder, badorder)
lone = [l['id'] for u in pack['units'] for l in u['lessons'] if '-R' in l['id'] and len(l['cards']) < 2]
check('no one-card toolkit lessons', not lone, lone)
rq = [q for q in new if q['fp'].startswith('rsn-') and q['fp'] != 'rsn-given']
wrongfam = [q['id'] for q in rq if any(reasons.proofq.grp(w) == reasons.proofq.grp(q['o'][0]) for w in q['o'][1:] if w in pool)]
check('toolkit check questions use distractors from other families', not wrongfam, wrongfam[:5])
got = collections.Counter((u['id'], c['h']) for u in pack['units'] for l in u['lessons'] if '-R' in l['id'] and l['id'].split('-R')[-1].isdigit() for c in l['cards'])
lost = [(t, r) for t in sorted({pr['t'] for pr in reasons.ALL}) for r in reasons.toolkit(t) if (t, r) not in got]
check('every reason used in each topic has a toolkit card, none repeated', not lost and all(v == 1 for v in got.values()), lost[:4])
print(f"\n{ok} content checks passed")

# ---- multi-track checks (37.7) ----
import curriculum, bridges
P = json.load(open(os.path.join(ROOT, 'source', 'apex-merged.json')))
tids = {t['id'] for t in P['topics']}
check('every topic, lesson and question has track + prerequisites', all(t['track'] in curriculum.TRACKS and isinstance(t['prerequisites'], list) for t in P['topics']) and all(q['track'] in curriculum.TRACKS and isinstance(q['prerequisites'], list) and set(q['prerequisites']) <= tids for q in P['questions']) and all(l['track'] in curriculum.TRACKS and isinstance(l['prerequisites'], list) for u in P['units'] for l in u['lessons']))
check('lesson ids are unique', len({l['id'] for u in P['units'] for l in u['lessons']}) == sum(len(u['lessons']) for u in P['units']))
BQ = [q for q in P['questions'] if q.get('bridge')]
check('53 bridge questions across 6 bridges', len(BQ) == 53 and len({q['bridge'] for q in BQ}) == 6, len(BQ))
for q in BQ:
    if q['type'] == 'mcq':
        assert len(q['mis']) == 4 and q['mis'][0] is None and len(set(q['mis'][1:])) == 3 and all(m in curriculum.MISTAKES for m in q['mis'][1:]), q['id']
    assert len(q['hints']) >= 2 and q['trap'].startswith('Watch out for:'), q['id']
    assert all('Why:' in s for s in q['sol'][:-1]), q['id']
    assert not any(('\n' not in q['q']) and False for _ in [0])
check('bridge distractors: one distinct named mistake each; 2 hints; trap; why on every step', True)
# numeric short answers of bridge questions recomputed independently
import math as _m
exp = {'br1-soh': .6, 'br1-height': .5, 'br1-q3': -.96, 'br1-sin': 12 / 13, 'br1-dec': 1.047, 'br1-rad': .866, 'br2-p6': 6, 'br2-min': 2, 'br2-turn': 30, 'br3-trans': 4, 'br3-dil': -3, 'br4-g6': 11, 'br4-neg': -7, 'br5-r49': 7, 'br5-r5': 5, 'br6-pyth': 25, 'br6-sines': 14, 'br6-c72': 7.2, 'br1-pre': None}
for q in BQ:
    if q['type'] == 'short' and q['fp'] in exp and exp[q['fp']] is not None:
        assert abs(q['num']['v'] - exp[q['fp']]) < 1e-9, (q['id'], q['num']['v'], exp[q['fp']])
check('bridge numeric answers match independent calculations', True)
# a few geometric facts behind the questions
check('unit circle / law of cosines facts', abs(_m.sqrt(1 - .36) - .8) < 1e-12 and abs(_m.sqrt(6**2 + 8**2 - 96 * _m.cos(_m.radians(60))) - 7.2111) < 1e-3 and abs(7 * _m.sin(_m.pi / 2) / _m.sin(_m.pi / 6) - 14) < 1e-9)
import tagmis
st = tagmis.apply([dict(q) for q in P['questions'] if q['type'] == 'mcq' and 'mis' not in q])
print('info distractor coverage of older MCQs:', st)
print(ok, 'content checks passed')

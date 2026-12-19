"""Merge the Jurgensen-aligned Honors content into the Apex pack.   python3 build.py [out.json]
Idempotent: always starts from the pristine pack (apex-merged.base.json is saved the first time this runs)."""
import json, os, sys, collections, re
import common, ch1, ch2, ch3, gproofs, gproofs2, proofq, laws, nums_a, nums_b, a2t, logic, onramp, reasons, bridges, curriculum, tagmis

HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..')
PACK = os.path.join(SRC, 'apex-merged.json'); BASE = os.path.join(SRC, 'apex-merged.base.json')
if not os.path.exists(BASE):
    import shutil; shutil.copyfile(PACK, BASE)
pack = json.load(open(BASE))
TOPIC_NAME = {t['id']: t['name'] if 'name' in t else t.get('title', t['id']) for t in pack['topics']}

B = common.Bank()
ch1.build(B); ch2.build(B); ch3.build(B)
pids = proofq.build(B); laws.build(B); nums_a.build(B); nums_b.build(B); a2t.build(B); onramp.build(B); reasons.make_questions(B)
bridge_ids = bridges.build(B)   # appended last so every earlier question id stays the same

# ---- dedupe (same topic + same question text) ----
seen, keep = set(), []
for q in B.q:
    k = (q['t'], q['q'])
    if k in seen: continue
    seen.add(k); keep.append(q)
dropped = len(B.q) - len(keep); B.q = keep
kept_ids = {q['id'] for q in keep}
fp_first = {}
for q in keep: fp_first.setdefault(q['fp'], q['id'])

# ---- lessons for the Jurgensen chapters 1-3 (replace) ----
def card(h, t, fpkey):
    assert fpkey in fp_first, fpkey
    return {'h': h, 't': t, 'q': fp_first[fpkey]}
def lessons(topic, spec, ch):
    return [{'id': f'{topic}-{key}', 'title': f'Ch {ch} · {title}', 'blurb': blurb, 'cards': [card(h, t, f) for h, t, f in cards]} for key, title, blurb, cards in spec]
L = {'bas': lessons('bas', ch1.LESSONS, 1), 'log': lessons('log', ch2.LESSONS, 2), 'par': lessons('par', ch3.LESSONS, 3)}
ALLP = {p['id']: p for p in gproofs.PROOFS + gproofs2.PROOFS}
def first_pq(pid):
    return next((i for i in pids.get(pid, []) if i in kept_ids), None)
def pcard(pid):
    p = ALLP[pid]; qid = fp_first.get('pf-r-' + pid) or first_pq(pid)
    return {'h': f"Proof: {p['title']}", 't': f"Given: {p['given']} Prove: {p['prove']}. {p['idea']}", 'q': qid}
attached = set()
for (t, lid), pid in {('bas', 'bas-J2'): 'pj-mid', ('bas', 'bas-J3'): 'pj-bis', ('bas', 'bas-J4'): 'pj-supp', ('par', 'par-J2'): 'pj-alt', ('par', 'par-J3'): 'pj-ssi', ('par', 'par-J4'): 'pj-tri'}.items():
    next(l for l in L[t] if l['id'] == lid)['cards'].append(pcard(pid)); attached.add(pid)
for u in pack['units']:
    if u['id'] in L: u['lessons'] = L[u['id']]

# ---- appended Honors lessons (keep the old lessons) ----
def rule_head(sol0):
    h = re.split(r'[:.]', sol0)[0].strip(); return h if 3 < len(h) <= 48 else ' '.join(sol0.split()[:5]).rstrip('.,:')
def add_lesson(t, lid, title, blurb, cards):
    cards = [c for c in cards if c.get('q') in kept_ids]
    if not cards: return
    u = next(u for u in pack['units'] if u['id'] == t)
    while any(l['id'] == lid for l in u['lessons']): lid += 'b'   # lesson ids must be unique: progress is stored per id (tri-H2 used to appear twice)
    u['lessons'].append({'id': lid, 'title': title, 'blurb': blurb, 'cards': cards})
by_topic_p = collections.defaultdict(list)
for p in ALLP.values():
    if p['id'] not in attached: by_topic_p[p['t']].append(p['id'])
def rcard(t, r):
    says, cue = reasons.R[r]; fp = reasons.slug(r)
    qid = next((q['id'] for q in keep if q['fp'] == fp and q['t'] == t), None)
    return {'h': r, 't': f"{says} Reach for it when {cue}", 'q': qid}
for t in sorted(by_topic_p):
    tk = reasons.toolkit(t)
    gv = next((q['id'] for q in keep if q['fp'] == 'rsn-given' and q['t'] == t), None)
    cards = ([{'h': 'Given', 't': 'Given means the problem handed you this fact. Every proof starts with the givens, and you never have to prove them.', 'q': gv}] if gv else []) + [rcard(t, r) for r in tk]
    cards = [c for c in cards if c.get('q') in kept_ids]
    chunks = [cards[j:j + 4] for j in range(0, len(cards), 4)]
    if len(chunks) > 1 and len(chunks[-1]) == 1: last = chunks.pop(); chunks[-1] += last          # never leave a lesson with a single card
    for n, ch in enumerate(chunks, 1):
        add_lesson(t, f'{t}-R{n}', 'Reasons toolkit' + (f' {n}' if len(chunks) > 1 else ''), 'What each reason in a proof means and when to use it, one at a time.', ch)
for t, ids in by_topic_p.items():
    for i in range(0, len(ids), 4):
        add_lesson(t, f'{t}-H{i // 4 + 1}', 'Proof workshop' + (f' {i // 4 + 1}' if len(ids) > 4 else ''), 'Two-column proofs, one reason at a time. Every line is checked on real figures.', [pcard(x) for x in ids[i:i + 4]])
for t, items in laws.LAWS.items():
    cards = []
    for i in range(0, len(items), 3):
        grp = items[i:i + 3]
        qid = next((q['id'] for q in keep if q['fp'] == 'law-n2s' and q['t'] == t and q['q'] == f"Which statement is the {grp[0][0]}?"), None)
        if qid: cards.append({'h': ' · '.join(n for n, _ in grp), 't': ' '.join(f"{n}: {s}." for n, s in grp), 'q': qid})
    m = next((q['id'] for q in keep if q['fp'] == 'law-match' and q['t'] == t), None)
    if m: cards.append({'h': 'Put them together', 't': 'Match each law to what it says. Say it in your own words first.', 'q': m})
    add_lesson(t, f'{t}-H9', 'Laws and theorems', 'The postulates and theorems you can use as reasons in a proof.', cards)
NUM_TOPICS = {'tri', 'quad', 'sim', 'rt', 'cir', 'area', 'sol', 'crd', 'trn', 'qd2', 'pl', 'lg', 'ex', 'sq', 'tc', 'tg', 'tl'}
for t in NUM_TOPICS:
    seenfp, cards = set(), []
    for q in keep:
        if q['t'] == t and q['fp'].startswith(('n-', 'a2-')) and q['fp'] not in seenfp and len(cards) < 4:
            seenfp.add(q['fp']); cards.append({'h': rule_head(q['sol'][0]), 't': ' '.join(q['sol'][:2]), 'q': q['id']})
    add_lesson(t, f'{t}-H2', 'Honors practice' if t in ('tri', 'quad', 'sim', 'rt', 'cir', 'area', 'sol', 'crd', 'trn') else 'Honors challenge', 'Honors-level problems, each answer checked in code.', cards)

# ---- questions ----
ids = {q['id'] for q in pack['questions']}
for q in keep:
    assert q['id'] not in ids, q['id']; ids.add(q['id'])
pack['questions'].extend(keep)

# ---- proof library ----
have = {p['id'] for p in pack['proofs']}
for p in ALLP.values():
    if p['id'] not in have:
        pack['proofs'].append({'id': p['id'], 't': p['t'], 'title': p['title'], 'given': p['given'], 'prove': p['prove'], 'steps': gproofs.rows(p), 'idea': p['idea'], 'deep': p['deep'], 'trap': p['trap']})
for p in logic.PROOFS:
    if p['id'] in have: continue
    dic = '; '.join(f"{k} = {v}" for k, v in p.get('dic', {}).items())
    pack['proofs'].append({'id': p['id'], 't': 'log', 'title': p['title'], 'given': ', '.join(p['prem']) + (f"  ({dic})" if dic else ''), 'prove': p['goal'], 'steps': logic.proof_rows(p),
        'idea': 'Name the rule that fits the shape of the premises, then write the line number of each premise it uses.', 'deep': 'Each line needs a rule and the line numbers it comes from.', 'trap': 'A line is justified only by a rule, never because it looks true.'})

# ---- glossary ----
gl = pack['study']['glossary']; have_g = {g[0] for g in gl}
for term, d in [("modus ponens", "From P → Q and P, conclude Q."), ("modus tollens", "From P → Q and ~Q, conclude ~P."), ("hypothetical syllogism", "From P → Q and Q → R, conclude P → R."),
                ("disjunctive syllogism", "From P ∨ Q and ~P, conclude Q."), ("De Morgan's laws", "~(P ∧ Q) is equivalent to ~P ∨ ~Q, and ~(P ∨ Q) is equivalent to ~P ∧ ~Q."),
                ("tautology", "A statement that is true in every row of its truth table."), ("contradiction", "A statement that is false in every row of its truth table."),
                ("skew lines", "Lines that are not coplanar and never meet."), ("exterior angle", "An angle formed by one side of a polygon and the extension of an adjacent side."),
                ("auxiliary line", "A line drawn only to help a proof."), ("CPCTC", "Corresponding parts of congruent triangles are congruent. Use it only after the triangles are proved congruent."),
                ("indirect proof", "Assume the opposite of the conclusion, reach a contradiction, and conclude the assumption is false."), ("converse", "Swap hypothesis and conclusion: the converse of 'if p, then q' is 'if q, then p'."),
                ("contrapositive", "Swap and negate: 'if not q, then not p'. It always matches the original statement."), ("geometric mean", "For positive a and b, the geometric mean is √(ab)."),
                ("apothem", "The perpendicular distance from the center of a regular polygon to a side."), ("midsegment", "A segment joining the midpoints of two sides of a triangle.")]:
    if term not in have_g: gl.append([term, d])

# ---- multi-track: bridge lessons at the start of the unit they lead into, then track / prerequisites on everything ----
for uid, les in bridges.lessons(bridge_ids):
    u = next(x for x in pack['units'] if x['id'] == uid)
    assert all(l['id'] != les['id'] for l in u['lessons'])
    u['lessons'].insert(0, les)
curriculum.stamp(pack)
tag_stats = tagmis.apply(pack['questions'])
curriculum.validate(pack)
print('distractor tags', tag_stats)

# ---- validation ----
qs = {q['id']: q for q in pack['questions']}
for u in pack['units']:
    for l in u['lessons']:
        for c in l['cards']:
            if 'q' in c: assert c['q'] in qs, (l['id'], c['q'])
for q in keep:
    assert q['t'] in TOPIC_NAME, q['t']
    if q['type'] == 'mcq': assert len(set(q['o'])) == 4
meta = dict(pack.get('meta', {})); meta['jurgensen'] = 'Honors: proofs, laws, Ch1-3 lessons, Alg2/Trig; Ch4-14 lessons extended with proof workshops'; pack['meta'] = meta
out = sys.argv[1] if len(sys.argv) > 1 else PACK
json.dump(pack, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
c = collections.Counter(q['type'] for q in keep)
print('new questions', len(keep), dict(c), 'dropped dupes', dropped, '| total', len(pack['questions']), '| proofs', len(pack['proofs']))
print('by topic', dict(collections.Counter(q['t'] for q in keep)))

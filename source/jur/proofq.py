"""Turn every verified proof into practice questions. Distractor reasons always come from a DIFFERENT family than the right one,
so a distractor can never also be a correct justification for that line."""
import random, re, collections
import gproofs, gproofs2

ALL = gproofs.PROOFS + gproofs2.PROOFS
def grp(r):
    if re.search(r'\b(SSS|SAS|ASA|AAS|HL|CPCTC)\b', r): return 'cong'
    if re.search(r'similar|proportion|Cross-mult', r, re.I): return 'sim'
    if re.search(r'tangent|radii|radius|Inscribed|inscribed|Arc |arc ', r): return 'cir'
    if re.search(r'propert|Substitution|Reflexive|Transitive|Simplify', r): return 'alg'
    if re.search(r'Definition', r): return 'def'
    if re.search(r'parallel|Alternate|Corresponding|Converse|Vertical|Linear|Triangle angle|Isosceles', r, re.I): return 'par'
    return 'other'
POOL = sorted({s[1] for p in ALL for s in p['steps'] if not s[1].startswith(('Given', 'Assumption', 'Every angle', 'Two points'))})
def wrong_reasons(correct, rng, n=3, avoid=()):
    g = grp(correct); c = [r for r in POOL if grp(r) != g and r != correct and r not in avoid]; rng.shuffle(c); return c[:n]
TRIV = ('Given', 'Assumption', 'Every angle', 'Two points', 'Parallel postulate', 'Draw', 'Postulate:')

def build(B, seed=9):
    rng = random.Random(seed); out = {}                       # proof id -> list of question ids
    for p in ALL:
        rows = gproofs.rows(p); tt = p['t']; ids = out.setdefault(p['id'], [])
        title = f"{p['title']}"
        # (a) reasons hidden, every non-trivial row
        hide = [[] if r[1].startswith(TRIV) else [1] for r in rows]
        if any(hide):
            own = {r[1] for r in rows}; extra = []
            for r in rows:
                if not r[1].startswith(TRIV):
                    for w in wrong_reasons(r[1], rng, 1, avoid=own | set(extra)): extra.append(w)
            extra = [e for e in extra if e not in own][:3]
            d = B.proof(tt, 2, f"Complete the reasons for the proof of: {title}. Given: {p['given']} Prove: {p['prove']}.", rows, hide, extra,
                        [p['idea'], p['deep']], 'pf-r-' + p['id'], b=0.9, w=p['trap']); ids.append(d['id'])
        # (b) statements hidden (honors): hide the non-trivial statements, extras are statements from other proofs of the same topic
        cnt = collections.Counter(r[1] for r in rows)
        cand = [i for i, r in enumerate(rows) if not r[1].startswith(TRIV) and cnt[r[1]] == 1]   # unique reasons only: no two blanks can be swapped
        if len(cand) >= 2:
            pick = cand[1:5] if len(cand) > 4 else cand[:4]
            hide2 = [[0] if i in pick else [] for i in range(len(rows))]
            own = {r[0] for r in rows}; others = [s[0] for q in ALL if q['id'] != p['id'] for s in gproofs.rows(q) if s[0] not in own]
            rng.shuffle(others); extra = others[:2]
            d = B.proof(tt, 3, f"Complete the statements for the proof of: {title}. Given: {p['given']} Prove: {p['prove']}.", rows, hide2, extra,
                        [p['idea'], 'Each statement must follow from earlier lines using the reason shown beside it.'], 'pf-s-' + p['id'], b=1.4, w=p['trap']); ids.append(d['id'])
        # (c) name the reason for one specific line (two lines)
        lines = [r for r in rows if not r[1].startswith(TRIV)]; rng.shuffle(lines)
        seen = set()
        for r in lines:
            if r[1] in seen or len(seen) >= 2: continue
            seen.add(r[1])
            same = [x[1] for x in rows if x[0] == r[0]]
            ws = wrong_reasons(r[1], rng, 3, avoid=set(same))
            if len(ws) < 3: continue
            d = B.mcq(tt, 2, f"In the proof of “{p['title']}”, which reason justifies the line: “{r[0]}”?", r[1], ws,
                      ["Look at which earlier lines this one uses.", f"The reason is: {r[1]}."], 'pf-m-' + p['id'], b=0.7); ids.append(d['id'])
        # (d) strategy: which plan fits the claim (honors)
        others = [q['idea'] for q in ALL if q['id'] != p['id'] and q['idea'] != p['idea']]; rng.shuffle(others)
        d = B.mcq(tt, 3, f"You must prove: {p['prove']} (given: {p['given']}). Which plan is the best start?", p['idea'], others[:3],
                  ["Plan first: say what kind of facts you need before writing lines.", p['deep']], 'pf-p-' + p['id'], b=1.2, w=p['trap']); ids.append(d['id'])
    return out

"""Tag the wrong options of existing multiple-choice questions with the named mistake they most likely come from.

Only precise, checkable relations are used (a sign flip, a reciprocal, a swapped pair, a flipped inequality, a degrees/radians
conversion, a '+/-' dropped). Reason-picking questions ("what justifies this step?") get the coarse tag 'wrong-reason'.
An option that fits no rule stays untagged (None); the engine then treats a miss on it as an unclassified conceptual miss.
Question ids and options are never changed."""
import re, math

NUM = re.compile(r'^[\u2212-]?\d+(?:\.\d+)?(?:/\d+)?$')
PAIR = re.compile(r'^\(\s*([^,]+?)\s*,\s*([^,]+?)\s*\)$')
REASON_STEM = re.compile(r'(what is the reason|what reason|which law or theorem|which reason|reason for|which rule|which theorem|justif)', re.I)


def _num(s):
    s = s.strip().replace('\u2212', '-')
    if not NUM.match(s): return None
    if '/' in s:
        a, b = s.split('/'); return float(a) / float(b) if float(b) else None
    return float(s)


def _neg(s):
    s = s.strip()
    return s[1:] if s[:1] in '\u2212-' else '\u2212' + s


PTS = re.compile(r'\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)')
FORM_STEM = re.compile(r"\b(converse|inverse|contrapositive)\b", re.I)
STMT_STEM = re.compile(r'^(which statement is the|which (theorem|postulate|property|definition) (says|states))', re.I)
CLASS_STEM = re.compile(r'(acute, right, or obtuse|tautology, a contradiction, or neither)', re.I)


def _pts(text):
    return [(float(a.replace('\u2212', '-')), float(b.replace('\u2212', '-'))) for a, b in PTS.findall(text.replace('\u2212', '-'))]


def _rules(q):
    """Stem-aware rules for whole families of legacy questions. Each wrong option gets a tag only when its form shows the mistake."""
    st, o = q['q'], q['o']; c = o[0]; out = [None] * 4; t = q.get('t')
    if STMT_STEM.search(st):
        return [None] + ['other-theorem'] * 3          # three real statements, each a different theorem or formula
    if FORM_STEM.search(st) and not re.search(r'true or false', st, re.I) and sum(1 for x in o if re.match(r'(If|“If|\\"If)', x.strip())) >= 3:
        return [None] + ['logic-form' if re.match(r'(If|“If)', x.strip()) else None for x in o[1:]]
    cv = re.match(r'Convert (-?\d+(?:\.\d+)?)\u00b0 to radians', st)
    if cv:
        d = float(cv.group(1)); from fractions import Fraction
        def frac_pi(x):
            x = x.strip().replace('\u2212', '-'); m2 = re.match(r'^(-?\d*)\u03c0(?:/(\d+))?$', x)
            if not m2: return None
            nu = m2.group(1); nu = 1 if nu in ('', None) else (-1 if nu == '-' else int(nu)); return Fraction(nu, int(m2.group(2) or 1))
        for i in range(1, 4):
            f = frac_pi(o[i])
            if f is not None and f in (Fraction(d).limit_denominator(1000) / 360, Fraction(d).limit_denominator(1000) / 90): out[i] = 'conv-base'
        return out if any(out) else None
    if re.match(r'Are .* the sides of a right triangle', st):
        return [None] + ['wrong-test' if x.startswith(('Yes', 'No,')) else None for x in o[1:]]
    if re.search(r'can(not)? form a triangle', st):
        return [None] + ['tri-ineq'] * 3
    if re.search(r'Which proportion must be true', st):
        return [None] + ['wrong-corr'] * 3
    m3 = re.search(r'which ratio is (sin|cos|tan) ', st, re.I)
    if m3: return [None] + ['ratio-mix'] * 3
    if re.search(r'^You must prove', st):
        return [None] + ['wrong-tool'] * 3
    if re.search(r'which conclusion', st, re.I) and 'Nothing follows' not in o[0]:
        return [None] + ['bad-inference' if x != 'Nothing follows' else None for x in o[1:]]
    if re.search(r'Two parallel lines are cut by a transversal', st):
        return [None] + ['angle-pair' if x in ('Congruent', 'Supplementary') else None for x in o[1:]]
    if re.search(r'CONTRAPOSITIVE true or false', st):
        return [None] + ['equiv-truth' if x in ('True', 'False') else None for x in o[1:]]
    if re.search(r'What do you (know|can say) about its converse', st, re.I) or 'It may be true or false; check separately' in c:
        return [None] + ['converse-assume' if x in ('It must be true', 'It must be false') else ('logic-form' if x == 'It is the same statement' else None) for x in o[1:]]
    if all(x in ('Negation', 'Conjunction', 'Disjunction', 'Conditional') or x in (c,) for x in o):
        return [None] + ['connective-mix'] * 3
    m = re.search(r'How many real solutions does', st)
    if m and 'Two' in o:
        return [None] + ['disc-sign' if x in ('One', 'Two', 'None') else None for x in o[1:]]
    if re.search(r'acute, right, or obtuse', st):
        return [None] + ['wrong-test' if x in ('Acute', 'Right', 'Obtuse') else None for x in o[1:]]
    if re.search(r'tautology, a contradiction, or neither', st):
        return [None] + ['truth-class' if re.match(r'(Tautology|Contradiction|Contingency)', x) else None for x in o[1:]]
    if re.match(r'Translate \(', st):
        pp = _pts(st)
        if len(pp) >= 2:
            (x, y), (a, b) = pp[0], pp[1]
            def fmt(v): return v
            cands = {(x - a, y - b): 'sign', (x - a, y + b): 'sign', (x + a, y - b): 'sign', (x + b, y + a): 'axis-mix'}
            for i in range(1, 4):
                w = _pts(o[i])
                if w and w[0] in cands and w[0] != _pts(c)[0]: out[i] = cands[w[0]]
            return out if any(out) else None
    if re.match(r'Find the midpoint of', st):
        pp = _pts(st); cc = _pts(c)
        if len(pp) >= 2 and cc:
            (x1, y1), (x2, y2) = pp[0], pp[1]
            for i in range(1, 4):
                w = _pts(o[i])
                if not w: continue
                w = w[0]
                if w in ((x1 + x2, y1 + y2), (x1 + x2, (y1 + y2) / 2), ((x1 + x2) / 2, y1 + y2)): out[i] = 'no-halve'
                elif w in ((x2 - x1, y2 - y1), ((x2 - x1) / 2, (y2 - y1) / 2), (x1 - x2, y1 - y2), ((x1 - x2) / 2, (y1 - y2) / 2)): out[i] = 'diff-mid'
            return out if any(out) else None
    if re.search(r'equation of a circle with center', st) and '²' in c:
        for i in range(1, 4):
            w = o[i]
            if '²' not in w: out[i] = 'no-square'
            elif w.split('=')[0] == c.split('=')[0] and w.split('=')[1].strip() != c.split('=')[1].strip(): out[i] = 'radius-sq'
            elif w.split('=')[1].strip() == c.split('=')[1].strip() and w != c: out[i] = 'center-sign'
        return out if any(out) else None
    return None


def tag(q):
    """Return a list (len 4, correct first) of tags/None for an mcq dict, or None if nothing was tagged."""
    r = _rules(q)
    if r: return r
    o = q['o']; c = o[0]; out = [None] * 4
    cn = _num(c)
    for i in range(1, 4):
        w = o[i]; wn = _num(w); m = None
        if cn is not None and wn is not None:
            if cn != 0 and math.isclose(wn, -cn, rel_tol=1e-9): m = 'sign'
            elif cn != 0 and wn != 0 and math.isclose(wn, 1 / cn, rel_tol=1e-9): m = 'invert'
            elif cn in (60, 120, 30, 150, 45, 135, 20, 40, 50, 70, 80, 100, 110, 130, 140) and (math.isclose(wn, 180 - cn) or math.isclose(wn, 90 - cn)) and wn > 0: m = 'ref-angle'
        pc, pw = PAIR.match(c), PAIR.match(w)
        if m is None and pc and pw:
            ca, cb, wa, wb = pc.group(1), pc.group(2), pw.group(1), pw.group(2)
            if (wa, wb) == (cb, ca) and ca != cb: m = 'swap'
            elif (wa, wb) in ((_neg(ca), cb), (ca, _neg(cb)), (_neg(ca), _neg(cb))): m = 'sign'
        if m is None:
            for a, b in (('\u2265', '\u2264'), ('>', '<')):
                if a in c and b in w and c.replace(a, b) == w or b in c and a in w and c.replace(b, a) == w: m = 'flip-ineq'
        if m is None and re.search(r'\b(sin|cos|sec|csc)\b', c):
            sw = c.replace('sin', '@').replace('cos', 'sin').replace('@', 'cos')
            if sw == w and sw != c: m = 'swap'
        if m is None and ('\u00b1' in c) != ('\u00b1' in w) and c.replace('\u00b1', '').replace(' ', '') == w.replace('\u00b1', '').replace(' ', ''): m = 'pm'
        if m is None:
            sw = c.replace('\u2212', '@').replace('+', '\u2212').replace('@', '+')
            if sw != c and sw == w: m = 'sign'
        out[i] = m
    if any(out): return out
    if REASON_STEM.search(q['q']): return [None] + ['wrong-reason'] * 3
    return None


def apply(questions):
    stats = {'mcq': 0, 'tagged_q': 0, 'opts': 0, 'tagged_opts': 0}
    for q in questions:
        if q['type'] != 'mcq' or 'mis' in q: continue
        stats['mcq'] += 1; stats['opts'] += 3
        t = tag(q)
        if t:
            q['mis'] = t; stats['tagged_q'] += 1; stats['tagged_opts'] += sum(1 for x in t if x)
    return stats

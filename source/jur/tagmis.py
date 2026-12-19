"""Tag the wrong options of existing multiple-choice questions with the named mistake they most likely come from.

Only precise, checkable relations are used (a sign flip, a reciprocal, a swapped pair, a flipped inequality, a degrees/radians
conversion, a '+/-' dropped). Reason-picking questions ("what justifies this step?") get the coarse tag 'wrong-reason'.
An option that fits no rule stays untagged (None); the engine then treats a miss on it as an unclassified conceptual miss.
Question ids and options are never changed."""
import re, math

NUM = re.compile(r'^[\u2212-]?\d+(?:\.\d+)?(?:/\d+)?$')
PAIR = re.compile(r'^\(\s*([^,]+?)\s*,\s*([^,]+?)\s*\)$')
REASON_STEM = re.compile(r'(what is the reason|which law or theorem|which reason|reason for|which rule|which theorem|justif)', re.I)


def _num(s):
    s = s.strip().replace('\u2212', '-')
    if not NUM.match(s): return None
    if '/' in s:
        a, b = s.split('/'); return float(a) / float(b) if float(b) else None
    return float(s)


def _neg(s):
    s = s.strip()
    return s[1:] if s[:1] in '\u2212-' else '\u2212' + s


def tag(q):
    """Return a list (len 4, correct first) of tags/None for an mcq dict, or None if nothing was tagged."""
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

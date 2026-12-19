"""Shared helpers for the Jurgensen-aligned geometry content. Every question is built through Bank, which
checks the shape the app expects. Answers are checked in the generator that makes them (see logic.py, geo.py)."""
import random, re
from fractions import Fraction

TOPICS = set('eq lin sys exp fac rad qdr bas log par tri quad sim rt cir con area sol crd trn fn qd2 pl ra ex lg sq tc tg tl cn pp'.split())
TIER = {1: 3, 2: 8, 3: 14}
BDEF = {1: -0.8, 2: 0.2, 3: 1.0}

class Bank:
    def __init__(self):
        self.q = []; self.n = {}
    def _id(self, t):
        self.n[t] = self.n.get(t, 0) + 1
        return f"{t}-J{self.n[t]:03d}"
    def _base(self, t, l, typ, q, fp, b, sol, w):
        assert t in TOPICS and l in (1, 2, 3)
        assert isinstance(q, str) and len(q) > 12 and q.strip() == q, q
        assert sol and all(isinstance(x, str) and x for x in sol), q
        mn = lambda s: re.sub(r'(?<![\w)\]])-(?=\d)', '\u2212', s)
        q = mn(q); sol = [mn(x) for x in sol]; w = mn(w) if w else w
        return {"t": t, "l": l, "type": typ, "q": q, "sol": sol, "w": (w or sol[-1]).replace("**", ""), "fp": fp,
                "b": round(BDEF[l] if b is None else b, 2), "id": self._id(t), "tier": TIER[l]}
    def mcq(self, t, l, q, correct, wrong, sol, fp, b=None, w=None, mis=None, hints=None, trap=None, svg=None, prereq=None):
        """mis: one named mistake (curriculum.MISTAKES) per wrong option, same order as `wrong`.
        hints: two progressive hints. trap: the 'Watch out for' line. svg: a figure."""
        if mis is not None:
            assert len(mis) == len(wrong) and len(set(wrong)) == len(wrong), ("one mistake per distractor", q)
            pairs = [(x, m) for x, m in zip(wrong, mis)]
        else: pairs = [(x, None) for x in dict.fromkeys(wrong)]
        assert correct not in [x for x, _ in pairs], ("correct among wrong", q)
        assert len(pairs) >= 3, ("need 3 wrong", q, wrong)
        pairs = pairs[:3]
        d = self._base(t, l, 'mcq', q, fp, b, sol, w); d['o'] = [correct] + [x for x, _ in pairs]
        if mis is not None: d['mis'] = [None] + [m for _, m in pairs]
        self._extra(d, hints, trap, svg, prereq)
        assert len(set(d['o'])) == 4; self.q.append(d); return d
    def _extra(self, d, hints, trap, svg, prereq):
        if hints is not None:
            assert len(hints) >= 2 and all(isinstance(h, str) and h for h in hints), ("need 2 hints", d['q']); d['hints'] = list(hints)
        if trap: d['trap'] = trap
        if svg: d['svg'] = svg
        if prereq: d['prerequisites'] = list(prereq)
    def num(self, t, l, q, v, sol, fp, b=None, w=None, show=None, tol=0.005, hints=None, trap=None, svg=None, prereq=None):
        d = self._base(t, l, 'short', q, fp, b, sol, w); self._extra(d, hints, trap, svg, prereq)
        v = float(v); d['num'] = {"v": v, "tol": tol, "free": True, "show": show if show is not None else (str(int(v)) if v == int(v) else str(round(v, 4)))}
        self.q.append(d); return d
    def multi(self, t, l, q, options, right_idx, sol, fp, b=None, w=None):
        assert len(set(options)) == len(options) and 0 < len(right_idx) < len(options)
        d = self._base(t, l, 'multi', q, fp, b, sol, w); d['o'] = options; d['a'] = sorted(right_idx)
        self.q.append(d); return d
    def order(self, t, l, q, items, sol, fp, b=None, w=None):
        assert len(set(items)) == len(items) >= 3
        d = self._base(t, l, 'order', q, fp, b, sol, w); d['items'] = items; self.q.append(d); return d
    def match(self, t, l, q, pairs, sol, fp, b=None, w=None):
        assert len({a for a, _ in pairs}) == len(pairs) and len({c for _, c in pairs}) == len(pairs) >= 3
        d = self._base(t, l, 'match', q, fp, b, sol, w); d['pairs'] = [list(p) for p in pairs]; self.q.append(d); return d
    def proof(self, t, l, q, rows, hide, extra, sol, fp, b=None, w=None):
        assert len(rows) == len(hide) and all(len(r) == 2 for r in rows)
        d = self._base(t, l, 'proof', q, fp, b, sol, w); d['rows'] = [list(r) for r in rows]; d['hide'] = hide; d['extra'] = extra
        cols = {c for h in hide for c in h}; assert cols and len(cols) == 1, "hide one column per question"
        c0 = cols.pop(); same_col = {r[c0] for r in rows}
        assert not any(x in same_col for x in extra), ("distractor equals a real entry", extra)
        self.q.append(d); return d

def lin(a, b, c):
    """solve a*x + b = c for x exactly"""
    return Fraction(c - b, 1) / Fraction(a)

def fmt(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{float(x):g}"

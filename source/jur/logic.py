"""Symbolic logic engine used to MAKE and CHECK the Chapter 2 questions.
Formulas are nested tuples: ('var','P'), ('not',x), ('and',x,y), ('or',x,y), ('imp',x,y), ('iff',x,y).
Two independent evaluators, an entailment checker, and a line-by-line proof checker."""
import itertools, re

V = lambda s: ('var', s)
N = lambda x: ('not', x)
A = lambda x, y: ('and', x, y)
O = lambda x, y: ('or', x, y)
I = lambda x, y: ('imp', x, y)
E = lambda x, y: ('iff', x, y)
SYM = {'and': '∧', 'or': '∨', 'imp': '→', 'iff': '⇿'}

def show(f, top=True):
    k = f[0]
    if k == 'var': return f[1]
    if k == 'not':
        c = f[1]; return '~' + (show(c, False) if c[0] in ('var', 'not') else '(' + show(c, True) + ')')
    s = f"{show(f[1], False)} {SYM[k]} {show(f[2], False)}"
    return s if top else '(' + s + ')'

_tok = re.compile(r'\s*([A-Z]|~|∧|∨|→|⇿|\(|\))')
def parse(s):
    toks = _tok.findall(s); assert ''.join(toks) == re.sub(r'\s+', '', s), s
    pos = [0]
    def peek(): return toks[pos[0]] if pos[0] < len(toks) else None
    def eat(): pos[0] += 1; return toks[pos[0] - 1]
    def iff():
        x = imp()
        while peek() == '⇿': eat(); x = E(x, imp())
        return x
    def imp():
        x = or_()
        if peek() == '→': eat(); return I(x, imp())
        return x
    def or_():
        x = and_()
        while peek() == '∨': eat(); x = O(x, and_())
        return x
    def and_():
        x = not_()
        while peek() == '∧': eat(); x = A(x, not_())
        return x
    def not_():
        if peek() == '~': eat(); return N(not_())
        if peek() == '(':
            eat(); x = iff(); assert eat() == ')'; return x
        t = eat(); assert re.fullmatch('[A-Z]', t), t; return V(t)
    f = iff(); assert pos[0] == len(toks), s; return f

def atoms(f):
    return sorted({f[1]} if f[0] == 'var' else set().union(*[atoms(c) for c in f[1:]]))

def ev(f, env):                      # evaluator 1: structural recursion
    k = f[0]
    if k == 'var': return env[f[1]]
    if k == 'not': return not ev(f[1], env)
    a, b = ev(f[1], env), ev(f[2], env)
    return {'and': a and b, 'or': a or b, 'imp': (not a) or b, 'iff': a == b}[k]

def to_py(f):                        # evaluator 2: compile to a Python expression and eval it
    k = f[0]
    if k == 'var': return f"env['{f[1]}']"
    if k == 'not': return f"(not {to_py(f[1])})"
    a, b = to_py(f[1]), to_py(f[2])
    return {'and': f"({a} and {b})", 'or': f"({a} or {b})", 'imp': f"((not {a}) or {b})", 'iff': f"(bool({a}) == bool({b}))"}[k]
def ev2(f, env): return bool(eval(to_py(f), {"env": env}))

def rows(vs): return [dict(zip(vs, vals)) for vals in itertools.product([True, False], repeat=len(vs))]
def table(f):
    vs = atoms(f); out = []
    for env in rows(vs):
        a, b = ev(f, env), ev2(f, env); assert a == b, (show(f), env)
        out.append((env, a))
    return out
def kind(f):
    r = [v for _, v in table(f)]
    return 'tautology' if all(r) else 'contradiction' if not any(r) else 'contingency'
def equivalent(f, g):
    vs = sorted(set(atoms(f)) | set(atoms(g))); return all(ev(f, e) == ev(g, e) for e in rows(vs))
def entails(prems, c):
    vs = sorted(set(atoms(c)).union(*[atoms(p) for p in prems]))
    return all(ev(c, e) for e in rows(vs) if all(ev(p, e) for p in prems))

# ---------- the inference and replacement rules from the slides, as checkers ----------
def _mp(p, c): a, b = p; return any(x[0] == 'imp' and x[1] == y and x[2] == c for x, y in ((a, b), (b, a)))
def _mt(p, c): a, b = p; return any(x[0] == 'imp' and y == N(x[2]) and c == N(x[1]) for x, y in ((a, b), (b, a)))
def _hs(p, c): a, b = p; return any(x[0] == 'imp' and y[0] == 'imp' and x[2] == y[1] and c == I(x[1], y[2]) for x, y in ((a, b), (b, a)))
def _ds(p, c): a, b = p; return any(x[0] == 'or' and ((y == N(x[1]) and c == x[2]) or (y == N(x[2]) and c == x[1])) for x, y in ((a, b), (b, a)))
def _dn(p, c): x, = p; return x == N(N(c)) or c == N(N(x))
def _ce(p, c): x, = p; return x[0] == 'and' and c in (x[1], x[2])
def _ca(p, c): a, b = p; return c == A(a, b)
def _da(p, c): x, = p; return c[0] == 'or' and c[1] == x
def _cd(p, c):
    for a, b, d in itertools.permutations(p):
        if a[0] == 'imp' and b[0] == 'imp' and d == O(a[1], b[1]) and c == O(a[2], b[2]): return True
    return False
def _taut(p, c): x, = p; return (x[0] in ('or', 'and') and x[1] == x[2] == c)
def _comm(p, c): x, = p; return x[0] in ('or', 'and') and c == (x[0], x[2], x[1])
def _equiv(p, c):
    x, = p
    f1 = lambda a, b: a[0] == 'iff' and b == A(I(a[1], a[2]), I(a[2], a[1]))
    return f1(x, c) or f1(c, x)
def _dm(p, c):
    x, = p
    def f(a, b):
        if a[0] == 'not' and a[1][0] == 'and': return b == O(N(a[1][1]), N(a[1][2]))
        if a[0] == 'not' and a[1][0] == 'or': return b == A(N(a[1][1]), N(a[1][2]))
        return False
    return f(x, c) or f(c, x)
RULES = {'MP': (2, _mp), 'MT': (2, _mt), 'HS': (2, _hs), 'DS': (2, _ds), 'DN': (1, _dn), 'CE': (1, _ce), 'CA': (2, _ca),
         'DA': (1, _da), 'CD': (3, _cd), 'TAUT': (1, _taut), 'COMM': (1, _comm), 'EQUIV': (1, _equiv), 'DM': (1, _dm)}
RULE_NAMES = {'MP': 'Modus ponens', 'MT': 'Modus tollens', 'HS': 'Hypothetical syllogism', 'DS': 'Disjunctive syllogism',
              'DN': 'Double negation', 'CE': 'Conjunctive elimination', 'CA': 'Conjunctive addition', 'DA': 'Disjunctive addition',
              'CD': 'Constructive dilemma', 'TAUT': 'Tautology', 'COMM': 'Commutation', 'EQUIV': 'Equivalence', 'DM': "De Morgan's law"}

def verify_proof(premises, steps, goal):
    """premises: list of strings. steps: list of (formula string, rule, [line numbers]).
    Lines 1..n are the premises; derived lines continue the numbering. Returns the numbered lines or raises."""
    lines = [parse(p) for p in premises]
    for s, rule, refs in steps:
        c = parse(s)
        n, fn = RULES[rule]
        assert len(refs) == n, (s, rule, refs)
        assert all(1 <= r <= len(lines) for r in refs), ('reference to a later or missing line', s, refs)
        used = [lines[r - 1] for r in refs]
        assert fn(used, c), f"rule {rule} does not give {s} from {[show(u) for u in used]}"
        assert entails(used, c), f"{s} is not a logical consequence"          # second, independent check
        lines.append(c)
    assert lines[-1] == parse(goal), (show(lines[-1]), goal)
    assert entails([parse(p) for p in premises], parse(goal))
    return lines

# ---------- proof library (slide notation: P = premise) ----------
PROOFS = [
 dict(id='lp-mp1', title='Modus ponens, one step', prem=['~R', '~R → S'], goal='S', steps=[('S', 'MP', [1, 2])], dic={'R': 'it rains', 'S': 'we stay in'}),
 dict(id='lp-mp2', title='February, rain, wet ground', prem=['F → R', 'R → G', 'F'], goal='G',
      steps=[('R', 'MP', [1, 3]), ('G', 'MP', [2, 4])], dic={'F': 'it is February', 'R': 'it rains', 'G': 'the ground is wet'}),
 dict(id='lp-hs1', title='February again, with hypothetical syllogism', prem=['F → R', 'R → G', 'F'], goal='G',
      steps=[('F → G', 'HS', [1, 2]), ('G', 'MP', [4, 3])], dic={'F': 'it is February', 'R': 'it rains', 'G': 'the ground is wet'}),
 dict(id='lp-mt1', title='Modus tollens', prem=['P → Q', '~Q'], goal='~P', steps=[('~P', 'MT', [1, 2])]),
 dict(id='lp-mt2', title='A chain, then modus tollens', prem=['R → S', 'S → T', '~T'], goal='~R',
      steps=[('R → T', 'HS', [1, 2]), ('~R', 'MT', [4, 3])]),
 dict(id='lp-ds1', title='Disjunctive syllogism', prem=['A ∨ B', '~A'], goal='B', steps=[('B', 'DS', [1, 2])]),
 dict(id='lp-dn1', title='Modus tollens, then double negation', prem=['~P → Q', '~Q'], goal='P',
      steps=[('~~P', 'MT', [1, 2]), ('P', 'DN', [3])]),
 dict(id='lp-ca1', title='Take apart, then put together', prem=['W ∧ X', 'T ∧ Y'], goal='W ∧ T',
      steps=[('W', 'CE', [1]), ('T', 'CE', [2]), ('W ∧ T', 'CA', [3, 4])]),
 dict(id='lp-da1', title='Disjunctive addition', prem=['P'], goal='P ∨ Q', steps=[('P ∨ Q', 'DA', [1])]),
 dict(id='lp-cd1', title='Constructive dilemma', prem=['P → Q', 'R → S', 'P ∨ R'], goal='Q ∨ S', steps=[('Q ∨ S', 'CD', [1, 2, 3])],
      dic={'P': 'it is raining', 'Q': 'we stay indoors', 'R': 'it is sunny', 'S': 'we go outside'}),
 dict(id='lp-taut1', title='Tautology', prem=['T ∨ T'], goal='T', steps=[('T', 'TAUT', [1])], dic={'T': 'we will have a test'}),
 dict(id='lp-comm1', title='Commutation', prem=['A ∧ B'], goal='B ∧ A', steps=[('B ∧ A', 'COMM', [1])]),
 dict(id='lp-equiv1', title='Building a biconditional', prem=['P → Q', 'Q → P'], goal='P ⇿ Q',
      steps=[('(P → Q) ∧ (Q → P)', 'CA', [1, 2]), ('P ⇿ Q', 'EQUIV', [3])]),
 dict(id='lp-dm1', title="De Morgan's law", prem=['~(C ∧ H)'], goal='~C ∨ ~H', steps=[('~C ∨ ~H', 'DM', [1])],
      dic={'C': 'it is cold', 'H': 'it is hot'}),
 dict(id='lp-m1', title='Take apart, then modus tollens', prem=['A → B', '~B ∧ C'], goal='~A',
      steps=[('~B', 'CE', [2]), ('~A', 'MT', [1, 3])]),
 dict(id='lp-m2', title='Combine, then modus ponens', prem=['(P ∧ Q) → R', 'P', 'Q'], goal='R',
      steps=[('P ∧ Q', 'CA', [2, 3]), ('R', 'MP', [1, 4])]),
 dict(id='lp-m3', title="De Morgan, take apart, modus tollens", prem=['~(A ∨ B)', 'C → A'], goal='~C',
      steps=[('~A ∧ ~B', 'DM', [1]), ('~A', 'CE', [3]), ('~C', 'MT', [2, 4])]),
 dict(id='lp-m4', title='Eliminate a choice, then use it', prem=['P ∨ Q', '~P', 'Q → R'], goal='R',
      steps=[('Q', 'DS', [1, 2]), ('R', 'MP', [3, 4])]),
 dict(id='lp-m6', title='Pull one part out, then chain', prem=['A ∧ B', 'A → C', 'C → D'], goal='D',
      steps=[('A', 'CE', [1]), ('C', 'MP', [2, 4]), ('D', 'MP', [3, 5])]),
 dict(id='lp-m8', title='Add, then use, then add again', prem=['(A ∨ B) → C', 'A'], goal='C ∨ D',
      steps=[('A ∨ B', 'DA', [2]), ('C', 'MP', [1, 3]), ('C ∨ D', 'DA', [4])]),
 dict(id='lp-m5', title='A long chain', prem=['P → Q', 'Q → R', 'R → S', 'P'], goal='S',
      steps=[('P → R', 'HS', [1, 2]), ('P → S', 'HS', [5, 3]), ('S', 'MP', [6, 4])]),
]
for _p in PROOFS: verify_proof(_p['prem'], _p['steps'], _p['goal'])        # the library must pass its own checker at import time

def proof_rows(p):
    """-> list of [statement, reason] including premises. Reason like 'P' or 'MP 1, 3'."""
    rows_ = [[s, 'P'] for s in p['prem']]
    for s, rule, refs in p['steps']:
        rows_.append([s, rule + ' ' + ', '.join(map(str, refs))])
    return rows_

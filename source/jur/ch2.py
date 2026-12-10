"""Jurgensen Chapter 2 (Deductive reasoning) + symbolic logic, topic 'log'. Each answer is computed or checked by logic.py."""
import random, itertools
from logic import *
import logic as L

CTX = [
 dict(M=('it is morning', 'it is not morning'), F=('it is foggy', 'it is not foggy'), C=('I am cold', 'I am not cold')),
 dict(H=('I am an honor student', 'I am not an honor student'), M=('I enjoy math', 'I do not enjoy math'), S=('I study every night', 'I do not study every night')),
 dict(R=('it rains', 'it does not rain'), G=('the ground is wet', 'the ground is not wet'), U=('I bring an umbrella', 'I do not bring an umbrella')),
 dict(T=('the team wins', 'the team does not win'), B=('the band plays', 'the band does not play'), F=('the fans cheer', 'the fans do not cheer')),
 dict(D=('the dog barks', 'the dog does not bark'), C=('the cat hides', 'the cat does not hide'), N=('it is night', 'it is not night')),
 dict(S=('the store is open', 'the store is closed'), L=('the line is long', 'the line is short'), W=('I wait', 'I do not wait')),
 dict(A=('the alarm rings', 'the alarm is silent'), K=('the kids wake up', 'the kids stay asleep'), B=('breakfast is ready', 'breakfast is not ready')),
 dict(J=('Jada runs', 'Jada does not run'), K=('Kai swims', 'Kai does not swim'), L=('Lena bikes', 'Lena does not bike')),
]
cap = lambda s: s[0].upper() + s[1:] + '.'

# shape: (formula builder over (a,b,c) variable names, english builder over (pos, neg) dicts)
SHAPES = {
 'and':   (lambda a, b, c: A(V(a), V(b)),            lambda p, n, a, b, c: f"{p[a]} and {p[b]}"),
 'or':    (lambda a, b, c: O(V(a), V(b)),            lambda p, n, a, b, c: f"either {p[a]} or {p[b]}"),
 'imp':   (lambda a, b, c: I(V(a), V(b)),            lambda p, n, a, b, c: f"if {p[a]}, then {p[b]}"),
 'not':   (lambda a, b, c: N(V(a)),                  lambda p, n, a, b, c: f"{n[a]}"),
 'nand':  (lambda a, b, c: A(N(V(a)), V(b)),         lambda p, n, a, b, c: f"{n[a]} and {p[b]}"),
 'andn':  (lambda a, b, c: A(V(a), N(V(b))),         lambda p, n, a, b, c: f"{p[a]} and {n[b]}"),
 'nor':   (lambda a, b, c: N(O(V(a), V(b))),         lambda p, n, a, b, c: f"it is neither true that {p[a]} nor true that {p[b]}"),
 'notboth': (lambda a, b, c: N(A(V(a), V(b))),       lambda p, n, a, b, c: f"it is not the case that both {p[a]} and {p[b]}"),
 'orand': (lambda a, b, c: A(O(V(a), V(b)), V(c)),   lambda p, n, a, b, c: f"either {p[a]} or {p[b]}, and {p[c]}"),
 'oran':  (lambda a, b, c: O(V(a), A(V(b), V(c))),   lambda p, n, a, b, c: f"{p[a]}, or both {p[b]} and {p[c]}"),
 'andimp': (lambda a, b, c: I(A(V(a), V(b)), V(c)),  lambda p, n, a, b, c: f"if both {p[a]} and {p[b]}, then {p[c]}"),
 'impor': (lambda a, b, c: I(V(a), O(V(b), V(c))),   lambda p, n, a, b, c: f"if {p[a]}, then either {p[b]} or {p[c]}"),
 'nimp':  (lambda a, b, c: I(N(V(a)), V(b)),         lambda p, n, a, b, c: f"if {n[a]}, then {p[b]}"),
 'impn':  (lambda a, b, c: I(V(a), N(V(b))),         lambda p, n, a, b, c: f"if {p[a]}, then {n[b]}"),
 'nor2':  (lambda a, b, c: O(N(V(a)), N(V(b))),      lambda p, n, a, b, c: f"either {n[a]} or {n[b]}"),
}
TWO = ['and', 'or', 'imp', 'nand', 'andn', 'nor', 'notboth', 'nimp', 'impn', 'nor2']
THREE = ['orand', 'oran', 'andimp', 'impor']
TOPNAME = {'and': 'conjunction', 'or': 'disjunction', 'imp': 'conditional', 'not': 'negation', 'iff': 'biconditional'}

def mk(rng, shape, ctx=None):
    ctx = ctx or rng.choice(CTX); ks = list(ctx); rng.shuffle(ks); a, b, c = ks[:3]
    p = {k: ctx[k][0] for k in ctx}; n = {k: ctx[k][1] for k in ctx}
    f = SHAPES[shape][0](a, b, c); return f, cap(SHAPES[shape][1](p, n, a, b, c)), (a, b, c), ctx

def wrong_forms(rng, f, vs, k=3):
    """formulas over the same letters that are NOT equivalent to f (so they are genuinely wrong answers)"""
    a, b, c = vs; pool = set()
    for sh in TWO + THREE:
        g = SHAPES[sh][0](a, b, c)
        if not equivalent(f, g): pool.add(show(g))
    for g in (I(V(b), V(a)), A(V(b), V(a)) if f[0] != 'and' else O(V(a), V(b))):
        if not equivalent(f, g): pool.add(show(g))
    pool.discard(show(f)); pool = sorted(pool); rng.shuffle(pool)
    # prefer wrongs that look close to the right answer: share the same atoms
    close = [s for s in pool if set(atoms(parse(s))) == set(atoms(f))]
    out = (close + [s for s in pool if s not in close])[:k]; assert len(out) == k; return out

def build(B, seed=2):
    rng = random.Random(seed); Q = {}
    def reg(key, *qs): Q.setdefault(key, []).extend(x['id'] for x in qs)

    # ================= J1: statements and connectives =================
    atomic = ["Mr. Reyes is a great teacher.", "The number 12 is even.", "It is raining.", "Triangle ABC has three sides.", "x = 5.", "The soup is hot.", "Angle 1 measures 40°.", "The school bus is yellow."]
    molec = ["The soup is hot and the bread is fresh.", "If it rains, then the game is cancelled.", "It is not snowing.", "Either Kai or Lena won the race.", "The number 12 is even and it is divisible by 3.", "Angle 1 is acute or it is right.", "Triangle ABC is not isosceles.", "If x = 5, then 2x = 10."]
    for i in range(6):
        s = rng.choice([True, False]); pool = molec if s else atomic
        sent = rng.choice(pool)
        reg('J1', B.mcq('log', 1, f"Is this statement atomic or molecular?  “{sent}”", 'Molecular: it has a connective' if s else 'Atomic: one simple idea',
            ['Atomic: one simple idea' if s else 'Molecular: it has a connective', 'Neither: it is not a statement', 'Both atomic and molecular'][:3] + ['Molecular only if it contains the word “and”'],
            ["An atomic statement is one simple idea. A molecular statement joins atomic statements with a connective or uses “not”.", ("It uses a connective (and, or, if…then, or not), so it is molecular." if s else "It is one simple idea with no connective, so it is atomic.")], 'j1-am', b=-1.0))
        if i == 1: break
    # count the atomic pieces: built from known parts, so the count is exact by construction
    for ctx in rng.sample(CTX, 3):
        ks = list(ctx); rng.shuffle(ks); n_ = rng.choice([2, 3])
        parts = [ctx[k][0] for k in ks[:n_]]
        sent = (parts[0] + ' and ' + parts[1]) if n_ == 2 else f"{parts[0]}, {parts[1]}, and {parts[2]}"
        reg('J1', B.num('log', 1, f"How many atomic statements are joined together in this sentence?  “{cap(sent)}”", n_,
            [f"Find each simple idea that could stand alone: {'; '.join(parts)}.", f"That is {n_} atomic statements."], 'j1-count', b=-0.9))
    reg('J1', B.match('log', 1, "Match each connective to its name and symbol.",
        [("and", "conjunction  ∧"), ("or", "disjunction  ∨"), ("if … then", "conditional  →"), ("not", "negation  ~")],
        ["“and” makes a conjunction (∧). “or” makes a disjunction (∨).", "“if … then” makes a conditional (→). “not” makes a negation (~)."], 'j1-match', b=-1.0))
    reg('J1', B.match('log', 1, "Match each part of a conditional to its job. Use: If P, then Q.",
        [("P", "antecedent (the “if” part)"), ("Q", "consequent (the “then” part)"), ("P → Q", "conditional"), ("~P", "negation of P")],
        ["In a conditional, the antecedent comes first and the consequent follows.", "P → Q is the whole conditional."], 'j1-match2', b=-0.8))
    for ctx in rng.sample(CTX, 3):
        f, e, vs, _ = mk(rng, 'imp', ctx); a, b_ = vs[0], vs[1]
        which = rng.choice(['antecedent', 'consequent']); ans = ctx[a if which == 'antecedent' else b_][0]; oth = ctx[b_ if which == 'antecedent' else a][0]
        third = ctx[vs[2]][0]
        reg('J1', B.mcq('log', 1, f"In this conditional, which part is the {which}?  “{e}”", ans[0].upper() + ans[1:], [oth[0].upper() + oth[1:], third[0].upper() + third[1:], "The whole sentence"],
            ["The antecedent is the “if” part. The consequent is the “then” part.", f"The {which} is: {ans}."], 'j1-ac', b=-0.7))
    # which are molecular (multi)
    for _ in range(2):
        pool = rng.sample(atomic, 3) + rng.sample(molec, 3); rng.shuffle(pool)
        reg('J1', B.multi('log', 2, "Select ALL of the molecular statements.", pool, [i for i, s in enumerate(pool) if s in molec],
            ["Look for and, or, if…then, or not.", "Statements with one of these are molecular."], 'j1-multi', b=0.0))

    # ================= J2: translating =================
    # English -> symbols
    for sh in TWO + THREE:
        f, e, vs, ctx = mk(rng, sh)
        letters = ', '.join(f"{k} = {ctx[k][0]}" for k in vs if k in atoms(f)) if True else ''
        key = ', '.join(f"{k}: {ctx[k][0]}" for k in sorted(atoms(f)))
        reg('J2', B.mcq('log', 2 if sh in THREE else 1, f"Let {key}. Which formula says: “{e}”", show(f), wrong_forms(rng, f, vs),
            ["Find the main connective first (look for commas, “both”, “either”, “if”).", f"Translate the pieces, then group: {show(f)}."], 'j2-e2s', b=(0.3 if sh in THREE else -0.4)))
    # symbols -> English
    for sh in rng.sample(TWO + THREE, 7):
        f, e, vs, ctx = mk(rng, sh)
        key = ', '.join(f"{k}: {ctx[k][0]}" for k in sorted(atoms(f)))
        wrongs = []
        for sh2 in TWO + THREE:
            if sh2 == sh: continue
            g, e2, _, _ = (lambda r: (SHAPES[sh2][0](*vs), cap(SHAPES[sh2][1]({k: ctx[k][0] for k in ctx}, {k: ctx[k][1] for k in ctx}, *vs)), None, None))(None)
            if not equivalent(f, g) and e2 != e: wrongs.append(e2)
        rng.shuffle(wrongs)
        reg('J2', B.mcq('log', 2, f"Let {key}. Which sentence says  {show(f)} ?", e, wrongs[:3],
            ["Read the symbols left to right and keep the grouping.", f"{show(f)} means: {e}"], 'j2-s2e', b=0.1))
    # main connective
    for sh in rng.sample(TWO + THREE, 6):
        f, e, vs, ctx = mk(rng, sh); nm = TOPNAME[f[0]]
        reg('J2', B.mcq('log', 1, f"Which is the main (dominant) connective of  {show(f)} ?", nm.capitalize(), [x.capitalize() for x in TOPNAME.values() if x != nm][:3],
            ["The main connective is the one that is applied last, outside all the parentheses.", f"Here it is the {nm}."], 'j2-main', b=-0.2))
    # classify the sentence
    for sh in rng.sample(TWO, 4):
        f, e, vs, ctx = mk(rng, sh); nm = TOPNAME[f[0]]
        reg('J2', B.mcq('log', 1, f"Classify this sentence as a conjunction, disjunction, conditional, or negation:  “{e}”", nm.capitalize(), [x.capitalize() for x in ('conjunction', 'disjunction', 'conditional', 'negation') if x != nm],
            ["“neither … nor” and “it is not the case that” are negations.", f"The sentence is a {nm}."], 'j2-class', b=-0.3))
    # neither/nor and not-both are different
    reg('J2', B.mcq('log', 2, "“It is neither foggy nor morning.” Let F = it is foggy, M = it is morning. Which formula is correct?", "~(F ∨ M)", ["~(F ∧ M)", "~F ∨ ~M", "~F → M"],
        ["“Neither … nor” means both are false, so it is the negation of “F or M”.", "~(F ∨ M) is the same as ~F ∧ ~M."], 'j2-neither', b=0.3))
    assert equivalent(parse('~(F ∨ M)'), parse('~F ∧ ~M')) and not equivalent(parse('~(F ∨ M)'), parse('~(F ∧ M)'))

    # ================= J3: truth values and tables =================
    def true_formula_q(l):
        for _ in range(500):
            shs = rng.sample(TWO + THREE, 4); vs_ = ('P', 'Q', 'R'); fs = [SHAPES[s][0](*vs_) for s in shs]
            env = dict(zip(vs_, [rng.random() < .5 for _ in vs_])); tv = [ev(f, env) for f in fs]
            if tv.count(True) == 1 and len({show(f) for f in fs}) == 4 and all(ev2(f, env) == t for f, t in zip(fs, tv)): return fs, env, tv.index(True)
    for i in range(6):
        fs, env, k = true_formula_q(2); vtxt = ', '.join(f"{a} is {'true' if v else 'false'}" for a, v in env.items())
        reg('J3', B.mcq('log', 2, f"Suppose {vtxt}. Exactly one of these formulas is true. Which one?", show(fs[k]), [show(f) for j, f in enumerate(fs) if j != k],
            ["Replace each letter with T or F, then work from the inside out.", f"Only {show(fs[k])} comes out true."], 'j3-eval', b=0.3))
    for sh in ['and', 'or', 'imp', 'nimp', 'nor', 'notboth']:
        f = SHAPES[sh][0]('P', 'Q', 'R'); t = table(f); n_true = sum(v for _, v in t)
        reg('J3', B.num('log', 1, f"In a truth table for  {show(f)} , in how many of the 4 rows is the formula true?", n_true,
            ["List the four rows: PQ = TT, TF, FT, FF.", f"Evaluate each row. It is true in {n_true} of them."], 'j3-count', b=-0.3))
    for f_s in ['(P ∧ Q) → R', 'P ∨ (Q ∧ R)', '(P → Q) ∧ (Q → R)', '~P ∨ (Q ∧ ~R)']:
        f = parse(f_s); t = table(f); n_true = sum(v for _, v in t)
        reg('J3', B.num('log', 2, f"A truth table for  {f_s}  has 8 rows. In how many rows is the formula true?", n_true,
            ["Build all 8 rows of P, Q, R.", f"Count the rows where {f_s} is true: {n_true}."], 'j3-count3', b=0.6))
    for n_ in (1, 2, 3, 4, 5):
        reg('J3', B.num('log', 1 if n_ < 4 else 2, f"A formula uses {n_} different statement {'letter' if n_ == 1 else 'letters'}. How many rows does its truth table have?", 2 ** n_,
            [f"Each letter can be T or F, so the rows double with every letter: 2 × … × 2 ({n_} times).", f"2^{n_} = {2 ** n_}."], 'j3-rows', b=-0.4 + 0.15 * n_))
    for f_s in ['P ∨ ~P', 'P ∧ ~P', 'P → P', 'P ∧ Q', '(P ∧ Q) → P', '~(P ∨ ~P)', 'P → (P ∨ Q)', '(P → Q) ∧ P ∧ ~Q']:
        f = parse(f_s); k = kind(f)
        names = {'tautology': 'Tautology: always true', 'contradiction': 'Contradiction: always false', 'contingency': 'Contingency: sometimes true, sometimes false'}
        wr = [v for kk, v in names.items() if kk != k] + ['It depends on the letters, but never both true and false']
        reg('J3', B.mcq('log', 2, f"Is  {f_s}  a tautology, a contradiction, or neither?", names[k], wr[:3],
            ["Check every row of its truth table.", f"It is a {k}."], 'j3-kind', b=0.4))
    for a_s, b_s in [('~(P ∨ Q)', '~P ∧ ~Q'), ('~(P ∧ Q)', '~P ∨ ~Q'), ('P → Q', '~Q → ~P'), ('P → Q', '~P ∨ Q')]:
        a_, b_ = parse(a_s), parse(b_s); assert equivalent(a_, b_)
        pool = ['~P ∧ ~Q', '~P ∨ ~Q', 'P ∧ Q', 'Q → P', '~P → ~Q', 'P ∨ Q', '~Q ∨ P']
        wr = [x for x in pool if not equivalent(a_, parse(x)) and x != b_s]; rng.shuffle(wr)
        reg('J3', B.mcq('log', 2, f"Which formula is logically equivalent to  {a_s} ?", b_s, wr[:3],
            ["Two formulas are equivalent when their truth tables match in every row.", f"{a_s} and {b_s} match in every row."], 'j3-equiv', b=0.5))
    reg('J3', B.mcq('log', 1, "A conditional P → Q is false in exactly one row. Which one?", "P is true and Q is false", ["P is false and Q is true", "P is false and Q is false", "P is true and Q is true"],
        ["A promise is broken only when the “if” happens and the “then” does not."], 'j3-cond', b=-0.5))
    cf = table(parse('P → Q')); assert [e for e, v in cf if not v] == [{'P': True, 'Q': False}]

    # ================= J4: converse, inverse, contrapositive =================
    def vers(f, which):
        a, b = f[1], f[2]; return {'converse': I(b, a), 'inverse': I(N(a), N(b)), 'contrapositive': I(N(b), N(a))}[which]
    def eng_imp(ctx, f):
        def pos(x): return ctx[x[1]][0]
        def neg(x): return ctx[x[1]][1] if x[0] == 'var' else None
        def part(x):
            if x[0] == 'var': return ctx[x[1]][0]
            assert x[0] == 'not' and x[1][0] == 'var'; return ctx[x[1][1]][1]
        return cap(f"if {part(f[1])}, then {part(f[2])}")
    for which in ['converse', 'inverse', 'contrapositive', 'converse', 'inverse', 'contrapositive']:
        ctx = rng.choice(CTX); ks = list(ctx); rng.shuffle(ks); a, b = ks[:2]; f = I(V(a), V(b)); e = eng_imp(ctx, f)
        ans = vers(f, which); others = [w for w in ('converse', 'inverse', 'contrapositive') if w != which]
        wr = [eng_imp(ctx, vers(f, w)) for w in others] + [eng_imp(ctx, I(N(V(b)), V(a)))]
        right = eng_imp(ctx, ans); assert right not in wr
        for w in wr: assert not equivalent(parse(show(ans)), parse(show(f))) or w != right
        reg('J4', B.mcq('log', 1 if which != 'inverse' else 2, f"What is the {which} of this statement?  “{e}”", right, wr,
            ["Converse: swap the parts. Inverse: negate both parts. Contrapositive: swap and negate.", f"The {which} is: {right}"], 'j4-name', b=-0.3 if which == 'converse' else 0.2))
    for _ in range(3):
        ctx = rng.choice(CTX); ks = list(ctx); rng.shuffle(ks); a, b = ks[:2]; f = I(V(a), V(b)); e = eng_imp(ctx, f)
        opts = [("Converse: " + eng_imp(ctx, vers(f, 'converse')), 'converse'), ("Inverse: " + eng_imp(ctx, vers(f, 'inverse')), 'inverse'),
                ("Contrapositive: " + eng_imp(ctx, vers(f, 'contrapositive')), 'contrapositive'), ("Original: " + e, 'original')]
        right = [i for i, (_, w) in enumerate(opts) if equivalent(f, f if w == 'original' else vers(f, w))]
        reg('J4', B.multi('log', 2, f"Which of these always have the same truth value as “{e}”? Select ALL.", [o for o, _ in opts], right,
            ["A statement and its contrapositive are always both true or both false.", "The converse and inverse can differ from the original."], 'j4-same', b=0.4))
    assert [w for w in ('converse', 'inverse', 'contrapositive') if equivalent(I(V('P'), V('Q')), vers(I(V('P'), V('Q')), w))] == ['contrapositive']
    # brute-force numbers: truth and counterexamples are found by search, not by hand
    stm = [("a whole number is divisible by 6", "it is divisible by 3", lambda n: n % 6 == 0, lambda n: n % 3 == 0),
           ("a whole number is divisible by 4", "it is even", lambda n: n % 4 == 0, lambda n: n % 2 == 0),
           ("a whole number is a multiple of 9", "it is a multiple of 3", lambda n: n % 9 == 0, lambda n: n % 3 == 0),
           ("a whole number is a multiple of 10", "it is a multiple of 5", lambda n: n % 10 == 0, lambda n: n % 5 == 0),
           ("a whole number is divisible by 8", "it is divisible by 4", lambda n: n % 8 == 0, lambda n: n % 4 == 0)]
    for hyp, con, ph, pc in stm:
        assert all((not ph(n)) or pc(n) for n in range(1, 2000))                    # original is true
        cex = next(n for n in range(1, 2000) if pc(n) and not ph(n))                 # smallest counterexample to the converse
        reg('J4', B.num('log', 2, f"The statement “If {hyp}, then {con}” is true. Its converse is “If {con}, then {hyp.replace('a whole number is ', 'the number is ')}”. Find the smallest positive whole number that is a counterexample to the converse.", cex,
            ["A counterexample makes the hypothesis true and the conclusion false.", f"Try 1, 2, 3, …  The first number that works is {cex}."], 'j4-cex', b=0.4))
    for sym, nm, rowsT in [('P ⇿ Q', 'biconditional', None)]:
        f = parse('P ⇿ Q'); nt = sum(v for _, v in table(f))
        reg('J4', B.num('log', 2, "In a truth table for the biconditional  P ⇿ Q  (“P if and only if Q”), in how many of the 4 rows is it true?", nt,
            ["P ⇿ Q is true when P and Q have the same truth value.", "That happens in TT and FF: 2 rows."], 'j4-bic', b=0.0))
    reg('J4', B.mcq('log', 2, "P ⇿ Q is logically the same as which formula?", "(P → Q) ∧ (Q → P)", ["(P → Q) ∨ (Q → P)", "(P ∧ Q) → (Q ∨ P)", "P → Q"],
        ["“If and only if” means the conditional works both ways.", "That is the rule EQUIV: P ⇿ Q ≡ (P → Q) ∧ (Q → P)."], 'j4-bic2', b=0.2))
    assert equivalent(parse('P ⇿ Q'), parse('(P → Q) ∧ (Q → P)')) and not equivalent(parse('P ⇿ Q'), parse('(P → Q) ∨ (Q → P)'))

    # ================= J5: valid arguments (MP, HS, MT, DS) and fallacies =================
    LET = ['P', 'Q', 'R', 'S', 'T', 'U']
    def three():
        a, b, c = rng.sample(LET, 3); return V(a), V(b), V(c)
    def prem_for(rule):
        a, b, c = three()
        return {'MP': ([I(a, b), a], b), 'MT': ([I(a, b), N(b)], N(a)), 'HS': ([I(a, b), I(b, c)], I(a, c)), 'DS': ([O(a, b), N(a)], b)}[rule]
    for rule in ['MP', 'MT', 'HS', 'DS'] * 3:
        prems, concl = prem_for(rule); assert RULES[rule][1](prems, concl) and entails(prems, concl)
        wrong_rules = [r for r in ('MP', 'MT', 'HS', 'DS') if r != rule]
        assert not any(RULES[r][1](prems, concl) for r in wrong_rules)               # only the intended rule fits
        reg('J5', B.mcq('log', 1 if rule in ('MP', 'HS') else 2, f"Which rule lets you conclude  {show(concl)}  from  {show(prems[0])}  and  {show(prems[1])} ?", RULE_NAMES[rule],
            [RULE_NAMES[r] for r in wrong_rules], {"MP": ["You have a conditional and its antecedent.", "So you may conclude the consequent."], "MT": ["You have a conditional and the negation of its consequent.", "So you may conclude the negation of its antecedent."],
            "HS": ["Two conditionals chain: the consequent of the first is the antecedent of the second.", "So you may conclude the first antecedent → the last consequent."], "DS": ["You have a disjunction and the negation of one side.", "So the other side must be true."]}[rule],
            'j5-name', b=-0.4 if rule in ('MP', 'HS') else 0.3))
    for rule in ['MP', 'MT', 'HS', 'DS', 'MP', 'MT', 'DS', 'HS']:
        prems, concl = prem_for(rule)
        # tempting wrong conclusions, each checked to NOT be a logical consequence
        a, b = prems[0][1], prems[0][2]
        cands = {'MP': lambda: [a, N(b), I(b, a), N(a)], 'MT': lambda: [N(b), b, I(b, a), a], 'HS': lambda: [I(a, a), I(prems[1][2], a), I(N(a), prems[1][2]), prems[1][2]], 'DS': lambda: [a, N(b), A(a, b), O(N(a), N(b))]}[rule]()
        wr = [show(c_) for c_ in cands if not entails(prems, c_) and c_ != concl]
        if len(wr) < 3: continue
        reg('J5', B.mcq('log', 1 if rule in ('MP', 'HS') else 2, f"Given  {show(prems[0])}  and  {show(prems[1])} , which conclusion must be true?", show(concl), wr[:3],
            ["Name the rule that fits the two lines.", f"By {rule}, {show(concl)} follows."], 'j5-follow', b=-0.3 if rule in ('MP', 'HS') else 0.3))
    # valid or invalid, with named fallacies (checked by truth table)
    for i in range(6):
        ctx = rng.choice(CTX); ks = list(ctx); rng.shuffle(ks); a, b = ks[:2]
        kind_ = ['MP', 'MT', 'AC', 'DA'][i % 4]
        cond = I(V(a), V(b)); second = {'MP': V(a), 'MT': N(V(b)), 'AC': V(b), 'DA': N(V(a))}[kind_]; concl = {'MP': V(b), 'MT': N(V(a)), 'AC': V(a), 'DA': N(V(b))}[kind_]
        valid = entails([cond, second], concl); assert valid == (kind_ in ('MP', 'MT'))
        def sen(x): return (ctx[x[1]][0] if x[0] == 'var' else ctx[x[1][1]][1])
        arg = f"Premise 1: If {ctx[a][0]}, then {ctx[b][0]}.  Premise 2: {cap(sen(second))}  Conclusion: {cap(sen(concl))}"
        right = {'MP': 'Valid (modus ponens)', 'MT': 'Valid (modus tollens)', 'AC': 'Invalid (affirming the consequent)', 'DA': 'Invalid (denying the antecedent)'}[kind_]
        wr = [x for x in ['Valid (modus ponens)', 'Valid (modus tollens)', 'Invalid (affirming the consequent)', 'Invalid (denying the antecedent)'] if x != right]
        reg('J5', B.mcq('log', 2, f"Is this argument valid?  {arg}", right, wr,
            ["Write it in symbols and compare it to MP, MT, and the two common mistakes.", {"MP": "Antecedent given, consequent concluded: valid.", "MT": "Consequent denied, antecedent denied: valid.", "AC": "The consequent being true does not force the antecedent: invalid.", "DA": "The antecedent being false does not force the consequent false: invalid."}[kind_]], 'j5-valid', b=0.5))
    # slide-style
    reg('J5', B.mcq('log', 2, "If Mr. Nabas has a cat, then Mr. Nabas has a pet. It is not the case that Mr. Nabas has a cat. Therefore, Mr. Nabas does not have a pet. Is this valid by modus ponens?",
        "No: it denies the antecedent, which does not prove the consequent false", ["Yes: modus ponens always works with a negation", "Yes: modus tollens makes it valid", "No: the premises are false"],
        ["Modus ponens needs the antecedent to be TRUE.", "He could have a dog, so he can still have a pet."], 'j5-pet', b=0.4))
    assert not entails([I(V('C'), V('P')), N(V('C'))], N(V('P')))

    # ================= J6: more rules =================
    def inst(rule):
        a, b, c, d = [V(x) for x in rng.sample(LET, 4)]
        return {'DN': ([N(N(a))], a), 'CE': ([A(a, b)], rng.choice([a, b])), 'CA': ([a, b], A(a, b)), 'DA': ([a], O(a, b)),
                'CD': ([I(a, b), I(c, d), O(a, c)], O(b, d)), 'TAUT': ([O(a, a)], a), 'COMM': ([O(a, b)], O(b, a)),
                'EQUIV': ([E(a, b)], A(I(a, b), I(b, a))), 'DM': ([N(A(a, b))], O(N(a), N(b)))}[rule]
    rule_list = ['DN', 'CE', 'CA', 'DA', 'CD', 'TAUT', 'COMM', 'EQUIV', 'DM']
    for rule in rule_list + ['CE', 'DM', 'DA', 'CD']:
        prems, concl = inst(rule); assert RULES[rule][1](prems, concl) and entails(prems, concl)
        fit = [r for r in rule_list + ['MP', 'MT', 'HS', 'DS'] if r != rule and RULES[r][0] == len(prems) and RULES[r][1](prems, concl)]
        assert not fit, (rule, fit)
        pool = [r for r in rule_list + ['MP', 'MT', 'HS', 'DS'] if r != rule and RULES[r][0] == len(prems)]
        pool = pool if len(pool) >= 3 else [r for r in rule_list + ['MP', 'MT', 'HS', 'DS'] if r != rule]
        rng.shuffle(pool)
        ps = '  and  '.join(show(p) for p in prems)
        reg('J6', B.mcq('log', 2, f"Which rule justifies  {show(concl)}  from  {ps} ?", RULE_NAMES[rule], [RULE_NAMES[r] for r in pool[:3]],
            [f"Match the shape of the lines to the rule.", f"This is {RULE_NAMES[rule]} ({rule})."], 'j6-name', b=0.3))
    reg('J6', B.match('log', 2, "Match each rule to its pattern.",
        [("Modus ponens (MP)", "P → Q, P  ⊢  Q"), ("Modus tollens (MT)", "P → Q, ~Q  ⊢  ~P"), ("Hypothetical syllogism (HS)", "P → Q, Q → R  ⊢  P → R"), ("Disjunctive syllogism (DS)", "P ∨ Q, ~P  ⊢  Q"), ("Conjunctive addition (CA)", "P, Q  ⊢  P ∧ Q")],
        ["Each pattern lists the lines you have, then ⊢ and what you may conclude."], 'j6-match1', b=0.0))
    for rl, pat in [('MP', ([I(V('P'), V('Q')), V('P')], V('Q'))), ('MT', ([I(V('P'), V('Q')), N(V('Q'))], N(V('P')))), ('HS', ([I(V('P'), V('Q')), I(V('Q'), V('R'))], I(V('P'), V('R')))), ('DS', ([O(V('P'), V('Q')), N(V('P'))], V('Q'))), ('CA', ([V('P'), V('Q')], A(V('P'), V('Q'))))]:
        assert RULES[rl][1](*pat) and entails(*pat)
    reg('J6', B.match('log', 2, "Match each rule to what it does.",
        [("Double negation (DN)", "~~P  and  P are interchangeable"), ("Conjunctive elimination (CE)", "From P ∧ Q, keep P (or Q)"), ("Disjunctive addition (DA)", "From P, you may write P ∨ anything"), ("Commutation (COMM)", "Swap the two sides of ∧ or ∨"), ("Tautology (TAUT)", "P ∨ P  becomes  P")],
        ["CE takes a conjunction apart. DA adds a new disjunct. COMM changes the order only."], 'j6-match2', b=0.1))
    for a_s, wr_s in [('~(A ∧ B)', ['~A ∧ ~B', 'A ∨ B', '~A → B']), ('~(A ∨ B)', ['~A ∨ ~B', '~A → ~B', 'A ∧ B']), ('~(C ∨ H)', ['~C ∨ ~H', 'C ∧ H', '~C → H']), ('~(C ∧ H)', ['~C ∧ ~H', 'C ∨ H', 'C → H'])]:
        a_ = parse(a_s); right = show(O(N(a_[1][1]), N(a_[1][2])) if a_[1][0] == 'and' else A(N(a_[1][1]), N(a_[1][2])))
        assert equivalent(a_, parse(right)) and all(not equivalent(a_, parse(w)) for w in wr_s)
        reg('J6', B.mcq('log', 2, f"By De Morgan's law,  {a_s}  is the same as:", right, wr_s,
            ["Negate each member, and change ∧ to ∨ (or ∨ to ∧).", f"{a_s} ≡ {right}."], 'j6-dm', b=0.4))
    for rule, a_s, c_s in [('CE', 'A ∧ B', 'A'), ('DA', 'A', 'A ∨ B'), ('TAUT', 'T ∨ T', 'T'), ('DN', '~~A', 'A')]:
        pass
    # can you use the rule? mistakes
    bads = [("Given A ∨ B, a student writes A.", "A ∨ B only says one of them is true. You cannot pick one.", 'DS'), ("Given A → B and B, a student writes A.", "That is affirming the consequent. It is not a valid rule.", 'MP'),
            ("Given A ∧ B, a student writes A. ", "This is valid: conjunctive elimination.", None), ("Given A, a student writes A ∧ B.", "B was never given. You cannot add a conjunct from nowhere.", 'CA')]
    reg('J6', B.mcq('log', 2, "Given A ∨ B, a student writes A. What is the problem?", "A ∨ B does not tell you which one is true", ["Nothing: this is conjunctive elimination", "Nothing: this is double negation", "A should have been written as ~A"],
        ["Conjunctive elimination works on ∧, not on ∨.", "An “or” statement does not let you pick a side."], 'j6-bad', b=0.4)); assert not entails([parse('A ∨ B')], parse('A'))
    reg('J6', B.mcq('log', 3, "Given A and nothing else, a student writes  A ∧ B  by conjunctive addition. What is the problem?", "B was never given or proved, so it cannot be added with ∧", ["Nothing is wrong: CA lets you add any statement", "It should have been A ∨ B", "CA only works on conditionals"],
        ["CA needs both parts as earlier lines.", "Disjunctive addition (DA) is the one that lets you add anything, with ∨."], 'j6-bad2', b=0.8)); assert not entails([parse('A')], parse('A ∧ B')) and entails([parse('A')], parse('A ∨ B'))

    # ================= J7: two-column logic proofs =================
    P = {p['id']: p for p in PROOFS}
    def ptxt(p):
        dic = p.get('dic');
        return f"Premises: {',  '.join(p['prem'])}.  Prove: {p['goal']}."
    fillable = ['lp-mp1', 'lp-mp2', 'lp-hs1', 'lp-mt2', 'lp-dn1', 'lp-ca1', 'lp-cd1', 'lp-equiv1', 'lp-m1', 'lp-m2', 'lp-m3', 'lp-m4', 'lp-m5']
    ALLR = [f"{r} {a}" for r, a in [('MP', '1, 2'), ('MT', '1, 3'), ('DS', '2, 3'), ('HS', '1, 2'), ('CE', '1'), ('DN', '3'), ('CA', '2, 3'), ('DA', '1'), ('DM', '1'), ('COMM', '2')]]
    def distractors(p, k=3):
        used = {r for _, r in proof_rows(p)}; out = []
        for x in ALLR + ['Given', 'Definition', 'Substitution', 'Transitive property']:
            if x in used: continue
            if x.split()[0] in RULES:
                nref = RULES[x.split()[0]][0]; refs = [int(t) for t in x.split(' ', 1)[1].replace(' ', '').split(',')]
                # a distractor must not be a valid justification for ANY derived line
                if any(len(refs) == nref and all(r <= len(p['prem']) + j for r in refs) and RULES[x.split()[0]][1]([parse(proof_rows(p)[r - 1][0]) for r in refs], parse(s)) for j, (s, _, _) in enumerate(p['steps'])): continue
            out.append(x)
        return out[:k]
    for pid in fillable:
        p = P[pid]; rows_ = proof_rows(p); n0 = len(p['prem'])
        nd = len(p['steps']); lvl = 1 if nd == 1 else 2 if nd <= 2 else 3
        hide = [[] if i < n0 else [1] for i in range(len(rows_))]
        reg('J7', B.proof('log', lvl, f"Complete the proof. {ptxt(p)} Fill in each reason. (P means premise; the numbers are the lines used.)", rows_, hide, distractors(p),
            ["Premises get the reason P.", "For each new line, name the rule and the numbered lines it uses."], 'j7-reasons', b=-0.3 + 0.35 * (lvl - 1)))
    for pid in ['lp-mp2', 'lp-m2', 'lp-m4', 'lp-ca1', 'lp-m1']:
        p = P[pid]; rows_ = proof_rows(p); n0 = len(p['prem']); hide = [[] if i < n0 else ([0] if i == len(rows_) - 2 else []) for i in range(len(rows_))]
        # distractor statements: plausible but not derivable by the reason shown on that row
        i = len(rows_) - 2; reason = rows_[i][1]; rule = reason.split()[0]; refs = [int(t) for t in reason.split(' ', 1)[1].replace(' ', '').split(',')]
        used = [parse(rows_[r - 1][0]) for r in refs]; correct = parse(rows_[i][0])
        junk = []
        for s in ['P', 'Q', 'R', 'S', '~P', '~Q', '~R', 'P ∧ Q', 'Q ∨ R', 'R → P', 'A', 'B', 'C', '~A', '~B', 'A ∧ B', 'W', 'T', 'D']:
            f = parse(s)
            if f != correct and not RULES[rule][1](used, f) and s not in [r[0] for r in rows_]: junk.append(s)
        reg('J7', B.proof('log', 2, f"Fill in the missing statement. {ptxt(p)}", rows_, hide, junk[:3],
            ["Look at the reason on the blank row.", "Apply that rule to the lines it names. Write what it gives."], 'j7-stmt', b=0.4))
    for pid in ['lp-m3', 'lp-m5', 'lp-m6', 'lp-m8']:
        if pid not in P: continue
        p = P[pid]; rows_ = proof_rows(p); n0 = len(p['prem']); items = [f"{s}   ({r})" for s, r in rows_[n0:]]
        reg('J7', B.order('log', 3, f"Put the steps of this proof in order. {ptxt(p)}", items,
            ["Each step can only use lines that already came before it.", "Start with the step that uses only premises."], 'j7-order', b=0.9))
        reg('J7', B.match('log', 3, f"Match each line of the proof to its reason. {ptxt(p)}", [(s, r) for s, r in rows_[n0:]],
            ["Check which rule gives the line from the numbered lines."], 'j7-match', b=0.8))
    # which rule justifies line k
    for pid in ['lp-m3', 'lp-m5', 'lp-m2', 'lp-mt2', 'lp-m4', 'lp-m1']:
        p = P[pid]; rows_ = proof_rows(p); n0 = len(p['prem']); k = rng.randrange(n0, len(rows_)); rule = rows_[k][1].split()[0]
        pool = [r for r in RULES if r != rule]; rng.shuffle(pool)
        listing = '   '.join(f"{i + 1}. {r[0]} ({'P' if i < n0 else r[1]})" for i, r in enumerate(rows_) if i != k) 
        stmts = '   '.join(f"{i + 1}. {r[0]}" for i, r in enumerate(rows_[:k + 1]))
        refs = [int(t) for t in rows_[k][1].split(' ', 1)[1].replace(' ', '').split(',')]
        wr = [RULE_NAMES[r] for r in pool if not RULES[r][1]([parse(rows_[x - 1][0]) for x in refs] if len(refs) == RULES[r][0] else [None] * RULES[r][0], parse(rows_[k][0])) ] if False else [RULE_NAMES[r] for r in pool[:3]]
        reg('J7', B.mcq('log', 2, f"Here are the lines of a proof:  {stmts}.  Which rule gives line {k + 1} from lines {', '.join(map(str, refs))}?", RULE_NAMES[rule], wr,
            ["Look at the shapes of the lines it uses.", f"Line {k + 1} follows by {RULE_NAMES[rule]}."], 'j7-which', b=0.2))
    # find the mistake: corrupt one line, then let the checker prove it is the only bad one
    for pid in ['lp-m2', 'lp-m5', 'lp-m3', 'lp-m4']:
        p = P[pid]; rows_ = proof_rows(p); n0 = len(p['prem']); bad_i = n0 + rng.randrange(len(p['steps']))
        steps = [list(s) for s in p['steps']]
        j = bad_i - n0; rule = steps[j][1]
        steps[j][1] = {'MP': 'MT', 'MT': 'MP', 'HS': 'DS', 'DS': 'MP', 'CA': 'CE', 'CE': 'CA', 'DM': 'COMM'}[rule]
        n_ = RULES[steps[j][1]][0]; steps[j][2] = (steps[j][2] + [1, 2, 3])[:n_]
        fails = []
        for jj, (s, r_, rf) in enumerate(steps):
            lines = [parse(x) for x in p['prem']] + [parse(x[0]) for x in steps[:jj]]
            ok = len(rf) == RULES[r_][0] and all(1 <= x <= len(lines) for x in rf) and RULES[r_][1]([lines[x - 1] for x in rf], parse(s)); fails.append(not ok)
        assert fails.count(True) >= 1 and fails[j]
        first_bad = fails.index(True)
        shown = [[s, 'P'] for s in p['prem']] + [[s, r_ + ' ' + ', '.join(map(str, rf))] for s, r_, rf in steps]
        text = '   '.join(f"{i + 1}. {a}  [{b_}]" for i, (a, b_) in enumerate(shown))
        opts = [f"Line {i + 1}" for i in range(n0, len(shown))]
        if len(opts) < 4: opts = opts + ["No line: the proof is fine", "Line 1", "Line 2"][:4 - len(opts)] if len(opts) < 4 else opts
        right = f"Line {first_bad + n0 + 1}"; wr = [o for o in opts if o != right]
        if len(wr) >= 3:
            reg('J7', B.mcq('log', 3, f"One reason in this proof is wrong. Premises: {', '.join(p['prem'])}. Prove: {p['goal']}.  {text}  Which is the FIRST line with a wrong reason?", right, wr[:3],
                ["Check each line: does the named rule really give that statement from the named lines?", f"The first line that fails the check is line {first_bad + n0 + 1}."], 'j7-find', b=1.1))
    # English proofs (slide 16/19 style)
    reg('J7', B.mcq('log', 2, "F: it is February. R: it rains. G: the ground is wet.  Premises: F → R, R → G, F.  Which is a correct FIRST new line of a proof of G?", "R   (MP 1, 3)", ["G   (MP 2, 3)", "~R   (MT 1, 3)", "F ∧ R   (CA 1, 3)"],
        ["MP needs a conditional and its antecedent.", "Lines 1 and 3 give R. Lines 2 and 3 do not fit MP."], 'j7-first', b=0.1))
    assert RULES['MP'][1]([parse('F → R'), parse('F')], parse('R')) and not RULES['MP'][1]([parse('R → G'), parse('F')], parse('G'))
    return Q

LESSONS = [
 ('J1', 'Statements and connectives', 'Atomic and molecular statements, the four connectives, and their symbols.',
  [("Two kinds of statements", "An atomic statement is one simple idea, like “It is raining.” A molecular (compound) statement joins atomic statements with a connective, like “It is raining and I am cold.” Adding “not” also makes a statement molecular.", 'j1-am'),
   ("The connectives and their symbols", "and → ∧ (conjunction). or → ∨ (disjunction). if … then → → (conditional). not → ~ (negation). Capital letters stand for atomic statements: P = it is raining.", 'j1-match'),
   ("Antecedent and consequent", "In P → Q, P is the antecedent (the “if” part) and Q is the consequent (the “then” part).", 'j1-ac')]),
 ('J2', 'Translating words into symbols', 'Find the main connective, then translate the pieces.',
  [("Find the main connective", "Look for commas, “both … and”, “either … or”, and “if … then”. The main connective is applied last. “It is raining, or it is sunny and I am cold” and “It is raining or sunny, and I am cold” are different.", 'j2-main'),
   ("Translate to symbols", "Choose a letter for each atomic statement, translate each piece, then add the connectives with parentheses. “Neither P nor Q” is ~(P ∨ Q).", 'j2-e2s'),
   ("Translate back to words", "Read the symbols left to right and keep the grouping. ~H is “I am not an honor student.” H ∧ ~M is “I am an honor student and I do not enjoy math.”", 'j2-s2e')]),
 ('J3', 'Truth values and truth tables', 'Decide when a statement is true, and when two statements say the same thing.',
  [("Truth tables", "A truth table lists every way the letters can be true or false. With n letters there are 2ⁿ rows. P → Q is false only when P is true and Q is false.", 'j3-cond'),
   ("Tautologies and contradictions", "A tautology is true in every row, like P ∨ ~P. A contradiction is false in every row, like P ∧ ~P. Most statements are neither.", 'j3-kind'),
   ("Logical equivalence", "Two statements are equivalent when their truth tables match row by row. For example ~(P ∨ Q) is equivalent to ~P ∧ ~Q.", 'j3-equiv')]),
 ('J4', 'If–then statements', 'Converse, inverse, contrapositive, and the biconditional.',
  [("Converse, inverse, contrapositive", "Start with P → Q. Converse: Q → P. Inverse: ~P → ~Q. Contrapositive: ~Q → ~P. Only the contrapositive always has the same truth value as P → Q.", 'j4-name'),
   ("Counterexamples", "One example that makes the hypothesis true and the conclusion false proves a conditional false. “If a number is divisible by 3, then it is divisible by 6” fails for 3.", 'j4-cex'),
   ("If and only if", "P ⇿ Q means P → Q and Q → P. It is true when P and Q have the same truth value.", 'j4-bic2')]),
 ('J5', 'Valid arguments', 'Modus ponens, hypothetical syllogism, modus tollens, and disjunctive syllogism.',
  [("Modus ponens (MP)", "From P → Q and P, conclude Q. Memorize this one first: it is the most useful rule.", 'j5-name'),
   ("Hypothetical syllogism (HS), modus tollens (MT), disjunctive syllogism (DS)", "HS: from P → Q and Q → R, conclude P → R. MT: from P → Q and ~Q, conclude ~P. DS: from P ∨ Q and ~P, conclude Q.", 'j5-follow'),
   ("Two mistakes to avoid", "Affirming the consequent (P → Q, Q, so P) and denying the antecedent (P → Q, ~P, so ~Q) are NOT valid.", 'j5-valid')]),
 ('J6', 'More rules of inference', 'DN, CE, CA, DA, CD, TAUT, COMM, EQUIV, and De Morgan’s law.',
  [("Take apart and put together", "CE (simplification): from P ∧ Q, write P (or Q). CA: from P and Q, write P ∧ Q. DA: from P, write P ∨ anything. DN: ~~P and P are interchangeable.", 'j6-name'),
   ("Choices and swaps", "CD: from P → Q, R → S, and P ∨ R, conclude Q ∨ S. TAUT: P ∨ P becomes P. COMM: swap the sides of ∧ or ∨. EQUIV: P ⇿ Q is the same as (P → Q) ∧ (Q → P).", 'j6-match2'),
   ("De Morgan’s law", "To move a ~ across ∧ or ∨: negate each part and flip ∧ ↔ ∨. ~(P ∧ Q) ≡ ~P ∨ ~Q. ~(P ∨ Q) ≡ ~P ∧ ~Q.", 'j6-dm')]),
 ('J7', 'Two-column proofs in logic', 'Write a proof line by line, with a reason for every line.',
  [("Parts of a proof", "List the premises first (reason: P). Every new line needs a rule and the earlier lines it uses, like MP 1, 3. The last line is what you wanted to prove (QED).", 'j7-first'),
   ("Working forward", "Ask: which two lines fit a rule? Write what the rule gives. Repeat until the goal appears.", 'j7-reasons'),
   ("Checking a proof", "A proof is correct only if every line follows from the lines it names. Check each line, not just the last one.", 'j7-find')]),
]

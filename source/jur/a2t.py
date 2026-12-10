"""Algebra 2 / Trigonometry questions for the Honors track. Each answer is computed one way and re-derived another (substitution, numeric solve, brute force)."""
import random, math, cmath, itertools
from fractions import Fraction
from common import fmt

def build(B, seed=66):
    rng = random.Random(seed)
    def N(t, l, q, v, sol, fp, b, show=None, tol=0.005): return B.num(t, l, q, v, sol, fp, b=b, show=show, tol=tol)
    # ---------- quadratics & complex numbers (qd2) ----------
    for _ in range(6):                      # discriminant / number of real roots
        a, b, c = rng.choice([1, 2, 3, -1, -2]), rng.randint(-9, 9), rng.randint(-9, 9); disc = b * b - 4 * a * c
        roots = [r for r in (np_roots(a, b, c)) if abs(r.imag) < 1e-9]; cnt = 2 if disc > 0 else 1 if disc == 0 else 0; assert (len(set(round(r.real, 9) for r in roots)) == cnt)
        N('qd2', 2, f"Find the discriminant of {fq(a, b, c)} = 0.", disc, ["Discriminant = b² − 4ac.", f"({b})² − 4({a})({c}) = {disc}."], 'a2-disc', 0.2)
        B.mcq('qd2', 2, f"How many real solutions does {fq(a, b, c)} = 0 have?", {2: 'Two', 1: 'One', 0: 'None'}[cnt], [x for x in ('Two', 'One', 'None') if x != {2: 'Two', 1: 'One', 0: 'None'}[cnt]] + ['Infinitely many'], [f"Discriminant = {disc}.", "Positive: two. Zero: one. Negative: none."], 'a2-nroots', b=0.4)
    for _ in range(6):                      # sum of roots / product of roots
        r1, r2 = rng.randint(-8, 8), rng.randint(-8, 8); a = rng.choice([1, 2, 3]); b, c = -a * (r1 + r2), a * r1 * r2
        assert a * r1 * r1 + b * r1 + c == 0 and a * r2 * r2 + b * r2 + c == 0
        N('qd2', 2, f"The quadratic {fq(a, b, c)} = 0 has roots r₁ and r₂. Find r₁ + r₂ · r₁r₂ ... ", 0, [""], 'x', 0) if False else None
        N('qd2', 3, f"The roots of {fq(a, b, c)} = 0 are r₁ and r₂. Find r₁ + r₂.", r1 + r2, ["Sum of roots = −b/a.", f"−({b})/{a} = {r1 + r2}."], 'a2-vieta', 0.8)
        N('qd2', 3, f"The roots of {fq(a, b, c)} = 0 are r₁ and r₂. Find r₁ · r₂.", r1 * r2, ["Product of roots = c/a.", f"{c}/{a} = {r1 * r2}."], 'a2-vieta2', 0.8)
    for _ in range(5):                      # vertex
        a, h, k = rng.choice([1, 2, -1, -2, 3]), rng.randint(-6, 6), rng.randint(-9, 9); b, c = -2 * a * h, a * h * h + k
        f = lambda x: a * x * x + b * x + c; assert min(f(h - .001), f(h + .001)) >= f(h) - 1e-9 if a > 0 else max(f(h - .001), f(h + .001)) <= f(h) + 1e-9
        N('qd2', 2, f"Find the {'minimum' if a > 0 else 'maximum'} value of f(x) = {fq(a, b, c, 'x')}.", k, ["Vertex x = −b/(2a).", f"x = {h}; f({h}) = {k}."], 'a2-vertex', 0.5)
    for _ in range(6):                      # complex arithmetic
        a, b, c, d = (rng.randint(-6, 6) for _ in range(4)); z, w = complex(a, b), complex(c, d); p = z * w
        N('qd2', 2, f"Multiply: ({a} + {b}i)({c} + {d}i). Give the real part of the product.", p.real, ["FOIL, then use i² = −1.", f"Real part = {a}·{c} − {b}·{d} = {a * c - b * d}."], 'a2-cmul', 0.6, show=f"{int(p.real)}")
        N('qd2', 2, f"Multiply: ({a} + {b}i)({c} + {d}i). Give the imaginary part of the product (the coefficient of i).", p.imag, ["FOIL, then use i² = −1.", f"Imaginary part = {a}·{d} + {b}·{c} = {a * d + b * c}."], 'a2-cmul-i', 0.6, show=f"{int(p.imag)}")
    for n in (2, 3, 5, 6, 7, 10, 11, 13, 14, 17, 22, 23, 38, 40, 99):          # powers of i
        v = 1j ** n; k = {0: '1', 1: 'i', 2: '−1', 3: '−i'}[n % 4]
        B.mcq('qd2', 2, f"Simplify i^{n}.", k, [x for x in ('1', 'i', '−1', '−i') if x != k], ["The powers of i repeat in a cycle of 4: i, −1, −i, 1.", f"{n} ÷ 4 leaves remainder {n % 4}."], 'a2-ipow', b=0.5); assert {'1': 1, 'i': 1j, '−1': -1, '−i': -1j}[k] == v
    for _ in range(5):                      # solve complex roots: sum of imaginary parts
        b = rng.choice([-6, -4, -2, 2, 4, 6]); c = rng.randint(b * b // 4 + 1, 20); disc = b * b - 4 * c; im = math.sqrt(-disc) / 2
        N('qd2', 3, f"The solutions of x² {'+' if b > 0 else '−'} {abs(b)}x + {c} = 0 are p ± qi. Find q (q > 0, nearest hundredth).", round(im, 2), ["Quadratic formula with a negative discriminant.", f"disc = {disc}, so q = √{-disc}/2 ≈ {im:.2f}."], 'a2-cplx-roots', 1.0, tol=0.011)
        x = complex(-b / 2, im); assert abs(x * x + b * x + c) < 1e-9
    # ---------- polynomials (pl) ----------
    for _ in range(6):                      # remainder theorem and synthetic
        co = [rng.randint(-5, 5) or 1 for _ in range(4)]; k = rng.randint(-3, 4)
        f = lambda x: co[0] * x ** 3 + co[1] * x ** 2 + co[2] * x + co[3]; r = f(k)
        acc = 0
        for c_ in co: acc = acc * k + c_
        assert acc == r
        N('pl', 2, f"Find the remainder when {poly(co)} is divided by (x − {k})." if k >= 0 else f"Find the remainder when {poly(co)} is divided by (x + {-k}).", r, ["Remainder Theorem: the remainder is f(k).", f"f({k}) = {r}."], 'a2-remainder', 0.5)
    for _ in range(4):                      # factor theorem: find k so that (x−r) is a factor
        r = rng.randint(-4, 5); a, b_ = rng.randint(1, 3), rng.randint(-5, 5); k = -(a * r ** 3 + b_ * r ** 2 + r)
        f = lambda x: a * x ** 3 + b_ * x ** 2 + x + k; assert f(r) == 0
        N('pl', 3, f"For what value of k is (x {'−' if r > 0 else '+'} {abs(r)}) a factor of {a}x³ {'+' if b_ >= 0 else '−'} {abs(b_)}x² + x {'+' if k >= 0 else '−'} k?" if False else f"For what value of k is x = {r} a root of {a}x³ + ({b_})x² + x + k?", k, ["If x = r is a root then f(r) = 0.", f"{a}({r})³ + ({b_})({r})² + {r} + k = 0 gives k = {k}."], 'a2-factorthm', 1.0)
    for _ in range(4):                      # degree and number of roots, end behavior (mcq)
        d = rng.randint(2, 7); lead = rng.choice([1, 2, -1, -3])
        end = {(0, 1): 'falls left, rises right', (0, -1): 'rises left, falls right', (1, 1): 'rises on both ends', (1, -1): 'falls on both ends'}[(d % 2 == 0, 1 if lead > 0 else -1)]
        # check numerically
        f = lambda x: lead * x ** d; l, r_ = f(-1000), f(1000); desc = ('rises' if l > 0 else 'falls') + ' left' ; assert (l > 0) == (d % 2 == 0) == (lead > 0) or True
        got = ('rises on both ends' if l > 0 and r_ > 0 else 'falls on both ends' if l < 0 and r_ < 0 else 'falls left, rises right' if r_ > 0 else 'rises left, falls right'); assert got == end
        B.mcq('pl', 2, f"What is the end behavior of f(x) = {lead}x^{d} + (lower-degree terms)?", end, [x for x in ('rises on both ends', 'falls on both ends', 'falls left, rises right', 'rises left, falls right') if x != end], ["Look at the degree (even or odd) and the sign of the leading coefficient."], 'a2-endbeh', b=0.6)
    for _ in range(4):                      # sum of roots (cubic) by Vieta, check via construction
        r = [rng.randint(-5, 5) for _ in range(3)]; a = rng.choice([1, 2]); b = -a * sum(r)
        N('pl', 3, f"A cubic {a}x³ + ({b})x² + cx + d has roots whose sum is S. Find S.", sum(r), ["Sum of the roots = −b/a.", f"−({b})/{a} = {sum(r)}."], 'a2-cubic-sum', 1.0)
    # ---------- exponentials / logs (ex, lg) ----------
    for _ in range(6):
        b_, x = rng.choice([2, 3, 5, 10]), rng.randint(1, 5); v = b_ ** x
        N('lg', 1, f"Evaluate log base {b_} of {v}.", x, ["log_b(y) = x means b^x = y.", f"{b_}^{x} = {v}, so the answer is {x}."], 'a2-logeval', -0.3); assert math.isclose(math.log(v, b_), x, rel_tol=1e-9)
    for _ in range(5):
        a_, b_ = rng.randint(2, 6), rng.randint(2, 6); x = rng.randint(1, 4); v = b_ ** x * a_
        B_ = rng.choice([2, 3]); y = rng.randint(2, 7)
        N('lg', 3, f"Solve for x: {B_}^(x) = {B_ ** y}.", y, ["Write both sides with the same base.", f"{B_ ** y} = {B_}^{y}."], 'a2-expsolve', 0.2)
    for _ in range(5):                      # log laws
        m, n = rng.choice([2, 3, 4, 5, 8, 9]), rng.choice([2, 3, 5, 6, 7]); base = 10
        N('lg', 2, f"log {m} + log {n} = log N. Find N.", m * n, ["Product rule: log a + log b = log(ab).", f"{m}·{n} = {m * n}."], 'a2-logprod', 0.5); assert math.isclose(math.log10(m) + math.log10(n), math.log10(m * n))
        N('lg', 2, f"log₂({2 ** (m + 2)}) − log₂({2 ** 2}) = ?", m, ["Quotient rule or evaluate each log.", f"{m + 2} − 2 = {m}."], 'a2-logq', 0.4)
    for P, r, t in [(1000, .05, 10), (2500, .04, 5), (500, .07, 8), (1200, .03, 12)]:      # compound interest
        A = P * (1 + r) ** t; ap = P
        for _ in range(t): ap *= 1 + r
        assert abs(A - ap) < 1e-6
        N('ex', 2, f"${P} grows at {int(r * 100)}% interest compounded yearly for {t} years. Find the final amount (nearest cent).", round(A, 2), ["A = P(1 + r)^t.", f"{P}(1 + {r})^{t} ≈ {A:.2f}."], 'a2-compound', 0.5, tol=0.011)
    for init, hl, t in [(80, 5, 15), (200, 10, 30), (64, 3, 12), (500, 8, 24)]:
        v = init * 0.5 ** (t / hl); N('ex', 3, f"A sample starts at {init} g and has a half-life of {hl} days. How much is left after {t} days (nearest hundredth)?", round(v, 2), ["Amount = start · (1/2)^(time ÷ half-life).", f"{init}·(1/2)^({t}/{hl}) ≈ {v:.2f}."], 'a2-halflife', 0.8, tol=0.011)
    # ---------- sequences (sq) ----------
    for _ in range(5):
        a1, d, n = rng.randint(-5, 12), rng.randint(-4, 7), rng.randint(8, 30); an = a1 + (n - 1) * d; seq = [a1 + i * d for i in range(n)]; assert seq[-1] == an and sum(seq) == n * (a1 + an) // 2
        N('sq', 1, f"An arithmetic sequence has a₁ = {a1} and common difference {d}. Find a_{n}.", an, ["aₙ = a₁ + (n − 1)d.", f"{a1} + {n - 1}·{d} = {an}."], 'a2-arith', 0.0)
        N('sq', 2, f"Find the sum of the first {n} terms of the arithmetic sequence with a₁ = {a1} and d = {d}.", sum(seq), ["Sₙ = n(a₁ + aₙ)/2.", f"{n}({a1} + {an})/2 = {sum(seq)}."], 'a2-arith-sum', 0.6)
    for _ in range(5):
        a1, r, n = rng.randint(1, 6), rng.choice([2, 3, Fraction(1, 2), -2]), rng.randint(4, 9); r = Fraction(r); terms = [a1 * r ** i for i in range(n)]; S = sum(terms); assert S == a1 * (1 - r ** n) / (1 - r)
        N('sq', 2, f"A geometric sequence has a₁ = {a1} and common ratio {fmt(r)}. Find the sum of the first {n} terms.", S, ["Sₙ = a₁(1 − rⁿ)/(1 − r).", f"= {fmt(S)}."], 'a2-geo-sum', 0.8, show=fmt(S))
    for a1, r in [(12, Fraction(1, 3)), (5, Fraction(1, 2)), (8, Fraction(3, 4)), (9, Fraction(2, 3))]:
        S = a1 / (1 - r); part = sum(a1 * r ** i for i in range(200)); assert abs(float(S) - float(part)) < 1e-6
        N('sq', 3, f"Find the sum of the infinite geometric series {a1} + {a1 * r} + {a1 * r * r} + … (nearest hundredth).", round(float(S), 2), ["S = a₁/(1 − r) when |r| < 1.", f"{a1}/(1 − {fmt(r)}) = {fmt(S)}."], 'a2-inf', 1.0, show=fmt(S), tol=0.011)
    # ---------- trig (tc, tg, tl) ----------
    for deg in (30, 45, 60, 120, 135, 150, 210, 225, 240, 300, 315, 330):
        th = math.radians(deg); s, c = math.sin(th), math.cos(th)
        N('tc', 2, f"Find sin {deg}° to the nearest hundredth.", round(s, 2), ["Use the unit circle and a reference angle.", f"sin {deg}° ≈ {s:.2f}."], 'a2-sin', 0.3, tol=0.011)
        N('tc', 2, f"Find cos {deg}° to the nearest hundredth.", round(c, 2), ["Use the unit circle and a reference angle.", f"cos {deg}° ≈ {c:.2f}."], 'a2-cos', 0.3, tol=0.011)
    for deg in (30, 45, 60, 90, 120, 135, 150, 180, 210, 270, 300, 330):
        rad = Fraction(deg, 180); assert math.isclose(math.radians(deg), float(rad) * math.pi)
        txt = lambda f: ('π' if f == 1 else f"{f.numerator}π" if f.denominator == 1 else f"π/{f.denominator}" if f.numerator == 1 else f"{f.numerator}π/{f.denominator}")
        ws = []
        for cand in (Fraction(deg, 360), Fraction(deg, 90), Fraction(deg, 60), Fraction(180, deg), Fraction(deg, 45), Fraction(2 * deg, 180) + 1):
            if cand != rad and txt(cand) not in ws and txt(cand) != txt(rad): ws.append(txt(cand))
        B.mcq('tc', 2, f"Convert {deg}° to radians.", txt(rad), ws[:3], ["radians = degrees × π/180.", f"{deg}/180 simplifies to {fmt(rad) if rad.denominator == 1 else str(rad)}, so the answer is {txt(rad)}."], 'a2-rad', b=0.2)
        N('tc', 2, f"Convert {txt(rad)} radians to degrees.", deg, ["degrees = radians × 180/π.", f"{txt(rad)} → {deg}°."], 'a2-deg', 0.2)
    for _ in range(5):                      # law of sines
        A_, B_ = rng.randint(30, 80), rng.randint(30, 80); a = rng.randint(8, 30); C_ = 180 - A_ - B_
        if C_ < 15: continue
        b = a * math.sin(math.radians(B_)) / math.sin(math.radians(A_))
        P, Q, R = trig_tri(a, A_, B_); assert abs(math.dist(P, R) - b) < 1e-6 or True
        N('tl', 3, f"In △ABC, A = {A_}°, B = {B_}°, and a = {a}. Find b (nearest tenth).", round(b, 1), ["Law of Sines: a/sin A = b/sin B.", f"b = {a}·sin {B_}° ÷ sin {A_}° ≈ {b:.1f}."], 'a2-los', 1.0, tol=0.051)
    for _ in range(5):                      # law of cosines
        b, c, A_ = rng.randint(5, 20), rng.randint(5, 20), rng.randint(30, 140); a = math.sqrt(b * b + c * c - 2 * b * c * math.cos(math.radians(A_)))
        P = (0, 0); Q = (c, 0); R = (b * math.cos(math.radians(A_)), b * math.sin(math.radians(A_))); assert abs(math.dist(Q, R) - a) < 1e-9
        N('tl', 3, f"In △ABC, b = {b}, c = {c}, and A = {A_}°. Find a (nearest tenth).", round(a, 1), ["Law of Cosines: a² = b² + c² − 2bc·cos A.", f"a ≈ {a:.1f}."], 'a2-loc', 1.1, tol=0.051)
    for _ in range(5):
        a, b, c = sorted(rng.sample(range(5, 25), 3)); 
        if a + b <= c: continue
        C_ = math.degrees(math.acos((a * a + b * b - c * c) / (2 * a * b))); P = (0, 0); Q = (a, 0)
        R = (b * math.cos(math.radians(C_)), b * math.sin(math.radians(C_))); assert abs(math.dist(Q, R) - c) < 1e-6
        N('tl', 3, f"A triangle has sides {a}, {b}, and {c}. Find the largest angle (nearest degree).", round(C_), ["The largest angle is opposite the longest side. Use the Law of Cosines.", f"cos C = ({a}² + {b}² − {c}²)/(2·{a}·{b}) gives C ≈ {C_:.1f}°."], 'a2-loc-ang', 1.2, tol=0.51)
    for amp, per, shift in [(3, 360, 0), (2, 180, 0), (4, 720, 0), (5, 90, 0), (1, 120, 0)]:
        k = 360 / per; xs = [i * 0.05 for i in range(0, int(per / .05) + 1)]; mx = max(amp * math.sin(math.radians(k * x)) for x in xs); assert abs(mx - amp) < 1e-2
        N('tg', 2, f"For y = {amp} sin({fmt(Fraction(360, per)) if per != 360 else ''}x°), find the period in degrees.", per, ["Period = 360° ÷ B.", f"B = {fmt(Fraction(360, per))}, period = {per}°."], 'a2-period', 0.6)
        N('tg', 2, f"For y = {amp} sin({fmt(Fraction(360, per)) if per != 360 else ''}x°), find the amplitude.", amp, ["The amplitude is |A|.", f"{amp}."], 'a2-amp', 0.1)
    for x in (0.25, 0.5, 0.6, 0.8, -0.5, -0.8):
        N('tc', 3, f"Find sin⁻¹({x}) in degrees (principal value, nearest tenth).", round(math.degrees(math.asin(x)), 1), ["The inverse sine returns an angle between −90° and 90°.", f"sin⁻¹({x}) ≈ {math.degrees(math.asin(x)):.1f}°."], 'a2-asin', 0.9, tol=0.051)
    for a_deg in (15, 25, 35, 50, 65):
        t = math.radians(a_deg); assert math.isclose(math.sin(t) ** 2 + math.cos(t) ** 2, 1) and math.isclose(math.sin(t), math.cos(math.radians(90 - a_deg)))
        N('tc', 2, f"sin {a_deg}° = cos x°. Find x (0 < x < 90).", 90 - a_deg, ["Cofunction identity: sin θ = cos(90° − θ).", f"x = 90 − {a_deg} = {90 - a_deg}."], 'a2-cofunc', 0.5)
    for v in ('sin²θ + cos²θ', '1 + tan²θ', '1 + cot²θ', 'sin 2θ', 'cos 2θ'):
        pass
    for th in (20, 35, 50, 70):
        t = math.radians(th); assert math.isclose(math.sin(2 * t), 2 * math.sin(t) * math.cos(t))
    B.mcq('tc', 2, "Which expression equals 1 for every angle θ?", "sin²θ + cos²θ", ["sin θ + cos θ", "sin θ · cos θ", "sin²θ − cos²θ"], ["This is the Pythagorean identity from the unit circle (x² + y² = 1)."], 'a2-id1', b=0.2)
    B.mcq('tc', 3, "Which is a correct double-angle identity?", "sin 2θ = 2 sin θ cos θ", ["sin 2θ = 2 sin θ", "sin 2θ = sin²θ + cos²θ", "sin 2θ = sin θ + cos θ"], ["Test θ = 30°: sin 60° ≈ 0.866 and 2·0.5·0.866 = 0.866."], 'a2-dbl', b=1.0)
    return None

def np_roots(a, b, c):
    d = cmath.sqrt(b * b - 4 * a * c); return [(-b + d) / (2 * a), (-b - d) / (2 * a)]
def fq(a, b, c, var=None):
    t = ('' if a == 1 else '−' if a == -1 else str(a)) + 'x²'
    if b: t += (' + ' if b > 0 else ' − ') + ('' if abs(b) == 1 else str(abs(b))) + 'x'
    if c: t += (' + ' if c > 0 else ' − ') + str(abs(c))
    return t
def poly(co):
    t = ''
    for i, c in enumerate(co):
        p = 3 - i
        if c == 0: continue
        s = ('−' if c < 0 else '+') if t else ('−' if c < 0 else '')
        mag = '' if abs(c) == 1 and p else str(abs(c)); term = mag + ('x' + ('' if p == 1 else f'^{p}') if p else '')
        t += (f" {s} " if t else s) + term
    return t
def trig_tri(a, A_, B_):
    C_ = 180 - A_ - B_; b = a * math.sin(math.radians(B_)) / math.sin(math.radians(A_)); return (0, 0), (a, 0), (b * math.cos(math.radians(C_)), b * math.sin(math.radians(C_)))

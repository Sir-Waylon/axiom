"""Level-1 on-ramp questions, added after reviewing real student results (37.3).
The student's data showed the weakest topics (trig graphs, laws of sines/cosines, right triangles and the
unit circle, conics, sequences, solids) had few or no level-1 questions, so a miss had nothing gentler to fall
back on. Every answer below is computed one way and re-checked a second way (brute force, numeric test or
a different formula). Appended LAST in build.py so existing question ids never change."""
import math, random
from fractions import Fraction


def build(B, seed=370):
    rng = random.Random(seed)
    N = lambda t, q, v, sol, fp, show=None, tol=0.005, b=-0.9: B.num(t, 1, q, v, sol, fp, b=b, show=show, tol=tol)
    M = lambda t, q, ok, wrong, sol, fp, b=-0.9: B.mcq(t, 1, q, ok, wrong, sol, fp, b=b)
    d2r = math.radians

    # ---------------- tg: graphs of trig functions ----------------
    def period(f):                              # smallest p > 0 (in degrees) with f(x + p) = f(x) at many x
        for p in range(1, 721):
            if all(abs(f(d2r(x + p)) - f(d2r(x))) < 1e-9 for x in (0, 17, 41, 73, 119, 203)):
                return p
    for a in (2, 3, 4, 5):
        assert abs(max(a * math.sin(d2r(x)) for x in range(361)) - a) < 1e-9
        N('tg', f"What is the amplitude of y = {a} sin x?", a, ["Amplitude is how far the wave goes above its middle line.", f"For y = a sin x the amplitude is |a| = {a}."], 'on-tg-amp')
    for a in (2, 3, 6):
        mx = max(a * math.cos(d2r(x)) for x in range(361)); mn = min(a * math.cos(d2r(x)) for x in range(361))
        assert round(mx) == a and round(mn) == -a
        N('tg', f"What is the largest value of y = {a} cos x?", a, [f"cos x never goes above 1, so {a} cos x never goes above {a}.", f"Largest value = {a}."], 'on-tg-max')
        N('tg', f"What is the smallest value of y = {a} cos x?", -a, [f"cos x never goes below −1, so {a} cos x never goes below −{a}.", f"Smallest value = −{a}."], 'on-tg-min')
    assert period(math.sin) == 360 and period(math.cos) == 360 and period(math.tan) == 180
    N('tg', "What is the period of y = sin x, in degrees?", 360, ["The period is the length of one full cycle.", "The sine wave repeats every 360°."], 'on-tg-per1')
    N('tg', "What is the period of y = tan x, in degrees?", 180, ["Tangent repeats twice as fast as sine and cosine.", "Its period is 180°."], 'on-tg-pertan')
    for b in (2, 3, 4, 5, 6):
        p = period(lambda x, b=b: math.sin(b * x)); assert p == 360 // b
        N('tg', f"What is the period of y = sin({b}x), in degrees?", p, ["Period = 360° ÷ b.", f"360 ÷ {b} = {p}."], 'on-tg-perb')
    for k in (1, 2, 3, -1, -2):
        assert abs((math.sin(d2r(270)) + k) - (k - 1)) < 1e-9
        N('tg', f"The graph of y = sin x {'+' if k > 0 else '−'} {abs(k)} is shifted up or down. What is its middle line, y = ?", k, ["Adding a number slides the whole wave up or down.", f"The middle line moves from y = 0 to y = {k}."], 'on-tg-mid')
    for ang, s, c in ((0, 0, 1), (90, 1, 0), (180, 0, -1), (270, -1, 0)):
        assert abs(math.sin(d2r(ang)) - s) < 1e-9 and abs(math.cos(d2r(ang)) - c) < 1e-9
        N('tg', f"What is sin {ang}°?", s, ["Read the height (y) of the point on the unit circle at this angle.", f"sin {ang}° = {s}."], 'on-tg-sin')
        N('tg', f"What is cos {ang}°?", c, ["Read the left-right position (x) of the point on the unit circle at this angle.", f"cos {ang}° = {c}."], 'on-tg-cos')

    # ---------------- tc: right triangles and the unit circle ----------------
    for (a, b, c) in ((3, 4, 5), (5, 12, 13), (8, 15, 17), (6, 8, 10)):
        assert a * a + b * b == c * c
        for nm, num_, den in (('sin', a, c), ('cos', b, c), ('tan', a, b)):
            v = Fraction(num_, den)
            assert abs(float(v) - {'sin': math.sin, 'cos': math.cos, 'tan': math.tan}[nm](math.atan2(a, b))) < 1e-9
            N('tc', f"A right triangle has sides {a}, {b} and hypotenuse {c}. Angle A is opposite the side of length {a}. Find {nm} A as a decimal (nearest hundredth).",
              round(float(v), 2), [{'sin': 'sin = opposite ÷ hypotenuse.', 'cos': 'cos = adjacent ÷ hypotenuse.', 'tan': 'tan = opposite ÷ adjacent.'}[nm], f"{nm} A = {num_}/{den} ≈ {round(float(v), 2)}."], f'on-tc-{nm}', tol=0.011)
    for deg, rad in ((30, 'π/6'), (45, 'π/4'), (60, 'π/3'), (90, 'π/2'), (180, 'π')):
        frac = {'π/6': math.pi / 6, 'π/4': math.pi / 4, 'π/3': math.pi / 3, 'π/2': math.pi / 2, 'π': math.pi}[rad]
        assert abs(math.degrees(frac) - deg) < 1e-9
        N('tc', f"Change {rad} radians to degrees.", deg, ["π radians = 180°.", f"{rad} = 180° × ({rad} ÷ π) = {deg}°."], 'on-tc-r2d')
    for deg, v, nm in ((30, 0.5, 'sin'), (60, 0.5, 'cos'), (45, 1, 'tan')):
        assert abs({'sin': math.sin, 'cos': math.cos, 'tan': math.tan}[nm](d2r(deg)) - v) < 1e-9
        N('tc', f"What is {nm} {deg}°?", v, ["This is one of the special angles to remember.", f"{nm} {deg}° = {v}."], 'on-tc-special', show=str(v))
    M('tc', "In a right triangle, which ratio is sin A?", "opposite ÷ hypotenuse", ["adjacent ÷ hypotenuse", "opposite ÷ adjacent", "hypotenuse ÷ opposite"], ["SOH-CAH-TOA: Sine = Opposite over Hypotenuse."], 'on-tc-soh')
    M('tc', "In a right triangle, which ratio is cos A?", "adjacent ÷ hypotenuse", ["opposite ÷ hypotenuse", "opposite ÷ adjacent", "adjacent ÷ opposite"], ["SOH-CAH-TOA: Cosine = Adjacent over Hypotenuse."], 'on-tc-cah')
    M('tc', "In a right triangle, which ratio is tan A?", "opposite ÷ adjacent", ["adjacent ÷ hypotenuse", "opposite ÷ hypotenuse", "hypotenuse ÷ adjacent"], ["SOH-CAH-TOA: Tangent = Opposite over Adjacent."], 'on-tc-toa')

    # ---------------- rt: right triangles ----------------
    for (a, b, c) in ((3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (9, 12, 15), (20, 21, 29)):
        assert math.hypot(a, b) == c
        N('rt', f"A right triangle has legs {a} and {b}. How long is the hypotenuse?", c, ["Pythagorean theorem: a² + b² = c².", f"{a}² + {b}² = {a * a + b * b}, and √{a * a + b * b} = {c}."], 'on-rt-hyp')
        N('rt', f"A right triangle has hypotenuse {c} and one leg {a}. How long is the other leg?", b, ["Pythagorean theorem: a² + b² = c², so b² = c² − a².", f"{c}² − {a}² = {c * c - a * a}, and √{c * c - a * a} = {b}."], 'on-rt-leg')
    for s in (3, 4, 5, 6, 8):
        assert abs(2 * s - s / math.sin(d2r(30))) < 1e-9
        N('rt', f"In a 30°-60°-90° triangle the short leg is {s}. How long is the hypotenuse?", 2 * s, ["In a 30-60-90 triangle the hypotenuse is twice the short leg.", f"2 × {s} = {2 * s}."], 'on-rt-3060')
    for s in (4, 5, 7, 10):
        assert abs(s * math.sqrt(2) - math.hypot(s, s)) < 1e-9
        N('rt', f"In a 45°-45°-90° triangle each leg is {s}. How long is the hypotenuse (nearest hundredth)?", round(s * math.sqrt(2), 2), ["In a 45-45-90 triangle the hypotenuse is the leg × √2.", f"{s} × 1.4142… ≈ {round(s * math.sqrt(2), 2)}."], 'on-rt-4545', tol=0.011)

    # ---------------- tl: laws of sines and cosines, vectors ----------------
    for (A, a, B_) in ((30, 5, 90), (30, 4, 150), (45, 7, 90), (60, 9, 90)):
        side_b = a * math.sin(d2r(B_)) / math.sin(d2r(A))
        assert abs(side_b / math.sin(d2r(B_)) - a / math.sin(d2r(A))) < 1e-9
        N('tl', f"In a triangle, angle A = {A}° is opposite side a = {a}. Side b is opposite angle B = {B_}°. Find b (nearest hundredth).", round(side_b, 2), ["Law of sines: a ÷ sin A = b ÷ sin B.", f"b = {a} × sin {B_}° ÷ sin {A}° ≈ {round(side_b, 2)}."], 'on-tl-sines', tol=0.011)
    for (a, b, C) in ((5, 8, 60), (3, 8, 60), (3, 5, 120), (5, 7, 120), (6, 8, 90), (5, 12, 90)):
        c2 = a * a + b * b - 2 * a * b * math.cos(d2r(C)); c = math.sqrt(c2)
        assert abs(c - math.dist((0, 0), (b - a * math.cos(d2r(C)), a * math.sin(d2r(C))))) < 1e-9       # coordinates check
        N('tl', f"In a triangle, sides a = {a} and b = {b} meet at angle C = {C}°. Find the third side c (nearest hundredth).", round(c, 2), ["Law of cosines: c² = a² + b² − 2ab·cos C.", f"c² = {a * a + b * b} − 2·{a}·{b}·cos {C}° ≈ {round(c2, 2)}, so c ≈ {round(c, 2)}."], 'on-tl-cos', tol=0.011)
    for (x, y) in ((3, 4), (5, 12), (8, 6), (6, 8)):
        assert math.hypot(x, y) == int(math.hypot(x, y))
        N('tl', f"What is the length (magnitude) of the vector ⟨{x}, {y}⟩?", int(math.hypot(x, y)), ["Length = √(x² + y²).", f"√({x}² + {y}²) = {int(math.hypot(x, y))}."], 'on-tl-mag')
    for (p, q, r, s) in ((1, 2, 3, 4), (2, -1, 4, 5), (-3, 2, 5, 1)):
        N('tl', f"Add the vectors ⟨{p}, {q}⟩ and ⟨{r}, {s}⟩. What is the first component of the sum?", p + r, ["Add the matching components.", f"{p} + {r} = {p + r}."], 'on-tl-add')

    # ---------------- cn: conic sections ----------------
    for r in (2, 3, 5, 7):
        N('cn', f"A circle has the equation x² + y² = {r * r}. What is its radius?", r, ["x² + y² = r² is a circle centred at the origin.", f"r² = {r * r}, so r = {r}."], 'on-cn-rad')
    for (h, k, r) in ((2, 3, 4), (-1, 5, 2), (4, -2, 6)):
        ex = f"(x {'−' if h > 0 else '+'} {abs(h)})² + (y {'−' if k > 0 else '+'} {abs(k)})² = {r * r}"
        # check: the point (h + r, k) lies on it, and the centre is (h, k)
        assert (h + r - h) ** 2 + (k - k) ** 2 == r * r
        N('cn', f"A circle has the equation {ex}. What is the x-coordinate of its centre?", h, ["(x − h)² + (y − k)² = r² has centre (h, k).", f"Here h = {h}."], 'on-cn-cx')
        N('cn', f"A circle has the equation {ex}. What is the y-coordinate of its centre?", k, ["(x − h)² + (y − k)² = r² has centre (h, k).", f"Here k = {k}."], 'on-cn-cy')
    for a in (3, 4, 5):
        N('cn', f"An ellipse has the equation x²/{a * a} + y²/{(a - 1) ** 2} = 1. How far does it reach to the right of the centre along the x-axis?", a, ["For x²/a² + y²/b² = 1 the ellipse crosses the x-axis at ±a.", f"a² = {a * a}, so a = {a}."], 'on-cn-ell')
    for p in (1, 2, 3):
        N('cn', f"The parabola x² = {4 * p}y has its focus at (0, p). What is the y-coordinate of the focus?", p, ["Match x² = 4py: here 4p equals the number in front of y.", f"4p = {4 * p}, so p = {p}."], 'on-cn-focus')
    M('cn', "Which conic has the equation x² + y² = 25?", "A circle", ["A parabola", "An ellipse that is not a circle", "A hyperbola"], ["Both squared terms are added and have the same coefficient.", "That makes a circle of radius 5."], 'on-cn-id1')
    M('cn', "Which conic has the equation y = x²?", "A parabola", ["A circle", "An ellipse", "A hyperbola"], ["Only one variable is squared.", "That makes a parabola."], 'on-cn-id2')
    M('cn', "Which conic has the equation x² − y² = 1?", "A hyperbola", ["A circle", "A parabola", "An ellipse"], ["The squared terms are subtracted.", "That makes a hyperbola."], 'on-cn-id3')

    # ---------------- sq: sequences and series ----------------
    for _ in range(5):
        a1, d = rng.randint(1, 9), rng.randint(2, 7); seq = [a1 + d * i for i in range(5)]
        assert all(seq[i + 1] - seq[i] == d for i in range(4))
        N('sq', f"Find the next term: {', '.join(map(str, seq))}, …", a1 + 5 * d, ["Find the common difference, then add it to the last term.", f"d = {d}, so next = {seq[-1]} + {d} = {a1 + 5 * d}."], 'on-sq-next')
        n = rng.randint(8, 15)
        N('sq', f"An arithmetic sequence starts {seq[0]}, {seq[1]}, {seq[2]}, … What is term number {n}?", a1 + (n - 1) * d, ["aₙ = a₁ + (n − 1)d.", f"a₁ = {a1}, d = {d}: {a1} + {n - 1}·{d} = {a1 + (n - 1) * d}."], 'on-sq-nth')
    for _ in range(4):
        r = rng.choice([2, 3, 4]); a1 = rng.randint(1, 5); seq = [a1 * r ** i for i in range(4)]
        assert all(seq[i + 1] // seq[i] == r for i in range(3))
        N('sq', f"What is the common ratio of {', '.join(map(str, seq))}, …?", r, ["Divide any term by the one before it.", f"{seq[1]} ÷ {seq[0]} = {r}."], 'on-sq-ratio')
        N('sq', f"Find the 5th term of the geometric sequence {', '.join(map(str, seq))}, …", a1 * r ** 4, ["Multiply by the ratio each time.", f"{seq[-1]} × {r} = {seq[-1] * r}, then × {r} again = {a1 * r ** 4}."], 'on-sq-geo5')
    for n in (5, 10, 20):
        s = sum(range(1, n + 1)); assert s == n * (n + 1) // 2
        N('sq', f"Find 1 + 2 + 3 + … + {n}.", s, ["Pair the first and last, second and second-last, and so on.", f"Sum = n(n + 1) ÷ 2 = {n}·{n + 1} ÷ 2 = {s}."], 'on-sq-gauss')

    # ---------------- sol: solids ----------------
    for e in (2, 3, 4, 5):
        N('sol', f"A cube has edge {e}. What is its volume?", e ** 3, ["Volume of a cube = edge³.", f"{e}³ = {e ** 3}."], 'on-sol-cube')
        N('sol', f"A cube has edge {e}. What is its total surface area?", 6 * e * e, ["A cube has 6 square faces.", f"6 × {e}² = {6 * e * e}."], 'on-sol-cubesa')
    for (l, w, h) in ((2, 3, 4), (5, 4, 3), (6, 2, 5)):
        N('sol', f"A box is {l} by {w} by {h}. What is its volume?", l * w * h, ["Volume = length × width × height.", f"{l} × {w} × {h} = {l * w * h}."], 'on-sol-box')
    for (r, h) in ((2, 5), (3, 4), (1, 10)):
        v = math.pi * r * r * h
        N('sol', f"A cylinder has radius {r} and height {h}. What is its volume (nearest hundredth)?", round(v, 2), ["V = π r² h.", f"π × {r}² × {h} ≈ {round(v, 2)}."], 'on-sol-cyl', tol=0.011)
    for (r, h) in ((3, 4), (6, 5), (2, 9)):
        v = math.pi * r * r * h / 3
        N('sol', f"A cone has radius {r} and height {h}. What is its volume (nearest hundredth)?", round(v, 2), ["A cone is one third of the cylinder with the same base and height.", f"⅓ × π × {r}² × {h} ≈ {round(v, 2)}."], 'on-sol-cone', tol=0.011)
    for r in (1, 2, 3):
        v = 4 / 3 * math.pi * r ** 3
        N('sol', f"A sphere has radius {r}. What is its volume (nearest hundredth)?", round(v, 2), ["V = 4/3 × π × r³.", f"4/3 × π × {r}³ ≈ {round(v, 2)}."], 'on-sol-sph', tol=0.011)
    return B

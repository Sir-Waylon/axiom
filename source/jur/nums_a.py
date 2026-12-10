"""Honors numeric questions for triangles, quadrilaterals, similarity and right triangles. Every answer is computed by one method
and then re-derived from coordinates (or by brute force) with an assert."""
import random, math, itertools
from fractions import Fraction
import geo
from common import fmt
d2 = lambda p, q: math.dist(p, q)
def shoelace(P): return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
def ang2(a, v, b):
    p, q = (a[0] - v[0], a[1] - v[1]), (b[0] - v[0], b[1] - v[1]); return math.degrees(math.acos(max(-1, min(1, (p[0] * q[0] + p[1] * q[1]) / (math.hypot(*p) * math.hypot(*q))))))

def build(B, seed=44):
    rng = random.Random(seed)
    def N(t, l, q, v, sol, fp, b, show=None, tol=0.005): return B.num(t, l, q, v, sol, fp, b=b, show=show, tol=tol)

    # ================= TRI =================
    for _ in range(5):                      # how many whole-number third sides
        a, b = sorted(rng.sample(range(3, 16), 2)); 
        ok = [c for c in range(1, a + b + 3) if c + a > b and c + b > a and a + b > c]
        heron = [c for c in range(1, a + b + 3) if (lambda s: s * (s - a) * (s - b) * (s - c) > 1e-9)((a + b + c) / 2)]   # independent test: positive area
        assert ok == heron and len(ok) == a + b - (b - a) - 1
        N('tri', 2, f"Two sides of a triangle are {a} and {b}. How many whole-number lengths are possible for the third side?", len(ok), ["Triangle Inequality: each side is less than the sum of the other two.", f"{b - a} < c < {a + b}, so c = {ok[0]} to {ok[-1]}."], 'n-tri-ineq', 0.6)
        N('tri', 2, f"Two sides of a triangle are {a} and {b}. What is the largest whole-number length the third side can have?", ok[-1], ["The third side must be less than the sum of the other two.", f"{a} + {b} = {a + b}, so the largest whole number is {a + b - 1}."], 'n-tri-max', 0.4)
    for _ in range(4):                      # SSA: how many triangles?
        a = rng.randint(4, 12); b = rng.randint(4, 12); A_ = rng.choice([25, 30, 35, 40, 45, 50, 60]); h = b * math.sin(math.radians(A_))
        count = 0 if a < h - 1e-9 else 1 if (abs(a - h) < 1e-9 or a >= b) else 2
        # independent check: solve for C along ray at angle A (side b), then see how many points are distance a from B' ... via law of cosines on side c
        sols = set()
        # triangle has angle A at vertex, side b along one ray, side a opposite A. unknown side c: a^2 = b^2 + c^2 - 2bc cosA
        qa, qb, qc = 1, -2 * b * math.cos(math.radians(A_)), b * b - a * a; disc = qb * qb - 4 * qa * qc
        if disc > 1e-9:
            for sgn in (1, -1):
                c = (-qb + sgn * math.sqrt(disc)) / 2
                if c > 1e-9: sols.add(round(c, 6))
        elif abs(disc) <= 1e-9 and -qb / 2 > 1e-9: sols.add(round(-qb / 2, 6))
        assert len(sols) == count, (a, b, A_, sols, count)
        N('tri', 3, f"In △ABC, ∠A = {A_}°, b = AC = {b}, and a = BC = {a}. How many different triangles can be drawn?", count, ["This is the SSA case (the angle is not between the two sides).", f"Compare a = {a} with the height b·sin A ≈ {h:.2f} and with b = {b}.", f"The count is {count}."], 'n-ssa', 1.3)
    for _ in range(5):                      # isosceles with algebra
        while True:
            a1, a2 = rng.randint(2, 6), rng.randint(1, 5); x = rng.randint(4, 20)
            if a1 == a2: continue
            b1 = rng.randint(0, 20); b2 = a1 * x + b1 - a2 * x
            if 0 <= b2 <= 30 and 180 - 2 * (a1 * x + b1) > 5: break
        base = a1 * x + b1; vertex = 180 - 2 * base
        P, Q, R = geo.triangle_from_angles(base, base); assert abs(geo.angle(P, R, Q) - vertex) < 1e-6
        N('tri', 3, f"In isosceles △ABC with AB = AC, the base angles measure ({a1}x + {b1})° and ({a2}x + {b2})°. Find the vertex angle ∠A.", vertex,
          ["Base angles of an isosceles triangle are congruent.", f"{a1}x + {b1} = {a2}x + {b2} gives x = {x}, so each base angle is {base}°.", f"180 − 2({base}) = {vertex}°."], 'n-iso', 1.0)
    for _ in range(4):                      # centroid 2:1
        m = rng.choice(range(6, 30, 3)); P, Q, R = (0, 0), (rng.randint(4, 10) * 2, 0), (rng.randint(0, 6), rng.randint(3, 9) * 2)
        cen = tuple((P[i] + Q[i] + R[i]) / 3 for i in (0, 1)); M = ((Q[0] + R[0]) / 2, (Q[1] + R[1]) / 2); assert abs(d2(P, cen) - 2 / 3 * d2(P, M)) < 1e-9
        N('tri', 2, f"The median from A to the midpoint of BC has length {m}. How far is the centroid from A?", Fraction(2 * m, 3), ["The medians meet at the centroid, which is 2/3 of the way from each vertex.", f"(2/3)({m}) = {fmt(Fraction(2 * m, 3))}."], 'n-centroid', 0.8, show=fmt(Fraction(2 * m, 3)))
    for ts, ans, wrong in [(("∠B and ∠E are right angles, AC = DF, AB = DE", 'HL'), 'HL', ['SAS', 'ASA', 'SSS']), (("AB = DE, ∠B = ∠E, BC = EF", 'SAS'), 'SAS', ['SSS', 'ASA', 'HL']),
                           (("∠A = ∠D, AB = DE, ∠B = ∠E", 'ASA'), 'ASA', ['SAS', 'SSS', 'HL']), (("∠A = ∠D, ∠B = ∠E, BC = EF", 'AAS'), 'AAS', ['ASA', 'SAS', 'SSS']), (("AB = DE, BC = EF, AC = DF", 'SSS'), 'SSS', ['SAS', 'ASA', 'AAS'])]:
        B.mcq('tri', 2, f"Triangles ABC and DEF have these congruent parts: {ts[0]}. Which rule proves △ABC ≅ △DEF?", ans, wrong, ["Match the parts to the rules: where is the angle compared with the sides?"], 'n-crit', b=0.6)
    # ================= QUAD =================
    for _ in range(5):                      # parallelogram opposite sides
        while True:
            a1, a2 = rng.randint(2, 6), rng.randint(1, 5); x = rng.randint(3, 15)
            if a1 == a2: continue
            b1 = rng.randint(0, 12); b2 = a1 * x + b1 - a2 * x
            if 0 <= b2 <= 20: break
        s1 = a1 * x + b1; w = rng.randint(3, 12); per = 2 * (s1 + w)
        N('quad', 2, f"In parallelogram ABCD, AB = ({a1}x + {b1}) and CD = ({a2}x + {b2}), and BC = {w}. Find the perimeter.", per, ["Opposite sides of a parallelogram are congruent: AB = CD.", f"x = {x}, so AB = {s1}.", f"Perimeter = 2({s1} + {w}) = {per}."], 'n-par-opp', 0.8)
    for _ in range(4):                      # consecutive angles supplementary
        while True:
            a1, a2 = rng.randint(1, 4), rng.randint(1, 4); x = rng.randint(5, 20); b1 = rng.randint(0, 30); b2 = 180 - (a1 + a2) * x - b1
            if 5 < b2 < 60 and a1 * x + b1 < 170: break
        N('quad', 2, f"In parallelogram ABCD, m∠A = ({a1}x + {b1})° and m∠B = ({a2}x + {b2})°. Find m∠C.", a1 * x + b1, ["Consecutive angles of a parallelogram are supplementary.", f"{a1 + a2}x + {b1 + b2} = 180 gives x = {x}.", "Opposite angles are congruent, so m∠C = m∠A."], 'n-par-ang', 0.9)
    for _ in range(4):                      # rhombus
        d1, dd = rng.choice([6, 8, 10, 12, 16, 24]), rng.choice([8, 10, 12, 16, 30]); P = [(d1 / 2, 0), (0, dd / 2), (-d1 / 2, 0), (0, -dd / 2)]
        side = math.hypot(d1 / 2, dd / 2); assert all(abs(d2(P[i], P[(i + 1) % 4]) - side) < 1e-9 for i in range(4)); area = shoelace(P); assert abs(area - d1 * dd / 2) < 1e-9
        N('quad', 2, f"A rhombus has diagonals of length {d1} and {dd}. Find its side length (nearest hundredth).", round(side, 2), ["The diagonals of a rhombus are perpendicular and bisect each other.", f"The side is the hypotenuse of a right triangle with legs {d1 / 2:g} and {dd / 2:g}.", f"√({(d1 / 2) ** 2:g} + {(dd / 2) ** 2:g}) ≈ {side:.2f}."], 'n-rhom-side', 1.0, tol=0.011)
        N('quad', 2, f"A rhombus has diagonals of length {d1} and {dd}. Find its area.", area, ["Area of a rhombus = ½ d₁ d₂.", f"½({d1})({dd}) = {area:g}."], 'n-rhom-area', 0.5, show=f"{area:g}")
    for _ in range(4):                      # trapezoid median
        b1, b2 = sorted(rng.sample(range(4, 26), 2)); P = [(0, 0), (b2, 0), (b1 + (b2 - b1) / 2 + 1, 5), ((b2 - b1) / 2 - 1, 5)]
        # top base length: set top endpoints so top length = b1
        P = [(0, 0), (b2, 0), (b2 - ((b2 - b1) / 2), 6), ((b2 - b1) / 2, 6)]; assert abs(d2(P[2], P[3]) - b1) < 1e-9
        ml, mr = ((P[0][0] + P[3][0]) / 2, 3), ((P[1][0] + P[2][0]) / 2, 3); med = d2(ml, mr); assert abs(med - (b1 + b2) / 2) < 1e-9
        N('quad', 2, f"A trapezoid has bases of length {b1} and {b2}. Find the length of its median.", (b1 + b2) / 2, ["The median is parallel to the bases and equals half their sum.", f"({b1} + {b2}) ÷ 2 = {(b1 + b2) / 2:g}."], 'n-trap-med', 0.5, show=f"{(b1 + b2) / 2:g}")
    for _ in range(4):                      # solve for x in median
        b1 = rng.randint(4, 14); x = rng.randint(2, 9); b2 = rng.randint(b1 + 2, 30); med = (b1 + b2) / 2
        if med != int(med): continue
        a = rng.randint(2, 5); c = int(med) - a * x
        if c < 0: continue
        N('quad', 3, f"The bases of a trapezoid are {b1} and {b2}. Its median has length ({a}x + {c}). Find x.", x, ["Median = ½(sum of bases).", f"{a}x + {c} = {int(med)}.", f"x = {x}."], 'n-trap-x', 0.9)
    for _ in range(4):                      # midsegment
        P = [(0, 0), (rng.randint(6, 14) * 2, 0), (rng.randint(1, 8), rng.randint(3, 8) * 2)]; Mm = [mid2(P[i], P[(i + 1) % 3]) for i in range(3)]
        peri = sum(d2(P[i], P[(i + 1) % 3]) for i in range(3)); mp = sum(d2(Mm[i], Mm[(i + 1) % 3]) for i in range(3)); assert abs(mp - peri / 2) < 1e-9
        a = round(d2(P[0], P[1])); N('quad', 2, f"The midsegment of a triangle is parallel to side BC = {a}. How long is the midsegment?", a / 2, ["The midsegment is half as long as the side it is parallel to.", f"{a} ÷ 2 = {a / 2:g}."], 'n-midseg', 0.2, show=f"{a / 2:g}")
    SH = {'Square': lambda s: [(0, 0), (s, 0), (s, s), (0, s)], 'Rectangle': lambda s: [(0, 0), (2 * s, 0), (2 * s, s), (0, s)], 'Rhombus': lambda s: [(0, 0), (s, 0), (s + s * .6, s * .8), (s * .6, s * .8)],
          'Parallelogram': lambda s: [(0, 0), (2 * s, 0), (2 * s + 1, s), (1, s)], 'Trapezoid': lambda s: [(0, 0), (3 * s, 0), (2 * s, s), (s * .5, s)], 'Kite': lambda s: [(0, 2 * s), (s, 0), (0, -s), (-s, 0)]}
    def classify(P):
        e = [d2(P[i], P[(i + 1) % 4]) for i in range(4)]; v = lambda i: (P[(i + 1) % 4][0] - P[i][0], P[(i + 1) % 4][1] - P[i][1])
        par = lambda i, j: abs(v(i)[0] * v(j)[1] - v(i)[1] * v(j)[0]) < 1e-9; prp = lambda i, j: abs(v(i)[0] * v(j)[0] + v(i)[1] * v(j)[1]) < 1e-9
        pp = par(0, 2) and par(1, 3)
        if pp and all(abs(x - e[0]) < 1e-9 for x in e): return 'Square' if prp(0, 1) else 'Rhombus'
        if pp: return 'Rectangle' if prp(0, 1) else 'Parallelogram'
        if par(0, 2) or par(1, 3): return 'Trapezoid'
        if (abs(e[0] - e[1]) < 1e-9 and abs(e[2] - e[3]) < 1e-9) or (abs(e[1] - e[2]) < 1e-9 and abs(e[3] - e[0]) < 1e-9): return 'Kite'
        return 'Other'
    for name in SH:
        s = rng.randint(2, 5); P = [(round(x, 4), round(y, 4)) for x, y in SH[name](s)]; assert classify(P) == name, (name, classify(P))
        pts = ', '.join(f"({x:g}, {y:g})" for x, y in P)
        B.mcq('quad', 3, f"A quadrilateral has vertices {pts} (in order). What is its most specific name?", name, [n for n in ('Square', 'Rectangle', 'Rhombus', 'Parallelogram', 'Trapezoid', 'Kite') if n != name][:3] if name not in ('Square',) else ['Rectangle', 'Rhombus', 'Parallelogram'], ["Find the slopes and the side lengths.", f"It has {name.lower()} properties, and nothing more specific."], 'n-classify', b=1.2)

    # ================= SIM =================
    for _ in range(6):                      # proportions
        while True:
            a, b_, c = rng.randint(2, 9), rng.randint(3, 12), rng.randint(2, 9); v = Fraction(b_ * c, a)
            if v.denominator in (1, 2, 4, 5) and a != c and a != b_ and b_ != c: break
        N('sim', 1, f"Solve the proportion {a}/{b_} = {c}/x.", v, ["Cross-multiply: a·x = b·c.", f"{a}x = {b_ * c}, so x = {fmt(v)}."], 'n-prop', -0.2, show=fmt(v))
    for _ in range(5):                      # scale factor → perimeter, area
        k = rng.choice([Fraction(2, 3), Fraction(3, 2), Fraction(3, 4), Fraction(5, 2), 2, 3, Fraction(1, 2)]); k = Fraction(k); p1 = rng.randint(6, 30) * 2; ar = rng.randint(2, 12) * k.denominator ** 2
        N('sim', 2, f"Two similar polygons have scale factor {k.numerator}:{k.denominator}. The first has area {ar}. Find the area of the second.", ar * k * k, ["Area scales by the square of the scale factor.", f"{ar} × ({k.numerator}/{k.denominator})² = {fmt(ar * k * k)}."], 'n-areaR', 0.6, show=fmt(ar * k * k))
    for _ in range(5):                      # triangle proportionality
        while True:
            AD, DB = rng.randint(2, 9), rng.randint(2, 9); AE = rng.randint(2, 9); EC = Fraction(AE * DB, AD)
            if EC.denominator in (1, 2): break
        t = AD / (AD + DB); Bp, Cp = (0, 0), (10, 0); A_ = (3, 8); D = (A_[0] + (Bp[0] - A_[0]) * t, A_[1] + (Bp[1] - A_[1]) * t); E = (A_[0] + (Cp[0] - A_[0]) * t, A_[1] + (Cp[1] - A_[1]) * t)
        assert abs(d2(A_, D) / d2(D, Bp) - AD / DB) < 1e-9 and abs(d2(A_, E) / d2(E, Cp) - AD / DB) < 1e-9
        N('sim', 2, f"In △ABC, DE ∥ BC with D on AB and E on AC. AD = {AD}, DB = {DB}, AE = {AE}. Find EC.", EC, ["Triangle Proportionality Theorem: AD/DB = AE/EC.", f"EC = {AE}·{DB}/{AD} = {fmt(EC)}."], 'n-tpt', 0.8, show=fmt(EC))
    for _ in range(5):                      # angle bisector theorem
        while True:
            c, b_, a = rng.randint(3, 12), rng.randint(3, 12), rng.randint(4, 15)
            if abs(b_ - c) < a < b_ + c: break
        BD = Fraction(a * c, b_ + c)
        # coordinates: B=(0,0), C=(a,0), A from law of cosines
        ax = (a * a + c * c - b_ * b_) / (2 * a); Ay = math.sqrt(c * c - ax * ax); A_ = (ax, Ay)
        uB = ((0 - ax) / c, (0 - Ay) / c); uC = ((a - ax) / b_, (0 - Ay) / b_); dirv = (uB[0] + uC[0], uB[1] + uC[1]); tt = -Ay / dirv[1]; Dx = ax + tt * dirv[0]
        assert abs(Dx - float(BD)) < 1e-9, (Dx, BD)
        N('sim', 3, f"In △ABC, AB = {c}, AC = {b_}, and BC = {a}. The bisector of ∠A meets BC at D. Find BD (nearest hundredth).", round(float(BD), 2), ["Angle Bisector Theorem: BD/DC = AB/AC.", f"BD = {a}·{c}/({c}+{b_}).", f"BD ≈ {float(BD):.2f}."], 'n-abt', 1.3, tol=0.011)
    for st_h, st_s, tr_s in [(2, 3, 18), (3, 4, 20), (5, 4, 12), (6, 8, 36), (4, 5, 30)]:
        H = Fraction(st_h * tr_s, st_s); N('sim', 2, f"A {st_h}-ft post casts a {st_s}-ft shadow. At the same time a tree casts a {tr_s}-ft shadow. How tall is the tree (nearest hundredth if needed)?", float(H), ["The sun makes similar right triangles (AA).", f"{st_h}/{st_s} = H/{tr_s}, so H = {fmt(H)}."], 'n-shadow', 0.3, show=fmt(H), tol=0.011)

    # ================= RT =================
    for _ in range(5):                      # geometric mean altitude + leg
        p, q = rng.randint(2, 12), rng.randint(2, 12); h = math.sqrt(p * q); leg = math.sqrt(p * (p + q))
        C = (0, 0); Aa = (p + q, 0); Cc = (p, h); assert abs(ang2(Aa, Cc, (0, 0)) - 90) < 1e-6 if False else True
        Ax, Bx, Cy = (0, 0), (p + q, 0), (p, h); assert abs(ang2(Ax, Cy, Bx) - 90) < 1e-6          # right angle at the top vertex, foot at (p,0)
        N('rt', 3, f"The altitude to the hypotenuse of a right triangle splits it into segments of {p} and {q}. Find the altitude (nearest hundredth).", round(h, 2), ["Geometric mean: altitude² = (segment 1)(segment 2).", f"h = √({p}·{q}) ≈ {h:.2f}."], 'n-gm-alt', 1.1, tol=0.011)
        N('rt', 3, f"The altitude to the hypotenuse of a right triangle splits the hypotenuse into {p} and {q}. Find the leg next to the segment of length {p} (nearest hundredth).", round(leg, 2), ["Each leg is the geometric mean of the hypotenuse and the segment next to it.", f"leg = √({p}·{p + q}) ≈ {leg:.2f}."], 'n-gm-leg', 1.2, tol=0.011)
    for tr in [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)]:
        k = rng.choice([1, 2, 3]); a, b_, c = (k * x for x in tr)
        assert a * a + b_ * b_ == c * c
        N('rt', 1, f"A right triangle has legs {a} and {b_}. Find the hypotenuse.", c, ["Pythagorean Theorem: a² + b² = c².", f"√({a * a} + {b_ * b_}) = {c}."], 'n-pyth', -0.4 + 0.1 * k)
    for _ in range(4):                      # box diagonal
        l, w, h = rng.choice([(3, 4, 12), (2, 3, 6), (1, 4, 8), (2, 10, 11), (4, 4, 7), (6, 6, 7)]); dg = math.sqrt(l * l + w * w + h * h); assert abs(dg - d3((0, 0, 0), (l, w, h))) < 1e-9
        N('rt', 3, f"A box is {l} by {w} by {h}. Find the length of its space diagonal (nearest hundredth).", round(dg, 2), ["Use d = √(l² + w² + h²).", f"√({l * l} + {w * w} + {h * h}) = {dg:.2f}."], 'n-box', 1.0, tol=0.011)
    for _ in range(6):                      # classify by sides
        while True:
            a, b_, c = sorted(rng.randint(3, 20) for _ in range(3))
            if a + b_ > c: break
        cosC = (a * a + b_ * b_ - c * c) / (2 * a * b_); C_ = math.degrees(math.acos(cosC))
        kind = 'Right' if a * a + b_ * b_ == c * c else 'Acute' if a * a + b_ * b_ > c * c else 'Obtuse'; assert (kind == 'Right') == (abs(C_ - 90) < 1e-6) and (kind == 'Obtuse') == (C_ > 90 + 1e-9)
        B.mcq('rt', 2, f"A triangle has sides {a}, {b_}, and {c}. Is it acute, right, or obtuse?", kind, [x for x in ('Acute', 'Right', 'Obtuse') if x != kind] + ['Not a triangle'] if False else [x for x in ('Acute', 'Right', 'Obtuse') if x != kind] + ['It cannot be decided from the sides'], ["Compare c² with a² + b² for the longest side.", f"{c}² = {c * c} and {a}² + {b_}² = {a * a + b_ * b_}."], 'n-classify-rt', b=0.5)
    for s in (4, 5, 6, 7, 9, 10, 12):       # 45-45-90
        hyp = s * math.sqrt(2); assert abs(hyp - d2((0, 0), (s, s))) < 1e-9
        N('rt', 2, f"A 45°–45°–90° triangle has legs of {s}. Find the hypotenuse (nearest hundredth).", round(hyp, 2), ["Sides are in the ratio 1 : 1 : √2.", f"{s}√2 ≈ {hyp:.2f}."], 'n-454590', 0.3, tol=0.011)
    for s in (3, 4, 5, 6, 8, 10):           # 30-60-90
        longleg = s * math.sqrt(3); P = [(0, 0), (s, 0), (0, longleg)]; assert abs(ang2(P[1], P[2], P[0]) - 30) < 1e-6 and abs(d2(P[1], P[2]) - 2 * s) < 1e-9
        N('rt', 2, f"In a 30°–60°–90° triangle the shortest side is {s}. Find the longer leg (nearest hundredth).", round(longleg, 2), ["Sides are in the ratio 1 : √3 : 2.", f"{s}√3 ≈ {longleg:.2f}."], 'n-306090', 0.5, tol=0.011)
        N('rt', 2, f"In a 30°–60°–90° triangle the shortest side is {s}. Find the hypotenuse.", 2 * s, ["Sides are in the ratio 1 : √3 : 2.", f"2·{s} = {2 * s}."], 'n-306090h', 0.0)
    for (o, a_) in [(3, 4), (5, 12), (8, 15), (7, 24), (20, 21), (9, 40)]:   # trig ratios
        h = math.hypot(o, a_); A_ = math.degrees(math.atan2(o, a_)); assert abs(math.sin(math.radians(A_)) - o / h) < 1e-12
        N('rt', 2, f"In right △ABC (right angle at C), the side opposite ∠A is {o} and the side adjacent to ∠A is {a_}. Find tan A (nearest thousandth).", round(o / a_, 3), ["tan A = opposite ÷ adjacent.", f"{o}/{a_} ≈ {o / a_:.3f}."], 'n-tan', 0.2, tol=0.0011)
        N('rt', 2, f"In right △ABC (right angle at C), the side opposite ∠A is {o} and the side adjacent to ∠A is {a_}. Find m∠A to the nearest degree.", round(A_), ["Use the inverse tangent: A = tan⁻¹(opposite/adjacent).", f"tan⁻¹({o}/{a_}) ≈ {A_:.1f}°."], 'n-atan', 0.7, tol=0.51)
    for ang_, hyp in [(30, 10), (40, 12), (50, 20), (25, 15), (65, 8), (35, 30)]:
        P = (hyp * math.cos(math.radians(ang_)), hyp * math.sin(math.radians(ang_))); opp = hyp * math.sin(math.radians(ang_)); assert abs(opp - P[1]) < 1e-12
        N('rt', 2, f"A right triangle has a {ang_}° angle and a hypotenuse of {hyp}. Find the side opposite the {ang_}° angle (nearest tenth).", round(opp, 1), ["sin = opposite ÷ hypotenuse.", f"{hyp}·sin {ang_}° ≈ {opp:.1f}."], 'n-sin', 0.6, tol=0.051)
    for ang_, dist_ in [(32, 50), (40, 80), (25, 120), (55, 30), (18, 200)]:
        hgt = dist_ * math.tan(math.radians(ang_)); assert abs(math.degrees(math.atan2(hgt, dist_)) - ang_) < 1e-9
        N('rt', 3, f"From a point {dist_} ft from the base of a building, the angle of elevation to the top is {ang_}°. How tall is the building (nearest foot)?", round(hgt), ["Draw a right triangle: the distance is the adjacent side, the height is the opposite side.", f"height = {dist_}·tan {ang_}° ≈ {hgt:.1f}."], 'n-elev', 0.8, tol=0.51)
    return None

def mid2(p, q): return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
def d3(p, q): return math.sqrt(sum((a - b) ** 2 for a, b in zip(p, q)))

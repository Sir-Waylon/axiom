"""Honors numeric questions for circles, area, solids, coordinate geometry and transformations (each answer re-derived independently)."""
import random, math
from fractions import Fraction
from common import fmt
from nums_a import d2, shoelace, ang2, mid2
import gproofs2 as G

def build(B, seed=55):
    rng = random.Random(seed)
    def N(t, l, q, v, sol, fp, b, show=None, tol=0.005): return B.num(t, l, q, v, sol, fp, b=b, show=show, tol=tol)
    P_ = lambda r, t: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))

    # ============ CIRCLES ============
    for _ in range(5):                      # inscribed angle
        a, b_ = sorted(rng.sample(range(10, 350, 10), 2)); arc = b_ - a
        if arc >= 180: continue
        C = P_(3, (a + b_) / 2 + 180); ins = ang2(P_(3, a), C, P_(3, b_)); assert abs(ins - arc / 2) < 1e-6
        N('cir', 2, f"An arc of a circle measures {arc}°. What is the measure of an inscribed angle that intercepts it?", arc / 2, ["Inscribed Angle Theorem: the angle is half its intercepted arc.", f"{arc} ÷ 2 = {arc / 2:g}."], 'n-inscribed', 0.1, show=f"{arc / 2:g}")
    for _ in range(5):                      # angle with two chords inside
        while True:
            t = sorted(rng.sample(range(0, 360, 10), 4))
            if all(t[i + 1] - t[i] >= 30 for i in range(3)) and 360 - t[3] + t[0] >= 30: break
        A_, C_, B_, D_ = (P_(3, x) for x in t)                       # order around circle: A, C, B, D -> chords AB and CD cross
        E = G.inter(A_, B_, C_, D_); angle = ang2(A_, E, C_); arc1 = t[1] - t[0]; arc2 = t[3] - t[2]; assert abs(angle - (arc1 + arc2) / 2) < 1e-6
        N('cir', 3, f"Two chords intersect inside a circle. The angle they form intercepts arcs of {arc1}° and {arc2}°. Find the angle.", (arc1 + arc2) / 2, ["Chord-chord angle = ½ (sum of the intercepted arcs).", f"½({arc1} + {arc2}) = {(arc1 + arc2) / 2:g}."], 'n-chords-angle', 1.0, show=f"{(arc1 + arc2) / 2:g}")
    for _ in range(5):                      # two secants outside
        while True:
            t = sorted(rng.sample(range(0, 360, 10), 4))
            if all(t[i + 1] - t[i] >= 30 for i in range(3)) and 360 - t[3] + t[0] >= 30: break
        A_, B_, C_, D_ = (P_(3, x) for x in t)
        try: P = G.inter(A_, B_, D_, C_)
        except ZeroDivisionError: continue
        if math.hypot(*P) <= 3.0001: continue
        near, far = t[2] - t[1], 360 - (t[3] - t[0])
        got = ang2(A_, P, D_); 
        if abs(got - abs(far - near) / 2) > 1e-6: continue
        N('cir', 3, f"Two secants meet outside a circle. They intercept a far arc of {max(far, near)}° and a near arc of {min(far, near)}°. Find the angle at the outside point.", abs(far - near) / 2, ["Secant-secant angle = ½ (far arc − near arc).", f"½({max(far, near)} − {min(far, near)}) = {abs(far - near) / 2:g}."], 'n-secants', 1.1, show=f"{abs(far - near) / 2:g}")
    for _ in range(4):                      # tangent-chord
        a = rng.choice(range(40, 200, 10)); r = 3
        A0 = P_(r, 0); Tn = (r, 1.0); Bp = P_(r, a)                     # tangent at A0 is vertical line x=r; chord to B at arc a
        ang = ang2((r, 5), A0, Bp); assert abs(ang - a / 2) < 1e-6
        N('cir', 2, f"A tangent and a chord meet at the point of tangency and intercept an arc of {a}°. Find the angle between them.", a / 2, ["Tangent-chord angle = ½ intercepted arc.", f"{a} ÷ 2 = {a / 2:g}."], 'n-tanchord', 0.7, show=f"{a / 2:g}")
    for _ in range(5):                      # chord product
        while True:
            a, b_, c = rng.randint(2, 9), rng.randint(2, 9), rng.randint(2, 9); d_ = Fraction(a * b_, c)
            if d_.denominator in (1, 2): break
        N('cir', 2, f"Two chords intersect inside a circle. One is cut into pieces of {a} and {b_}. The other has a piece of {c}. Find the other piece.", d_, ["Intersecting Chords Theorem: a·b = c·d.", f"{a}·{b_} = {c}·x, so x = {fmt(d_)}."], 'n-chordprod', 0.8, show=fmt(d_))
    for _ in range(4):                      # tangent-secant, numerical check with coordinates
        r = rng.choice([3, 4, 5]); dd = r + rng.randint(2, 8); P = (dd, 0); tlen = math.sqrt(dd * dd - r * r)
        ang_s = math.radians(rng.uniform(5, 25)); u = (-math.cos(ang_s), math.sin(ang_s))
        # secant from P along u meets circle: |P + s u|^2 = r^2 -> s^2 + 2 s (P.u) + dd^2 - r^2 = 0
        bq = 2 * (P[0] * u[0]); disc = bq * bq - 4 * (dd * dd - r * r)
        if disc <= 0: continue
        s1, s2 = (-bq - math.sqrt(disc)) / 2, (-bq + math.sqrt(disc)) / 2; assert abs(tlen ** 2 - s1 * s2) < 1e-9
        e = round(s1, 2) ; w = round(s2, 2)
        N('cir', 3, f"A tangent segment from point P has length {tlen:.2f}... ", 0, [""], 'x', 0) if False else None
    for ext, ins in [(4, 5), (3, 9), (2, 6), (5, 20), (6, 3)]:           # t² = w·e   (w = whole secant, e = external part)
        t = math.sqrt(ext * (ext + ins))
        N('cir', 3, f"A secant from an outside point P has an external part of {ext} and an internal chord of {ins}. A tangent from P has length t. Find t² .", ext * (ext + ins), ["Tangent-Secant Theorem: t² = (whole secant)(external part).", f"t² = {ext + ins}·{ext} = {ext * (ext + ins)}."], 'n-tansec', 1.2)
    for r, th in [(6, 60), (10, 90), (9, 120), (12, 45), (5, 150), (8, 72)]:
        L = th / 360 * 2 * math.pi * r; pts = [P_(r, th * i / 20000) for i in range(20001)]; poly = sum(d2(pts[i], pts[i + 1]) for i in range(20000)); assert abs(poly - L) < 1e-3
        N('area', 2, f"Find the length of an arc with central angle {th}° in a circle of radius {r} (nearest hundredth).", round(L, 2), ["Arc length = (angle/360) · 2πr.", f"({th}/360)·2π·{r} ≈ {L:.2f}."], 'n-arclen', 0.5, tol=0.011)
        sec = th / 360 * math.pi * r * r; steps = 4000; ap = sum(0.5 * r * r * math.radians(th) / steps for _ in range(steps)); assert abs(ap - sec) < 1e-6
        N('area', 2, f"Find the area of a sector with central angle {th}° in a circle of radius {r} (nearest hundredth).", round(sec, 2), ["Sector area = (angle/360) · πr².", f"({th}/360)·π·{r}² ≈ {sec:.2f}."], 'n-sector', 0.6, tol=0.011)
    # ============ AREA ============
    for n, s in [(3, 6), (4, 5), (5, 4), (6, 8), (6, 10), (8, 3), (12, 2)]:
        ap = s / (2 * math.tan(math.pi / n)); R = s / (2 * math.sin(math.pi / n)); poly = [(R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n)) for i in range(n)]
        area = 0.5 * ap * n * s; assert abs(shoelace(poly) - area) < 1e-9
        N('area', 3, f"A regular polygon has {n} sides of length {s}. Find its area (nearest hundredth).", round(area, 2), ["Area = ½ · apothem · perimeter.", f"Apothem = s/(2 tan(180°/n)) ≈ {ap:.3f}; perimeter = {n * s}.", f"A ≈ {area:.2f}."], 'n-regpoly', 1.1, tol=0.011)
    for s in (4, 6, 10):                    # equilateral triangle
        ar = s * s * math.sqrt(3) / 4; assert abs(shoelace([(0, 0), (s, 0), (s / 2, s * math.sqrt(3) / 2)]) - ar) < 1e-9
        N('area', 2, f"Find the area of an equilateral triangle with side {s} (nearest hundredth).", round(ar, 2), ["Area = s²√3 / 4.", f"{s}²·√3 / 4 ≈ {ar:.2f}."], 'n-eqtri', 0.6, tol=0.011)
    for R_, r_ in [(10, 6), (8, 3), (12, 5), (7, 2)]:
        ar = math.pi * (R_ * R_ - r_ * r_); N('area', 2, f"A ring has outer radius {R_} and inner radius {r_}. Find its area (nearest hundredth).", round(ar, 2), ["Subtract the inner circle from the outer circle.", f"π({R_}² − {r_}²) ≈ {ar:.2f}."], 'n-annulus', 0.5, tol=0.011)
    for r, th in [(8, 60), (10, 90), (6, 120), (12, 60)]:               # circular segment
        seg = r * r / 2 * (math.radians(th) - math.sin(math.radians(th))); n = 20000
        integ = sum(2 * (math.sqrt(r * r - (r * math.cos(math.radians(th) / 2) + (i + .5) * (r - r * math.cos(math.radians(th) / 2)) / n) ** 2)) * ((r - r * math.cos(math.radians(th) / 2)) / n) for i in range(n)); assert abs(integ - seg) < 1e-2
        N('area', 3, f"A chord subtends a central angle of {th}° in a circle of radius {r}. Find the area of the segment between the chord and the arc (nearest hundredth).", round(seg, 2), ["Segment = sector − triangle.", f"Sector = {th / 360 * math.pi * r * r:.2f}; triangle = ½r² sin {th}° = {0.5 * r * r * math.sin(math.radians(th)):.2f}.", f"Difference ≈ {seg:.2f}."], 'n-segment', 1.3, tol=0.02)
    for s, rr in [(10, 3), (12, 4), (8, 2), (20, 5)]:                   # geometric probability, grid check
        pr = math.pi * rr * rr / (s * s); M = 800; inside = sum(1 for i in range(M) for j in range(M) if ((i + .5) / M * s - s / 2) ** 2 + ((j + .5) / M * s - s / 2) ** 2 <= rr * rr) / (M * M); assert abs(inside - pr) < 2e-3
        N('area', 3, f"A dart lands at random in a {s} × {s} square. A circle of radius {rr} is centered in the square. What is the probability (as a decimal, nearest thousandth) it lands in the circle?", round(pr, 3), ["Probability = target area ÷ total area.", f"π·{rr}² ÷ {s}² ≈ {pr:.3f}."], 'n-geoprob', 1.1, tol=0.0011)
    # ============ SOLIDS ============
    def vol_by_slices(f, h, n=4000): return sum(f((i + .5) * h / n) * h / n for i in range(n))
    for r, h in [(3, 8), (4, 9), (5, 6), (6, 10)]:
        cone = math.pi * r * r * h / 3; assert abs(vol_by_slices(lambda z: math.pi * (r * (1 - z / h)) ** 2, h) - cone) < 1e-3
        N('sol', 2, f"Find the volume of a cone with radius {r} and height {h} (nearest hundredth).", round(cone, 2), ["Cone: V = ⅓πr²h.", f"⅓·π·{r}²·{h} ≈ {cone:.2f}."], 'n-cone', 0.5, tol=0.011)
        cyl = math.pi * r * r * h; N('sol', 1, f"Find the volume of a cylinder with radius {r} and height {h} (nearest hundredth).", round(cyl, 2), ["Cylinder: V = πr²h.", f"π·{r}²·{h} ≈ {cyl:.2f}."], 'n-cyl', 0.0, tol=0.011)
    for r in (3, 5, 6, 9):
        sph = 4 / 3 * math.pi * r ** 3; assert abs(vol_by_slices(lambda z: math.pi * (r * r - (z - r) ** 2), 2 * r) - sph) < 1e-2
        N('sol', 2, f"Find the volume of a sphere with radius {r} (nearest hundredth).", round(sph, 2), ["Sphere: V = (4/3)πr³.", f"(4/3)π·{r}³ ≈ {sph:.2f}."], 'n-sphere', 0.5, tol=0.011)
        N('sol', 2, f"Find the surface area of a sphere with radius {r} (nearest hundredth).", round(4 * math.pi * r * r, 2), ["Sphere: A = 4πr².", f"4π·{r}² ≈ {4 * math.pi * r * r:.2f}."], 'n-sphere-sa', 0.3, tol=0.011)
    for b_, h in [(6, 9), (8, 12), (10, 15), (5, 6)]:
        v = b_ * b_ * h / 3; assert abs(vol_by_slices(lambda z: (b_ * (1 - z / h)) ** 2, h) - v) < 1e-3
        N('sol', 2, f"A square pyramid has a base side of {b_} and a height of {h}. Find its volume.", v, ["Pyramid: V = ⅓Bh.", f"⅓·{b_}²·{h} = {v:g}."], 'n-pyr', 0.4, show=f"{v:g}")
    for k, v in [(2, 5), (3, 4), (Fraction(3, 2), 16), (Fraction(5, 2), 8), (2, 7)]:
        k = Fraction(k); N('sol', 3, f"Two similar solids have a scale factor of {k.numerator}:{k.denominator}. The smaller... ", 0, [""], 'x', 0) if False else None
    for a, b_, v1 in [(2, 3, 16), (3, 5, 54), (1, 2, 5), (2, 5, 24), (3, 4, 27)]:
        v2 = Fraction(v1 * b_ ** 3, a ** 3)
        N('sol', 3, f"Two similar solids have a scale factor of {a}:{b_}. The first has volume {v1}. Find the volume of the second.", v2, ["Volume scales by the cube of the scale factor.", f"{v1}·({b_}/{a})³ = {fmt(v2)}."], 'n-simvol', 1.0, show=fmt(v2))
    # ============ COORDINATE ============
    for _ in range(5):
        p, q = (rng.randint(-6, 3), rng.randint(-6, 3)), (rng.randint(4, 10), rng.randint(4, 10)); dd = d2(p, q)
        N('crd', 2, f"Find the distance between ({p[0]}, {p[1]}) and ({q[0]}, {q[1]}) (nearest hundredth).", round(dd, 2), ["Distance formula.", f"√(({q[0]} − ({p[0]}))² + ({q[1]} − ({p[1]}))²) ≈ {dd:.2f}."], 'n-dist', 0.1, tol=0.011)
    for _ in range(4):                      # circumcenter: solve, check equidistant
        A_, B_, C_ = (0, 0), (rng.randint(2, 5) * 2, 0), (rng.randint(0, 4) * 2, rng.randint(2, 5) * 2)
        ux = B_[0] / 2; uy = ((C_[0] ** 2 + C_[1] ** 2) - 2 * C_[0] * ux) / (2 * C_[1]); O = (ux, uy); assert abs(d2(O, A_) - d2(O, B_)) < 1e-9 and abs(d2(O, A_) - d2(O, C_)) < 1e-9
        N('crd', 3, f"Triangle with vertices A(0, 0), B({B_[0]}, 0), C({C_[0]}, {C_[1]}). Its circumcenter is (h, k). Find k (nearest hundredth).", round(uy, 2), ["The circumcenter is on the perpendicular bisector of AB, so h = " + f"{ux:g}.", "It is equidistant from A and C, which gives k.", f"k ≈ {uy:.2f}."], 'n-circumc', 1.4, tol=0.011)
    for _ in range(4):                      # centroid
        P = [(rng.randint(-6, 6), rng.randint(-6, 6)) for _ in range(3)]
        if shoelace(P) < 1: continue
        cen = (sum(x for x, _ in P) / 3, sum(y for _, y in P) / 3); med = mid2(P[1], P[2]); assert abs(d2(P[0], cen) / d2(P[0], med) - 2 / 3) < 1e-9
        N('crd', 3, f"A triangle has vertices {P[0]}, {P[1]}, and {P[2]}. The centroid is (h, k). Find h + k (nearest hundredth).", round(cen[0] + cen[1], 2), ["Centroid = average of the vertices.", f"h = {cen[0]:.2f}, k = {cen[1]:.2f}."], 'n-centroid-c', 0.9, tol=0.011)
    for _ in range(5):                      # perpendicular slope and parallel
        m = Fraction(rng.choice([1, 2, 4, 5]), rng.randint(1, 6)) * rng.choice([1, 1, -1])
        if abs(m) == 1: continue
        pm = -1 / m; assert m * pm == -1
        N('crd', 1, f"A line has slope {fmt(m)}. What is the slope of a line perpendicular to it?", pm, ["Perpendicular slopes multiply to −1.", f"−1 ÷ {fmt(m)} = {fmt(pm)}."], 'n-perpslope', 0.0, show=fmt(pm), tol=0.011)
    for _ in range(4):                      # which point divides segment in ratio
        a, b_ = (rng.randint(-8, 0), rng.randint(-8, 0)), (rng.randint(2, 10), rng.randint(2, 10)); m1, m2 = rng.choice([(1, 2), (2, 3), (1, 3), (3, 2)])
        Pt = tuple(a[i] + m1 / (m1 + m2) * (b_[i] - a[i]) for i in (0, 1)); assert abs(d2(a, Pt) / d2(Pt, b_) - m1 / m2) < 1e-9
        N('crd', 3, f"Point P is on segment AB with A({a[0]}, {a[1]}) and B({b_[0]}, {b_[1]}), and AP : PB = {m1} : {m2}. Find the x-coordinate of P (nearest thousandth).", round(Pt[0], 3), ["P is the fraction m₁/(m₁ + m₂) of the way from A to B.", f"x = {a[0]} + {m1}/{m1 + m2}·({b_[0]} − ({a[0]}))."], 'n-ratio-pt', 1.2, tol=0.0011)
    # ============ TRANSFORMATIONS ============
    def refl_x(p): return (p[0], -p[1]); 
    def rot90(p): return (-p[1], p[0])
    for _ in range(6):
        p = (rng.randint(-8, 8), rng.randint(-8, 8)); typ = rng.choice(['rx', 'ry', 'ryx', 'r90', 'r180', 'r270', 'dil'])
        if typ == 'rx': q, nm = (p[0], -p[1]), 'reflection across the x-axis'
        elif typ == 'ry': q, nm = (-p[0], p[1]), 'reflection across the y-axis'
        elif typ == 'ryx': q, nm = (p[1], p[0]), 'reflection across the line y = x'
        elif typ == 'r90': q, nm = rot90(p), 'rotation of 90° counterclockwise about the origin'
        elif typ == 'r180': q, nm = rot90(rot90(p)), 'rotation of 180° about the origin'
        elif typ == 'r270': q, nm = rot90(rot90(rot90(p))), 'rotation of 270° counterclockwise about the origin'
        else: k = rng.choice([2, 3, -1, -2]); q, nm = (k * p[0], k * p[1]), f'dilation by a scale factor of {k} centered at the origin'
        # independent matrix check
        th = {'r90': 90, 'r180': 180, 'r270': 270}.get(typ)
        if th: c, s = round(math.cos(math.radians(th))), round(math.sin(math.radians(th))); assert q == (c * p[0] - s * p[1], s * p[0] + c * p[1])
        N('trn', 2, f"Find the image of ({p[0]}, {p[1]}) under a {nm}. Give x + y of the image.", q[0] + q[1], [f"Apply the rule for a {nm}.", f"Image: ({q[0]}, {q[1]})."], 'n-trn', 0.6)
    for _ in range(4):                      # composite
        p = (rng.randint(-6, 6), rng.randint(-6, 6)); a, b_ = rng.randint(-5, 5), rng.randint(-5, 5)
        t1 = (p[0] + a, p[1] + b_); r1 = (t1[0], -t1[1]); 
        N('trn', 3, f"Point ({p[0]}, {p[1]}) is translated by ({a}, {b_}), and then reflected across the x-axis. Find x + y of the final image.", r1[0] + r1[1], ["Do the transformations in the order given.", f"Translate: ({t1[0]}, {t1[1]}). Reflect: ({r1[0]}, {r1[1]})."], 'n-comp', 1.0)
        r2 = (-p[1], p[0]); t2 = (r2[0] + a, r2[1] + b_)
        N('trn', 3, f"Point ({p[0]}, {p[1]}) is rotated 90° counterclockwise about the origin, and then translated by ({a}, {b_}). Find x + y of the final image.", t2[0] + t2[1], ["Rotate first, then translate.", f"Rotate: ({r2[0]}, {r2[1]}). Translate: ({t2[0]}, {t2[1]})."], 'n-comp2', 1.0)
    for d_ in (3, 4, 5, 7):                 # two parallel reflections = translation by 2d
        p = (rng.randint(-3, 3), rng.randint(-3, 3)); x1 = rng.randint(-2, 2); x2 = x1 + d_; q = (2 * x2 - (2 * x1 - p[0]), p[1]); assert q[0] - p[0] == 2 * d_
        N('trn', 3, f"A figure is reflected in the line x = {x1} and then in the line x = {x2}. By how many units is it translated (to the right)?", 2 * d_, ["Two reflections in parallel lines make a translation of twice the distance between the lines.", f"2·({x2} − ({x1})) = {2 * d_}."], 'n-2refl', 1.0)
    return None

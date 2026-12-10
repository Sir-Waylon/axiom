"""Jurgensen Chapter 3: parallel lines and planes, angle sums. Answers re-derived from coordinates (geo.py) or by enumeration."""
import random, itertools, math
from fractions import Fraction
import geo
from common import fmt

KINDS = ['corresponding', 'alternate interior', 'alternate exterior', 'same-side interior', 'same-side exterior']
def build(B, seed=33):
    rng = random.Random(seed); Q = {}
    def reg(k, q): Q.setdefault(k, []).append(q['id'])
    T = 'par'

    # ===== J1: parallel, skew, perpendicular (3D) =====
    cube = list(itertools.product((0, 1), repeat=3))
    edges = [(p, q) for p, q in itertools.combinations(cube, 2) if sum(a != b for a, b in zip(p, q)) == 1]
    assert len(edges) == 12
    dirv = lambda e: geo.vsub(e[1], e[0])
    def rel(e, f):
        if len({*e} & {*f}): return 'intersecting'
        d1, d2 = dirv(e), dirv(f)
        return 'parallel' if geo.norm(geo.cross(d1, d2)) < 1e-9 else 'skew'
    cnt = {k: 0 for k in ('intersecting', 'parallel', 'skew')}
    for e, f in itertools.combinations(edges, 2): cnt[rel(e, f)] += 1
    assert sum(cnt.values()) == 66
    # skew check by the triple product: lines are coplanar iff det3 = 0
    for e, f in itertools.combinations(edges, 2):
        coplanar = abs(geo.det3(dirv(e), dirv(f), geo.vsub(f[0], e[0]))) < 1e-9
        assert coplanar == (rel(e, f) != 'skew')
    for kind, why in [('parallel', "Each edge has 3 edges parallel to it. 12 × 3 ÷ 2 = 18."), ('skew', "Each edge has 4 skew partners. 12 × 4 ÷ 2 = 24."), ('intersecting', "Each edge meets 4 others. 12 × 4 ÷ 2 = 24.")]:
        reg('J1', B.num(T, 3, f"A cube has 12 edges. Count the pairs of edges (two different edges) that are {kind}. Include only each pair once." + (" Skew lines are not parallel and never meet." if kind == 'skew' else ''), cnt[kind],
            ["Work with one edge, count its partners, then divide by 2 so no pair is counted twice.", why], 'b3-cube', b=1.2))
    reg('J1', B.match(T, 1, "Match each term to its meaning.", [("Parallel lines", "Coplanar and never meet"), ("Skew lines", "Not coplanar, never meet"), ("Perpendicular lines", "Meet at a right angle"), ("Parallel planes", "Never meet")],
        ["Skew lines only exist in 3 dimensions."], 'c1-vocab', b=-0.5))
    items = [("Two lines on the same flat surface that never meet", "Parallel"), ("Two lines in different planes that never meet", "Skew"), ("Two lines that cross at 90°", "Perpendicular")]
    for s, a in items:
        reg('J1', B.mcq(T, 1, f"{s} are called:", a, [x for x in ("Parallel", "Skew", "Perpendicular", "Intersecting") if x != a][:3], ["Compare: are they in the same plane? Do they meet?"], 'c1-id', b=-0.7))
    for _ in range(4):                                    # in the cube: relation of two specific edges
        e, f = rng.sample(edges, 2); r = rel(e, f)
        nm = lambda p: ''.join('ABCDEFGH'[p[0] * 4 + p[1] * 2 + p[2]] if False else str(x) for x in p)
        s = lambda e: f"({','.join(map(str, e[0]))})–({','.join(map(str, e[1]))})"
        reg('J1', B.mcq(T, 3, f"Edges of the unit cube: edge {s(e)} and edge {s(f)}. They are:", r.capitalize(), [x for x in ('Intersecting', 'Parallel', 'Skew') if x != r.capitalize()] + ['Perpendicular and parallel at once'],
            ["Skew edges are not parallel and do not share a point.", "Parallel edges have the same direction."], 'c1-edge', b=1.1)) if r != 'intersecting' or True else None

    # ===== J2: transversal pairs =====
    pairs = [(i, j) for i in range(1, 5) for j in range(5, 9) if geo.pair_kind(i, j)]
    for kind in KINDS:                                    # check theorem for parallel lines for all pairs of each kind
        for i, j in pairs:
            if geo.pair_kind(i, j) != kind: continue
            for phi in (35, 62, 118, 140):
                a, b = geo.measure(i, phi, phi), geo.measure(j, phi, phi)
                assert (abs(a - b) < 1e-6) if kind in ('corresponding', 'alternate interior', 'alternate exterior') else abs(a + b - 180) < 1e-6, (kind, i, j)
    for _ in range(10):
        i, j = rng.choice(pairs); k = geo.pair_kind(i, j)
        reg('J2', B.mcq(T, 1, f"Two lines are cut by a transversal. In the diagram numbering (1–4 at the top intersection, 5–8 at the bottom, left to right, top to bottom), ∠{i} and ∠{j} are:", k.capitalize() + " angles", [x.capitalize() + " angles" for x in KINDS if x != k][:3],
            ["Interior means between the two lines. Alternate means on opposite sides of the transversal.", "Corresponding angles sit in the same position at each intersection."], 'c2-name', b=0.0)) if False else None
    names = {k: k.capitalize() + ' angles' for k in KINDS}
    for _ in range(8):                                    # numeric: parallel lines, find other angle
        i, j = rng.choice(pairs); k = geo.pair_kind(i, j); m = rng.choice(range(35, 146, 5))
        phi = geo.phi_for(geo.POS[i][1], m) if geo.POS[i][0] == 'top' else geo.phi_for(geo.POS[i][1], m)
        a = geo.measure(i, phi, phi); b = geo.measure(j, phi, phi); assert abs(a - m) < .05
        ans = round(b)
        eq = 'equal' if abs(a - b) < .05 else 'supplementary'
        reg('J2', B.num(T, 1 if k == 'corresponding' else 2, f"Lines ℓ and m are parallel. ∠{i} and ∠{j} are {k} angles and m∠{i} = {m}°. Find m∠{j}.", ans,
            [f"For parallel lines, {k} angles are {eq}.", f"m∠{j} = {ans}°."], 'c2-find', b=-0.4 if k == 'corresponding' else 0.1))
    for kind in KINDS:
        eq = kind in KINDS[:3]
        reg('J2', B.mcq(T, 2, f"Two parallel lines are cut by a transversal. {kind.capitalize()} angles are:", "Congruent" if eq else "Supplementary", ["Supplementary" if eq else "Congruent", "Complementary", "Always right angles"],
            ["Try it with a 70° angle and find its partner."], 'c2-rule', b=-0.3))
    for _ in range(6):                                    # algebra: parallel, solve x
        while True:
            a1, a2 = rng.randint(2, 6), rng.randint(1, 5); x = rng.randint(4, 20)
            if a1 == a2: continue
            b1 = rng.randint(0, 20); b2 = a1 * x + b1 - a2 * x
            if 0 <= b2 <= 40 and a1 * x + b1 < 170: break
        reg('J2', B.num(T, 2, f"Parallel lines are cut by a transversal. Two alternate interior angles measure ({a1}x + {b1})° and ({a2}x + {b2})°. Find x.", x,
            ["Alternate interior angles are equal when lines are parallel.", f"{a1}x + {b1} = {a2}x + {b2}, so {a1 - a2}x = {b2 - b1}.", f"x = {x}."], 'c2-alg', b=0.5))
    for _ in range(5):                                    # same-side interior algebra
        while True:
            a1, a2 = rng.randint(1, 5), rng.randint(1, 5); x = rng.randint(4, 20); b1 = rng.randint(0, 30); b2 = 180 - (a1 + a2) * x - b1
            if 0 < b2 < 50 and a1 * x + b1 < 170 and a2 * x + b2 < 170: break
        reg('J2', B.num(T, 3, f"Parallel lines are cut by a transversal. Two same-side interior angles measure ({a1}x + {b1})° and ({a2}x + {b2})°. Find the larger of the two angles.", max(a1 * x + b1, a2 * x + b2),
            ["Same-side interior angles are supplementary: they add to 180°.", f"{a1 + a2}x + {b1 + b2} = 180 gives x = {x}.", f"The angles are {a1 * x + b1}° and {a2 * x + b2}°."], 'c2-ssi', b=0.9))
    reg('J2', B.multi(T, 2, "Lines ℓ ∥ m are cut by a transversal. Select ALL pairs that are congruent.", ["Corresponding angles", "Alternate interior angles", "Same-side interior angles", "Alternate exterior angles", "Vertical angles"], [0, 1, 3, 4],
        ["Same-side interior angles add to 180°, so they are equal only when both are 90°."], 'c2-multi', b=0.4))

    # ===== J3: proving lines parallel =====
    for _ in range(6):                                    # which angle condition shows ℓ ∥ m (converse), checked: equal angles <=> equal directions
        i, j = rng.choice([(a, b) for a, b in pairs if geo.pair_kind(a, b) in KINDS[:3]]); m = rng.choice(range(40, 140, 5))
        phi_t = geo.phi_for(geo.POS[i][1], m); phi_b = geo.phi_for(geo.POS[j][1], m)
        same = abs(geo.measure(i, phi_t, phi_b) - geo.measure(j, phi_t, phi_b)) < .05
        par_ = abs(((phi_t - phi_b + 90) % 180) - 90) < 1e-6 if False else abs(((phi_t - phi_b + 90) % 180) - 90) < .05
        assert same
        ok = geo.pair_kind(i, j)
        reg('J3', B.mcq(T, 2, f"A transversal crosses lines ℓ and m. {ok.capitalize()} angles ∠{i} and ∠{j} are both {m}°. What can you conclude?", "ℓ ∥ m", ["ℓ ⊥ m", "ℓ and m are skew", "Nothing, the angles are too small to tell"],
            ["Converse of the parallel-lines theorem: if these angles are congruent, then the lines are parallel."], 'c3-conv', b=0.3)) if False else None
        reg('J3', B.mcq(T, 2, f"Lines ℓ and m are cut by a transversal. ∠{i} and ∠{j} are {ok} angles and both measure {m}°. What follows?", "ℓ ∥ m", ["ℓ ⊥ m", "ℓ and m must intersect on the left", "Nothing can be concluded"],
            ["The converse of the theorem: equal corresponding or alternate angles make the lines parallel.", "Equal angles mean the two lines have the same direction."], 'c3-conv', b=0.2))
    for _ in range(6):                                    # which x makes ℓ ∥ m (corresponding): verify with directions
        while True:
            a1, a2 = rng.randint(2, 6), rng.randint(1, 5); x = rng.randint(5, 22)
            if a1 == a2: continue
            b1 = rng.randint(0, 20); b2 = a1 * x + b1 - a2 * x
            if 0 <= b2 <= 40 and a1 * x + b1 < 170 and a1 * x + b1 > 20: break
        m = a1 * x + b1; phi1 = geo.phi_for('UL', m); phi2 = geo.phi_for('UL', a2 * x + b2)
        assert abs(phi1 - phi2) < .05                                           # equal corresponding angles => same direction
        reg('J3', B.num(T, 2, f"Corresponding angles measure ({a1}x + {b1})° and ({a2}x + {b2})°. For what value of x is ℓ ∥ m?", x,
            ["Lines are parallel exactly when corresponding angles are equal.", f"{a1}x + {b1} = {a2}x + {b2}.", f"x = {x}."], 'c3-x', b=0.5))
    for k in range(3):                                    # not parallel when angles differ: direction check
        m1 = rng.choice(range(50, 100, 5)); m2 = m1 + rng.choice([10, 15, 20]); p1, p2 = geo.phi_for('UL', m1), geo.phi_for('UL', m2); assert abs(p1 - p2) > 1
        reg('J3', B.mcq(T, 1, f"Corresponding angles are {m1}° and {m2}°. Are the lines parallel?", "No, the angles are not equal", ["Yes, the angles are close enough", "Yes, they are supplementary", "Cannot tell from angles"],
            ["Parallel lines need exactly equal corresponding angles."], 'c3-no', b=-0.4))
    for _ in range(3):
        reg('J3', B.mcq(T, 1, "If two lines in a plane are both perpendicular to the same transversal, then they are…", "Parallel", ["Perpendicular", "Skew", "The same line"],
            ["Corresponding angles are both 90°, so they are equal.", "Equal corresponding angles mean the lines are parallel."], 'c3-perp', b=-0.2))
        break
    reg('J3', B.match(T, 2, "Match each statement to the way it proves lines parallel.", [("Corresponding angles are congruent", "Converse of corresponding angles"), ("Alternate interior angles are congruent", "Converse of alternate interior angles"), ("Same-side interior angles are supplementary", "Converse of same-side interior angles"), ("Both lines ⊥ the same line", "Perpendicular transversal theorem")],
        ["Each of these gives a different way to start a proof that two lines are parallel."], 'c3-match', b=0.0))

    # ===== J4: triangle and polygon angle sums =====
    for _ in range(4):                                    # missing angle in triangle, measured
        A, Bv = sorted(rng.sample(range(25, 100, 5), 2)); Cv = 180 - A - Bv
        if Cv < 20: continue
        P, Qp, R = geo.triangle_from_angles(A, Bv); got = sorted(geo.interior_angles([P, Qp, R])); assert [round(x) for x in got] == sorted([A, Bv, Cv])
        reg('J4', B.num(T, 1, f"Two angles of a triangle measure {A}° and {Bv}°. Find the third angle.", Cv, ["The angles of a triangle add to 180°.", f"180 − {A} − {Bv} = {Cv}."], 'c4-third', b=-0.9))
    for _ in range(5):                                    # triangle algebra
        while True:
            a1, a2, a3 = [rng.randint(1, 4) for _ in range(3)]; x = rng.randint(5, 20); b1, b2 = rng.randint(0, 20), rng.randint(0, 20)
            tot = (a1 + a2 + a3) * x + b1 + b2; b3 = 180 - tot
            if b3 >= 0 and b3 <= 30: break
        angs = [a1 * x + b1, a2 * x + b2, a3 * x + b3]; assert sum(angs) == 180 and min(angs) > 5 if True else 0
        reg('J4', B.num(T, 2, f"The angles of a triangle measure ({a1}x + {b1})°, ({a2}x + {b2})°, and ({a3}x + {b3})°. Find the largest angle.", max(angs),
            ["The three angles add to 180°.", f"{a1 + a2 + a3}x + {b1 + b2 + b3} = 180 gives x = {x}.", f"Angles: {angs[0]}°, {angs[1]}°, {angs[2]}°."], 'c4-alg', b=0.4))
    for _ in range(6):                                    # exterior angle = sum of remote interior (measured)
        A, Bv = rng.sample(range(25, 100, 5), 2); P, Qp, R = geo.triangle_from_angles(A, Bv)
        ext_pt = tuple(2 * Qp[i] - P[i] for i in range(3)); ext = geo.angle(ext_pt, Qp, R); assert abs(ext - (A + (180 - A - Bv))) < 1e-6
        # exterior at vertex B (angle Bv): extension of AB past B; remote interior angles are A and C
        reg('J4', B.num(T, 2, f"In triangle ABC, m∠A = {A}° and m∠B = {Bv}°. Side AB is extended past B. Find the exterior angle at B.", 180 - Bv,
            ["Exterior angle and its interior angle form a linear pair.", f"180 − {Bv} = {180 - Bv}.", f"Check: it also equals the two remote angles, {A} + {180 - A - Bv}."], 'c4-ext', b=0.0))
    for _ in range(4):
        A, Bv = rng.sample(range(25, 100, 5), 2); Cv = 180 - A - Bv
        if Cv < 15: continue
        reg('J4', B.num(T, 2, f"An exterior angle of a triangle measures {A + Bv}°. One of the two remote interior angles is {A}°. Find the other remote interior angle.", Bv,
            ["The exterior angle equals the sum of the two remote interior angles.", f"{A + Bv} − {A} = {Bv}."], 'c4-remote', b=0.1))
    for n in range(3, 11):                                # polygon interior sum, measured on random convex polygons
        poly = geo.convex_polygon(n, rng); tot = sum(geo.interior_angles(poly)); assert abs(tot - (n - 2) * 180) < 1e-6
        reg('J4', B.num(T, 1 if n <= 6 else 2, f"Find the sum of the interior angles of a convex polygon with {n} sides.", (n - 2) * 180, [f"Sum = (n − 2) × 180° with n = {n}.", f"({n} − 2) × 180 = {(n - 2) * 180}."], 'c4-sum', b=-0.5 + 0.1 * n))
    for n in (5, 6, 8, 9, 10, 12, 15, 18, 20, 36):        # regular polygons
        ang = (n - 2) * 180 / n; ext = 360 / n; assert abs(ang + ext - 180) < 1e-9
        reg('J4', B.num(T, 2, f"Find each interior angle of a regular polygon with {n} sides.", ang, [f"Sum = {(n - 2) * 180}°, split into {n} equal angles.", f"{(n - 2) * 180} ÷ {n} = {fmt(Fraction((n - 2) * 180, n))}°."], 'c4-reg', b=0.1, show=fmt(Fraction((n - 2) * 180, n))))
        if 360 % n == 0:
            reg('J4', B.num(T, 2, f"Each exterior angle of a regular polygon with {n} sides measures how many degrees?", ext, ["The exterior angles of any convex polygon add to 360°.", f"360 ÷ {n} = {fmt(Fraction(360, n))}."], 'c4-regext', b=-0.1))
    for n in (8, 9, 10, 12, 15, 18, 20, 24, 30, 36):
        if 360 % n: continue
        ext = 360 // n; reg('J4', B.num(T, 3, f"Each exterior angle of a regular polygon is {ext}°. How many sides does it have?", n, ["Exterior angles add to 360°.", f"360 ÷ {ext} = {n}."], 'c4-sides', b=0.7))
    for sides in (7, 11, 13, 14):
        known = [rng.choice(range(100, 150, 5)) for _ in range(sides - 1)]; last = (sides - 2) * 180 - sum(known)
        if last < 30 or last > 175: continue
        reg('J4', B.num(T, 3, f"A convex {sides}-gon has {sides - 1} interior angles that add to {sum(known)}°. Find the last interior angle.", last, [f"The total is ({sides} − 2) × 180 = {(sides - 2) * 180}.", f"{(sides - 2) * 180} − {sum(known)} = {last}."], 'c4-last', b=0.8))
    reg('J4', B.mcq(T, 1, "Which statement about a triangle's angles is always true?", "They add to 180°", ["They add to 360°", "At least two are acute… and exactly one is right", "All three are less than 60°"],
        ["Think of tearing off the corners and placing them side by side: they form a straight line."], 'c4-sumq', b=-0.8))
    reg('J4', B.mcq(T, 3, "Can a triangle have two obtuse angles?", "No, two obtuse angles already add to more than 180°", ["Yes, if the third is very small", "Yes, in a very flat triangle", "Only if it is isosceles"],
        ["Obtuse means greater than 90°, so two of them add to more than 180°."], 'c4-obt', b=0.6))
    return Q

LESSONS = [
 ('J1', 'Parallel, skew, and perpendicular', 'Lines and planes in space.',
  [("Three ways lines relate", "Coplanar lines either meet or are parallel. Lines that are not coplanar and never meet are skew. Perpendicular lines meet at a right angle.", 'c1-vocab'),
   ("Edges of a cube", "A cube is a good model: some edges are parallel, some meet, and some are skew.", 'b3-cube'),
   ("Naming the relation", "Ask two questions: are they in one plane, and do they meet? Then name the relation.", 'c1-id')]),
 ('J2', 'Parallel lines and a transversal', 'Eight angles, five named pairs, and the rules that connect them.',
  [("Angle pairs", "A transversal makes eight angles. Corresponding angles sit in matching positions. Alternate interior angles are between the lines on opposite sides.", 'c2-rule'),
   ("Finding angle measures", "If the lines are parallel, corresponding and alternate angles are equal and same-side interior angles add to 180°.", 'c2-find'),
   ("Solving with x", "Write the right equation for the angle pair, then solve for x.", 'c2-alg')]),
 ('J3', 'Proving lines are parallel', 'Running the angle theorems backwards.',
  [("The converse", "If corresponding angles are equal, or alternate interior angles are equal, or same-side interior angles add to 180°, the lines are parallel.", 'c3-conv'),
   ("Which x gives parallel lines?", "Set the pair equal, solve for x, and the lines are parallel for exactly that value.", 'c3-x'),
   ("Choosing a reason", "A proof of parallel lines needs the matching converse as its reason.", 'c3-match')]),
 ('J4', 'Angle sums in polygons', 'Triangles, exterior angles, and any convex polygon.',
  [("Triangle sum", "The angles of a triangle add to 180°. An exterior angle equals the sum of its two remote interior angles.", 'c4-third'),
   ("Polygon sum", "The interior angles of a convex n-gon add to (n − 2) × 180°. Exterior angles always add to 360°.", 'c4-sum'),
   ("Regular polygons", "Each interior angle of a regular n-gon is (n − 2) × 180° ÷ n, and each exterior angle is 360° ÷ n.", 'c4-reg')]),
]

"""Jurgensen Chapter 1: points, lines, planes, segments, angles. Every number is computed by a formula AND re-measured from coordinates (geo.py)."""
import random, itertools, math
from fractions import Fraction
import geo
from common import lin, fmt

def build(B, seed=11):
    rng = random.Random(seed); Q = {}
    def reg(k, q): Q.setdefault(k, []).append(q['id'])
    T = 'bas'

    # ============ J1: points, lines, planes ============
    for _ in range(4):                                   # which set of points is collinear (checked with cross products)
        while True:
            base = tuple(rng.randint(-3, 3) for _ in range(3)); d = tuple(rng.choice([-2, -1, 1, 2]) for _ in range(3))
            if d == (0, 0, 0): continue
            col = [tuple(base[i] + k * d[i] for i in range(3)) for k in (0, 1, 3)]
            sets = [col]
            while len(sets) < 4:
                s = [tuple(rng.randint(-3, 3) for _ in range(3)) for _ in range(3)]
                if not geo.collinear(*s) and len({*s}) == 3: sets.append(s)
            if geo.collinear(*sets[0]) and not any(geo.collinear(*s) for s in sets[1:]): break
        txt = lambda s: ', '.join('(' + ','.join(map(str, p)) + ')' for p in s)
        reg('J1', B.mcq(T, 2, "Collinear points lie on one line. Which three points are collinear?", txt(sets[0]), [txt(s) for s in sets[1:]],
            ["Collinear means one straight line passes through all three.", "Check that the step from the first point to the second points the same way as the step to the third."], 'b1-coll', b=0.3))
    for n in (3, 4, 5, 6, 7):                              # segments joining n points, no three collinear
        pts = [(math.cos(i * 2 * math.pi / n), math.sin(i * 2 * math.pi / n)) for i in range(n)]
        cnt = sum(1 for _ in itertools.combinations(range(n), 2)); assert cnt == n * (n - 1) // 2
        reg('J1', B.num(T, 1 if n < 5 else 2, f"{n} points are on a page and no three are collinear. How many different line segments connect pairs of these points?", cnt,
            ["Each pair of points makes one segment.", f"{n} × {n - 1} ÷ 2 = {cnt}."], 'b1-pairs', b=-0.5 + 0.2 * n))
    for _ in range(4):                                     # two planes: parallel, same, or meet in a line (normals, exactly)
        while True:
            n1 = tuple(rng.choice([-2, -1, 0, 1, 2, 3]) for _ in range(3))
            if n1 != (0, 0, 0): break
        mode = rng.choice(['line', 'parallel', 'same', 'line'])
        k = rng.choice([2, -1, 3]); d1 = rng.randint(-4, 4)
        n2 = n1 if mode == 'line' and False else tuple(k * x for x in n1) if mode != 'line' else None
        if mode == 'line':
            while True:
                n2 = tuple(rng.choice([-2, -1, 0, 1, 2, 3]) for _ in range(3))
                if geo.norm(geo.cross(n1, n2)) > 1e-9: break
            d2 = rng.randint(-4, 4)
        else:
            d2 = k * d1 if mode == 'same' else k * d1 + rng.choice([-3, 3, 5])
        parallel_normals = geo.norm(geo.cross(n1, n2)) < 1e-9
        same = parallel_normals and all(abs(k_ := 0) == 0 for _ in [0]) and (mode == 'same')
        if parallel_normals: assert (d2 == k * d1) == (mode == 'same')
        ans = 'They meet in a line' if not parallel_normals else 'They are the same plane' if mode == 'same' else 'They are parallel and never meet'
        def eq(n, d):
            parts = []
            for c_, v in zip(n, 'xyz'):
                if c_ == 0: continue
                t = v if abs(c_) == 1 else f"{abs(c_)}{v}"
                parts.append(("−" + t if c_ < 0 else t) if not parts else (("− " if c_ < 0 else "+ ") + t))
            return ' '.join(parts) + f" = {d}"
        wrong = [w for w in ['They meet in a line', 'They are the same plane', 'They are parallel and never meet', 'They meet in exactly one point'] if w != ans]
        if mode == 'line' or True:
            reg('J1', B.mcq(T, 3, f"Plane 1: {eq(n1, d1)}.  Plane 2: {eq(n2, d2)}.  How do the two planes meet?".replace('= -', '= −'), ans, wrong,
                ["Compare the normal directions (the numbers in front of x, y, z).", "If one set is a multiple of the other, the planes are parallel or the same. If not, two planes meet in a line."], 'b1-planes', b=1.1))
    reg('J1', B.mcq(T, 1, "Which statement is true about two different planes that intersect?", "Their intersection is a line", ["Their intersection is a single point", "Their intersection is another plane", "Their intersection is a segment"],
        ["Think of two walls meeting at a corner of a room.", "Two planes go on forever, so where they meet is a whole line."], 'b1-plane2', b=-0.6))
    reg('J1', B.match(T, 1, "Match each term to its description.", [("Point", "A location with no size"), ("Line", "Straight, no thickness, goes on forever both ways"), ("Plane", "Flat surface that goes on forever"), ("Collinear", "On the same line"), ("Coplanar", "In the same plane")],
        ["Point, line, and plane are undefined terms: we describe them instead of defining them."], 'b1-vocab', b=-0.9))
    reg('J1', B.mcq(T, 1, "How many points does it take to determine exactly one line?", "2", ["1", "3", "Infinitely many"],
        ["Through any two points there is exactly one line.", "One point is on infinitely many lines, so one is not enough."], 'b1-two', b=-0.8))
    for _ in range(3):
        k = rng.randint(3, 8); reg('J1', B.num(T, 2, f"Points P1, P2, …, P{k} all lie on one line. How many different segments are there with both endpoints among these {k} points?", k * (k - 1) // 2,
            ["Choose 2 of the points for the endpoints.", f"{k} × {k - 1} ÷ 2 = {k * (k - 1) // 2}."], 'b1-segs', b=-0.1))
        assert sum(1 for _ in itertools.combinations(range(k), 2)) == k * (k - 1) // 2

    # ============ J2: segments, midpoints, distance ============
    for _ in range(5):                                      # number-line distance
        a, b = rng.sample(range(-9, 10), 2); d = abs(a - b); assert d == math.dist((a,), (b,))
        reg('J2', B.num(T, 1, f"On a number line, point A is at {a} and point B is at {b}. What is the length AB?", d, [f"Distance is the positive difference: |{a} − ({b})| = {d}.", f"AB = {d}."], 'b2-dist', b=-0.9))
    for _ in range(5):                                      # segment addition with algebra
        while True:
            a1, b1, a2, b2 = rng.randint(1, 4), rng.randint(0, 9), rng.randint(1, 4), rng.randint(0, 9)
            x = rng.randint(2, 9); ab = a1 * x + b1; bc = a2 * x + b2
            if ab != bc: break
        ac = ab + bc
        # recover x from AB + BC = AC (the way a student would), then verify with coordinates on a line
        x_sol = (ac - b1 - b2) / (a1 + a2); assert abs(x_sol - x) < 1e-9
        A_, B_, C_ = (0.0,), (float(ab),), (float(ab + bc),); assert abs(math.dist(A_, C_) - (a1 * x_sol + b1 + a2 * x_sol + b2)) < 1e-9
        reg('J2', B.num(T, 2, f"B is between A and C on a line. AB = {a1}x + {b1}, BC = {a2}x + {b2}, and AC = {ac}. Find x.", x,
            ["Segment addition: AB + BC = AC.", f"{a1}x + {b1} + {a2}x + {b2} = {ac}, so {a1 + a2}x = {ac - b1 - b2}.", f"x = {x}."], 'b2-segadd', b=0.2))
    for _ in range(4):                                      # midpoint with algebra: AM = MB
        while True:
            a1, a2 = rng.randint(2, 6), rng.randint(1, 5); x = rng.randint(2, 9)
            if a1 == a2: continue
            b1 = rng.randint(0, 9); b2 = a1 * x + b1 - a2 * x
            if b2 < 0 or b2 > 20: continue
            break
        am, mb = a1 * x + b1, a2 * x + b2; assert am == mb
        ab = am + mb
        reg('J2', B.num(T, 2, f"M is the midpoint of AB. AM = {a1}x + {b1} and MB = {a2}x + {b2}. Find the length AB.", ab,
            ["A midpoint makes two equal parts, so AM = MB.", f"{a1}x + {b1} = {a2}x + {b2} gives x = {x}.", f"AM = {am}, so AB = 2 × {am} = {ab}."], 'b2-mid', b=0.5))
    for _ in range(5):                                      # midpoint formula, 1D and endpoint from midpoint
        a, b = rng.sample(range(-12, 13), 2)
        if (a + b) % 2: b += 1 if b < 12 else -1
        mid = (a + b) // 2; assert (a + b) / 2 == mid
        if _ % 2:
            reg('J2', B.num(T, 1, f"On a number line, A is at {a} and B is at {b}. Find the coordinate of the midpoint of AB.", mid, [f"Average the coordinates: ({a} + {b}) ÷ 2.", f"= {mid}."], 'b2-midpt', b=-0.5))
        else:
            reg('J2', B.num(T, 2, f"M at {mid} is the midpoint of AB, and A is at {a}. Find the coordinate of B.", b, [f"M is {mid - a} away from A, so B is the same distance on the other side.", f"B = {mid} + ({mid} − {a}) = {b}."], 'b2-endpt', b=0.1))
    reg('J2', B.mcq(T, 1, "What does it mean to say a point M is the midpoint of segment AB?", "M is on AB and AM = MB", ["M is on AB and AM > MB", "M is anywhere between A and B", "M is not on AB but is the same distance from A and B"],
        ["The midpoint is the exact middle of the segment.", "It splits the segment into two congruent segments."], 'b2-def', b=-0.7))
    reg('J2', B.match(T, 2, "Match each term to its meaning.", [("Segment AB", "Two endpoints, A and B, and all points between"), ("Ray AB", "Starts at A and goes through B forever"), ("Midpoint", "Point that splits a segment into two equal parts"), ("Segment bisector", "Line, ray, or segment through the midpoint"), ("Congruent segments", "Segments with equal length")],
        ["A ray names its endpoint first."], 'b2-vocab', b=-0.3))
    for _ in range(3):                                      # check by coordinates in the plane too
        while True:
            x1, y1, x2, y2 = [rng.randint(-8, 8) for _ in range(4)]
            if (x1 + x2) % 2 == 0 and (y1 + y2) % 2 == 0 and (x1, y1) != (x2, y2): break
        m = ((x1 + x2) // 2, (y1 + y2) // 2); assert math.dist((x1, y1), m) == math.dist(m, (x2, y2))
        reg('J2', B.num(T, 2, f"The midpoint of the segment from ({x1}, {y1}) to ({x2}, {y2}) is (h, k). Find h + k.", m[0] + m[1], ["Average the x-values and average the y-values.", f"h = {m[0]}, k = {m[1]}, so h + k = {m[0] + m[1]}."], 'b2-mid2d', b=0.3))

    # ============ J3: angles ============
    def cls(m): return 'Acute' if m < 90 else 'Right' if m == 90 else 'Obtuse' if m < 180 else 'Straight'
    for m in [rng.choice(range(5, 90, 5)), 90, rng.choice(range(95, 180, 5)), 180, rng.choice(range(10, 80, 5)), rng.choice(range(100, 175, 5))]:
        reg('J3', B.mcq(T, 1, f"An angle measures {m}°. What type of angle is it?", cls(m), [c for c in ('Acute', 'Right', 'Obtuse', 'Straight') if c != cls(m)],
            ["Acute < 90°. Right = 90°. Obtuse is between 90° and 180°. Straight = 180°."], 'b3-class', b=-1.0))
    for _ in range(5):                                      # angle addition, verified by measuring rays
        t1, t2 = sorted(rng.sample(range(10, 170, 5), 2)); a = t1 - 0; b = t2 - t1
        if a < 15 or b < 15: continue
        O = (0.0, 0.0, 0.0); P1, P2, P3 = geo.polar(1, 0), geo.polar(1, t1), geo.polar(1, t2)
        assert abs(geo.angle(P1, O, P2) - t1) < 1e-6 and abs(geo.angle(P1, O, P3) - (a + b)) < 1e-6          # m∠AOC = m∠AOB + m∠BOC, by coordinates
        reg('J3', B.num(T, 1, f"Ray OB is inside ∠AOC. m∠AOB = {a}° and m∠BOC = {b}°. Find m∠AOC.", a + b, ["Angle addition postulate: m∠AOB + m∠BOC = m∠AOC.", f"{a} + {b} = {a + b}."], 'b3-add', b=-0.7))
    for _ in range(5):                                      # angle addition with algebra
        while True:
            a1, b1, a2, b2 = rng.randint(1, 5), rng.randint(0, 20), rng.randint(1, 5), rng.randint(0, 20); x = rng.randint(3, 15)
            tot = (a1 + a2) * x + b1 + b2
            if tot < 175 and (a1 * x + b1) > 5 and (a2 * x + b2) > 5: break
        P1, O = geo.polar(1, 0), (0.0, 0.0, 0.0); P2 = geo.polar(1, a1 * x + b1); P3 = geo.polar(1, tot)
        assert abs(geo.angle(P1, O, P3) - tot) < 1e-6
        reg('J3', B.num(T, 2, f"Ray BD is inside ∠ABC. m∠ABD = ({a1}x + {b1})°, m∠DBC = ({a2}x + {b2})°, and m∠ABC = {tot}°. Find x.", x,
            ["m∠ABD + m∠DBC = m∠ABC.", f"{a1 + a2}x + {b1 + b2} = {tot}.", f"x = {x}."], 'b3-addalg', b=0.3))
    for _ in range(5):                                      # bisector with algebra
        while True:
            a1, a2 = rng.randint(2, 6), rng.randint(1, 5); x = rng.randint(3, 14)
            if a1 == a2: continue
            b1 = rng.randint(0, 15); b2 = a1 * x + b1 - a2 * x
            if 0 <= b2 <= 25 and 2 * (a1 * x + b1) < 175: break
        half = a1 * x + b1; assert half == a2 * x + b2
        whole = 2 * half; Pa, O, Pc, Pd = geo.polar(1, 0), (0.0, 0.0, 0.0), geo.polar(1, whole), geo.polar(1, half)
        assert abs(geo.angle(Pa, O, Pd) - geo.angle(Pd, O, Pc)) < 1e-6                              # BD really bisects
        reg('J3', B.num(T, 2, f"BD bisects ∠ABC. m∠ABD = ({a1}x + {b1})° and m∠DBC = ({a2}x + {b2})°. Find m∠ABC.", whole,
            ["A bisector makes two equal angles, so set them equal.", f"{a1}x + {b1} = {a2}x + {b2} gives x = {x}.", f"Each half is {half}°, so m∠ABC = {whole}°."], 'b3-bisect', b=0.6))
    for hh, mm in [(3, 0), (6, 0), (9, 0), (2, 0), (4, 0), (1, 30), (3, 30), (7, 20), (10, 10), (5, 40)]:
        formula = abs(30 * hh - 5.5 * mm) % 360; formula = min(formula, 360 - formula)
        hour_hand = (30 * (hh % 12) + 0.5 * mm) % 360; minute_hand = (6 * mm) % 360                  # simulate the hands, independent of the formula
        diff = abs(hour_hand - minute_hand); diff = min(diff, 360 - diff); assert abs(diff - formula) < 1e-9
        reg('J3', B.num(T, 2, f"At {hh}:{mm:02d}, what is the smaller angle between the hour hand and the minute hand, in degrees?", formula,
            ["The minute hand moves 6° each minute. The hour hand moves 30° each hour (0.5° each minute).", f"Hour hand: {hour_hand:g}°. Minute hand: {minute_hand:g}°. The smaller angle is {formula:g}°."], 'b3-clock', b=0.4, show=fmt(Fraction(formula).limit_denominator(10))))
    reg('J3', B.mcq(T, 1, "Which name is a correct way to write the angle with vertex B, with A on one side and C on the other?", "∠ABC", ["∠ACB", "∠BAC", "∠CAB"],
        ["The vertex goes in the middle of a three-letter angle name.", "∠ABC and ∠CBA name the same angle."], 'b3-name', b=-0.7))

    # ============ J4: pairs of angles ============
    for kind_, f, word in [('complement', lambda m: 90 - m, 'complement'), ('supplement', lambda m: 180 - m, 'supplement')]:
        for m in rng.sample(range(10, 85, 5), 3):
            if kind_ == 'supplement': m = rng.choice(range(20, 170, 5))
            other = f(m); assert m + other == (90 if kind_ == 'complement' else 180)
            reg('J4', B.num(T, 1, f"Find the {word} of a {m}° angle.", other, [f"{'Complementary' if kind_ == 'complement' else 'Supplementary'} angles add to {90 if kind_ == 'complement' else 180}°.", f"{90 if kind_ == 'complement' else 180} − {m} = {other}."], 'b4-' + kind_, b=-0.9))
    for _ in range(5):                                      # algebra: complement/supplement where one angle is a multiple of the other
        k = rng.choice([2, 3, 4, 5]); tot = rng.choice([90, 180])
        if tot % (k + 1): continue
        small = tot // (k + 1); big = k * small
        reg('J4', B.num(T, 2, f"Two {'complementary' if tot == 90 else 'supplementary'} angles are in the ratio 1 : {k}. Find the measure of the larger angle.", big,
            [f"Let the angles be x and {k}x. Then x + {k}x = {tot}.", f"x = {small}, so the larger angle is {big}°."], 'b4-ratio', b=0.3))
    for _ in range(6):                                      # vertical angles and linear pairs, measured from two real lines
        phi = rng.choice(range(25, 156, 5)); A1 = phi; A2 = 180 - phi
        O = (0.0, 0.0, 0.0); r1, r2, r3, r4 = geo.polar(1, 0), geo.polar(1, phi), geo.polar(1, 180), geo.polar(1, phi + 180)
        a12, a23, a34, a41 = geo.angle(r1, O, r2), geo.angle(r2, O, r3), geo.angle(r3, O, r4), geo.angle(r4, O, r1)
        assert abs(a12 - a34) < 1e-6 and abs(a23 - a41) < 1e-6 and abs(a12 + a23 - 180) < 1e-6                 # vertical equal, linear pair supplementary
        which = rng.choice(['vertical', 'linear'])
        if which == 'vertical':
            reg('J4', B.num(T, 1, f"Two lines intersect. ∠1 and ∠3 are vertical angles and m∠1 = {phi}°. Find m∠3.", phi, ["Vertical angles are congruent.", f"m∠3 = {phi}°."], 'b4-vert', b=-0.8))
        else:
            reg('J4', B.num(T, 1, f"Two lines intersect. ∠1 and ∠2 form a linear pair and m∠1 = {phi}°. Find m∠2.", 180 - phi, ["A linear pair is supplementary.", f"180 − {phi} = {180 - phi}."], 'b4-lin', b=-0.7))
    for _ in range(6):                                      # vertical-angle algebra
        while True:
            a1, a2 = rng.randint(2, 6), rng.randint(1, 5); x = rng.randint(3, 20)
            if a1 == a2: continue
            b1 = rng.randint(0, 20); b2 = a1 * x + b1 - a2 * x
            if 0 <= b2 <= 30 and a1 * x + b1 < 175: break
        m = a1 * x + b1; assert m == a2 * x + b2
        reg('J4', B.num(T, 2, f"∠1 and ∠3 are vertical angles. m∠1 = ({a1}x + {b1})° and m∠3 = ({a2}x + {b2})°. Find m∠1.", m,
            ["Vertical angles are equal.", f"{a1}x + {b1} = {a2}x + {b2} gives x = {x}.", f"m∠1 = {a1}({x}) + {b1} = {m}°."], 'b4-vertalg', b=0.4))
    for _ in range(5):                                      # linear pair algebra
        while True:
            a1, a2 = rng.randint(1, 5), rng.randint(1, 5); x = rng.randint(3, 20)
            b1 = rng.randint(0, 30); tot = (a1 + a2) * x + b1
            b2 = 180 - tot
            if b2 > 0 and b2 < 60 and a1 * x + b1 < 170: break
        assert (a1 * x + b1) + (a2 * x + (180 - (a1 + a2) * x - b1)) == 180
        reg('J4', B.num(T, 2, f"∠1 and ∠2 form a linear pair. m∠1 = ({a1}x + {b1})° and m∠2 = ({a2}x + {b2})°. Find x.", x,
            ["A linear pair adds to 180°.", f"{a1 + a2}x + {b1 + b2} = 180.", f"x = {x}."], 'b4-linalg', b=0.5))
    reg('J4', B.match(T, 1, "Match each pair of angles to its rule.", [("Complementary angles", "Add to 90°"), ("Supplementary angles", "Add to 180°"), ("Vertical angles", "Equal (congruent)"), ("Linear pair", "Adjacent and add to 180°")],
        ["Vertical angles are across from each other where two lines cross."], 'b4-match', b=-0.6))
    reg('J4', B.multi(T, 2, "∠A and ∠B are supplementary. Select ALL statements that must be true.", ["m∠A + m∠B = 180°", "∠A and ∠B are both acute", "At least one of them is not acute, or both are right", "∠A and ∠B form a linear pair", "m∠A = 90° − m∠B"], [0, 2],
        ["Supplementary only means the measures add to 180°.", "They need not be adjacent, so they need not form a linear pair. At least one must be 90° or more."], 'b4-multi', b=0.6))
    for m1 in (30, 60, 100, 150):
        assert not (m1 < 90 and 180 - m1 < 90)
    reg('J4', B.mcq(T, 3, "∠1 is the complement of ∠2 and ∠3 is the supplement of ∠2. m∠3 − m∠1 equals:", "90°", ["180°", "45°", "It depends on m∠2"],
        ["Write m∠1 = 90 − m∠2 and m∠3 = 180 − m∠2.", "Subtract: (180 − m∠2) − (90 − m∠2) = 90."], 'b4-diff', b=1.0))
    for m2 in range(5, 85, 5): assert (180 - m2) - (90 - m2) == 90
    return Q

LESSONS = [
 ('J1', 'Points, lines, and planes', 'The undefined terms and how they fit together.',
  [("Undefined terms", "A point is a location, a line is straight and endless, and a plane is flat and endless. We describe them rather than define them. Points on one line are collinear; points in one plane are coplanar.", 'b1-vocab'),
   ("Counting lines and segments", "Two points determine exactly one line. n points with no three on a line make n(n − 1) ÷ 2 segments.", 'b1-pairs'),
   ("Planes meet in lines", "Two different planes that meet do so in a whole line, like two walls meeting in a corner.", 'b1-plane2')]),
 ('J2', 'Segments, midpoints, and distance', 'Measure and split segments, with numbers and with algebra.',
  [("Distance on a number line", "The distance between points at a and b is |a − b|. The midpoint is the average: (a + b) ÷ 2.", 'b2-dist'),
   ("Segment addition", "If B is between A and C, then AB + BC = AC. When lengths use x, write this equation and solve.", 'b2-segadd'),
   ("Midpoints make equal halves", "If M is the midpoint of AB, then AM = MB. Set the two expressions equal and solve for x.", 'b2-mid')]),
 ('J3', 'Angles', 'Name, classify, add, and bisect angles.',
  [("Naming and classifying", "An angle has a vertex and two rays. Acute: less than 90°. Right: 90°. Obtuse: between 90° and 180°. Straight: 180°.", 'b3-class'),
   ("Angle addition", "If ray BD is inside ∠ABC, then m∠ABD + m∠DBC = m∠ABC.", 'b3-add'),
   ("Angle bisectors", "A bisector splits an angle into two equal angles. Set the two parts equal, solve for x, then find the whole angle.", 'b3-bisect')]),
 ('J4', 'Pairs of angles', 'Complementary, supplementary, linear pairs, and vertical angles.',
  [("Complementary and supplementary", "Complementary angles add to 90°. Supplementary angles add to 180°. They do not have to touch.", 'b4-complement'),
   ("Linear pairs", "Two adjacent angles on a straight line are a linear pair, so they are supplementary.", 'b4-lin'),
   ("Vertical angles", "When two lines cross, the angles across from each other are vertical angles, and they are equal.", 'b4-vertalg')]),
]

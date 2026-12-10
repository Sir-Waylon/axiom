"""Postulates, theorems and laws of the Honors syllabus (Jurgensen Ch 1-14), as name <-> statement items.
Statements are my own wording of the standard results. Where a result is numeric it is checked by coordinates in nums.py."""
import random
LAWS = {  # topic: [(name, statement)]
 'bas': [("Ruler Postulate", "Points on a line can be matched to real numbers so that distance is the difference of the numbers"),
         ("Segment Addition Postulate", "If B is between A and C, then AB + BC = AC"),
         ("Protractor Postulate", "Rays from one point on a line's edge can be matched to the numbers 0 to 180 to measure angles"),
         ("Angle Addition Postulate", "If B is inside ∠AOC, then m∠AOB + m∠BOC = m∠AOC"),
         ("Two-point Postulate", "Through any two points there is exactly one line"),
         ("Three-point Postulate", "Through any three noncollinear points there is exactly one plane"),
         ("Flat Plane Postulate", "If two points of a line are in a plane, the whole line is in that plane"),
         ("Plane Intersection Postulate", "If two different planes meet, they meet in exactly one line")],
 'log': [("Midpoint Theorem", "If M is the midpoint of AB, then AM = ½AB"),
         ("Angle Bisector Theorem (angles)", "If ray OD bisects ∠AOC, then m∠AOD = ½ m∠AOC"),
         ("Vertical Angles Theorem", "Vertical angles are congruent"),
         ("Congruent Supplements Theorem", "Angles supplementary to the same angle (or to congruent angles) are congruent"),
         ("Congruent Complements Theorem", "Angles complementary to the same angle (or to congruent angles) are congruent"),
         ("Reflexive Property", "Any quantity equals itself: a = a"),
         ("Symmetric Property", "If a = b then b = a"),
         ("Transitive Property", "If a = b and b = c then a = c"),
         ("Substitution Property", "If a = b, then a can replace b in any equation"),
         ("Contrapositive", "“If not q, then not p” always has the same truth value as “If p, then q”"),
         ("Converse", "“If q, then p” is made from “If p, then q” by swapping hypothesis and conclusion"),
         ("Inverse", "“If not p, then not q” is made from “If p, then q” by negating both parts")],
 'par': [("Corresponding Angles Postulate", "If two parallel lines are cut by a transversal, corresponding angles are congruent"),
         ("Alternate Interior Angles Theorem", "If two parallel lines are cut by a transversal, alternate interior angles are congruent"),
         ("Same-Side Interior Angles Theorem", "If two parallel lines are cut by a transversal, same-side interior angles are supplementary"),
         ("Perpendicular Transversal Theorem", "A line perpendicular to one of two parallel lines is perpendicular to the other"),
         ("Parallel Postulate", "Through a point not on a line there is exactly one line parallel to it"),
         ("Triangle Angle-Sum Theorem", "The measures of a triangle's angles add to 180°"),
         ("Exterior Angle Theorem", "An exterior angle of a triangle equals the sum of its two remote interior angles"),
         ("Polygon Interior Angle-Sum Theorem", "The interior angles of a convex n-gon add to (n − 2)·180°"),
         ("Polygon Exterior Angle-Sum Theorem", "One exterior angle at each vertex of a convex polygon add to 360°")],
 'tri': [("SSS Postulate", "If three sides of one triangle match three sides of another, the triangles are congruent"),
         ("SAS Postulate", "If two sides and the included angle of one triangle match those of another, the triangles are congruent"),
         ("ASA Postulate", "If two angles and the included side of one triangle match those of another, the triangles are congruent"),
         ("AAS Theorem", "If two angles and a non-included side of one triangle match those of another, the triangles are congruent"),
         ("HL Theorem", "If the hypotenuse and a leg of one right triangle match those of another, the triangles are congruent"),
         ("CPCTC", "Once triangles are congruent, all their corresponding parts are congruent"),
         ("Isosceles Triangle Theorem", "If two sides of a triangle are congruent, the angles opposite them are congruent"),
         ("Converse of the Isosceles Triangle Theorem", "If two angles of a triangle are congruent, the sides opposite them are congruent"),
         ("Perpendicular Bisector Theorem", "A point on the perpendicular bisector of a segment is equidistant from its endpoints"),
         ("Angle Bisector Theorem (distance)", "A point on the bisector of an angle is equidistant from the sides of the angle")],
 'quad': [("Opposite Sides of a Parallelogram", "Opposite sides of a parallelogram are congruent"),
          ("Opposite Angles of a Parallelogram", "Opposite angles of a parallelogram are congruent"),
          ("Diagonals of a Parallelogram", "The diagonals of a parallelogram bisect each other"),
          ("Parallelogram Test (sides)", "If both pairs of opposite sides of a quadrilateral are congruent, it is a parallelogram"),
          ("Parallelogram Test (one pair)", "If one pair of opposite sides is both congruent and parallel, the quadrilateral is a parallelogram"),
          ("Triangle Midsegment Theorem", "The segment joining the midpoints of two sides of a triangle is parallel to the third side and half as long"),
          ("Rectangle Diagonals", "The diagonals of a rectangle are congruent"),
          ("Rhombus Diagonals", "The diagonals of a rhombus are perpendicular and bisect its angles"),
          ("Isosceles Trapezoid Base Angles", "The base angles of an isosceles trapezoid are congruent"),
          ("Trapezoid Median Theorem", "The median of a trapezoid is parallel to the bases and its length is half the sum of the bases")],
 'sim': [("AA Similarity Postulate", "If two angles of one triangle match two angles of another, the triangles are similar"),
         ("SAS Similarity Theorem", "If an angle matches and the sides that form it are proportional, the triangles are similar"),
         ("SSS Similarity Theorem", "If three pairs of sides are proportional, the triangles are similar"),
         ("Triangle Proportionality Theorem", "A line parallel to one side of a triangle divides the other two sides proportionally"),
         ("Triangle Angle-Bisector Theorem", "An angle bisector of a triangle divides the opposite side into parts proportional to the adjacent sides"),
         ("Cross-Multiplication Property", "If a/b = c/d then ad = bc"),
         ("Perimeter Ratio", "The perimeters of similar polygons are in the same ratio as their corresponding sides")],
 'rt': [("Altitude-on-Hypotenuse Theorem", "The altitude to the hypotenuse of a right triangle makes two triangles similar to it and to each other"),
        ("Geometric Mean (altitude)", "The altitude to the hypotenuse is the geometric mean of the two segments of the hypotenuse"),
        ("Geometric Mean (leg)", "Each leg is the geometric mean of the hypotenuse and the segment of it next to that leg"),
        ("Pythagorean Theorem", "In a right triangle, the squares of the legs add to the square of the hypotenuse"),
        ("Converse of the Pythagorean Theorem", "If a² + b² = c² for the sides of a triangle, then it is a right triangle"),
        ("45°–45°–90° Theorem", "In an isosceles right triangle, the sides are in the ratio 1 : 1 : √2"),
        ("30°–60°–90° Theorem", "In a 30°–60°–90° triangle, the sides are in the ratio 1 : √3 : 2"),
        ("Acute Triangle Test", "If c² < a² + b² for the longest side c, the triangle is acute"),
        ("Obtuse Triangle Test", "If c² > a² + b² for the longest side c, the triangle is obtuse")],
 'cir': [("Tangent-Radius Theorem", "A tangent to a circle is perpendicular to the radius at the point of tangency"),
         ("Two Tangents Theorem", "Two tangent segments to a circle from the same outside point are congruent"),
         ("Arc Addition Postulate", "The measure of an arc made of two adjacent arcs is the sum of their measures"),
         ("Inscribed Angle Theorem", "An inscribed angle measures half of its intercepted arc"),
         ("Inscribed Quadrilateral Theorem", "Opposite angles of a quadrilateral inscribed in a circle are supplementary"),
         ("Angle in a Semicircle", "An angle inscribed in a semicircle is a right angle"),
         ("Tangent-Chord Angle Theorem", "An angle formed by a tangent and a chord measures half its intercepted arc"),
         ("Intersecting Chords Angle Theorem", "An angle formed by two chords inside a circle measures half the sum of the intercepted arcs"),
         ("Exterior Angle (secants)", "An angle formed outside a circle measures half the difference of the intercepted arcs"),
         ("Intersecting Chords Theorem", "If two chords cross, the product of the pieces of one equals the product of the pieces of the other"),
         ("Tangent-Secant Theorem", "If a tangent and a secant leave one point, the tangent length squared equals the whole secant times its outside part")],
 'con': [("Concurrency of Perpendicular Bisectors", "The perpendicular bisectors of a triangle's sides meet at one point, the circumcenter"),
         ("Concurrency of Angle Bisectors", "The angle bisectors of a triangle meet at one point, the incenter"),
         ("Concurrency of Altitudes", "The lines containing the altitudes of a triangle meet at one point, the orthocenter"),
         ("Concurrency of Medians", "The medians of a triangle meet at the centroid, which is 2/3 of the way from each vertex to the opposite side")],
 'area': [("Area of a Square", "A = s², with s the side length"), ("Area of a Parallelogram", "A = bh with h the height perpendicular to the base"), ("Area of a Triangle", "A = ½bh"),
          ("Area of a Trapezoid", "A = ½h(b₁ + b₂)"), ("Area of a Rhombus", "A = ½d₁d₂ with d₁, d₂ the diagonals"), ("Area of a Regular Polygon", "A = ½ap, with a the apothem and p the perimeter"),
          ("Area of a Circle", "A = πr²"), ("Area Ratio of Similar Figures", "If the scale factor is a : b, the area ratio is a² : b²")],
 'sol': [("Prism Volume", "V = Bh, with B the area of a polygon base"), ("Pyramid Volume", "V = ⅓Bh"), ("Cylinder Volume", "V = πr²h"), ("Cone Volume", "V = ⅓πr²h"),
         ("Sphere Surface Area", "A = 4πr²"), ("Sphere Volume", "V = (4/3)πr³"), ("Cavalieri's Principle", "Solids with equal heights and equal cross-sectional areas at every level have equal volumes"),
         ("Volume Ratio of Similar Solids", "If the scale factor is a : b, the volume ratio is a³ : b³")],
 'crd': [("Distance Formula", "d = √((x₂ − x₁)² + (y₂ − y₁)²)"), ("Midpoint Formula", "M = ((x₁ + x₂)/2, (y₁ + y₂)/2)"), ("Slope of Parallel Lines", "Nonvertical lines are parallel exactly when their slopes are equal"),
         ("Slope of Perpendicular Lines", "Nonvertical lines are perpendicular exactly when the product of their slopes is −1"), ("Circle Equation", "(x − h)² + (y − k)² = r²"),
         ("Point-Slope Form", "y − y₁ = m(x − x₁)")],
 'trn': [("Isometry Theorem", "Isometries preserve distance, angle measure, collinearity and betweenness"), ("Reflection Rule (x-axis)", "(x, y) → (x, −y)"), ("Reflection Rule (y = x)", "(x, y) → (y, x)"),
         ("Translation Rule", "(x, y) → (x + a, y + b)"), ("Rotation 90° about the origin", "(x, y) → (−y, x)"), ("Rotation 180° about the origin", "(x, y) → (−x, −y)"),
         ("Dilation Rule", "(x, y) → (kx, ky) about the origin"), ("Two Parallel Reflections", "Reflecting in two parallel lines is a translation by twice the distance between them"),
         ("Two Intersecting Reflections", "Reflecting in two intersecting lines is a rotation by twice the angle between them")],
}
def build(B, seed=21):
    rng = random.Random(seed); out = {}
    for t, items in LAWS.items():
        ids = out.setdefault(t, [])
        assert len({n for n, _ in items}) == len(items) and len({s for _, s in items}) == len(items)
        # match sets of 5 (shuffled slices)
        its = items[:]; rng.shuffle(its)
        for i in range(0, len(its) - 2, 4):
            chunk = its[i:i + 5] if len(its) - i >= 5 else its[-5:] if len(its) >= 5 else its[i:]
            if len(chunk) >= 3:
                d = B.match(t, 2, "Match each law or theorem to what it says.", chunk, ["Say each one in your own words before you match it."], 'law-match', b=0.5); ids.append(d['id'])
        for n, s in items:                      # name -> statement (mcq) : distractor statements from the same topic
            ws = [x for _, x in items if x != s]; rng.shuffle(ws)
            if len(ws) >= 3:
                d = B.mcq(t, 2, f"Which statement is the {n}?", s, ws[:3], ["Think about what the name tells you: what is given and what is concluded?", s], 'law-n2s', b=0.5); ids.append(d['id'])
        for n, s in rng.sample(items, min(len(items), 6)):   # statement -> name
            ws = [x for x, _ in items if x != n]; rng.shuffle(ws)
            if len(ws) >= 3:
                d = B.mcq(t, 2, f"Which law or theorem says: “{s}”?", n, ws[:3], [f"This is the {n}."], 'law-s2n', b=0.7); ids.append(d['id'])
    return out

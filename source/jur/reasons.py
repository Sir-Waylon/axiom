"""Plain-language meaning and a "use it when" cue for every reason that appears in the proofs, plus the lesson builder.
Why this exists (37.5): in the student's results about half of the misses were "what is the reason for this line?" questions.
Nobody had taught the reasons one by one. Each reason now has a short card (what it says, when to reach for it) and a
check question built from a real proof line. Distractors always come from a different reason family (see proofq.grp)."""
import random, re
import gproofs, gproofs2, proofq

ALL = gproofs.PROOFS + gproofs2.PROOFS
R = {  # reason: (what it says, use it when)
 'Definition of midpoint': ('A midpoint cuts a segment into two equal pieces.', 'the line says M is the midpoint and you need the two halves to be equal.'),
 'Segment addition postulate': ('If B is between A and C, then AB + BC = AC.', 'a point sits on a segment and you need the parts to add up to the whole.'),
 'Substitution property': ('If two things are equal, you can swap one for the other.', 'you already know a = b and want to replace a with b inside another line.'),
 'Simplify (addition)': ('Add like things together: AM + AM = 2·AM.', 'the same quantity appears twice and you can combine it.'),
 'Definition of angle bisector': ('A bisector cuts an angle into two equal angles.', 'a ray bisects an angle and you need the two smaller angles to be equal.'),
 'Angle addition postulate': ('If a ray is inside an angle, the two small angles add up to the big one.', 'you need to add or split angles that share a side.'),
 'Angle addition postulate (a straight angle)': ('Angles that fit side by side on a straight line add to 180°.', 'angles sit together along a straight line.'),
 'Definition of supplementary angles': ('Supplementary angles add up to 180°.', 'the line says two angles are supplementary and you need their sum.'),
 'Subtraction property of equality': ('You can subtract the same amount from both sides of an equation.', 'you want to remove a number or angle from both sides.'),
 'Addition property of equality': ('You can add the same amount to both sides of an equation.', 'you want to move something over by adding it to both sides.'),
 'Division property of equality': ('You can divide both sides of an equation by the same non-zero number.', 'a number multiplies the whole side and you want to undo it.'),
 'Distributive property': ('a(b + c) = ab + ac.', 'a number is multiplying a bracket and you need to multiply it through.'),
 'Substitution property (combine like terms)': ('Replace a pile of terms with one simpler equal term.', 'like terms like 3x and 4x can be combined.'),
 'Addition and distributive properties': ('Add equal things, or factor out a shared part: ab + ac = a(b + c).', 'two terms share a common factor you can pull out.'),
 'Corresponding angles postulate': ('If two lines are parallel, corresponding angles (same spot at each crossing) are congruent.', 'parallel lines are cut by a transversal and the angles sit in matching positions.'),
 'Vertical angles theorem': ('Angles opposite each other where two lines cross are congruent.', 'two lines cross and you need the opposite angles.'),
 'Transitive property of congruence': ('If A ≅ B and B ≅ C, then A ≅ C.', 'a chain of congruent things needs to be joined end to end.'),
 'Alternate interior angles theorem': ('If two lines are parallel, alternate interior angles (between the lines, opposite sides of the transversal) are congruent.', 'parallel lines are cut by a transversal and the angles form a Z shape.'),
 'Converse of the alternate interior angles theorem': ('If alternate interior angles are congruent, the two lines are parallel.', 'you know the angles match and need to prove the lines are parallel.'),
 'Definition of congruent angles': ('Congruent angles have equal measures.', 'you need to switch between ∠A ≅ ∠B and m∠A = m∠B.'),
 'Linear pair postulate': ('Two angles that form a straight line add to 180°.', 'two angles are next to each other on a line.'),
 'Definition of linear pair': ('A linear pair is two adjacent angles whose outer sides form a straight line.', 'you need to say that two angles form a linear pair.'),
 'Parallel postulate (given for the auxiliary line)': ('Through a point not on a line there is exactly one line parallel to it.', 'you draw a new parallel line through a point.'),
 'Triangle angle sum theorem': ('The three angles of a triangle add up to 180°.', 'you know two angles of a triangle and need the third, or need the total.'),
 'Triangle angle-sum theorem': ('The three angles of a triangle add up to 180°.', 'you know two angles of a triangle and need the third, or need the total.'),
 'Every angle has exactly one bisector (auxiliary line)': ('Any angle can be cut in half by exactly one ray.', 'you draw an angle bisector to make helpful triangles.'),
 'Reflexive property': ('Anything is equal or congruent to itself: AD ≅ AD.', 'two triangles share a side or an angle.'),
 'SAS postulate': ('Two sides and the angle between them match, so the triangles are congruent.', 'you have side, angle, side in a row, with the angle between the sides.'),
 'ASA postulate': ('Two angles and the side between them match, so the triangles are congruent.', 'you have angle, side, angle in a row, with the side between the angles.'),
 'AAS theorem': ('Two angles and a side that is not between them match, so the triangles are congruent.', 'two angles match and the matching side is outside them.'),
 'SSS postulate': ('All three sides match, so the triangles are congruent.', 'you know all three pairs of sides are congruent.'),
 'HL theorem': ('Two right triangles with equal hypotenuses and one pair of equal legs are congruent.', 'both triangles are right triangles and you know hypotenuse and a leg.'),
 'CPCTC': ('Corresponding parts of congruent triangles are congruent.', 'you have already proved two triangles congruent and need a side or angle from them.'),
 'Definition of right triangle': ('A right triangle has one 90° angle.', 'the line says a triangle is a right triangle and you need the right angle.'),
 'Definition of perpendicular lines': ('Perpendicular lines meet at right angles (90°).', 'the line says two lines are perpendicular and you need the right angles.'),
 'All right angles are congruent': ('Every 90° angle matches every other 90° angle.', 'you have two right angles and need them congruent.'),
 'Definition of right angle': ('A right angle measures exactly 90°.', 'the line says an angle is a right angle and you need its measure.'),
 'Congruent supplementary angles are right angles': ('If two angles are supplementary and also congruent, each is 90°.', 'a linear pair has equal angles.'),
 'Definition of parallelogram': ('A parallelogram has both pairs of opposite sides parallel.', 'the line says a shape is a parallelogram and you need parallel sides.'),
 'Opposite sides of a parallelogram are congruent': ('In a parallelogram, opposite sides are equal in length.', 'you have a parallelogram and need a pair of equal sides.'),
 'Diagonals of a parallelogram bisect each other': ('The diagonals of a parallelogram cut each other in half.', 'you need the pieces of the diagonals to be equal.'),
 'Definition of rhombus (all sides congruent)': ('A rhombus has four congruent sides.', 'the line says a shape is a rhombus and you need equal sides.'),
 'Definition of rectangle': ('A rectangle has four right angles.', 'the line says a shape is a rectangle and you need right angles.'),
 'Two points determine a line': ('You can always draw one line through two points.', 'you add a new segment, diagonal or radius to the picture.'),
 'Two points determine a line (auxiliary line)': ('You can always draw one line through two points.', 'you add a new segment, diagonal or radius to the picture.'),
 'Two points determine a line (auxiliary lines)': ('You can always draw one line through two points.', 'you add new segments to the picture.'),
 'Definition of angle (and of triangle)': ('Every angle in a triangle is bigger than 0°.', 'an indirect proof needs every angle to be positive.'),
 'Definition of intersection': ('Where two lines meet, the point is on both lines.', 'you name the points where two lines intersect.'),
 'AA similarity postulate': ('Two pairs of matching angles make triangles similar.', 'you can show two angles of one triangle equal two angles of another.'),
 'Corresponding sides of similar polygons are proportional': ('In similar shapes, matching sides have the same ratio.', 'you know shapes are similar and want a ratio of sides.'),
 'Corresponding sides of similar triangles are proportional': ('In similar triangles, matching sides have the same ratio.', 'you have similar triangles and want a ratio of sides.'),
 'Cross-multiplication (properties of proportions)': ('If a/b = c/d then ad = bc.', 'you have a proportion and want to get rid of the fractions.'),
 'Thm 8-1: the altitude to the hypotenuse makes similar triangles (AA)': ('Drop an altitude from the right angle and you get two smaller triangles similar to the big one.', 'a right triangle has an altitude to its hypotenuse.'),
 'A tangent is perpendicular to the radius at the point of contact': ('A tangent line meets the radius at 90° where it touches the circle.', 'a line touches a circle at one point.'),
 'All radii of a circle are congruent': ('Every radius of the same circle has the same length.', 'two segments both go from the centre to the circle.'),
 'Isosceles triangle theorem (base angles are congruent)': ('If two sides of a triangle are congruent, the angles opposite them are congruent.', 'a triangle has two equal sides.'),
 'Inscribed angle theorem': ('An inscribed angle is half of the arc it cuts off.', 'an angle has its vertex on the circle.'),
 'Arc addition postulate (the arcs make the whole circle)': ('Arcs that fit together add up; a full circle is 360°.', 'arcs sit end to end around the circle.'),
 'Inscribed angles that intercept the same arc are congruent': ('Two inscribed angles that cut off the same arc are equal.', 'two angles on the circle look at the same arc.'),
 'Midpoint formula': ('The midpoint of (x₁, y₁) and (x₂, y₂) is ((x₁ + x₂)/2, (y₁ + y₂)/2).', 'a coordinate proof needs the middle point of a segment.'),
 'Slope formula': ('Slope = (y₂ − y₁) ÷ (x₂ − x₁).', 'you need to compare the steepness of two segments.'),
 'Lines with equal slopes are parallel': ('Lines with the same slope never meet.', 'two segments have the same slope.'),
 'Distance formula': ('The distance between two points is √((x₂ − x₁)² + (y₂ − y₁)²).', 'you need the length of a segment from coordinates.'),
 'Distance formula (same y-coordinate)': ('When the y-coordinates match, the length is just the difference of the x-coordinates.', 'a segment is flat (horizontal).'),
 'Postulate: unique line through two points': ('Two different points lie on exactly one line.', 'an indirect proof says two lines share two points.'),
}
SKIP = ('Given', 'Assumption', 'Line 2 and line 3', 'Contradiction', 'Indirect proof', 'Postulate: unique')   # taught together in one card
def slug(r): return 'rsn-' + re.sub(r'[^a-z0-9]+', '-', r.lower()).strip('-')[:40]

def make_questions(B, seed=371):
    """One 'which reason?' check per reason per topic, from a real proof line (plus the line before it for context)."""
    rng = random.Random(seed); made = {}
    for p in ALL:
        rows = gproofs.rows(p)
        for i, r in enumerate(rows):
            reason = r[1]
            if reason not in R or (reason, p['t']) in made: continue
            prev = rows[i - 1][0] if i else p['given']
            own = {x[1] for x in rows}
            wrong = [w for w in proofq.wrong_reasons(reason, rng, 40, avoid=own) if w in R][:3]      # a different family, and a reason we teach
            if len(wrong) < 3: wrong = [w for w in proofq.wrong_reasons(reason, rng, 80) if w in R][:3]   # small proofs: allow other lines' reasons, still a different family
            if len(wrong) < 3: continue
            says, cue = R[reason]
            q = f"In a proof of “{p['title']}”, one line says “{prev}”. The next line says “{r[0]}”. Which reason justifies that next line?"
            B.mcq(p['t'], 1, q, reason, wrong, [f"{reason}: {says}", f"Reach for it when {cue}"], slug(reason), b=-0.4)
            made[(reason, p['t'])] = 1
    for t in sorted({p['t'] for p in ALL}):
        B.mcq(t, 1, "In a two-column proof, a line is copied straight from the problem statement. What reason do you write?", 'Given',
              ['Definition of midpoint', 'Substitution property', 'CPCTC'],
              ["Given: the problem handed you this fact.", "Every proof starts with the givens. You do not have to prove them."], 'rsn-given', b=-0.8)
    return made

def toolkit(topic):
    """Ordered list of (reason, says, cue) for the reasons used by this topic's proofs."""
    seen, out = set(), []
    for p in ALL:
        if p['t'] != topic: continue
        for s in p['steps']:
            r = s[1]
            if r in R and r not in seen and not r.startswith(SKIP): seen.add(r); out.append(r)
    return out

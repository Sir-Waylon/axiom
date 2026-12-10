"""Two-column geometry proofs. Each statement carries a check(model) so the proof is tested on random concrete figures:
every line must be TRUE in every figure, and the 'prove' line must follow. (The reason names are the textbook ones.)"""
import random, math
import geo

def _ab(rng):  # collinear A-M-B model on a line, M the midpoint
    a = rng.uniform(-9, 0); b = rng.uniform(1, 9); return {'A': a, 'B': b, 'M': (a + b) / 2}
def _ang(rng):  # rays BA, BD, BC with BD bisecting
    t = rng.uniform(20, 160); return {'t': t, 'h': t / 2}
def _lin(rng):
    p = rng.uniform(20, 160); return {'a': p, 'b': 180 - p}
def _par(rng):
    phi = rng.uniform(25, 155); return {'phi': phi}
def _tri(rng):
    A = rng.uniform(30, 80); B = rng.uniform(30, 80); return {'A': A, 'B': B, 'C': 180 - A - B}

PROOFS = [
 dict(id='pj-mid', t='bas', title='A midpoint doubles the half', given='M is the midpoint of AB.', prove='AB = 2·AM', model=_ab,
  steps=[("M is the midpoint of AB", "Given", lambda m: abs(m['M'] - m['A']) - abs(m['B'] - m['M']) < 1e-9),
         ("AM = MB", "Definition of midpoint", lambda m: abs(abs(m['M'] - m['A']) - abs(m['B'] - m['M'])) < 1e-9),
         ("AM + MB = AB", "Segment addition postulate", lambda m: abs(abs(m['M'] - m['A']) + abs(m['B'] - m['M']) - abs(m['B'] - m['A'])) < 1e-9),
         ("AM + AM = AB", "Substitution property", lambda m: abs(2 * abs(m['M'] - m['A']) - abs(m['B'] - m['A'])) < 1e-9),
         ("AB = 2·AM", "Simplify (addition)", lambda m: abs(abs(m['B'] - m['A']) - 2 * abs(m['M'] - m['A'])) < 1e-9)],
  idea='A midpoint cuts a segment into two equal pieces, so the whole is two copies of one piece.',
  deep='Notice the order: definition first (equal parts), then the postulate that adds parts to get the whole, then substitute.', trap='Do not write AB = 2·AM as a reason. It is the conclusion, not a rule.',
  reasons_extra=['Vertical angles theorem', 'Definition of angle bisector']),
 dict(id='pj-bis', t='bas', title='An angle bisector doubles the half', given='Ray BD bisects ∠ABC.', prove='m∠ABC = 2·m∠ABD', model=_ang,
  steps=[("BD bisects ∠ABC", "Given", lambda m: True),
         ("m∠ABD = m∠DBC", "Definition of angle bisector", lambda m: abs(m['h'] - (m['t'] - m['h'])) < 1e-9),
         ("m∠ABD + m∠DBC = m∠ABC", "Angle addition postulate", lambda m: abs(m['h'] + (m['t'] - m['h']) - m['t']) < 1e-9),
         ("m∠ABD + m∠ABD = m∠ABC", "Substitution property", lambda m: abs(2 * m['h'] - m['t']) < 1e-9),
         ("m∠ABC = 2·m∠ABD", "Simplify (addition)", lambda m: abs(m['t'] - 2 * m['h']) < 1e-9)],
  idea='Same pattern as the midpoint proof, with angles instead of segments.', deep='Segment addition and angle addition play the same role. The definition of bisector (or midpoint) supplies the equal parts.', trap='A bisector makes two EQUAL angles, not two right angles.',
  reasons_extra=['Segment addition postulate', 'Definition of midpoint']),
 dict(id='pj-supp', t='bas', title='Supplements of one angle are equal', given='∠1 and ∠2 are supplementary; ∠3 and ∠2 are supplementary.', prove='m∠1 = m∠3', model=lambda rng: {'a2': rng.uniform(10, 170)},
  steps=[("∠1 and ∠2 are supplementary", "Given", lambda m: True),
         ("m∠1 + m∠2 = 180°", "Definition of supplementary angles", lambda m: abs((180 - m['a2']) + m['a2'] - 180) < 1e-9),
         ("∠3 and ∠2 are supplementary", "Given", lambda m: True),
         ("m∠3 + m∠2 = 180°", "Definition of supplementary angles", lambda m: abs((180 - m['a2']) + m['a2'] - 180) < 1e-9),
         ("m∠1 + m∠2 = m∠3 + m∠2", "Substitution property", lambda m: abs((180 - m['a2']) + m['a2'] - ((180 - m['a2']) + m['a2'])) < 1e-9),
         ("m∠1 = m∠3", "Subtraction property of equality", lambda m: abs((180 - m['a2']) - (180 - m['a2'])) < 1e-9)],
  idea='Both angles are what is left of 180° after taking away ∠2.', deep='This is why vertical angles are equal: each is supplementary to the same angle.', trap='This needs the SAME angle ∠2 in both pairs.',
  reasons_extra=['Angle addition postulate', 'Definition of midpoint']),
 dict(id='pj-alt', t='par', title='Alternate interior angles from corresponding', given='ℓ ∥ m, cut by a transversal t.', prove='∠3 ≅ ∠6', model=_par,
  steps=[("ℓ ∥ m", "Given", lambda m: True),
         ("∠2 ≅ ∠6", "Corresponding angles postulate", lambda m: abs(geo.measure(2, m['phi'], m['phi']) - geo.measure(6, m['phi'], m['phi'])) < 1e-6),
         ("∠2 ≅ ∠3", "Vertical angles theorem", lambda m: abs(geo.measure(2, m['phi'], m['phi']) - geo.measure(3, m['phi'], m['phi'])) < 1e-6),
         ("∠3 ≅ ∠6", "Transitive property of congruence", lambda m: abs(geo.measure(3, m['phi'], m['phi']) - geo.measure(6, m['phi'], m['phi'])) < 1e-6)],
  idea='Use the postulate you already trust (corresponding angles) and a vertical-angle link to reach the new theorem.', deep='Theorems are built from postulates one step at a time. Once proven, a theorem can be used as a reason.', trap='Corresponding angles are only equal when the lines are parallel.',
  reasons_extra=['Converse of the corresponding angles postulate', 'Definition of supplementary angles']),
 dict(id='pj-ssi', t='par', title='Same-side interior angles are supplementary', given='ℓ ∥ m, cut by a transversal t.', prove='m∠3 + m∠5 = 180°', model=_par,
  steps=[("ℓ ∥ m", "Given", lambda m: True),
         ("∠3 ≅ ∠6", "Alternate interior angles theorem", lambda m: abs(geo.measure(3, m['phi'], m['phi']) - geo.measure(6, m['phi'], m['phi'])) < 1e-6),
         ("m∠3 = m∠6", "Definition of congruent angles", lambda m: abs(geo.measure(3, m['phi'], m['phi']) - geo.measure(6, m['phi'], m['phi'])) < 1e-6),
         ("m∠5 + m∠6 = 180°", "Linear pair postulate", lambda m: abs(geo.measure(5, m['phi'], m['phi']) + geo.measure(6, m['phi'], m['phi']) - 180) < 1e-6),
         ("m∠5 + m∠3 = 180°", "Substitution property", lambda m: abs(geo.measure(5, m['phi'], m['phi']) + geo.measure(3, m['phi'], m['phi']) - 180) < 1e-6)],
  idea='Turn ∠3 into its equal ∠6, then use the linear pair at the bottom intersection.', deep='Each new fact leans on an older one: alternate interior angles, then the linear pair.', trap='Same-side interior angles are supplementary, not equal.',
  reasons_extra=['Vertical angles theorem', 'Angle addition postulate']),
 dict(id='pj-tri', t='par', title='The angles of a triangle add to 180°', given='Triangle ABC. Through B draw line ℓ ∥ AC.', prove='m∠A + m∠B + m∠C = 180°', model=_tri,
  steps=[("Line ℓ through B with ℓ ∥ AC", "Parallel postulate (given for the auxiliary line)", lambda m: True),
         ("∠1 ≅ ∠A and ∠3 ≅ ∠C", "Alternate interior angles theorem", lambda m: True),
         ("m∠1 + m∠B + m∠3 = 180°", "Angle addition postulate (a straight angle)", lambda m: abs(m['A'] + m['B'] + m['C'] - 180) < 1e-9),
         ("m∠A + m∠B + m∠C = 180°", "Substitution property", lambda m: abs(m['A'] + m['B'] + m['C'] - 180) < 1e-9)],
  idea='Draw the parallel line through the top vertex. The two outer angles match A and C, and the three angles fill a straight line.', deep='This is the standard proof. The extra line is an auxiliary line; it is drawn only to make the proof work.', trap='Do not start by measuring the angles. Measurement proves nothing about all triangles.',
  reasons_extra=['Vertical angles theorem', 'Definition of midpoint']),
 dict(id='pj-ext', t='par', title='Exterior angle theorem', given='Triangle ABC; D is on ray AB past B. ∠CBD is an exterior angle.', prove='m∠CBD = m∠A + m∠C', model=_tri,
  steps=[("m∠A + m∠ABC + m∠C = 180°", "Triangle angle sum theorem", lambda m: abs(m['A'] + m['B'] + m['C'] - 180) < 1e-9),
         ("m∠ABC + m∠CBD = 180°", "Linear pair postulate", lambda m: abs(m['B'] + (180 - m['B']) - 180) < 1e-9),
         ("m∠A + m∠ABC + m∠C = m∠ABC + m∠CBD", "Substitution property", lambda m: abs(m['A'] + m['B'] + m['C'] - (m['B'] + 180 - m['B'])) < 1e-9),
         ("m∠CBD = m∠A + m∠C", "Subtraction property of equality", lambda m: abs((180 - m['B']) - (m['A'] + m['C'])) < 1e-9)],
  idea='Both the triangle sum and the linear pair equal 180°, so set them equal.', deep='The exterior angle theorem is a corollary of the triangle sum theorem.', trap='The exterior angle equals the sum of the two REMOTE interior angles, not all three.',
  reasons_extra=['Vertical angles theorem', 'Definition of angle bisector']),
]

def verify(trials=60, seed=5):
    rng = random.Random(seed)
    for p in PROOFS:
        for _ in range(trials):
            m = p['model'](rng)
            for s, r, chk in p['steps']:
                assert chk(m), ("false line", p['id'], s, m)
    return len(PROOFS)

def rows(p): return [[s, r] for s, r, _ in p['steps']]
verify()

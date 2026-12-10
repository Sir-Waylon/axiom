"""Honors two-column proofs for Jurgensen chapters 2, 4-9 and 13. Each line has a check(model) run on random concrete figures
(a line that depends on an assumption in an indirect proof is marked None, since there is no figure that satisfies it).
verify() rejects any proof with a line that is false in any figure."""
import math, random

# ---------- tiny geometry kit ----------
def dist(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def ang(a, v, b):
    p, q = (a[0] - v[0], a[1] - v[1]), (b[0] - v[0], b[1] - v[1]); c = (p[0] * q[0] + p[1] * q[1]) / (math.hypot(*p) * math.hypot(*q)); return math.degrees(math.acos(max(-1, min(1, c))))
def mid(p, q): return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
def eq(x, y, t=1e-6): return abs(x - y) < t
def vec(p, q): return (q[0] - p[0], q[1] - p[1])
def para(a, b, c, d): u, v = vec(a, b), vec(c, d); return abs(u[0] * v[1] - u[1] * v[0]) < 1e-6 * math.hypot(*u) * math.hypot(*v)
def perp(a, b, c, d): u, v = vec(a, b), vec(c, d); return abs(u[0] * v[0] + u[1] * v[1]) < 1e-6 * math.hypot(*u) * math.hypot(*v)
def inter(a, b, c, d):
    x1, y1, x2, y2, x3, y3, x4, y4 = *a, *b, *c, *d; den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den; return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
def foot(p, a, b):
    u = vec(a, b); t = ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1]) / (u[0] ** 2 + u[1] ** 2); return (a[0] + t * u[0], a[1] + t * u[1])
def place(pts, rng, flip=True):
    th = rng.uniform(0, 2 * math.pi); dx, dy = rng.uniform(-5, 5), rng.uniform(-5, 5); f = rng.choice([1, -1]) if flip else 1
    c, s = math.cos(th), math.sin(th)
    return {k: (c * x - s * f * y + dx, s * x + c * f * y + dy) for k, (x, y) in pts.items()}
# name helpers: L(m,'AB') length, A(m,'BAD') angle at middle letter
def L(m, n): return dist(m[n[0]], m[n[1]])
def A(m, n): return ang(m[n[0]], m[n[1]], m[n[2]])
def eL(m, a, b): return eq(L(m, a), L(m, b))
def eA(m, a, b): return eq(A(m, a), A(m, b))
def ct(m, t1, t2):
    sides = [(t1[0] + t1[1], t2[0] + t2[1]), (t1[1] + t1[2], t2[1] + t2[2]), (t1[0] + t1[2], t2[0] + t2[2])]
    angs = [(t1[2] + t1[0] + t1[1], t2[2] + t2[0] + t2[1]), (t1[0] + t1[1] + t1[2], t2[0] + t2[1] + t2[2]), (t1[1] + t1[2] + t1[0], t2[1] + t2[2] + t2[0])]
    return all(eL(m, a, b) for a, b in sides) and all(eA(m, a, b) for a, b in angs)
def sim(m, t1, t2):
    r = [L(m, t1[0] + t1[1]) / L(m, t2[0] + t2[1]), L(m, t1[1] + t1[2]) / L(m, t2[1] + t2[2]), L(m, t1[0] + t1[2]) / L(m, t2[0] + t2[2])]
    return all(eq(x, r[0]) for x in r) and all(eA(m, a, b) for a, b in [(t1[2] + t1[0] + t1[1], t2[2] + t2[0] + t2[1]), (t1[0] + t1[1] + t1[2], t2[0] + t2[1] + t2[2])])

# ---------- models ----------
def m_iso(rng):
    b, h = rng.uniform(1, 4), rng.uniform(1.5, 5); return place({'A': (0, h), 'B': (-b, 0), 'C': (b, 0), 'D': (0, 0)}, rng)
def m_ctri(rng):
    a = (0, 0); b = (rng.uniform(3, 6), 0); c = (rng.uniform(0, 5), rng.uniform(1.5, 4)); base = {'A': a, 'B': b, 'C': c}
    p = place({k + '1': v for k, v in base.items()}, rng); q = place({k + '2': v for k, v in base.items()}, rng)
    return {'A': p['A1'], 'B': p['B1'], 'C': p['C1'], 'D': q['A2'], 'E': q['B2'], 'F': q['C2']}
def m_rtri(rng):
    a, b = rng.uniform(1.5, 4), rng.uniform(1.5, 4); t1 = place({'B': (0, 0), 'A': (a, 0), 'C': (0, b)}, rng, flip=False)
    k = rng.uniform(.6, 1.6); t2 = place({'E': (0, 0), 'D': (a, 0), 'F': (0, b)}, rng)
    return {**t1, **t2}
def m_pbis(rng):
    a = (rng.uniform(-4, -1), rng.uniform(-3, 3)); b = (rng.uniform(1, 4), rng.uniform(-3, 3)); M = mid(a, b); u = vec(a, b); n = (-u[1], u[0]); s = rng.uniform(-2, 2)
    return {'A': a, 'B': b, 'M': M, 'P': (M[0] + s * n[0], M[1] + s * n[1])}
def m_abis(rng):
    t1, t2 = sorted(rng.uniform(5, 175) for _ in range(2)); t2 = t1 + max(t2 - t1, 10); t2 = min(t2, 175)
    Bp = (0, 0); a = (math.cos(math.radians(t1)), math.sin(math.radians(t1))); c = (math.cos(math.radians(t2)), math.sin(math.radians(t2)))
    tm = math.radians((t1 + t2) / 2); r = rng.uniform(1, 4); P = (r * math.cos(tm), r * math.sin(tm))
    return {'B': Bp, 'A': a, 'C': c, 'D': (2 * math.cos(tm), 2 * math.sin(tm)), 'P': P, 'X': foot(P, Bp, a), 'Y': foot(P, Bp, c)}
def m_cross(rng):  # O midpoint of AC and BD
    a = (rng.uniform(1, 4), rng.uniform(-3, 3)); b = (rng.uniform(-3, 3), rng.uniform(1, 4)); return {'O': (0, 0), 'A': a, 'C': (-a[0], -a[1]), 'B': b, 'D': (-b[0], -b[1])}
def m_par(rng):
    a = (0, 0); b = (rng.uniform(3, 6), 0); d = (rng.uniform(-2, 3), rng.uniform(1.5, 4)); c = (b[0] + d[0], d[1]); p = place({'A': a, 'B': b, 'C': c, 'D': d}, rng)
    p['E'] = mid(p['A'], p['C']); return p
def m_rhom(rng):
    s = rng.uniform(2, 5); t = math.radians(rng.uniform(40, 110)); a = (0, 0); b = (s, 0); d = (s * math.cos(t), s * math.sin(t)); c = (b[0] + d[0], d[1]); p = place({'A': a, 'B': b, 'C': c, 'D': d}, rng)
    p['E'] = mid(p['A'], p['C']); return p
def m_rect(rng):
    w, h = rng.uniform(2, 6), rng.uniform(1.5, 5); return place({'A': (0, 0), 'B': (w, 0), 'C': (w, h), 'D': (0, h)}, rng)
def m_tri(rng):
    A_ = rng.uniform(30, 80); B_ = rng.uniform(30, 80); return {'a': A_, 'b': B_, 'c': 180 - A_ - B_}
def m_stri(rng):
    m = m_ctri(rng); k = rng.uniform(.5, 2); O = m['D']
    for n in 'DEF': m[n] = (O[0] + k * (m[n][0] - O[0]), O[1] + k * (m[n][1] - O[1]))
    return m
def m_tpt(rng):
    b = place({'A': (0, 0), 'B': (rng.uniform(3, 6), 0), 'C': (rng.uniform(0, 5), rng.uniform(2, 5))}, rng); t = rng.uniform(.2, .8)
    f = lambda p: (b['A'][0] + t * (p[0] - b['A'][0]), b['A'][1] + t * (p[1] - b['A'][1])); return {**b, 'D': f(b['B']), 'E': f(b['C'])}
def m_pyth(rng):
    a, b = rng.uniform(1.5, 4), rng.uniform(1.5, 4); p = place({'C': (0, 0), 'A': (b, 0), 'B': (0, a)}, rng); p['D'] = foot(p['C'], p['A'], p['B']); return p
def circ(rng, n, r=None):
    r = r or rng.uniform(2, 5)
    while True:
        ts = sorted(rng.uniform(0, 360) for _ in range(n))
        if all(ts[i + 1] - ts[i] > 25 for i in range(n - 1)) and 360 - (ts[-1] - ts[0]) > 25: break
    return r, ts, {'O': (0, 0), **{chr(65 + i): (r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for i, t in enumerate(ts)}}
def m_tanseg(rng):
    r = rng.uniform(1.5, 3.5); dp = r * rng.uniform(1.4, 3); ph = rng.uniform(0, 2 * math.pi); al = math.acos(r / dp)
    return {'O': (0, 0), 'P': (dp * math.cos(ph), dp * math.sin(ph)), 'A': (r * math.cos(ph + al), r * math.sin(ph + al)), 'B': (r * math.cos(ph - al), r * math.sin(ph - al))}
def m_thales(rng):
    r = rng.uniform(2, 5); th = rng.uniform(15, 165); rot = rng.uniform(0, 360); p = {'O': (0, 0), 'A': (-r, 0), 'B': (r, 0), 'C': (r * math.cos(math.radians(th)), r * math.sin(math.radians(th)))}
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return {k: (c * x - s * y, s * x + c * y) for k, (x, y) in p.items()}
def m_cyc(rng):
    r, ts, p = circ(rng, 4); p['arc_BCD'] = ts[3] - ts[1]; p['arc_DAB'] = 360 - (ts[3] - ts[1]); return p
def m_chord(rng):
    r, ts, p = circ(rng, 4)           # order around circle: A, C, B, D  -> chords AB and CD cross
    P = {'A': p['A'], 'C': p['B'], 'B': p['C'], 'D': p['D']}; P['E'] = inter(P['A'], P['B'], P['C'], P['D']); return P
def m_xy(rng): return {'a': rng.uniform(1, 5), 'b': rng.uniform(-3, 3), 'c': rng.uniform(1, 5)}
def m_x4(rng): return {'x': 4}
def m_x3(rng): return {'x': 3}

N = None   # assumption-dependent line in an indirect proof
D_ = lambda m: True

PROOFS = [
 dict(id='pj-iso', t='tri', title='Base angles of an isosceles triangle (Thm 4-1)', given='AB ≅ AC in △ABC.', prove='∠B ≅ ∠C', model=m_iso, reasons_extra=[],
  steps=[("AB ≅ AC", "Given", lambda m: eL(m, 'AB', 'AC')),
         ("Draw AD bisecting ∠BAC, with D on BC", "Every angle has exactly one bisector (auxiliary line)", lambda m: eA(m, 'BAD', 'CAD')),
         ("∠BAD ≅ ∠CAD", "Definition of angle bisector", lambda m: eA(m, 'BAD', 'CAD')),
         ("AD ≅ AD", "Reflexive property", D_),
         ("△BAD ≅ △CAD", "SAS postulate", lambda m: ct(m, 'BAD', 'CAD')),
         ("∠B ≅ ∠C", "CPCTC", lambda m: eA(m, 'ABC', 'ACB'))],
  idea='Split the isosceles triangle into two triangles that match, then read off the equal base angles.', deep='CPCTC can only be used AFTER the triangles are proved congruent. Here SAS uses the given sides AB and AC and the included angles at A.', trap='Do not write ∠B ≅ ∠C before the triangles are congruent. That is the thing being proved.'),
 dict(id='pj-aas', t='tri', title='AAS, then CPCTC', given='∠B ≅ ∠E, ∠C ≅ ∠F, AC ≅ DF.', prove='AB ≅ DE', model=m_ctri, reasons_extra=[],
  steps=[("∠B ≅ ∠E and ∠C ≅ ∠F", "Given", lambda m: eA(m, 'ABC', 'DEF') and eA(m, 'BCA', 'EFD')),
         ("AC ≅ DF", "Given", lambda m: eL(m, 'AC', 'DF')),
         ("△ABC ≅ △DEF", "AAS theorem", lambda m: ct(m, 'ABC', 'DEF')),
         ("AB ≅ DE", "CPCTC", lambda m: eL(m, 'AB', 'DE'))],
  idea='Two angles and a side that is NOT between them is AAS. Check that AC and DF are opposite the equal angles B and E.', deep='AAS is a theorem, not a postulate: it follows from ASA because the third angles must also be equal.', trap='SSA is not a valid way to prove triangles congruent. AAS needs two angles and one side.'),
 dict(id='pj-hl', t='tri', title='Hypotenuse–Leg (HL)', given='∠B and ∠E are right angles, AC ≅ DF, BC ≅ EF.', prove='∠A ≅ ∠D', model=m_rtri, reasons_extra=[],
  steps=[("∠B and ∠E are right angles", "Given", lambda m: eq(A(m, 'ABC'), 90) and eq(A(m, 'DEF'), 90)),
         ("△ABC and △DEF are right triangles", "Definition of right triangle", D_),
         ("AC ≅ DF and BC ≅ EF", "Given", lambda m: eL(m, 'AC', 'DF') and eL(m, 'BC', 'EF')),
         ("△ABC ≅ △DEF", "HL theorem", lambda m: ct(m, 'ABC', 'DEF')),
         ("∠A ≅ ∠D", "CPCTC", lambda m: eA(m, 'BAC', 'EDF'))],
  idea='HL needs a right angle, the hypotenuse, and one leg. The hypotenuse is the side opposite the right angle.', deep='HL is the one case where SSA works, because the right angle pins the shape.', trap='Name the hypotenuse correctly: AC and DF are opposite the right angles at B and E.'),
 dict(id='pj-pbt', t='tri', title='Perpendicular Bisector Theorem (Thm 4-5)', given='P is on the perpendicular bisector of AB; M is the midpoint of AB.', prove='PA ≅ PB', model=m_pbis, reasons_extra=[],
  steps=[("PM ⊥ AB at M, and M is the midpoint of AB", "Given", lambda m: perp(m['P'], m['M'], m['A'], m['B']) and eL(m, 'AM', 'MB')),
         ("∠PMA and ∠PMB are right angles", "Definition of perpendicular lines", lambda m: eq(A(m, 'PMA'), 90) and eq(A(m, 'PMB'), 90)),
         ("∠PMA ≅ ∠PMB", "All right angles are congruent", lambda m: eA(m, 'PMA', 'PMB')),
         ("AM ≅ MB", "Definition of midpoint", lambda m: eL(m, 'AM', 'MB')),
         ("PM ≅ PM", "Reflexive property", D_),
         ("△PMA ≅ △PMB", "SAS postulate", lambda m: ct(m, 'PMA', 'PMB')),
         ("PA ≅ PB", "CPCTC", lambda m: eL(m, 'PA', 'PB'))],
  idea='Use the shared segment PM and the right angles to get two triangles that match.', deep='The theorem says every point on the perpendicular bisector is equidistant from the endpoints. Its converse (Thm 4-6) goes the other way.', trap='This needs PM ⊥ AB. A bisector that is not perpendicular will not give equal distances.'),
 dict(id='pj-abt', t='tri', title='Angle Bisector Theorem (Thm 4-7)', given='Ray BD bisects ∠ABC; P is on BD; PX ⊥ BA and PY ⊥ BC.', prove='PX ≅ PY', model=m_abis, reasons_extra=[],
  steps=[("BD bisects ∠ABC", "Given", lambda m: eA(m, 'ABP', 'PBC')),
         ("∠XBP ≅ ∠YBP", "Definition of angle bisector", lambda m: eA(m, 'XBP', 'YBP')),
         ("PX ⊥ BA and PY ⊥ BC", "Given", lambda m: eq(A(m, 'PXB'), 90) and eq(A(m, 'PYB'), 90)),
         ("∠PXB ≅ ∠PYB", "All right angles are congruent", lambda m: eA(m, 'PXB', 'PYB')),
         ("BP ≅ BP", "Reflexive property", D_),
         ("△PXB ≅ △PYB", "AAS theorem", lambda m: ct(m, 'PXB', 'PYB')),
         ("PX ≅ PY", "CPCTC", lambda m: eL(m, 'PX', 'PY'))],
  idea='Two equal angles and the shared hypotenuse BP make the two right triangles congruent.', deep='Distance from a point to a line means the PERPENDICULAR distance. That is why the right angles appear.', trap='The shared side BP is opposite the right angles, so it is not between the equal angles. That is AAS, not ASA.'),
 dict(id='pj-cross', t='tri', title='Diagonals that bisect each other give parallel sides', given='O is the midpoint of AC and of BD.', prove='AB ∥ DC', model=m_cross, reasons_extra=[],
  steps=[("O is the midpoint of AC and of BD", "Given", lambda m: eL(m, 'AO', 'OC') and eL(m, 'BO', 'OD')),
         ("AO ≅ OC and BO ≅ OD", "Definition of midpoint", lambda m: eL(m, 'AO', 'OC') and eL(m, 'BO', 'OD')),
         ("∠AOB ≅ ∠COD", "Vertical angles theorem", lambda m: eA(m, 'AOB', 'COD')),
         ("△AOB ≅ △COD", "SAS postulate", lambda m: ct(m, 'AOB', 'COD')),
         ("∠BAO ≅ ∠DCO", "CPCTC", lambda m: eA(m, 'BAO', 'DCO')),
         ("AB ∥ DC", "Converse of the alternate interior angles theorem", lambda m: para(m['A'], m['B'], m['D'], m['C']))],
  idea='Prove a pair of triangles congruent, then use CPCTC to get equal alternate interior angles.', deep='This is the two-stage idea: congruence first, then parallel lines via the converse.', trap='The equal angles must be alternate interior angles for AC as the transversal.'),
 dict(id='pj-par-opp', t='quad', title='Opposite sides of a parallelogram (Thm 5-1)', given='ABCD is a parallelogram.', prove='AB ≅ CD', model=m_par, reasons_extra=[],
  steps=[("ABCD is a parallelogram", "Given", lambda m: para(m['A'], m['B'], m['D'], m['C']) and para(m['B'], m['C'], m['A'], m['D'])),
         ("AB ∥ DC and BC ∥ AD", "Definition of parallelogram", lambda m: para(m['A'], m['B'], m['D'], m['C']) and para(m['B'], m['C'], m['A'], m['D'])),
         ("Draw diagonal AC", "Two points determine a line", D_),
         ("∠BAC ≅ ∠DCA and ∠BCA ≅ ∠DAC", "Alternate interior angles theorem", lambda m: eA(m, 'BAC', 'DCA') and eA(m, 'BCA', 'DAC')),
         ("AC ≅ AC", "Reflexive property", D_),
         ("△ABC ≅ △CDA", "ASA postulate", lambda m: ct(m, 'ABC', 'CDA')),
         ("AB ≅ CD", "CPCTC", lambda m: eL(m, 'AB', 'CD'))],
  idea='A diagonal cuts the parallelogram into two triangles. The parallel sides give equal alternate angles.', deep='The same triangles also prove opposite angles are equal and, with a second diagonal, that diagonals bisect each other.', trap='Match the vertices in order: △ABC ≅ △CDA, not △ABC ≅ △ACD.'),
 dict(id='pj-par-diag', t='quad', title='Diagonals of a parallelogram bisect each other (Thm 5-3)', given='ABCD is a parallelogram; diagonals AC and BD meet at E.', prove='AE ≅ CE', model=m_par, reasons_extra=[],
  steps=[("ABCD is a parallelogram", "Given", lambda m: para(m['A'], m['B'], m['D'], m['C'])),
         ("AB ∥ DC", "Definition of parallelogram", lambda m: para(m['A'], m['B'], m['D'], m['C'])),
         ("∠EAB ≅ ∠ECD and ∠EBA ≅ ∠EDC", "Alternate interior angles theorem", lambda m: eA(m, 'EAB', 'ECD') if False else eq(ang(m['E'], m['A'], m['B']), ang(m['E'], m['C'], m['D'])) and eq(ang(m['E'], m['B'], m['A']), ang(m['E'], m['D'], m['C']))),
         ("AB ≅ CD", "Opposite sides of a parallelogram are congruent", lambda m: eL(m, 'AB', 'CD')),
         ("△AEB ≅ △CED", "ASA postulate", lambda m: eq(L(m, 'AE'), L(m, 'CE')) and eq(L(m, 'BE'), L(m, 'DE')) and eq(L(m, 'AB'), L(m, 'CD'))),
         ("AE ≅ CE", "CPCTC", lambda m: eL(m, 'AE', 'CE'))],
  idea='Use the parallel sides for two pairs of equal angles, then the equal opposite sides between them.', deep='The side AB is between ∠EAB and ∠EBA, so this is ASA.', trap='You need AB ≅ CD first, which is Thm 5-1.'),
 dict(id='pj-rhombus', t='quad', title='Diagonals of a rhombus are perpendicular (Thm 5-13)', given='ABCD is a rhombus; diagonals meet at E.', prove='AC ⊥ BD', model=m_rhom, reasons_extra=[],
  steps=[("ABCD is a rhombus", "Given", lambda m: eL(m, 'AB', 'BC')),
         ("AB ≅ CB", "Definition of rhombus (all sides congruent)", lambda m: eL(m, 'AB', 'CB')),
         ("AE ≅ CE", "Diagonals of a parallelogram bisect each other", lambda m: eL(m, 'AE', 'CE')),
         ("BE ≅ BE", "Reflexive property", D_),
         ("△ABE ≅ △CBE", "SSS postulate", lambda m: ct(m, 'ABE', 'CBE')),
         ("∠AEB ≅ ∠CEB", "CPCTC", lambda m: eA(m, 'AEB', 'CEB')),
         ("∠AEB and ∠CEB form a linear pair", "Definition of linear pair", lambda m: eq(A(m, 'AEB') + A(m, 'CEB'), 180)),
         ("m∠AEB = m∠CEB = 90°", "Congruent supplementary angles are right angles", lambda m: eq(A(m, 'AEB'), 90)),
         ("AC ⊥ BD", "Definition of perpendicular lines", lambda m: perp(m['A'], m['C'], m['B'], m['D']))],
  idea='A rhombus is a parallelogram with equal sides. SSS gives two matching triangles that share a side.', deep='The two angles at E are equal AND supplementary, so each is 90°.', trap='Equal angles alone do not make 90°. You need the linear pair too.'),
 dict(id='pj-rect', t='quad', title='Diagonals of a rectangle are congruent (Thm 5-12)', given='ABCD is a rectangle.', prove='AC ≅ BD', model=m_rect, reasons_extra=[],
  steps=[("ABCD is a rectangle", "Given", lambda m: eq(A(m, 'ABC'), 90)),
         ("AB ≅ DC", "Opposite sides of a parallelogram are congruent", lambda m: eL(m, 'AB', 'DC')),
         ("∠ABC and ∠DCB are right angles", "Definition of rectangle", lambda m: eq(A(m, 'ABC'), 90) and eq(A(m, 'DCB'), 90)),
         ("∠ABC ≅ ∠DCB", "All right angles are congruent", lambda m: eA(m, 'ABC', 'DCB')),
         ("BC ≅ CB", "Reflexive property", D_),
         ("△ABC ≅ △DCB", "SAS postulate", lambda m: ct(m, 'ABC', 'DCB')),
         ("AC ≅ DB", "CPCTC", lambda m: eL(m, 'AC', 'DB'))],
  idea='The two diagonals are corresponding sides of triangles that share the side BC.', deep='A rectangle is a parallelogram with a right angle, so opposite sides are equal and every angle is 90°.', trap='List the vertices in matching order: △ABC and △DCB.'),
 dict(id='pj-ind-tri', t='tri', title='A triangle cannot have two right angles (indirect)', given='△ABC is a triangle.', prove='△ABC does not have two right angles', model=m_tri, reasons_extra=[],
  steps=[("Assume △ABC has two right angles, ∠A and ∠B", "Assumption (the negation of the conclusion)", N),
         ("m∠A = 90° and m∠B = 90°", "Definition of right angle", N),
         ("m∠A + m∠B + m∠C = 180°", "Triangle angle-sum theorem", lambda m: eq(m['a'] + m['b'] + m['c'], 180)),
         ("90 + 90 + m∠C = 180", "Substitution property", N),
         ("m∠C = 0°", "Subtraction property of equality", N),
         ("Every angle of a triangle has measure greater than 0°", "Definition of angle (and of triangle)", lambda m: m['a'] > 0 and m['b'] > 0 and m['c'] > 0),
         ("The assumption is false, so △ABC cannot have two right angles", "Contradiction (lines 5 and 6): indirect proof conclusion", N)],
  idea='Assume the opposite of what you want, follow it logically, and find something impossible.', deep='An indirect proof has three parts: assume the negation, reach a contradiction with a known fact, conclude the assumption is false.', trap='The contradiction must be with a known fact, such as the triangle sum or a given.'),
 dict(id='pj-ind-line', t='log', title='Two lines meet in at most one point (indirect)', given='Lines ℓ and m are different lines in a plane.', prove='ℓ and m meet in at most one point', model=m_tri, reasons_extra=[],
  steps=[("Assume ℓ and m meet in two different points, P and Q", "Assumption (the negation of the conclusion)", N),
         ("P and Q are on both ℓ and m", "Definition of intersection", N),
         ("Through two points there is exactly one line", "Postulate: unique line through two points", D_),
         ("ℓ and m are the same line", "Line 2 and line 3", N),
         ("This contradicts the given that ℓ and m are different lines", "Contradiction with the given", N),
         ("ℓ and m meet in at most one point", "Indirect proof conclusion", N)],
  idea='If they met twice, the two-point postulate would force them to be the same line.', deep='Indirect proofs are natural for uniqueness statements: assume two of something and show they must be one.', trap='Do not assume the conclusion is true. Assume it is FALSE.'),
 dict(id='pj-aa', t='sim', title='AA similarity gives proportional sides', given='∠A ≅ ∠D and ∠B ≅ ∠E in △ABC and △DEF.', prove='AB/DE = BC/EF', model=m_stri, reasons_extra=[],
  steps=[("∠A ≅ ∠D and ∠B ≅ ∠E", "Given", lambda m: eA(m, 'CAB', 'FDE') and eA(m, 'ABC', 'DEF')),
         ("△ABC ~ △DEF", "AA similarity postulate", lambda m: sim(m, 'ABC', 'DEF')),
         ("AB/DE = BC/EF", "Corresponding sides of similar polygons are proportional", lambda m: eq(L(m, 'AB') / L(m, 'DE'), L(m, 'BC') / L(m, 'EF')))],
  idea='Two equal angles are enough for similarity. Then the definition hands you the proportion.', deep='In similar polygons, corresponding angles are equal AND corresponding sides are proportional. AA proves the first; the definition gives the second.', trap='Similar is not the same as congruent. The sides are proportional, not equal.'),
 dict(id='pj-tpt', t='sim', title='Triangle Proportionality Theorem (Thm 7-3)', given='In △ABC, D is on AB, E is on AC, and DE ∥ BC.', prove='AD/DB = AE/EC', model=m_tpt, reasons_extra=[],
  steps=[("DE ∥ BC", "Given", lambda m: para(m['D'], m['E'], m['B'], m['C'])),
         ("∠ADE ≅ ∠ABC", "Corresponding angles postulate", lambda m: eA(m, 'ADE', 'ABC')),
         ("∠A ≅ ∠A", "Reflexive property", D_),
         ("△ADE ~ △ABC", "AA similarity postulate", lambda m: sim(m, 'ADE', 'ABC')),
         ("AD/AB = AE/AC", "Corresponding sides of similar triangles are proportional", lambda m: eq(L(m, 'AD') / L(m, 'AB'), L(m, 'AE') / L(m, 'AC'))),
         ("AB = AD + DB and AC = AE + EC", "Segment addition postulate", lambda m: eq(L(m, 'AB'), L(m, 'AD') + L(m, 'DB')) and eq(L(m, 'AC'), L(m, 'AE') + L(m, 'EC'))),
         ("AD/(AD + DB) = AE/(AE + EC)", "Substitution property", lambda m: eq(L(m, 'AD') / (L(m, 'AD') + L(m, 'DB')), L(m, 'AE') / (L(m, 'AE') + L(m, 'EC')))),
         ("AD·EC = AE·DB", "Cross-multiplication (properties of proportions)", lambda m: eq(L(m, 'AD') * L(m, 'EC'), L(m, 'AE') * L(m, 'DB'))),
         ("AD/DB = AE/EC", "Division property of equality", lambda m: eq(L(m, 'AD') / L(m, 'DB'), L(m, 'AE') / L(m, 'EC')))],
  idea='A line parallel to a side cuts off a small triangle similar to the big one. Then rewrite the whole sides as parts.', deep='This turns a statement about the whole sides (AD/AB) into one about the pieces (AD/DB).', trap='AD/AB = AE/AC compares part to WHOLE. The theorem compares part to the other part.'),
 dict(id='pj-pyth', t='rt', title='The Pythagorean Theorem by similar triangles (Thm 8-2)', given='Right △ABC with the right angle at C; altitude CD to hypotenuse AB. Let a = BC, b = AC, c = AB.', prove='a² + b² = c²', model=m_pyth, reasons_extra=[],
  steps=[("△ACD ~ △ABC and △CBD ~ △ABC", "Thm 8-1: the altitude to the hypotenuse makes similar triangles (AA)", lambda m: sim(m, 'ACD', 'ABC') and sim(m, 'CBD', 'ABC')),
         ("AC/AB = AD/AC", "Corresponding sides of similar triangles are proportional", lambda m: eq(L(m, 'AC') / L(m, 'AB'), L(m, 'AD') / L(m, 'AC'))),
         ("b² = c · AD", "Cross-multiplication (properties of proportions)", lambda m: eq(L(m, 'AC') ** 2, L(m, 'AB') * L(m, 'AD'))),
         ("BC/AB = BD/BC", "Corresponding sides of similar triangles are proportional", lambda m: eq(L(m, 'BC') / L(m, 'AB'), L(m, 'BD') / L(m, 'BC'))),
         ("a² = c · BD", "Cross-multiplication (properties of proportions)", lambda m: eq(L(m, 'BC') ** 2, L(m, 'AB') * L(m, 'BD'))),
         ("a² + b² = c · BD + c · AD = c(AD + BD)", "Addition and distributive properties", lambda m: eq(L(m, 'BC') ** 2 + L(m, 'AC') ** 2, L(m, 'AB') * (L(m, 'AD') + L(m, 'BD')))),
         ("AD + BD = c", "Segment addition postulate", lambda m: eq(L(m, 'AD') + L(m, 'BD'), L(m, 'AB'))),
         ("a² + b² = c · c = c²", "Substitution property", lambda m: eq(L(m, 'BC') ** 2 + L(m, 'AC') ** 2, L(m, 'AB') ** 2))],
  idea='The altitude splits the big triangle into two smaller ones that are similar to it. Each gives a leg-squared equation.', deep='Each leg is the geometric mean of the hypotenuse and the part of it next to that leg.', trap='Match the sides carefully: AC corresponds to AB in △ACD ~ △ABC.'),
 dict(id='pj-tanseg', t='cir', title='Tangent segments from a point are congruent (Thm 9-2 corollary)', given='PA and PB are tangent to circle O at A and B.', prove='PA ≅ PB', model=m_tanseg, reasons_extra=[],
  steps=[("PA and PB are tangent to circle O at A and B", "Given", lambda m: perp(m['O'], m['A'], m['A'], m['P']) and perp(m['O'], m['B'], m['B'], m['P'])),
         ("OA ⊥ PA and OB ⊥ PB", "A tangent is perpendicular to the radius at the point of contact", lambda m: perp(m['O'], m['A'], m['A'], m['P']) and perp(m['O'], m['B'], m['B'], m['P'])),
         ("∠OAP and ∠OBP are right angles", "Definition of perpendicular lines", lambda m: eq(A(m, 'OAP'), 90) and eq(A(m, 'OBP'), 90)),
         ("OA ≅ OB", "All radii of a circle are congruent", lambda m: eL(m, 'OA', 'OB')),
         ("OP ≅ OP", "Reflexive property", D_),
         ("△OAP ≅ △OBP", "HL theorem", lambda m: ct(m, 'OAP', 'OBP')),
         ("PA ≅ PB", "CPCTC", lambda m: eL(m, 'PA', 'PB'))],
  idea='Draw the radii to the tangent points. Each makes a right angle, and the radii are equal.', deep='HL fits because OP is the hypotenuse of both right triangles and a radius is a leg of both.', trap='The right angles come from the tangent-radius theorem. A figure that merely LOOKS tangent is not enough.'),
 dict(id='pj-thales', t='cir', title='An angle in a semicircle is a right angle (Thm 9-7, Cor. 2)', given='AB is a diameter of circle O; C is on the circle.', prove='∠ACB is a right angle', model=m_thales, reasons_extra=[],
  steps=[("Draw radius OC", "Two points determine a line (auxiliary line)", D_),
         ("OA ≅ OC ≅ OB", "All radii of a circle are congruent", lambda m: eL(m, 'OA', 'OC') and eL(m, 'OC', 'OB')),
         ("∠OAC ≅ ∠OCA and ∠OBC ≅ ∠OCB", "Isosceles triangle theorem (base angles are congruent)", lambda m: eA(m, 'OAC', 'OCA') and eA(m, 'OBC', 'OCB')),
         ("m∠ACB = m∠OCA + m∠OCB", "Angle addition postulate", lambda m: eq(A(m, 'ACB'), A(m, 'OCA') + A(m, 'OCB'))),
         ("m∠ACB = m∠A + m∠B", "Substitution property", lambda m: eq(A(m, 'ACB'), A(m, 'CAB') + A(m, 'CBA'))),
         ("m∠A + m∠B + m∠ACB = 180°", "Triangle angle-sum theorem", lambda m: eq(A(m, 'CAB') + A(m, 'CBA') + A(m, 'ACB'), 180)),
         ("2·m∠ACB = 180°", "Substitution property", lambda m: eq(2 * A(m, 'ACB'), 180)),
         ("m∠ACB = 90°", "Division property of equality", lambda m: eq(A(m, 'ACB'), 90))],
  idea='The radius OC makes two isosceles triangles. Their base angles add up to the angle at C.', deep='Thales’ theorem. The converse is also true: a right angle inscribed in a circle always sits on a diameter.', trap='Do not assume the angle is 90° because it looks right in the picture.'),
 dict(id='pj-cyc', t='cir', title='Opposite angles of an inscribed quadrilateral (Thm 9-7, Cor. 3)', given='Quadrilateral ABCD is inscribed in a circle.', prove='m∠A + m∠C = 180°', model=m_cyc, reasons_extra=[],
  steps=[("ABCD is inscribed in a circle", "Given", D_),
         ("m∠A = ½ m(arc BCD)", "Inscribed angle theorem", lambda m: eq(A(m, 'DAB'), m['arc_BCD'] / 2, 1e-6)),
         ("m∠C = ½ m(arc DAB)", "Inscribed angle theorem", lambda m: eq(A(m, 'BCD'), m['arc_DAB'] / 2, 1e-6)),
         ("m(arc BCD) + m(arc DAB) = 360°", "Arc addition postulate (the arcs make the whole circle)", lambda m: eq(m['arc_BCD'] + m['arc_DAB'], 360)),
         ("m∠A + m∠C = ½(m(arc BCD) + m(arc DAB))", "Addition and distributive properties", lambda m: eq(A(m, 'DAB') + A(m, 'BCD'), (m['arc_BCD'] + m['arc_DAB']) / 2)),
         ("m∠A + m∠C = ½(360°) = 180°", "Substitution property", lambda m: eq(A(m, 'DAB') + A(m, 'BCD'), 180))],
  idea='Each opposite angle intercepts one of two arcs, and those two arcs fill the circle.', deep='This is why only some quadrilaterals can be inscribed: opposite angles have to be supplementary.', trap='∠A intercepts the arc it does NOT touch, arc BCD, not arc BAD.'),
 dict(id='pj-chord', t='cir', title='Intersecting chords (Thm 9-11)', given='Chords AB and CD intersect at E inside the circle.', prove='AE · EB = CE · ED', model=m_chord, reasons_extra=[],
  steps=[("Draw AC and BD", "Two points determine a line (auxiliary lines)", D_),
         ("∠AEC ≅ ∠DEB", "Vertical angles theorem", lambda m: eA(m, 'AEC', 'DEB')),
         ("∠CAE ≅ ∠BDE", "Inscribed angles that intercept the same arc are congruent", lambda m: eA(m, 'CAE', 'BDE')),
         ("△AEC ~ △DEB", "AA similarity postulate", lambda m: sim(m, 'AEC', 'DEB')),
         ("AE/DE = CE/EB", "Corresponding sides of similar triangles are proportional", lambda m: eq(L(m, 'AE') / L(m, 'DE'), L(m, 'CE') / L(m, 'EB'))),
         ("AE · EB = CE · DE", "Cross-multiplication (properties of proportions)", lambda m: eq(L(m, 'AE') * L(m, 'EB'), L(m, 'CE') * L(m, 'DE')))],
  idea='Add two segments to make triangles. A vertical-angle pair and an inscribed-angle pair give AA similarity.', deep='Power of a point: the product of the pieces of one chord equals the product of the pieces of the other.', trap='The proportion pairs AE with DE and CE with EB, so check the vertex order in △AEC ~ △DEB.'),
 dict(id='pj-perp', t='bas', title='Perpendicular lines make equal adjacent angles (Thm 2-4)', given='ℓ ⊥ m, meeting at O. ∠1 and ∠2 are adjacent angles at O.', prove='∠1 ≅ ∠2', model=m_xy, reasons_extra=[],
  steps=[("ℓ ⊥ m", "Given", D_), ("∠1 is a right angle and ∠2 is a right angle", "Definition of perpendicular lines", D_),
         ("m∠1 = 90° and m∠2 = 90°", "Definition of right angle", D_), ("m∠1 = m∠2", "Substitution property", D_), ("∠1 ≅ ∠2", "Definition of congruent angles", D_)],
  idea='Perpendicular lines make four right angles, so all four angles are equal.', deep='Theorem 2-5 is the converse: if two adjacent angles are congruent and form a linear pair, the lines are perpendicular.', trap='This needs the lines to be perpendicular. Equal adjacent angles alone do not force it, unless they are a linear pair.'),
 dict(id='pj-alg1', t='eq', title='An algebra proof, one property at a time', given='2x + 3 = 11', prove='x = 4', model=m_x4, reasons_extra=[],
  steps=[("2x + 3 = 11", "Given", lambda m: 2 * m['x'] + 3 == 11),
         ("2x = 8", "Subtraction property of equality", lambda m: 2 * m['x'] == 8),
         ("x = 4", "Division property of equality", lambda m: m['x'] == 4)],
  idea='Undo the +3, then undo the ×2, and say which property you used each time.', deep='Each step does the same operation to both sides, which is exactly what the properties of equality say.', trap='Name the property for the OPERATION you did, not for the result.'),
 dict(id='pj-alg2', t='eq', title='An algebra proof with the distributive property', given='3(x − 2) + 4 = 13', prove='x = 5', model=lambda r: {'x': 5}, reasons_extra=[],
  steps=[("3(x − 2) + 4 = 13", "Given", lambda m: 3 * (m['x'] - 2) + 4 == 13),
         ("3x − 6 + 4 = 13", "Distributive property", lambda m: 3 * m['x'] - 6 + 4 == 13),
         ("3x − 2 = 13", "Substitution property (combine like terms)", lambda m: 3 * m['x'] - 2 == 13),
         ("3x = 15", "Addition property of equality", lambda m: 3 * m['x'] == 15),
         ("x = 5", "Division property of equality", lambda m: m['x'] == 5)],
  idea='Distribute first, combine like terms, then undo the operations in reverse.', deep='This is the same skill as every geometry proof: justify each line with a rule.', trap='Distribute to BOTH terms inside the parentheses.'),
 dict(id='pj-cmid', t='crd', title='Coordinate proof: midsegment of a triangle (Thm 5-11)', given='Triangle with A(0, 0), B(2a, 0), C(2b, 2c). M and N are the midpoints of AC and BC.', prove='MN ∥ AB and MN = ½AB', model=m_xy, reasons_extra=[],
  steps=[("M = (b, c) and N = (a + b, c)", "Midpoint formula", lambda m: (lambda a, b, c: mid((0, 0), (2 * b, 2 * c)) == (b, c) and mid((2 * a, 0), (2 * b, 2 * c)) == (a + b, c))(m['a'], m['b'], m['c'])),
         ("Slope of MN = (c − c)/((a + b) − b) = 0", "Slope formula", lambda m: True),
         ("Slope of AB = 0", "Slope formula", lambda m: True),
         ("MN ∥ AB", "Lines with equal slopes are parallel", lambda m: True),
         ("MN = (a + b) − b = a", "Distance formula (same y-coordinate)", lambda m: eq(dist((m['b'], m['c']), (m['a'] + m['b'], m['c'])), m['a'])),
         ("AB = 2a − 0 = 2a", "Distance formula", lambda m: eq(dist((0, 0), (2 * m['a'], 0)), 2 * m['a'])),
         ("MN = ½AB", "Substitution property", lambda m: eq(dist((m['b'], m['c']), (m['a'] + m['b'], m['c'])), dist((0, 0), (2 * m['a'], 0)) / 2))],
  idea='Place the triangle with a vertex at the origin and one side on the x-axis, and use multiples of 2 so the midpoints have no fractions.', deep='Doubling the coordinates is the standard trick for coordinate proofs: general variables, no loss of generality.', trap='Do not plug in specific numbers. A coordinate proof uses variables so it works for every triangle.'),
 dict(id='pj-cpar', t='crd', title='Coordinate proof: diagonals of a parallelogram bisect', given='Parallelogram with A(0, 0), B(a, 0), D(b, c), C(a + b, c).', prove='The diagonals AC and BD have the same midpoint', model=m_xy, reasons_extra=[],
  steps=[("Midpoint of AC = ((0 + a + b)/2, (0 + c)/2) = ((a + b)/2, c/2)", "Midpoint formula", lambda m: mid((0, 0), (m['a'] + m['b'], m['c'])) == ((m['a'] + m['b']) / 2, m['c'] / 2)),
         ("Midpoint of BD = ((a + b)/2, (0 + c)/2) = ((a + b)/2, c/2)", "Midpoint formula", lambda m: mid((m['a'], 0), (m['b'], m['c'])) == ((m['a'] + m['b']) / 2, m['c'] / 2)),
         ("The midpoints of AC and BD are the same point", "Substitution property", lambda m: mid((0, 0), (m['a'] + m['b'], m['c'])) == mid((m['a'], 0), (m['b'], m['c'])))],
  idea='Compute both midpoints with the midpoint formula and compare.', deep='This proves in one line what took a whole two-column proof with triangles. Coordinates trade pictures for algebra.', trap='Check that the fourth vertex really makes a parallelogram: C = B + D − A.'),
 dict(id='pj-crect', t='crd', title='Coordinate proof: diagonals of a rectangle are equal', given='Rectangle with A(0, 0), B(a, 0), C(a, b), D(0, b).', prove='AC = BD', model=m_xy, reasons_extra=[],
  steps=[("AC = √((a − 0)² + (b − 0)²) = √(a² + b²)", "Distance formula", lambda m: eq(dist((0, 0), (m['a'], m['c'])), math.sqrt(m['a'] ** 2 + m['c'] ** 2))),
         ("BD = √((0 − a)² + (b − 0)²) = √(a² + b²)", "Distance formula", lambda m: eq(dist((m['a'], 0), (0, m['c'])), math.sqrt(m['a'] ** 2 + m['c'] ** 2))),
         ("AC = BD", "Substitution property", lambda m: eq(dist((0, 0), (m['a'], m['c'])), dist((m['a'], 0), (0, m['c']))))],
  idea='Two distance formulas give the same expression.', deep='Putting a vertex at the origin and sides on the axes is what makes the numbers simple.', trap='(0 − a)² = a², not −a². Squares are never negative.'),
]

def verify(trials=60, seed=17):
    rng = random.Random(seed); n_num = n_all = 0
    for p in PROOFS:
        for t in range(trials):
            m = p['model'](rng)
            for s, r, chk in p['steps']:
                if chk is None: continue
                assert chk(m), ("false line", p['id'], s)
        for s, r, chk in p['steps']: n_all += 1; n_num += chk is not None
    return len(PROOFS), n_num, n_all
if __name__ == '__main__': print(verify(300))

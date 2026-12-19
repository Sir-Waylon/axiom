"""Bridge lessons and questions: where the tracks overlap.

Six bridges (see curriculum.BRIDGES). Each has a lesson that follows the standard flow
(goal + prerequisite check, picture or worked example, guided practice, mastery check) and 7-11 questions that follow the
question-writing rules:
  * every wrong multiple-choice option is one named mistake (curriculum.MISTAKES), never a random number
  * formats rotate: direct solve, spot-the-error, which-method, representation transfer (picture to equation)
  * two progressive hints (concept/setup, then first step) that never state the answer
  * every solution line says why (the rule or theorem), and a "Watch out for" line names the usual slip
  * angle units are always stated, and every answer is computed in code before it is written down."""
import math
from fractions import Fraction
import curriculum as C

PI = math.pi


# ------------------------------------------------------------------ figures (native SVG, no libraries)
def _svg(w, h, inner, label):
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}" font-family="Arial,sans-serif" '
            f'font-size="12" fill="none" stroke="#111" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>')


def _t(x, y, s, anchor='middle', size=12, weight=400, fill='#111'):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}" stroke="none">{s}</text>'


class Plane:
    """A coordinate plane with whole-number grid lines; maps math coordinates to pixels."""
    def __init__(self, xmin, xmax, ymin, ymax, step, pad=26):
        self.xmin, self.xmax, self.ymin, self.ymax, self.k, self.pad = xmin, xmax, ymin, ymax, step, pad
        self.w = pad * 2 + (xmax - xmin) * step; self.h = pad * 2 + (ymax - ymin) * step
    def X(self, x): return self.pad + (x - self.xmin) * self.k
    def Y(self, y): return self.pad + (self.ymax - y) * self.k
    def base(self):
        s = ''
        for x in range(self.xmin, self.xmax + 1):
            s += f'<line x1="{self.X(x):.1f}" y1="{self.Y(self.ymin):.1f}" x2="{self.X(x):.1f}" y2="{self.Y(self.ymax):.1f}" stroke="#d0d4dc" stroke-width="1"/>'
        for y in range(self.ymin, self.ymax + 1):
            s += f'<line x1="{self.X(self.xmin):.1f}" y1="{self.Y(y):.1f}" x2="{self.X(self.xmax):.1f}" y2="{self.Y(y):.1f}" stroke="#d0d4dc" stroke-width="1"/>'
        s += f'<line x1="{self.X(self.xmin):.1f}" y1="{self.Y(0):.1f}" x2="{self.X(self.xmax):.1f}" y2="{self.Y(0):.1f}" stroke-width="2"/>'
        s += f'<line x1="{self.X(0):.1f}" y1="{self.Y(self.ymin):.1f}" x2="{self.X(0):.1f}" y2="{self.Y(self.ymax):.1f}" stroke-width="2"/>'
        for x in range(self.xmin, self.xmax + 1):
            if x: s += _t(self.X(x), self.Y(0) + 14, str(x).replace('-', '\u2212'), size=10)
        for y in range(self.ymin, self.ymax + 1):
            if y: s += _t(self.X(0) - 5, self.Y(y) + 4, str(y).replace('-', '\u2212'), 'end', size=10)
        return s


def fig_unit_circle(deg, label, legs=False):
    cx = cy = 120; R = 90; a = math.radians(deg)
    px, py = cx + R * math.cos(a), cy - R * math.sin(a)
    s = f'<line x1="10" y1="{cy}" x2="230" y2="{cy}"/><line x1="{cx}" y1="10" x2="{cx}" y2="230"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{R}"/>'
    s += _t(cx + R + 4, cy + 14, '1', 'start', 11) + _t(cx - R - 4, cy + 14, '\u22121', 'end', 11) + _t(cx + 6, cy - R - 3, '1', 'start', 11) + _t(cx + 6, cy + R + 12, '\u22121', 'start', 11)
    if legs:
        s += f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{cy}" stroke="#a61e4d" stroke-width="2.4" stroke-dasharray="5 3"/>'
        s += f'<line x1="{px:.1f}" y1="{cy}" x2="{cx}" y2="{cy}" stroke="#0b6e4f" stroke-width="2.4" stroke-dasharray="5 3"/>'
        s += _t(px + 6, (py + cy) / 2, 'sin \u03b8', 'start', 12, 700, '#a61e4d') + _t((px + cx) / 2, cy + (15 if py < cy else -6), 'cos \u03b8', 'middle', 12, 700, '#0b6e4f')
    s += f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="#2b3ed6" stroke-width="2.6"/>'
    r2 = 24; ax, ay = cx + r2 * math.cos(a), cy - r2 * math.sin(a)
    s += f'<path d="M {cx + r2} {cy} A {r2} {r2} 0 {1 if deg > 180 else 0} 0 {ax:.1f} {ay:.1f}" stroke="#2b3ed6"/>'
    mid = math.radians(deg / 2)
    s += _t(cx + 40 * math.cos(mid) + 4, cy - 40 * math.sin(mid) + 4, f'{deg}\u00b0' if not legs else '\u03b8', 'middle', 12, 700, '#2b3ed6')
    s += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="#2b3ed6" stroke="none"/>'
    lx = px + (9 if math.cos(a) >= 0 else -9); ly = py + (-8 if math.sin(a) >= 0 else 16)
    s += _t(lx, ly, 'P', 'middle', 13, 700, '#2b3ed6')
    return _svg(240, 240, s, label)


def fig_wave(A, B, D, label, cos=False, xmax_pi=2):
    """y = A sin(Bx) + D (or cos) on [0, xmax_pi*pi]."""
    x0, x1, yb, k = 44, 304, 168, 22   # left, right, y of v=-2, px per unit
    Xp = lambda t: x0 + t / (xmax_pi * PI) * (x1 - x0)
    Yp = lambda v: yb - (v + 2) * k
    s = ''
    for v in range(-2, 5):
        s += f'<line x1="{x0}" y1="{Yp(v):.1f}" x2="{x1}" y2="{Yp(v):.1f}" stroke="#d0d4dc" stroke-width="1"/>'
        s += _t(x0 - 6, Yp(v) + 4, str(v).replace('-', '\u2212'), 'end', 10)
    names = ['0', '\u03c0/2', '\u03c0', '3\u03c0/2', '2\u03c0']
    for i in range(5):
        t = i * PI / 2
        s += f'<line x1="{Xp(t):.1f}" y1="{Yp(4):.1f}" x2="{Xp(t):.1f}" y2="{Yp(-2):.1f}" stroke="#d0d4dc" stroke-width="1"/>' + _t(Xp(t), Yp(-2) + 16, names[i], size=10)
    s += f'<line x1="{x0}" y1="{Yp(0):.1f}" x2="{x1 + 6}" y2="{Yp(0):.1f}" stroke-width="2"/><line x1="{x0}" y1="{Yp(4):.1f}" x2="{x0}" y2="{Yp(-2):.1f}" stroke-width="2"/>'
    f = math.cos if cos else math.sin
    pts = ' '.join(f'{Xp(t):.1f},{Yp(A * f(B * t) + D):.1f}' for t in [i * xmax_pi * PI / 160 for i in range(161)])
    s += f'<polyline points="{pts}" stroke="#2b3ed6" stroke-width="2.6"/>'
    return _svg(320, 196, s, label)


def fig_triangles_reflect():
    pl = Plane(-5, 5, -1, 4, 22)
    s = pl.base()
    A, B, Cc = (1, 1), (4, 1), (1, 3)
    for tri, col, names in (((A, B, Cc), '#2b3ed6', 'ABC'), (((-1, 1), (-4, 1), (-1, 3)), '#a61e4d', "A'B'C'")):
        pts = ' '.join(f'{pl.X(x):.1f},{pl.Y(y):.1f}' for x, y in tri)
        s += f'<polygon points="{pts}" stroke="{col}" stroke-width="2.4" fill="{col}" fill-opacity=".10"/>'
        for (x, y), n in zip(tri, names if names == 'ABC' else ['A\u2032', 'B\u2032', 'C\u2032']):
            s += _t(pl.X(x) + (8 if x > 0 else -8), pl.Y(y) + (14 if y == 1 else -7), n, 'middle', 12, 700, col)
    return _svg(pl.w, pl.h, s, 'Triangle ABC with vertices (1, 1), (4, 1), (1, 3) and its image A prime B prime C prime with vertices (-1, 1), (-4, 1), (-1, 3)')


def fig_abs_shift(h, k, label):
    pl = Plane(-3, 7, -5, 4, 22)
    s = pl.base()
    pts = ' '.join(f'{pl.X(x):.1f},{pl.Y(abs(x - h) + k):.1f}' for x in [pl.xmin + i * .25 for i in range((pl.xmax - pl.xmin) * 4 + 1)] if pl.ymin <= abs(x - h) + k <= pl.ymax)
    s += f'<polyline points="{pts}" stroke="#2b3ed6" stroke-width="2.6"/>'
    return _svg(pl.w, pl.h, s, label)


def fig_circle(h, k, r, label):
    pl = Plane(-5, 4, -2, 5, 24)
    s = pl.base()
    s += f'<circle cx="{pl.X(h):.1f}" cy="{pl.Y(k):.1f}" r="{r * pl.k}" stroke="#2b3ed6" stroke-width="2.6"/>'
    s += f'<circle cx="{pl.X(h):.1f}" cy="{pl.Y(k):.1f}" r="3.5" fill="#2b3ed6" stroke="none"/>'
    return _svg(pl.w, pl.h, s, label)


def fig_right_triangle(a, b, label):
    sx = 8
    s = f'<polygon points="30,150 {30 + b * sx:.0f},150 30,{150 - a * sx:.0f}" stroke-width="2.2"/>'
    s += '<path d="M 30 136 L 44 136 L 44 150" stroke-width="1.6"/>'
    s += _t(30 + b * sx / 2, 168, f'{b}', size=13, weight=700) + _t(18, 150 - a * sx / 2 + 4, f'{a}', 'end', 13, 700)
    s += _t(30 + b * sx / 2 + 8, 150 - a * sx / 2 - 6, 'c', 'start', 13, 700) + _t(24, 168, 'C', 'end', 12, 700, '#a61e4d')
    return _svg(260, 184, s, label)


# ------------------------------------------------------------------ helpers
def _prereq(B, t, bridge):
    src = next(b['from'] for b in C.BRIDGES if b['id'] == bridge)
    return list(dict.fromkeys([src] + C.PREREQ[t]))


def build(B):
    """Add the bridge questions to bank B. Returns {bridge_id: {ids: {...}}} for the lesson builder."""
    ids = {}
    cur = {'br': None, 'n': 0}

    def reg(bridge, key, d):
        d['bridge'] = bridge; ids.setdefault(bridge, {})[key] = d['id']; return d

    def mc(bridge, key, t, l, q, ans, wrongs, sol, fp, hints, trap, b=None, svg=None):
        assert len(wrongs) == 3, key
        for _, m in wrongs: assert m in C.MISTAKES, (key, m)
        assert len({m for _, m in wrongs}) == 3, ("one distinct misconception per distractor", key)
        d = B.mcq(t, l, q, ans, [w for w, _ in wrongs], sol, fp, b=b, mis=[m for _, m in wrongs], hints=hints, trap=trap, svg=svg, prereq=_prereq(B, t, bridge))
        return reg(bridge, key, d)

    def nm(bridge, key, t, l, q, v, sol, fp, hints, trap, b=None, show=None, svg=None, tol=0.005):
        d = B.num(t, l, q, v, sol, fp, b=b, show=show, tol=tol, hints=hints, trap=trap, svg=svg, prereq=_prereq(B, t, bridge))
        return reg(bridge, key, d)

    # ======================================================= B1: right triangle -> unit circle
    b1 = 'br-rt-tc'
    assert math.isclose(6 / 10, 0.6)
    nm(b1, 'pre', 'rt', 1, 'A right triangle has hypotenuse 10 and a side of length 6 opposite angle \u03b8. What is sin \u03b8? Give a decimal.', 0.6,
       ['Sine is **opposite \u00f7 hypotenuse**. Why: that is the definition of sine in a right triangle.', 'The opposite side is 6 and the hypotenuse is 10, so sin \u03b8 = 6 \u00f7 10. Why: substitute the two lengths.', '6 \u00f7 10 = 0.6.'],
       'br1-soh', ['Sine compares the side opposite the angle with the hypotenuse.', 'Write opposite \u00f7 hypotenuse using the two numbers in the question, then divide.'],
       'Watch out for: putting the hypotenuse on top. The hypotenuse is always the denominator for sine and cosine.', b=-1.2)
    assert math.isclose(math.sin(math.radians(30)), 0.5)
    nm(b1, 'y30', 'tc', 1, 'A point P is on the unit circle (radius 1) at an angle of 30\u00b0 from the positive x-axis. What is the y-coordinate of P? Give a decimal.', 0.5,
       ['On the **unit circle** the hypotenuse is 1. Why: the radius of the unit circle is 1.', 'So the height of P is sin 30\u00b0 \u00f7 1 = sin 30\u00b0. Why: sine = opposite \u00f7 hypotenuse.', 'The side opposite 30\u00b0 is half the hypotenuse. Why: the **30\u00b0\u201360\u00b0\u201390\u00b0 theorem**.', 'So y = 0.5.'],
       'br1-height', ['On the unit circle the hypotenuse is 1, so the height of the point is the sine of the angle.', 'In a 30\u00b0\u201360\u00b0\u201390\u00b0 triangle the side opposite 30\u00b0 is half the hypotenuse.'],
       'Watch out for: giving the width (cos 30\u00b0 \u2248 0.87). Height is sine and width is cosine.', b=-1.0)
    assert math.isclose(math.sqrt(1 - 0.6 ** 2), 0.8)
    mc(b1, 'pyth', 'tc', 2, 'A point on the unit circle in quadrant I has x-coordinate 0.6. What is its y-coordinate?', '0.8',
       [('\u22120.8', 'sign'), ('0.4', 'no-pyth'), ('0.64', 'no-sqrt')],
       ['Points on the unit circle satisfy x\u00b2 + y\u00b2 = 1. Why: the distance from the origin is 1, by the **Pythagorean theorem**.', '0.6\u00b2 + y\u00b2 = 1, so y\u00b2 = 1 \u2212 0.36 = 0.64. Why: subtract 0.36 from both sides.', 'y = 0.8. Why: take the positive root because quadrant I has positive y.'],
       'br1-pyth', ['Every point on the unit circle satisfies x\u00b2 + y\u00b2 = 1.', 'Put x = 0.6 into x\u00b2 + y\u00b2 = 1 and solve for y\u00b2 first.'],
       'Watch out for: stopping at y\u00b2 = 0.64. That is y squared, not y.', b=0.1)
    assert math.isclose(-math.sqrt(1 - (7 / 25) ** 2), -0.96)
    nm(b1, 'q3', 'tc', 3, 'A point on the unit circle in quadrant III has x-coordinate \u22127/25. What is its y-coordinate? Give a decimal.', -0.96,
       ['Points on the unit circle satisfy x\u00b2 + y\u00b2 = 1. Why: the distance from the origin is 1.', '(7/25)\u00b2 = 49/625, so y\u00b2 = 1 \u2212 49/625 = 576/625. Why: subtract from both sides.', 'y = \u00b124/25. Why: a square root has two values, so check the quadrant.', 'Quadrant III has negative y, so y = \u22120.96.'],
       'br1-q3', ['Use x\u00b2 + y\u00b2 = 1 for points on the unit circle.', 'Find y\u00b2 first, then take the square root and choose the sign from the quadrant.'],
       'Watch out for: forgetting the sign. In quadrant III both coordinates are negative.', b=0.9, show='-0.96')
    mc(b1, 'spot150', 'tc', 3,
       'A student finds the point on the unit circle at 150\u00b0 and writes:\n1. The reference angle is 180\u00b0 \u2212 150\u00b0 = 30\u00b0.\n2. At 30\u00b0, cos = \u221a3/2 and sin = 1/2.\n3. In quadrant II both coordinates are positive.\n4. So P = (\u221a3/2, 1/2).\nWhich line has the first mistake?',
       'Line 3', [('Line 1', 'ref-angle'), ('Line 2', 'swap'), ('Line 4', 'xy-order')],
       ['The reference angle is 180\u00b0 \u2212 150\u00b0 = 30\u00b0. Why: 150\u00b0 is in quadrant II, so subtract it from 180\u00b0. Line 1 is fine.', 'At 30\u00b0, cos = \u221a3/2 and sin = 1/2. Why: values from the 30\u00b0\u201360\u00b0\u201390\u00b0 triangle. Line 2 is fine.', 'In quadrant II, x is **negative** and y is positive. Why: quadrant II is left of the y-axis and above the x-axis. Line 3 is the first mistake.', 'The correct point is P = (\u2212\u221a3/2, 1/2).'],
       'br1-spot', ['Check each line against what you know: reference angle, then the values, then the signs, then the coordinates.', 'Lines 1 and 2 are about the 30\u00b0 triangle. Ask whether the signs you meet match quadrant II.'],
       'Watch out for: signs. The reference angle gives the size, the quadrant gives the sign.', b=0.8)
    mc(b1, 'method', 'tc', 2, 'You know cos \u03b8 = 5/13 and that \u03b8 is in quadrant I. Which method finds sin \u03b8?',
       'Use sin\u00b2 \u03b8 + cos\u00b2 \u03b8 = 1, the unit circle\u2019s x\u00b2 + y\u00b2 = 1',
       [('Use the law of sines, which needs a side and its opposite angle', 'law-mix'), ('Use sin \u03b8 = 1 \u2212 cos \u03b8', 'no-pyth'), ('Use sin \u03b8 = 1 \u00f7 cos \u03b8', 'invert')],
       ['Cosine and sine are the x- and y-coordinates of a point on the unit circle. Why: this is the definition on the unit circle.', 'So cos\u00b2 \u03b8 + sin\u00b2 \u03b8 = 1. Why: x\u00b2 + y\u00b2 = 1 for every point on the circle.', 'Solve that equation for sin \u03b8. Why: it is the only equation that links the two values with the information given.'],
       'br1-method', ['The question gives one coordinate of a point on the unit circle and asks for the other.', 'Which equation is true for every point on the unit circle?'],
       'Watch out for: treating the identity like a plain sum. It has squares: sin\u00b2 \u03b8 + cos\u00b2 \u03b8 = 1.', b=0.2)
    assert math.isclose(math.sqrt(1 - (5 / 13) ** 2), 12 / 13)
    nm(b1, 'sin12', 'tc', 2, 'cos \u03b8 = 5/13 and \u03b8 is in quadrant I. What is sin \u03b8? Give a fraction or decimal.', 12 / 13,
       ['Use sin\u00b2 \u03b8 + cos\u00b2 \u03b8 = 1. Why: the unit-circle identity.', 'sin\u00b2 \u03b8 = 1 \u2212 25/169 = 144/169. Why: subtract (5/13)\u00b2 from both sides.', 'sin \u03b8 = 12/13. Why: take the positive root because sine is positive in quadrant I.'],
       'br1-sin', ['Use the identity that links sine and cosine on the unit circle.', 'Square 5/13 first, subtract it from 1, then take the square root.'],
       'Watch out for: taking the root of each piece separately. Subtract first, then take one square root.', b=0.3, show='12/13')
    assert math.isclose(math.cos(math.radians(120)), -0.5) and math.isclose(math.sin(math.radians(120)), math.sqrt(3) / 2)
    mc(b1, 'pic120', 'tc', 2, 'Point P on the unit circle is at 120\u00b0, as shown. Which coordinates match P?', '(\u22121/2, \u221a3/2)',
       [('(1/2, \u221a3/2)', 'sign'), ('(\u2212\u221a3/2, 1/2)', 'swap'), ('(\u221a3/2, 1/2)', 'ref-angle')],
       ['Read the angle: 120\u00b0 is in quadrant II. Why: it is between 90\u00b0 and 180\u00b0.', 'The reference angle is 180\u00b0 \u2212 120\u00b0 = 60\u00b0, where cos = 1/2 and sin = \u221a3/2. Why: values from the 30\u00b0\u201360\u00b0\u201390\u00b0 triangle.', 'Quadrant II has x negative and y positive, so P = (\u22121/2, \u221a3/2). Why: x is cosine, y is sine.'],
       'br1-pic', ['Find which quadrant the point is in, then its reference angle.', 'The x-coordinate is cos 120\u00b0 and the y-coordinate is sin 120\u00b0. Which is negative?'],
       'Watch out for: measuring from the y-axis. Reference angles are measured from the x-axis.', b=0.4,
       svg=fig_unit_circle(120, 'Unit circle with point P at an angle of 120 degrees'))
    mc(b1, 'conv', 'tc', 2, 'Use \u03c0 radians = 180\u00b0 to convert 135\u00b0 to an exact number of radians.', '3\u03c0/4', [('4\u03c0/3', 'invert'), ('3\u03c0/8', 'conv-base'), ('135\u03c0', 'unit')],
       ['A half turn is 180\u00b0 = \u03c0 radians. Why: this is the definition of a radian.', 'Multiply by \u03c0/180: 135 \u00d7 \u03c0/180 = 135\u03c0/180. Why: this cancels degrees and leaves radians.', 'Simplify by 45: 135/180 = 3/4, so 3\u03c0/4. Why: divide top and bottom by their common factor.'],
       'br1-conv', ['The conversion factor comes from 180\u00b0 = \u03c0 radians.', 'Multiply 135 by \u03c0/180, then simplify the fraction.'],
       'Watch out for: dividing by 360 instead of 180. A half turn, not a full turn, is \u03c0.', b=0.1)
    assert math.isclose(math.radians(60), 1.0472, abs_tol=1e-4)
    nm(b1, 'dec60', 'tc', 1, 'Convert 60\u00b0 to radians. Give a decimal rounded to 3 places (use \u03c0 \u2248 3.1416).', 1.047,
       ['Multiply degrees by \u03c0/180. Why: 180\u00b0 = \u03c0 radians.', '60 \u00d7 \u03c0/180 = \u03c0/3. Why: 60/180 = 1/3.', '\u03c0/3 \u2248 3.1416 \u00f7 3 = 1.0472, which rounds to 1.047 radians.'],
       'br1-dec', ['Use the fact that 180\u00b0 equals \u03c0 radians.', 'Multiply 60 by \u03c0/180, then use \u03c0 \u2248 3.1416.'],
       'Watch out for: forgetting to say radians. Always state the unit of an angle.', b=-0.9, show='1.047', tol=0.0005)
    assert math.isclose(math.cos(PI / 6), 0.8660254, abs_tol=1e-6)
    nm(b1, 'rad30', 'tc', 2, 'Use the unit circle. For \u03b8 = \u03c0/6 radians (the angle is in radians), what is cos \u03b8? Give a decimal rounded to 3 places.', 0.866,
       ['\u03c0/6 radians is 30\u00b0. Why: \u03c0 radians = 180\u00b0, and 180\u00b0 \u00f7 6 = 30\u00b0.', 'cos 30\u00b0 is the x-coordinate of the point at 30\u00b0. Why: x = cosine on the unit circle.', 'In a 30\u00b0\u201360\u00b0\u201390\u00b0 triangle with hypotenuse 1 the long leg is \u221a3/2 \u2248 0.866.'],
       'br1-rad', ['Change \u03c0/6 radians into degrees first.', 'Cosine is the x-coordinate (width) of the point at that angle.'],
       'Watch out for: putting your calculator in degree mode for a radian angle (or the other way round).', b=0.3, show='0.866', tol=0.0005)

    # ======================================================= B2: unit circle -> sinusoidal graphs
    b2 = 'br-tc-tg'
    nm(b2, 'pre', 'tc', 1, 'On the unit circle, what is the y-coordinate of the point at 90\u00b0 from the positive x-axis?', 1,
       ['At 90\u00b0 the point is straight up from the origin. Why: 90\u00b0 is a quarter turn counterclockwise.', 'The radius is 1, so the point is (0, 1). Why: the unit circle has radius 1.', 'The y-coordinate is 1.'],
       'br2-pre', ['Picture the quarter turn from the positive x-axis.', 'The point lies on the y-axis, one unit from the origin.'],
       'Watch out for: giving the x-coordinate (0). The question asks for y.', b=-1.2)
    mc(b2, 'period', 'tg', 1, 'For y = 3 sin(2x), where x is in radians, what is the period?', '\u03c0', [('2\u03c0', 'ignore-b'), ('4\u03c0', 'invert'), ('6\u03c0', 'param-mix')],
       ['In y = A sin(Bx) the period is 2\u03c0 \u00f7 B. Why: B squeezes the wave sideways by the factor B.', 'Here B = 2, so the period is 2\u03c0 \u00f7 2 = \u03c0. Why: substitute B = 2.'],
       'br2-period', ['The number multiplying x changes how fast the wave repeats.', 'Period = 2\u03c0 divided by that number.'],
       'Watch out for: using the 3. The 3 is the amplitude, which changes height, not the period.', b=-0.6)
    mc(b2, 'max', 'tg', 2, 'What is the maximum value of y = \u22122 cos x + 1?', '3', [('2', 'param-mix'), ('\u22121', 'sign'), ('1', 'midline')],
       ['Cosine ranges from \u22121 to 1. Why: it is the x-coordinate on the unit circle.', 'So \u22122 cos x ranges from \u22122 to 2. Why: multiply the range by \u22122 (this flips it and stretches it by 2).', 'Adding 1 shifts the range up: from \u22121 to 3. Why: +1 moves every y-value up 1. The maximum is 3.'],
       'br2-max', ['Start from the range of cos x.', 'Multiply that range by \u22122, then add 1.'],
       'Watch out for: reading the amplitude as the maximum. The midline (+1) moves the maximum up.', b=0.2)
    mc(b2, 'phase', 'tg', 2, 'Compared with y = sin x, the graph of y = sin(x \u2212 \u03c0/3) is shifted\u2026', 'right by \u03c0/3',
       [('left by \u03c0/3', 'shift-dir'), ('up by \u03c0/3', 'axis-mix'), ('right by 3\u03c0', 'invert')],
       ['A change inside the bracket moves the graph sideways. Why: f(x \u2212 c) uses the old output at x \u2212 c.', 'The graph of y = f(x \u2212 c) is f moved right by c. Why: the input must be c larger to get the same output.', 'Here c = \u03c0/3, so the shift is right by \u03c0/3.'],
       'br2-phase', ['Inside the bracket means sideways, not up or down.', 'Ask: which x gives the old starting value, x = 0 of sin x?'],
       'Watch out for: the minus sign. x \u2212 c moves the graph right, not left.', b=0.3)
    assert math.isclose(2 * math.sin(0) + 1, 1) and math.isclose(2 * math.sin(PI / 2) + 1, 3) and math.isclose(2 * math.sin(3 * PI / 2) + 1, -1)
    mc(b2, 'pic', 'tg', 2, 'Which equation matches the graph shown (x in radians)?', 'y = 2 sin x + 1',
       [('y = 2 sin x \u2212 1', 'sign'), ('y = 2 cos x + 1', 'swap'), ('y = sin 2x + 1', 'param-mix')],
       ['Read the highest and lowest points: 3 and \u22121. Why: these set the midline and amplitude.', 'Midline = (3 + (\u22121)) \u00f7 2 = 1 and amplitude = (3 \u2212 (\u22121)) \u00f7 2 = 2. Why: the midline is halfway between max and min.', 'At x = 0 the graph is on the midline and rising, so it is a sine curve, not cosine. Why: sin 0 = 0 and sine rises first; cosine starts at its maximum.', 'One cycle fits in 2\u03c0, so B = 1: y = 2 sin x + 1.'],
       'br2-pic', ['Find the maximum and minimum values on the graph.', 'Where does the graph start at x = 0: at the midline or at a peak?'],
       'Watch out for: sine versus cosine. Check what the graph does at x = 0.', b=0.5,
       svg=fig_wave(2, 1, 1, 'Wave with maximum 3 at x = pi/2, minimum -1 at x = 3 pi/2, crossing y = 1 at x = 0 and x = pi'))
    assert math.isclose(2 * PI / (PI / 3), 6) and math.isclose(2 * PI ** 2 / 3, 6.5797, abs_tol=1e-3)
    mc(b2, 'spot', 'tg', 3,
       'Find the period of y = 5 sin(\u03c0x/3), with the argument in radians. A student writes:\n1. Period = 2\u03c0 \u00f7 B.\n2. Here B = \u03c0/3.\n3. Period = 2\u03c0 \u00f7 (\u03c0/3) = 2\u03c0 \u00d7 \u03c0/3.\n4. Period = 2\u03c0\u00b2/3 \u2248 6.58.\nWhich line has the first mistake?',
       'Line 3', [('Line 1', 'invert'), ('Line 2', 'param-mix'), ('Line 4', 'arith')],
       ['Period = 2\u03c0 \u00f7 B is correct. Why: B compresses the wave horizontally. Line 1 is fine.', 'B is the number multiplying x, so B = \u03c0/3. Why: the 5 is the amplitude. Line 2 is fine.', 'Dividing by \u03c0/3 means multiplying by the reciprocal 3/\u03c0. Why: dividing by a fraction is multiplying by its reciprocal. Line 3 is the first mistake.', 'Correct: 2\u03c0 \u00d7 3/\u03c0 = 6.'],
       'br2-spot', ['Check each line: formula, value of B, the division, then the result.', 'One line divides by a fraction. What is the rule for that?'],
       'Watch out for: dividing by a fraction. Flip it and multiply.', b=0.8)
    nm(b2, 'p6', 'tg', 2, 'What is the period of y = sin(\u03c0x/3)? (The argument \u03c0x/3 is in radians.)', 6,
       ['Period = 2\u03c0 \u00f7 B. Why: B is the horizontal squeeze factor.', 'B = \u03c0/3, so the period is 2\u03c0 \u00f7 (\u03c0/3) = 2\u03c0 \u00d7 3/\u03c0. Why: dividing by a fraction means multiplying by its reciprocal.', 'The \u03c0 cancels, leaving 6.'],
       'br2-p6', ['Find B, the number multiplying x.', 'Divide 2\u03c0 by that number, and flip the fraction to divide.'],
       'Watch out for: leaving a \u03c0 in the answer. Here the \u03c0 should cancel.', b=0.1)
    nm(b2, 'min', 'tg', 2, 'A Ferris wheel\u2019s height in metres is h(t) = 10 sin((\u03c0/15)t) + 12, with t in seconds and the argument in radians. What is the lowest height, in metres?', 2,
       ['The sine part ranges from \u221210 to 10. Why: sin ranges from \u22121 to 1 and the amplitude is 10.', 'Adding 12 shifts the range to 2 to 22. Why: +12 is the midline.', 'The lowest height is 2 metres.'],
       'br2-min', ['The sine function never goes below \u22121.', 'Multiply the lowest sine value by 10, then add 12.'],
       'Watch out for: forgetting the +12. The midline is the average height, not zero.', b=0.0)
    assert math.isclose(2 * PI / (PI / 15), 30)
    nm(b2, 'turn', 'tg', 3, 'The wheel in h(t) = 10 sin((\u03c0/15)t) + 12 (t in seconds, argument in radians) turns once in how many seconds?', 30,
       ['One full turn is one period. Why: the wave repeats after one turn.', 'Period = 2\u03c0 \u00f7 (\u03c0/15) = 2\u03c0 \u00d7 15/\u03c0. Why: dividing by a fraction is multiplying by its reciprocal.', 'The \u03c0 cancels, leaving 30 seconds.'],
       'br2-turn', ['A full turn of the wheel is one period of the wave.', 'Use period = 2\u03c0 \u00f7 B with B = \u03c0/15.'],
       'Watch out for: using the amplitude 10. It controls height, not time.', b=0.7)
    mc(b2, 'which', 'tg', 2, 'You need the length of one full cycle of y = A sin(Bx) + D. Which method fits?', 'Divide 2\u03c0 by B (angles in radians)',
       [('Divide 2\u03c0 by A', 'param-mix'), ('Multiply 2\u03c0 by B', 'invert'), ('Subtract the lowest y-value from the highest', 'axis-mix')],
       ['A cycle is a horizontal length. Why: the period is measured along the x-axis.', 'B is the number that squeezes the wave horizontally. Why: it multiplies x.', 'So the period is 2\u03c0 \u00f7 B. Why: if B doubles, the wave repeats twice as fast.'],
       'br2-which', ['Is a cycle a horizontal length or a vertical height?', 'Which of A, B, D multiplies x?'],
       'Watch out for: height-based numbers (A, D). They never change the period.', b=0.0)

    # ======================================================= B3: coordinate geometry -> transformations
    b3 = 'br-crd-trn'
    nm(b3, 'pre', 'crd', 1, 'What is the distance from (0, 0) to (3, 4)?', 5,
       ['Use the distance formula d = \u221a((x\u2082 \u2212 x\u2081)\u00b2 + (y\u2082 \u2212 y\u2081)\u00b2). Why: it comes from the **Pythagorean theorem**.', 'd = \u221a(3\u00b2 + 4\u00b2) = \u221a25. Why: substitute the coordinates.', 'd = 5.'],
       'br3-pre', ['Draw a right triangle with legs along the axes.', 'Add the squares of the legs, then take the square root.'],
       'Watch out for: forgetting the square root. 25 is d\u00b2, not d.', b=-1.2)
    mc(b3, 'refl', 'trn', 1, 'Reflect the point (3, 5) across the y-axis. Where does it land?', '(\u22123, 5)', [('(3, \u22125)', 'axis-mix'), ('(\u22123, \u22125)', 'rule-mix'), ('(5, 3)', 'swap')],
       ['The y-axis is the mirror line, so the point flips left to right. Why: a reflection keeps the distance to the mirror and switches sides.', 'Its distance from the y-axis is 3, so the new x is \u22123 and y stays 5. Why: reflecting across the y-axis changes the sign of x only.'],
       'br3-refl', ['A mirror at the y-axis swaps left and right.', 'Which coordinate changes sign when you flip left to right?'],
       'Watch out for: changing both signs. That is a rotation by 180\u00b0, not a reflection.', b=-0.9)
    mc(b3, 'rot', 'trn', 2, 'Rotate (3, 5) by 90\u00b0 counterclockwise about the origin. Where does it land?', '(\u22125, 3)', [('(5, \u22123)', 'direction'), ('(\u22123, 5)', 'rule-mix'), ('(5, 3)', 'swap')],
       ['The rule for 90\u00b0 counterclockwise is (x, y) \u2192 (\u2212y, x). Why: a quarter turn sends the point on the positive x-axis to the positive y-axis.', 'Here x = 3 and y = 5, so (\u2212y, x) = (\u22125, 3). Why: substitute.', 'Check: (3, 5) is in quadrant I and (\u22125, 3) is in quadrant II, one quarter turn counterclockwise.'],
       'br3-rot', ['Counterclockwise is the direction the positive x-axis turns toward the positive y-axis.', 'Test the rule on (1, 0): it should land on (0, 1).'],
       'Watch out for: direction. Clockwise would give (5, \u22123).', b=0.1)
    mc(b3, 'which', 'trn', 2, 'Which transformation sends every point (x, y) to (x + 4, y \u2212 2)?', 'A translation 4 right and 2 down',
       [('A translation 4 left and 2 up', 'sign'), ('A dilation with scale factor 4', 'rule-mix'), ('A reflection across the line y = x', 'swap')],
       ['Adding to a coordinate slides every point the same amount. Why: a translation moves all points by the same vector.', 'x + 4 means 4 to the right, and y \u2212 2 means 2 down. Why: positive x is right, negative y is down.'],
       'br3-which', ['Does the rule add the same amount to every point, or multiply, or swap?', 'Which direction is a +4 on x?'],
       'Watch out for: reading the signs backwards. + on x is right, \u2212 on y is down.', b=-0.4)
    mc(b3, 'pic', 'trn', 2, 'Triangle ABC is mapped to triangle A\u2032B\u2032C\u2032 as shown. Which rule describes the transformation?', '(x, y) \u2192 (\u2212x, y)',
       [('(x, y) \u2192 (x, \u2212y)', 'axis-mix'), ('(x, y) \u2192 (\u2212x, \u2212y)', 'rule-mix'), ('(x, y) \u2192 (y, x)', 'swap')],
       ['Follow one vertex: A(1, 1) goes to A\u2032(\u22121, 1). Why: compare the coordinates before and after.', 'The y-coordinate stayed the same and the x-coordinate changed sign. Why: check a second vertex, C(1, 3) \u2192 C\u2032(\u22121, 3).', 'So the rule is (x, y) \u2192 (\u2212x, y), a reflection across the y-axis.'],
       'br3-pic', ['Pick one corner and compare its coordinates before and after.', 'Which coordinate stayed the same?'],
       'Watch out for: testing only one vertex. Check a second to be sure.', b=0.3, svg=fig_triangles_reflect())
    nm(b3, 'trans', 'trn', 2, 'A triangle has vertex A(2, \u22123). A translation uses the rule (x, y) \u2192 (x \u2212 5, y + 7). What is the y-coordinate of A\u2032?', 4,
       ['Apply the rule to the y-coordinate only. Why: the rule gives y + 7.', 'y\u2032 = \u22123 + 7. Why: substitute y = \u22123.', 'y\u2032 = 4.'],
       'br3-trans', ['Only one part of the rule changes y.', 'Add 7 to \u22123.'],
       'Watch out for: signs when adding a negative number. \u22123 + 7 = 4.', b=-0.5)
    mc(b3, 'spot', 'trn', 3,
       'Rotate P(2, 6) by 90\u00b0 counterclockwise about the origin. A student writes:\n1. The rule is (x, y) \u2192 (\u2212y, x).\n2. Here x = 2 and y = 6.\n3. So P\u2032 = (\u22122, 6).\n4. P\u2032 is in quadrant II.\nWhich line has the first mistake?',
       'Line 3', [('Line 1', 'direction'), ('Line 2', 'misread'), ('Line 4', 'sign')],
       ['The rule (x, y) \u2192 (\u2212y, x) is the 90\u00b0 counterclockwise rotation. Why: it sends (1, 0) to (0, 1). Line 1 is fine.', 'x = 2 and y = 6 are read correctly from P(2, 6). Why: they are the coordinates of P. Line 2 is fine.', 'Substituting gives (\u2212y, x) = (\u22126, 2), not (\u22122, 6). Why: the new x is minus the OLD y. Line 3 is the first mistake.', 'The correct image is P\u2032 = (\u22126, 2), also in quadrant II.'],
       'br3-spot', ['Check the rule, then the substitution, then the result.', 'In (\u2212y, x), which old number goes first?'],
       'Watch out for: putting x and y back in their old places. A rotation swaps their roles.', b=0.7)
    nm(b3, 'dil', 'trn', 2, 'Dilate B(4, \u22126) by scale factor 1/2 about the origin. What is the y-coordinate of B\u2032?', -3,
       ['A dilation about the origin multiplies both coordinates by the scale factor. Why: it moves each point along the line through the origin.', 'y\u2032 = \u22126 \u00d7 1/2. Why: substitute y = \u22126.', 'y\u2032 = \u22123.'],
       'br3-dil', ['A dilation multiplies, it does not add.', 'Multiply \u22126 by 1/2.'],
       'Watch out for: dropping the negative sign.', b=-0.2, show='-3')
    mc(b3, 'compose', 'trn', 3, 'Reflect (2, 3) across the x-axis, then translate it by (x, y) \u2192 (x + 1, y + 1). Where does it end up?', '(3, \u22122)',
       [('(3, \u22124)', 'order'), ('(3, 4)', 'skip-step'), ('(1, \u22124)', 'sign')],
       ['Do the reflection first, as the question says. Why: transformations are applied in the order given.', 'Reflecting across the x-axis changes the sign of y: (2, 3) \u2192 (2, \u22123). Why: the x-axis is the mirror.', 'Now translate: (2 + 1, \u22123 + 1) = (3, \u22122). Why: apply the rule to the new point.'],
       'br3-comp', ['Apply the first transformation to the point, then apply the second to the result.', 'The reflection changes y\u2019s sign before you add 1.'],
       'Watch out for: doing the steps in the wrong order. Translating first gives a different point.', b=0.6)

    # ======================================================= B4: transformations -> function shifts
    b4 = 'br-trn-fn'
    nm(b4, 'pre', 'trn', 1, 'Translate the point (3, 2) by the rule (x, y) \u2192 (x + 4, y \u2212 1). What is the new x-coordinate?', 7,
       ['The rule adds 4 to x. Why: that is what x + 4 says.', 'x\u2032 = 3 + 4 = 7.'],
       'br4-pre', ['Which part of the rule changes x?', 'Add 4 to 3.'],
       'Watch out for: changing y as well. The question asks only about x.', b=-1.2)
    mc(b4, 'pt', 'fn', 2, 'The point (2, 5) is on the graph of f. Which point must be on the graph of g(x) = f(x + 1) \u2212 3?', '(1, 2)',
       [('(3, 2)', 'shift-dir'), ('(1, 8)', 'sign'), ('(2, 2)', 'skip-step')],
       ['We need the input of f to be 2. Why: the known point is (2, 5), so f(2) = 5.', 'x + 1 = 2 gives x = 1. Why: solve for the new input.', 'Then g(1) = f(2) \u2212 3 = 5 \u2212 3 = 2. Why: substitute f(2) = 5.', 'So (1, 2) is on g.'],
       'br4-pt', ['g(x) uses f at x + 1. Which x makes x + 1 equal to 2?', 'Then subtract 3 from the value of f.'],
       'Watch out for: the direction of the horizontal shift. f(x + 1) moves the graph left 1, so x is 1 smaller.', b=0.3)
    assert 6 + 5 == 11
    nm(b4, 'g6', 'fn', 2, 'f(4) = 6. Let g(x) = f(x \u2212 2) + 5. What is g(6)?', 11,
       ['Put x = 6 into g. Why: that is what g(6) means.', 'g(6) = f(6 \u2212 2) + 5 = f(4) + 5. Why: simplify the input.', 'f(4) = 6, so g(6) = 6 + 5 = 11. Why: substitute the known value.'],
       'br4-g6', ['Substitute 6 for x inside the bracket first.', 'Use the fact f(4) = 6.'],
       'Watch out for: stopping after the input. You still need to add 5.', b=0.0)
    mc(b4, 'refl', 'fn', 2, 'Which equation reflects the graph of f across the y-axis?', 'g(x) = f(\u2212x)',
       [('g(x) = \u2212f(x)', 'axis-mix'), ('g(x) = 1/f(x)', 'invert'), ('g(x) = \u2212f(\u2212x)', 'rule-mix')],
       ['A reflection across the y-axis swaps left and right. Why: each point (x, y) goes to (\u2212x, y).', 'The new graph at x has the old height at \u2212x, so g(x) = f(\u2212x). Why: negating the input negates every x-coordinate.'],
       'br4-refl', ['Which coordinate changes sign when you reflect across the y-axis?', 'Changing the input changes x. Changing the output changes y.'],
       'Watch out for: \u2212f(x). That flips the graph top to bottom (across the x-axis).', b=0.2)
    assert 2 * 4 + 3 == 11
    mc(b4, 'spot', 'fn', 3,
       'The graph of f contains (\u22122, 4). A student finds a point on g(x) = 2f(x \u2212 1) + 3:\n1. Set x \u2212 1 equal to the old x-value: x \u2212 1 = \u22122.\n2. So x = \u22123.\n3. Then y = 2 \u00d7 4 + 3 = 11.\n4. The point is (\u22123, 11).\nWhich line has the first mistake?',
       'Line 2', [('Line 1', 'shift-dir'), ('Line 3', 'order'), ('Line 4', 'sign')],
       ['We need f to receive its old input \u22122, so x \u2212 1 = \u22122. Why: g(x) uses f(x \u2212 1). Line 1 is fine.', 'Add 1 to both sides: x = \u22122 + 1 = \u22121. Why: undo the subtraction. The student wrote \u22123, so Line 2 is the first mistake.', 'The vertical part is 2 \u00d7 4 + 3 = 11 (stretch first, then shift). Why: the order inside g is multiply, then add.', 'The correct point is (\u22121, 11).'],
       'br4-spot', ['Solve x \u2212 1 = \u22122 yourself and compare with the student\u2019s value of x.', 'Check the sign when you undo a subtraction.'],
       'Watch out for: undoing a subtraction by subtracting again. To undo \u22121, add 1.', b=0.8)
    mc(b4, 'pic', 'fn', 2, 'The graph shown is y = |x| shifted. Which equation matches it?', 'y = |x \u2212 2| \u2212 3',
       [('y = |x + 2| \u2212 3', 'shift-dir'), ('y = |x \u2212 2| + 3', 'sign'), ('y = |x \u2212 3| \u2212 2', 'axis-mix')],
       ['The vertex of y = |x| is (0, 0). Why: |x| is smallest at x = 0.', 'The shifted vertex is at (2, \u22123): 2 right and 3 down. Why: read it from the grid.', 'Right 2 is x \u2212 2 inside the bars, and down 3 is \u22123 outside. Why: horizontal shifts work backwards inside, vertical shifts work directly outside.'],
       'br4-pic', ['Find the corner (vertex) of the V on the grid.', 'Right or left goes inside the bars, up or down goes outside.'],
       'Watch out for: x + 2. That would move the vertex to the left.', b=0.3, svg=fig_abs_shift(2, -3, 'V-shaped graph with its vertex at 2 on the x-axis and minus 3 on the y-axis'))
    nm(b4, 'neg', 'fn', 3, 'g(x) = \u2212f(x + 3). If f(5) = 7, what is g(2)?', -7,
       ['g(2) = \u2212f(2 + 3) = \u2212f(5). Why: substitute x = 2 and simplify the input.', 'f(5) = 7, so g(2) = \u22127. Why: substitute the known value and keep the minus sign.'],
       'br4-neg', ['Put 2 in place of x, then simplify inside the bracket.', 'The minus sign in front applies to the whole value of f.'],
       'Watch out for: dropping the minus sign in front of f.', b=0.6, show='-7')

    # ======================================================= B5: distance formula -> circles
    b5 = 'br-crd-cn'
    nm(b5, 'pre', 'crd', 1, 'What is the distance between (1, 2) and (4, 6)?', 5,
       ['Use d = \u221a((x\u2082 \u2212 x\u2081)\u00b2 + (y\u2082 \u2212 y\u2081)\u00b2). Why: the distance formula comes from the **Pythagorean theorem**.', 'd = \u221a(3\u00b2 + 4\u00b2) = \u221a25. Why: the differences are 3 and 4.', 'd = 5.'],
       'br5-pre', ['Find the horizontal and vertical differences.', 'Square them, add, then take the square root.'],
       'Watch out for: leaving the answer as 25. Take the square root.', b=-1.2)
    mc(b5, 'read', 'cn', 1, 'A circle has equation (x \u2212 2)\u00b2 + (y + 3)\u00b2 = 16. What are its centre and radius?', 'centre (2, \u22123), radius 4',
       [('centre (\u22122, 3), radius 4', 'center-sign'), ('centre (2, \u22123), radius 16', 'radius-sq'), ('centre (2, 3), radius 4', 'sign')],
       ['The standard form is (x \u2212 h)\u00b2 + (y \u2212 k)\u00b2 = r\u00b2. Why: it says the distance from (x, y) to (h, k) is r.', 'x \u2212 2 means h = 2, and y + 3 = y \u2212 (\u22123) means k = \u22123. Why: match each bracket to x \u2212 h and y \u2212 k.', 'r\u00b2 = 16, so r = 4. Why: take the square root.'],
       'br5-read', ['Compare with (x \u2212 h)\u00b2 + (y \u2212 k)\u00b2 = r\u00b2.', 'Rewrite y + 3 as y minus something.'],
       'Watch out for: the signs of the centre. They are opposite to what you see in the brackets.', b=-0.6)
    nm(b5, 'r49', 'cn', 1, 'What is the radius of the circle x\u00b2 + y\u00b2 = 49?', 7,
       ['This is (x \u2212 0)\u00b2 + (y \u2212 0)\u00b2 = r\u00b2 with centre (0, 0). Why: standard form.', 'r\u00b2 = 49, so r = 7. Why: take the positive square root.'],
       'br5-r49', ['The right-hand side is r\u00b2, not r.', 'Take the square root of 49.'],
       'Watch out for: answering 49. That is the radius squared.', b=-1.0)
    mc(b5, 'eq', 'cn', 2, 'Which equation describes all points 5 units from (0, 0)?', 'x\u00b2 + y\u00b2 = 25', [('x\u00b2 + y\u00b2 = 5', 'radius-sq'), ('x + y = 5', 'no-pyth'), ('x\u00b2 + y\u00b2 = 10', 'arith')],
       ['The distance from (x, y) to (0, 0) is \u221a(x\u00b2 + y\u00b2). Why: the distance formula.', 'Set it equal to 5: \u221a(x\u00b2 + y\u00b2) = 5. Why: the points are 5 units away.', 'Square both sides: x\u00b2 + y\u00b2 = 25. Why: squaring removes the square root.'],
       'br5-eq', ['Start with the distance formula from (x, y) to the centre.', 'Set it equal to 5, then get rid of the square root.'],
       'Watch out for: x\u00b2 + y\u00b2 = 5. The right side is the radius squared, 25.', b=0.0)
    mc(b5, 'method', 'cn', 2, 'You want an equation for all points a fixed distance r from a centre (h, k). Which method fits?', 'Set the distance formula equal to r and square both sides',
       [('Use the midpoint formula', 'wrong-tool'), ('Use the slope formula', 'law-mix'), ('Add the coordinates and set the sum equal to r', 'no-pyth')],
       ['A circle is every point at a fixed distance from the centre. Why: that is the definition of a circle.', 'Distance is measured by the distance formula. Why: it gives the straight-line distance between two points.', 'Setting it equal to r and squaring gives (x \u2212 h)\u00b2 + (y \u2212 k)\u00b2 = r\u00b2.'],
       'br5-method', ['What property do all points of a circle share?', 'Which formula measures the distance between two points?'],
       'Watch out for: formulas for midpoint or slope. They do not measure distance.', b=0.1)
    mc(b5, 'pic', 'cn', 2, 'Which equation matches the circle shown?', '(x + 1)\u00b2 + (y \u2212 2)\u00b2 = 9',
       [('(x \u2212 1)\u00b2 + (y + 2)\u00b2 = 9', 'center-sign'), ('(x + 1)\u00b2 + (y \u2212 2)\u00b2 = 3', 'radius-sq'), ('(x + 1)\u00b2 + (y \u2212 2)\u00b2 = 6', 'arith')],
       ['Read the centre from the grid: (\u22121, 2). Why: it is the middle of the circle.', 'Read the radius: 3 units from the centre to the edge. Why: count along the grid.', 'Put h = \u22121, k = 2, r\u00b2 = 9 into (x \u2212 h)\u00b2 + (y \u2212 k)\u00b2 = r\u00b2. Why: standard form. That gives (x + 1)\u00b2 + (y \u2212 2)\u00b2 = 9.'],
       'br5-pic', ['Find the centre and the radius on the grid.', 'Write h and k with their signs inside the brackets, then square the radius.'],
       'Watch out for: writing the centre with its own sign. x \u2212 (\u22121) becomes x + 1.', b=0.4, svg=fig_circle(-1, 2, 3, 'Circle with centre at minus 1, 2 and radius 3'))
    assert -9 - 16 == -25 and 9 + 16 == 25 and math.isclose(math.sqrt(25), 5)
    mc(b5, 'spot', 'cn', 3,
       'A student studies x\u00b2 + y\u00b2 \u2212 6x + 8y = 0 and writes:\n1. Group: (x\u00b2 \u2212 6x) + (y\u00b2 + 8y) = 0.\n2. Complete squares: (x \u2212 3)\u00b2 \u2212 9 + (y + 4)\u00b2 \u2212 16 = 0.\n3. Move the constants: (x \u2212 3)\u00b2 + (y + 4)\u00b2 = \u22129 \u2212 16 = \u221225.\n4. So there is no circle.\nWhich line has the first mistake?',
       'Line 3', [('Line 1', 'center-sign'), ('Line 2', 'sign'), ('Line 4', 'radius-sq')],
       ['Group the x-terms and y-terms. Why: this prepares each group to become a perfect square. Line 1 is fine.', '(x \u2212 3)\u00b2 = x\u00b2 \u2212 6x + 9, so x\u00b2 \u2212 6x = (x \u2212 3)\u00b2 \u2212 9, and similarly for y. Why: completing the square adds then subtracts the same number. Line 2 is fine.', 'Moving \u22129 and \u221216 to the right side makes them +9 and +16. Why: add the same number to both sides. So the right side is 25. Line 3 is the first mistake.', 'The circle has centre (3, \u22124) and radius 5.'],
       'br5-spot', ['Check completing the square, then check what happens when you move a term across the equals sign.', 'Moving a negative term to the other side changes its sign.'],
       'Watch out for: moving constants across the equals sign without changing their signs.', b=0.9)
    nm(b5, 'r5', 'cn', 3, 'Find the radius of the circle x\u00b2 + y\u00b2 \u2212 6x + 8y = 0.', 5,
       ['Complete the square in x and y. Why: it turns the equation into standard form.', '(x \u2212 3)\u00b2 \u2212 9 + (y + 4)\u00b2 \u2212 16 = 0. Why: half of \u22126 is \u22123 and half of 8 is 4.', 'So (x \u2212 3)\u00b2 + (y + 4)\u00b2 = 25. Why: add 9 and 16 to both sides.', 'r\u00b2 = 25, so r = 5.'],
       'br5-r5', ['Group the x terms and the y terms, then complete each square.', 'The right side of the finished equation is r\u00b2.'],
       'Watch out for: answering 25. That is r\u00b2.', b=0.8)

    # ======================================================= B6: right triangles -> laws of sines and cosines
    b6 = 'br-rt-tl'
    nm(b6, 'pre', 'rt', 1, 'A right triangle has legs 7 and 24. What is the hypotenuse?', 25,
       ['Use the **Pythagorean theorem**: c\u00b2 = a\u00b2 + b\u00b2. Why: it holds in every right triangle.', 'c\u00b2 = 49 + 576 = 625. Why: substitute the legs.', 'c = 25. Why: take the positive square root.'],
       'br6-pre', ['The hypotenuse is opposite the right angle.', 'Add the squares of the legs, then take the square root.'],
       'Watch out for: stopping at 625. Take the square root.', b=-1.0)
    mc(b6, 'method', 'tl', 2, 'In triangle ABC you know sides a and b and the angle C between them. Which law finds side c?', 'The law of cosines',
       [('The law of sines, which needs an angle and its opposite side', 'law-mix'), ('SOH-CAH-TOA, which needs a right angle', 'wrong-tool'), ('The Pythagorean theorem c\u00b2 = a\u00b2 + b\u00b2 with no extra term', 'skip-step')],
       ['Two sides and the angle between them (SAS) are the given information. Why: the angle C is between a and b.', 'The law of sines needs a side and the angle opposite it, which we do not have. Why: C is opposite c, which is unknown.', 'The law of cosines c\u00b2 = a\u00b2 + b\u00b2 \u2212 2ab cos C uses exactly a, b and C. Why: it is the SAS law.'],
       'br6-method', ['Which three pieces of the triangle are you given?', 'Which law uses two sides and the angle between them?'],
       'Watch out for: using c\u00b2 = a\u00b2 + b\u00b2 on a non-right triangle. It needs the \u22122ab cos C term.', b=0.2)
    assert math.isclose(math.sqrt(7 ** 2 + 24 ** 2 - 2 * 7 * 24 * math.cos(PI / 2)), 25, abs_tol=1e-9)
    nm(b6, 'pyth', 'tl', 2, 'In triangle ABC, a = 7, b = 24 and C = 90\u00b0. Use c\u00b2 = a\u00b2 + b\u00b2 \u2212 2ab cos C to find c.', 25,
       ['Substitute into the **law of cosines**: c\u00b2 = 49 + 576 \u2212 2(7)(24) cos 90\u00b0. Why: SAS information.', 'cos 90\u00b0 = 0, so the last term vanishes. Why: cos 90\u00b0 = 0 on the unit circle.', 'c\u00b2 = 625, so c = 25. Why: this is the Pythagorean theorem, the special case C = 90\u00b0.'],
       'br6-pyth', ['Put the three numbers into the law of cosines.', 'What is cos 90\u00b0?'],
       'Watch out for: a calculator in radian mode. Here the angle is in degrees.', b=-0.2)
    assert math.isclose(7 * math.sin(PI / 2) / math.sin(PI / 6), 14)
    nm(b6, 'sines', 'tl', 2, 'In triangle ABC, A = 30\u00b0, B = 90\u00b0 and a = 7. Use a \u00f7 sin A = b \u00f7 sin B to find b.', 14,
       ['Write the **law of sines**: a \u00f7 sin A = b \u00f7 sin B. Why: it links each side to the angle opposite it.', '7 \u00f7 sin 30\u00b0 = b \u00f7 sin 90\u00b0, so 7 \u00f7 0.5 = b \u00f7 1. Why: sin 30\u00b0 = 0.5 and sin 90\u00b0 = 1.', 'b = 14. Why: this is the hypotenuse of a 30\u00b0\u201360\u00b0\u201390\u00b0 triangle, twice the short side, as SOH predicts.'],
       'br6-sines', ['Match each side with the angle opposite it.', 'Put the known values in, then solve for b.'],
       'Watch out for: matching a side with the wrong angle. a goes with A, b goes with B.', b=-0.1)
    c2 = 6 ** 2 + 8 ** 2 - 2 * 6 * 8 * math.cos(math.radians(60))
    assert math.isclose(c2, 52)
    mc(b6, 'expr', 'tl', 2, 'In triangle ABC, a = 6, b = 8 and C = 60\u00b0 (degrees). Which expression gives c\u00b2?', '6\u00b2 + 8\u00b2 \u2212 2(6)(8) cos 60\u00b0',
       [('6\u00b2 + 8\u00b2 + 2(6)(8) cos 60\u00b0', 'sign'), ('6\u00b2 + 8\u00b2 \u2212 2(6)(8) cos(60 radians)', 'unit'), ('(6 + 8)\u00b2 \u2212 2(6)(8) cos 60\u00b0', 'sq-sum')],
       ['The law of cosines is c\u00b2 = a\u00b2 + b\u00b2 \u2212 2ab cos C. Why: SAS information.', 'Substitute a = 6, b = 8, C = 60\u00b0. Why: the angle is in degrees, so use cos 60\u00b0.', 'That gives 6\u00b2 + 8\u00b2 \u2212 2(6)(8) cos 60\u00b0.'],
       'br6-expr', ['Write the law of cosines first.', 'Match a, b and C, and keep the units of C in degrees.'],
       'Watch out for: the minus sign in front of 2ab cos C, and the angle mode of your calculator.', b=0.0)
    assert math.isclose(math.sqrt(c2), 7.2111, abs_tol=1e-3)
    nm(b6, 'c72', 'tl', 3, 'Using the triangle a = 6, b = 8, C = 60\u00b0, find c. Round to the nearest tenth.', 7.2,
       ['c\u00b2 = 36 + 64 \u2212 2(6)(8) cos 60\u00b0. Why: **law of cosines**.', 'cos 60\u00b0 = 0.5, so c\u00b2 = 100 \u2212 48 = 52. Why: 2(6)(8)(0.5) = 48.', 'c = \u221a52 \u2248 7.2. Why: take the positive square root and round to the nearest tenth.'],
       'br6-c72', ['Use the law of cosines with your calculator in degree mode.', 'Find c\u00b2 first, then take the square root.'],
       'Watch out for: reporting c\u00b2 = 52 as the side length. Take the square root.', b=0.5, tol=0.003)
    assert math.isclose(7 * math.sin(math.radians(30)) / math.sin(math.radians(60)), 7 / math.sqrt(3))
    mc(b6, 'spot', 'tl', 3,
       'In triangle ABC, a = 7, A = 30\u00b0 and B = 60\u00b0. A student finds b:\n1. The law of sines: a \u00f7 sin A = b \u00f7 sin B.\n2. 7 \u00f7 sin 30\u00b0 = b \u00f7 sin 60\u00b0.\n3. b = 7 \u00d7 sin 30\u00b0 \u00f7 sin 60\u00b0.\n4. b = 7 \u00d7 (1/2) \u00f7 (\u221a3/2) = 7/\u221a3.\nWhich line has the first mistake?',
       'Line 3', [('Line 1', 'law-mix'), ('Line 2', 'unit'), ('Line 4', 'arith')],
       ['The law of sines is a \u00f7 sin A = b \u00f7 sin B. Why: each side over the sine of its opposite angle. Line 1 is fine.', 'Substituting a = 7, A = 30\u00b0, B = 60\u00b0 is correct. Why: these are the given values. Line 2 is fine.', 'To solve for b, multiply both sides by sin B: b = 7 \u00d7 sin 60\u00b0 \u00f7 sin 30\u00b0. Why: sin B moves to the top. The student put the sines the wrong way round. Line 3 is the first mistake.', 'Correct: b = 7 \u00d7 (\u221a3/2) \u00f7 (1/2) = 7\u221a3.'],
       'br6-spot', ['Solve a \u00f7 sin A = b \u00f7 sin B for b yourself.', 'Which sine ends up on top?'],
       'Watch out for: inverted sines. The sine of the angle opposite the unknown side goes on top.', b=0.9)
    assert math.isclose(math.cos(PI / 2), 0, abs_tol=1e-12)
    mc(b6, 'pic', 'tl', 2, 'For the triangle shown, c\u00b2 = 7\u00b2 + 24\u00b2 \u2212 2(7)(24) cos C. Which value of cos C turns this into the Pythagorean theorem?', '0, because C = 90\u00b0',
       [('1, because the sine of 90\u00b0 is 1', 'swap'), ('\u22121, because the angle is a straight line', 'sign'), ('1/2, because 60\u00b0 appears in special triangles', 'ref-angle')],
       ['The picture shows a right angle at C. Why: the small square marks 90\u00b0.', 'cos 90\u00b0 = 0. Why: the point at 90\u00b0 on the unit circle is (0, 1), and cosine is the x-coordinate.', 'Then the term \u22122(7)(24) cos C is 0, leaving c\u00b2 = 7\u00b2 + 24\u00b2.'],
       'br6-pic', ['Read the angle at C from the picture.', 'Cosine is the x-coordinate on the unit circle. Where is the point at 90\u00b0?'],
       'Watch out for: mixing up cos 90\u00b0 = 0 with sin 90\u00b0 = 1.', b=0.2, svg=fig_right_triangle(7, 24, 'Right triangle with legs 7 and 24, right angle at C, hypotenuse c'))
    return ids


# ------------------------------------------------------------------ lessons
def _check(ids, bridge, *keys):
    return [ids[bridge][k] for k in keys]


def lessons(ids):
    """One lesson per bridge: [(unit_id, lesson_dict)]. Standard flow:
    goal + prerequisite check (card 1, `pre`), picture/worked example, guided practice (each card's q), mastery check (`check`)."""
    I = ids
    L = []

    def lesson(bridge, uid, title, cards, check):
        b = next(x for x in C.BRIDGES if x['id'] == bridge)
        L.append((uid, {'id': b['lesson'], 'title': title, 'blurb': b['goal'], 'goal': b['goal'], 'bridge': bridge, 'cards': cards, 'check': check,
                        'pre': I[bridge]['pre']}))

    lesson('br-rt-tc', 'tc', 'Bridge: right triangles to the unit circle', [
        {'h': 'Goal: sine and cosine on a circle', 't': 'You will read sin \u03b8 and cos \u03b8 as the height and width of a point on a circle of radius 1. First, a quick check on right triangles.', 'f': 'sin \u03b8 = opposite \u00f7 hypotenuse', 'q': I['br-rt-tc']['pre'], 'pre': True},
        {'h': 'Make the hypotenuse 1', 't': 'Dividing by 1 changes nothing. So with hypotenuse 1, sine is the opposite side and cosine is the adjacent side.', 'f': 'hypotenuse = 1  \u2192  sin \u03b8 = height, cos \u03b8 = width', 'q': I['br-rt-tc']['y30'], 'svg': fig_unit_circle(40, 'Unit circle with a right triangle whose legs are cosine and sine of theta', legs=True)},
        {'h': 'Put the triangle on the circle', 't': 'Measure the angle counterclockwise from the positive x-axis. The point P at the end of the radius is (cos \u03b8, sin \u03b8).', 'f': 'x\u00b2 + y\u00b2 = 1 for every point P', 'q': I['br-rt-tc']['pyth']},
        {'h': 'The quadrant sets the signs', 't': 'Find the reference angle from the x-axis. Then give x and y the signs of the quadrant.', 'f': 'QI (+, +)   QII (\u2212, +)   QIII (\u2212, \u2212)   QIV (+, \u2212)', 'q': I['br-rt-tc']['spot150']},
        {'h': 'Degrees and radians', 't': 'A half turn is 180\u00b0, or \u03c0 radians. Multiply degrees by \u03c0/180 and always write the unit.', 'f': 'radians = degrees \u00d7 \u03c0/180', 'q': I['br-rt-tc']['conv']},
    ], _check(I, 'br-rt-tc', 'method', 'pic120'))
    lesson('br-tc-tg', 'tg', 'Bridge: unit circle to sine waves', [
        {'h': 'Goal: read a sine wave', 't': 'Unwrap the unit circle into a graph and read amplitude, period and midline. First, a quick unit-circle check.', 'f': 'height of P = sin \u03b8', 'q': I['br-tc-tg']['pre'], 'pre': True},
        {'h': 'Unwrap the circle', 't': 'Plot the height of P against the angle. You get a wave that repeats every 2\u03c0 radians.', 'f': 'y = sin x   period 2\u03c0', 'svg': fig_wave(1, 1, 0, 'Graph of y equals sine of x from 0 to 2 pi', xmax_pi=2)},
        {'h': 'Amplitude, midline, period', 't': 'A stretches the wave up and down, D lifts it, and B squeezes it sideways. Angles are in radians here.', 'f': 'y = A sin(Bx) + D:  amplitude |A|, midline D, period 2\u03c0 \u00f7 B', 'q': I['br-tc-tg']['period']},
        {'h': 'Shifts are function shifts', 't': 'Inside the bracket moves the graph sideways, and the sign works backwards. Outside the bracket moves it up or down.', 'f': 'sin(x \u2212 c): right c      + D: up D', 'q': I['br-tc-tg']['phase']},
    ], _check(I, 'br-tc-tg', 'pic', 'which'))
    lesson('br-crd-trn', 'trn', 'Bridge: coordinates to transformations', [
        {'h': 'Goal: a transformation is a rule', 't': 'You will write each transformation as a rule on (x, y). First, a quick coordinate-distance check.', 'f': 'd = \u221a((x\u2082 \u2212 x\u2081)\u00b2 + (y\u2082 \u2212 y\u2081)\u00b2)', 'q': I['br-crd-trn']['pre'], 'pre': True},
        {'h': 'Reflections flip a sign', 't': 'A mirror keeps the distance to the line and switches sides. Across an axis, one coordinate changes sign.', 'f': 'x-axis: (x, \u2212y)    y-axis: (\u2212x, y)    y = x: (y, x)', 'q': I['br-crd-trn']['refl']},
        {'h': 'Rotations and translations', 't': 'A quarter turn counterclockwise swaps the roles of x and y. A translation adds the same numbers to every point.', 'f': '90\u00b0 CCW: (\u2212y, x)    translate: (x + a, y + b)', 'q': I['br-crd-trn']['rot']},
        {'h': 'Read the rule from a picture', 't': 'Follow one corner from before to after. Then check a second corner.', 'f': 'compare (x, y) with (x\u2032, y\u2032)', 'q': I['br-crd-trn']['which']},
    ], _check(I, 'br-crd-trn', 'pic', 'compose'))
    lesson('br-trn-fn', 'fn', 'Bridge: transformations to function shifts', [
        {'h': 'Goal: transform a graph from its equation', 't': 'You will read g(x) = a f(x \u2212 h) + k as a rule on the points of f. First, a quick translation check.', 'f': '(x, y) \u2192 (x + h, y + k)', 'q': I['br-trn-fn']['pre'], 'pre': True},
        {'h': 'Inside is sideways, outside is up and down', 't': 'f(x \u2212 h) moves the graph right h. Adding k outside moves it up k.', 'f': 'g(x) = f(x \u2212 h) + k:  (x, y) \u2192 (x + h, y + k)', 'q': I['br-trn-fn']['g6']},
        {'h': 'Reflections', 't': 'Changing the output flips the graph top to bottom. Changing the input flips it left to right.', 'f': '\u2212f(x): across the x-axis      f(\u2212x): across the y-axis', 'q': I['br-trn-fn']['refl']},
        {'h': 'Move a point step by step', 't': 'Solve for the new input first, then work out the new output in the order stretch, then shift.', 'f': 'new x: solve x \u2212 h = old x', 'q': I['br-trn-fn']['pt']},
    ], _check(I, 'br-trn-fn', 'pic', 'neg'))
    lesson('br-crd-cn', 'cn', 'Bridge: the distance formula to circles', [
        {'h': 'Goal: a circle is a distance rule', 't': 'You will turn \u201call points a fixed distance from a centre\u201d into an equation. First, a quick distance check.', 'f': 'd = \u221a((x\u2082 \u2212 x\u2081)\u00b2 + (y\u2082 \u2212 y\u2081)\u00b2)', 'q': I['br-crd-cn']['pre'], 'pre': True},
        {'h': 'Set the distance equal to r', 't': 'Every point (x, y) on the circle is r units from the centre (h, k). Square both sides to remove the root.', 'f': '(x \u2212 h)\u00b2 + (y \u2212 k)\u00b2 = r\u00b2', 'q': I['br-crd-cn']['eq']},
        {'h': 'Read the centre and radius', 't': 'The centre has the opposite signs to the brackets. The right-hand side is r\u00b2, so take its square root.', 'f': '(x + 1)\u00b2 + (y \u2212 2)\u00b2 = 9:  centre (\u22121, 2), r = 3', 'q': I['br-crd-cn']['read']},
        {'h': 'Which method fits?', 't': 'Circles come from distance. Midpoint and slope formulas answer different questions.', 'f': 'distance \u2192 circle', 'q': I['br-crd-cn']['method']},
    ], _check(I, 'br-crd-cn', 'pic', 'r5'))
    lesson('br-rt-tl', 'tl', 'Bridge: right triangles to the laws of sines and cosines', [
        {'h': 'Goal: two laws, one idea', 't': 'You will see the Pythagorean theorem and SOH-CAH-TOA as special cases of the two laws. First, a quick check.', 'f': 'c\u00b2 = a\u00b2 + b\u00b2 in a right triangle', 'q': I['br-rt-tl']['pre'], 'pre': True},
        {'h': 'Pythagoras is a special case', 't': 'When C = 90\u00b0 the cosine term is 0. The law of cosines then becomes the Pythagorean theorem.', 'f': 'c\u00b2 = a\u00b2 + b\u00b2 \u2212 2ab cos C;  C = 90\u00b0 \u21d2 c\u00b2 = a\u00b2 + b\u00b2', 'q': I['br-rt-tl']['pyth']},
        {'h': 'Cut it into right triangles', 't': 'Drop an altitude from one vertex. The two right triangles share it, which links each side to the sine of its opposite angle.', 'f': 'a \u00f7 sin A = b \u00f7 sin B = c \u00f7 sin C', 'q': I['br-rt-tl']['sines']},
        {'h': 'Which law fits?', 't': 'Two sides and the angle between them: cosines. A side and its opposite angle: sines.', 'f': 'SAS \u2192 cosines    side + opposite angle \u2192 sines', 'q': I['br-rt-tl']['method']},
    ], _check(I, 'br-rt-tl', 'expr', 'pic'))
    return L

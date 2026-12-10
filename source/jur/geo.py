"""Plain coordinate geometry used to CHECK the geometry answers independently of the formulas used to write them."""
import math, itertools
from fractions import Fraction

def vsub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def angle(a, v, b):
    """measure in degrees of the angle with vertex v and rays toward a and b (any dimension)"""
    p, q = vsub(a, v), vsub(b, v); c = dot(p, q) / (norm(p) * norm(q)); return math.degrees(math.acos(max(-1, min(1, c))))
def collinear(*pts): return all(norm(cross(vsub(pts[1], pts[0]), vsub(p, pts[0]))) < 1e-9 for p in pts[2:])
def det3(a, b, c): return dot(a, cross(b, c))

def polar(r, deg): return (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)), 0.0)

def triangle_from_angles(A, B):
    """build a real triangle with angles A, B (degrees) and return its vertices; angles are then re-measured from coordinates"""
    C = 180 - A - B; assert C > 0
    ab = 1.0; ac = math.sin(math.radians(B)) / math.sin(math.radians(C)) * ab
    return (0.0, 0.0, 0.0), (ab, 0.0, 0.0), (ac * math.cos(math.radians(A)), ac * math.sin(math.radians(A)), 0.0)

def convex_polygon(n, rng):
    """random convex n-gon: points on an ellipse at sorted random angles"""
    while True:
        ts = sorted(rng.uniform(0, 360) for _ in range(n))
        if all((ts[(i + 1) % n] - ts[i]) % 360 < 170 and (ts[(i + 1) % n] - ts[i]) % 360 > 12 for i in range(n)):
            return [(5 * math.cos(math.radians(t)), 3 * math.sin(math.radians(t)), 0.0) for t in ts]

def interior_angles(poly):
    n = len(poly); return [angle(poly[i - 1], poly[i], poly[(i + 1) % n]) for i in range(n)]

# ---- two lines cut by a transversal (transversal vertical, lines through x=0 at y=1 and y=0) ----
def ray_right(phi):
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    return (c, s, 0.0) if c > 1e-12 else (-c, -s, 0.0) if c < -1e-12 else (0.0, 1.0, 0.0)
U, D = (0.0, 1.0, 0.0), (0.0, -1.0, 0.0)
def pos_angle(phi, pos):
    """measure of the angle at an intersection in position UL/UR/LL/LR, for a line with direction phi (degrees)"""
    R = ray_right(phi); Lf = tuple(-x for x in R); o = (0.0, 0.0, 0.0)
    return {'UR': angle(U, o, R), 'UL': angle(U, o, Lf), 'LR': angle(D, o, R), 'LL': angle(D, o, Lf)}[pos]
POS = {1: ('top', 'UL'), 2: ('top', 'UR'), 3: ('top', 'LL'), 4: ('top', 'LR'), 5: ('bot', 'UL'), 6: ('bot', 'UR'), 7: ('bot', 'LL'), 8: ('bot', 'LR')}
def measure(k, phi_top, phi_bot): w, p = POS[k]; return pos_angle(phi_top if w == 'top' else phi_bot, p)
def phi_for(pos, m):
    """direction of a line whose angle in position `pos` measures m (grid search, so no formula is shared with the generators)"""
    best = min((abs(pos_angle(p / 100, pos) - m), p / 100) for p in range(1, 18000)); assert best[0] < .02, (pos, m, best); return best[1]
def pair_kind(i, j):
    a, b = POS[i], POS[j]
    if a[0] == b[0]: return None
    same_pos = a[1] == b[1]
    inner = lambda p: p in ('LL', 'LR') if a[0] == 'top' else p in ('UL', 'UR')
    ia, ib = (a[1] in ('LL', 'LR')) == (a[0] == 'top'), (b[1] in ('LL', 'LR')) == (b[0] == 'top')   # interior = between the two lines
    if same_pos: return 'corresponding'
    side = lambda p: 'L' if p[1] == 'L' else 'R'
    if ia and ib: return 'alternate interior' if side(a[1]) != side(b[1]) else 'same-side interior'
    if (not ia) and (not ib): return 'alternate exterior' if side(a[1]) != side(b[1]) else 'same-side exterior'
    return None

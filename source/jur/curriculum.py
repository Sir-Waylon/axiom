"""Multi-track curriculum graph: which track each skill belongs to, what it needs first, and where the tracks meet.

One class, three tracks (geometry, algebra2, trig). Every topic, lesson and question carries `track` and
`prerequisites[]`. Bridge nodes connect overlapping ideas across (or inside) tracks.

Rules checked in validate():  every id exists, every prerequisite points at an earlier topic in COURSE_ORDER
(so the graph has no cycles), every bridge joins two real topics and lists its prerequisite topic."""

TRACKS = {
    'geometry': {'name': 'Geometry', 'short': 'Geo', 'icon': 'triangle'},
    'algebra2': {'name': 'Algebra 2', 'short': 'Alg 2', 'icon': 'function'},
    'trig': {'name': 'Trig', 'short': 'Trig', 'icon': 'wave'},
}

# topic -> track. Algebra 1 skills are the on-ramp to Algebra 2, so they sit in that track.
TRACK_OF = {}
for t in 'eq lin sys exp fac rad qdr fn qd2 pl ra ex lg sq cn'.split(): TRACK_OF[t] = 'algebra2'
for t in 'bas log par tri quad sim rt cir con area sol crd trn'.split(): TRACK_OF[t] = 'geometry'
for t in 'tc tg tl pp'.split(): TRACK_OF[t] = 'trig'

# Order in which the course meets topics. A prerequisite must come earlier in this list.
COURSE_ORDER = 'eq lin sys exp fac rad qdr bas log par tri quad sim rt cir con area sol crd trn fn qd2 pl ra ex lg sq tc tg tl cn pp'.split()

PREREQ = {
    'eq': [], 'lin': ['eq'], 'sys': ['lin'], 'exp': ['eq'], 'fac': ['exp'], 'rad': ['exp'], 'qdr': ['fac', 'rad'],
    'bas': ['eq'], 'log': ['bas'], 'par': ['bas', 'log'], 'tri': ['par', 'log'], 'quad': ['tri', 'par'],
    'sim': ['tri', 'eq'], 'rt': ['sim', 'rad'], 'cir': ['tri', 'rad'], 'con': ['tri', 'cir'], 'area': ['quad', 'rad'],
    'sol': ['area'], 'crd': ['lin', 'rt'], 'trn': ['crd'],
    'fn': ['lin', 'qdr', 'trn'], 'qd2': ['qdr', 'fn'], 'pl': ['fac', 'fn'], 'ra': ['pl', 'fac'], 'ex': ['exp', 'fn'],
    'lg': ['ex'], 'sq': ['lin', 'ex'],
    'tc': ['rt', 'crd'], 'tg': ['tc', 'fn'], 'tl': ['tc', 'rt'], 'cn': ['crd', 'qd2'], 'pp': ['tg', 'crd'],
}

# Bridge nodes: overlapping ideas. `lesson` is the id of the bridge lesson added at the start of the `to` unit.
BRIDGES = [
    {'id': 'br-rt-tc', 'from': 'rt', 'to': 'tc', 'lesson': 'tc-B1', 'tracks': ['geometry', 'trig'],
     'title': 'Right-triangle ratios to the unit circle',
     'goal': 'See sin and cos as the height and width of a point on a circle of radius 1.'},
    {'id': 'br-tc-tg', 'from': 'tc', 'to': 'tg', 'lesson': 'tg-B2', 'tracks': ['trig'],
     'title': 'Unit circle to sinusoidal graphs',
     'goal': 'Unwrap the unit circle into a wave and read amplitude, period and midline.'},
    {'id': 'br-crd-trn', 'from': 'crd', 'to': 'trn', 'lesson': 'trn-B3', 'tracks': ['geometry'],
     'title': 'Coordinate geometry to transformations',
     'goal': 'Describe a reflection, rotation or translation as a rule on (x, y).'},
    {'id': 'br-trn-fn', 'from': 'trn', 'to': 'fn', 'lesson': 'fn-B4', 'tracks': ['geometry', 'algebra2'],
     'title': 'Transformations to function shifts',
     'goal': 'Read g(x) = a f(x - h) + k as a transformation of the graph of f.'},
    {'id': 'br-crd-cn', 'from': 'crd', 'to': 'cn', 'lesson': 'cn-B5', 'tracks': ['geometry', 'algebra2'],
     'title': 'The distance formula to circles and conics',
     'goal': 'Turn "all points a fixed distance from a centre" into an equation.'},
    {'id': 'br-rt-tl', 'from': 'rt', 'to': 'tl', 'lesson': 'tl-B6', 'tracks': ['geometry', 'trig'],
     'title': 'Right triangles to the laws of sines and cosines',
     'goal': 'See the Pythagorean theorem and SOH-CAH-TOA as special cases of the two laws.'},
]

ERR_CAUSES = ('conceptual', 'reading', 'execution')

# Named mistakes. Every wrong multiple-choice option points at exactly one of these.
# tag -> (cause, short name used in "Watch out for", close?)  close = right idea, small slip (sign, unit, arithmetic)
MISTAKES = {
    'sign': ('execution', 'a sign error (a negative that should be positive, or the other way round)', True),
    'unit': ('execution', 'mixing up degrees and radians', True),
    'arith': ('execution', 'an arithmetic slip in the last step', True),
    'no-sqrt': ('execution', 'stopping before taking the square root', True),
    'order': ('execution', 'doing the steps in the wrong order', False),
    'pm': ('conceptual', 'forgetting the plus-or-minus when you take a square root', False),
    'swap': ('conceptual', 'swapping sine and cosine (or opposite and adjacent)', False),
    'domain': ('conceptual', 'skipping the domain or extraneous-solution check', False),
    'invert': ('conceptual', 'using the reciprocal or inverted ratio', False),
    'wrong-tool': ('conceptual', 'choosing a method that does not fit the information given', False),
    'ref-angle': ('conceptual', 'using the wrong reference angle', False),
    'shift-dir': ('conceptual', 'moving a graph the wrong way (the sign inside the bracket works backwards)', True),
    'axis-mix': ('conceptual', 'mixing up horizontal and vertical changes', False),
    'param-mix': ('conceptual', 'mixing up what each number in the equation controls (amplitude, period, shift)', False),
    'ignore-b': ('conceptual', 'ignoring the number that stretches the graph sideways', False),
    'no-pyth': ('conceptual', 'using subtraction where the Pythagorean identity needs squares', False),
    'conv-base': ('conceptual', 'converting with the wrong base angle (360 or 90 instead of 180)', False),
    'direction': ('conceptual', 'turning the wrong direction (clockwise instead of counterclockwise)', True),
    'rule-mix': ('conceptual', 'mixing up two different transformation rules', False),
    'radius-sq': ('execution', 'forgetting to take the square root to get the radius', True),
    'center-sign': ('execution', 'reading the centre with the wrong signs', True),
    'law-mix': ('conceptual', 'using a law that needs different given information', False),
    'misread': ('reading', 'using a number from the question as if it were the answer', False),
    'wrong-reason': ('conceptual', 'confusing this reason with a similar-sounding one', False),
    'xy-order': ('conceptual', 'writing the coordinates in the wrong order, (sine, cosine) instead of (cosine, sine)', False),
    'midline': ('conceptual', 'treating the midline as the maximum', False),
    'skip-step': ('conceptual', 'skipping one step of the process', False),
    'sq-sum': ('conceptual', 'squaring a sum instead of adding the squares', False),
    'flip-ineq': ('conceptual', 'forgetting to flip the inequality when you multiply or divide by a negative', False),
    'other-theorem': ('conceptual', 'picking a different theorem or formula that sounds related (match the name to its exact wording)', False),
    'logic-form': ('conceptual', 'mixing up the converse, the inverse and the contrapositive (the converse swaps the parts, the inverse negates both, the contrapositive does both)', False),
    'wrong-test': ('conceptual', 'comparing the wrong quantities when classifying the triangle (add the squares of the two shorter sides and compare with the square of the longest)', False),
    'disc-sign': ('conceptual', 'mixing up what the sign of b\u00b2 \u2212 4ac tells you (positive: two, zero: one, negative: none)', False),
    'truth-class': ('conceptual', 'confusing tautology, contradiction and contingency (check every row of the truth table)', False),
    'no-halve': ('execution', 'adding the coordinates but forgetting to divide by 2', True),
    'diff-mid': ('conceptual', 'subtracting the coordinates instead of averaging them', False),
    'no-square': ('conceptual', 'leaving the squares out of the circle equation', False),
    'tri-ineq': ('conceptual', 'not checking that the two shorter sides must add up to MORE than the longest side', False),
    'wrong-corr': ('conceptual', 'matching sides that do not correspond (the order of the letters tells you which sides match)', False),
    'ratio-mix': ('conceptual', 'mixing up sine, cosine and tangent (SOH-CAH-TOA)', False),
    'bad-inference': ('conceptual', 'drawing a conclusion the rule does not allow', False),
    'angle-pair': ('conceptual', 'mixing up which angle pairs are congruent and which are supplementary', False),
    'equiv-truth': ('conceptual', 'forgetting that a statement and its contrapositive always have the same truth value', False),
    'converse-assume': ('conceptual', 'assuming the converse has the same truth value as the original statement', False),
    'connective-mix': ('conceptual', 'mixing up the connectives: and, or, if-then, not (the main one is applied last)', False),
    'unlisted': ('conceptual', 'a different idea from the one the question tests', False),
}


def stamp(pack):
    """Add track / prerequisites to topics, units, lessons and questions, and add pack['bridges'], pack['tracks']."""
    tids = {t['id'] for t in pack['topics']}
    assert tids == set(TRACK_OF) == set(PREREQ) == set(COURSE_ORDER), (tids ^ set(TRACK_OF), tids ^ set(PREREQ), tids ^ set(COURSE_ORDER))
    for t in pack['topics']:
        t['track'] = TRACK_OF[t['id']]; t['prerequisites'] = list(PREREQ[t['id']])
    bridges_in = {}
    for b in BRIDGES: bridges_in.setdefault(b['to'], []).append(b)
    for u in pack['units']:
        tid = u['id']; u['track'] = TRACK_OF[tid]; u['prerequisites'] = list(PREREQ[tid])
        prev = None
        for l in u['lessons']:
            l['track'] = TRACK_OF[tid]
            l['prerequisites'] = list(PREREQ[tid]) if prev is None else [prev]
            prev = l['id']
    for q in pack['questions']:
        if 'track' not in q: q['track'] = TRACK_OF[q['t']]
        if 'prerequisites' not in q: q['prerequisites'] = list(PREREQ[q['t']])
    pack['tracks'] = TRACKS
    pack['mistakes'] = {t: list(v) for t, v in MISTAKES.items()}
    pack['bridges'] = [dict(b, track=TRACK_OF[b['to']], prerequisites=[b['from']]) for b in BRIDGES]


def validate(pack):
    pos = {t: i for i, t in enumerate(COURSE_ORDER)}
    for t, ps in PREREQ.items():
        for p in ps: assert p in pos and pos[p] < pos[t], ('prerequisite must come earlier', t, p)
    for b in BRIDGES:
        assert b['from'] in PREREQ[b['to']] or any(b['from'] in PREREQ[x] for x in PREREQ[b['to']]), ('bridge not on a prerequisite path', b['id'])
        assert pos[b['from']] < pos[b['to']]
        assert all(tr in TRACKS for tr in b['tracks'])
        assert TRACK_OF[b['from']] in b['tracks'] and TRACK_OF[b['to']] in b['tracks'], b['id']
    ids = set()
    for u in pack['units']:
        for l in u['lessons']:
            assert l['id'] not in ids, l['id']; ids.add(l['id'])
            assert l['track'] in TRACKS and isinstance(l['prerequisites'], list)
    qids = set()
    for q in pack['questions']:
        assert q['id'] not in qids, q['id']; qids.add(q['id'])
        assert q['track'] in TRACKS and isinstance(q['prerequisites'], list), q['id']
        for p in q['prerequisites']: assert p in PREREQ, (q['id'], p)
    for b in pack['bridges']:
        assert b['lesson'] in ids, ('bridge lesson missing', b['id'], b['lesson'])

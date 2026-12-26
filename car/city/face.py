"""The small city car's face, read off photographs (CARS_LOG.md)."""
from face import *
DEPTH = dict(mouth=.075, fog=.045); FOG = []
def pieces(C):
    M, V, B = C('mouth'), C('fog'), box_
    return [('bars', 'grille', rows(M.intersection(B(-1, .566, 1, 1)), .019, .008), dict(b=.022, th=.02)),
            ('blade', 'satin_dark', poly((0, .561), (.378, .561), (.440, .497), (.412, .490), (.366, .534), (0, .534), r=.004), dict(b=.001, th=.03, r=.005)),
            ('panel', 'gloss_black', poly((0, .527), (.358, .527), (.430, .458), (.440, .392), (0, .392), r=.004), dict(b=.013, th=.03)),
            ('net', 'grille', net(M.intersection(B(-.455, 0, .455, .386)), .078, .030, .0085), dict(b=.018, th=.03)),
            ('cover', 'gloss_black', M.intersection(poly((.442, .52), (.62, .52), (.62, .2), (.442, .2))).difference(poly((.482, .432), (.522, .432), (.522, .300), (.482, .300), r=.010)), dict(b=.004, th=.04)),
            ('hoop', 'satin_dark', frame(poly((.474, .440), (.530, .440), (.530, .292), (.474, .292), r=.014), .009), dict(b=-.004, th=.03, r=.003)),
            ('rim', 'gloss_black', frame(M, .008), dict(b=-.001, th=.03)),
            ('lip', 'plastic', line((0, .202), (.50, .202), (.70, .206), w=.022), dict(b=-.006, th=.030, r=.004, low=.216)),
            ('ribs', 'grille', rows(V, .026, .009), dict(b=.012, th=.02)), ('vent_rim', 'gloss_black', frame(V, .007), dict(b=-.001, th=.02)),
            ('line', 'satin', line(*curve([(0, .737), (.20, .738), (.30, .742), (.355, .752)]), taper=(.013, .013, .012, .006)), dict(b=-.004, th=.008, r=.003))]

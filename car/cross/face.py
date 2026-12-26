"""The crossover's face, read off photographs (CARS_LOG.md)."""
from face import *
DEPTH = dict(ugrille=.075, mouth=.075, fog=.050); FOG = []
def pieces(C):
    U, M, V = C('ugrille'), C('mouth'), C('fog')
    return [('net', 'grille', net(U, .100, .036, .0105), dict(b=.011, th=.035, r=.003)),
            ('surround', 'satin', frame(U.buffer(.017, join_style='mitre'), .017).difference(box_(-1, .782, 1, 1)), dict(b=-.005, th=.012, r=.005)),
            ('rim', 'gloss_black', frame(U, .007), dict(b=-.001, th=.03)),
            ('grid', 'grille', net(M, .062, .036, .009, 'box'), dict(b=.010, th=.03)), ('mouth_rim', 'plastic_sm', frame(M, .010), dict(b=-.002, th=.03)),
            ('skid', 'satin', poly((0, .243), (.575, .243), (.640, .262), (.672, .300), (.628, .432), (.600, .446), (.578, .440), (.612, .312), (.560, .292), (0, .292), r=.006), dict(b=-.0075, th=.030, r=.005, low=.262)),
            ('fog_rim', 'gloss_black', frame(V, .013), dict(b=-.003, th=.04, r=.004)),
            ('fog_bar', 'gloss_black', V.intersection(box_(-1, .507, 1, .521)), dict(b=.016, th=.02)),
            ('fog_hook', 'satin', line((.735, .566), (.702, .560), (.694, .545), (.694, .484), (.702, .469), (.735, .463), w=.009), dict(b=.004, th=.02, r=.003)),
            ('fog_led', 'L_drl', line((.722, .545), (.722, .484), w=.012), dict(b=.018, th=.01, r=.003))]

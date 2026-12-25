"""The saloon's face, read off photographs (CARS_LOG.md)."""
from face import *
DEPTH = dict(mouth=.080, fog=.040); FOG = [(.752, .338, .034)]
def pieces(C):
    M, V = C('mouth'), C('fog')
    return [('bars', 'grille', rows(M, .0335, .015, bow=.012), dict(b=.002, th=.035, r=.004, slant=.5)),
            ('ribs', 'grille', cols(M, .22, .007), dict(b=.014, th=.03)),
            ('rim', 'gloss_black', frame(M, .012), dict(b=-.001, th=.04, r=.003)),
            ('fog_rim', 'gloss_black', frame(V, .009), dict(b=-.002, th=.03)),
            ('line', 'chrome', line(*curve([(0.000, 0.6215), (0.100, 0.6220), (0.200, 0.6234), (0.276, 0.6251)]), w=.008), dict(b=-.003, th=.008, r=.003))]

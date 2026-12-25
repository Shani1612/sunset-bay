"""The estate's face, read off photographs (CARS_LOG.md)."""
from face import *
DEPTH = dict(mouth=.080, fog=.035); FOG = [(.590, .320, .028)]
def pieces(C):
    M = C('mouth')
    return [('bars', 'grille', rows(M, .046, .020, bow=-.010), dict(b=.003, th=.04, r=.005, slant=.6)),
            ('ribs', 'grille', cols(M, .22, .007), dict(b=.010, th=.03)),
            ('lip', 'plastic', line((0, .201), (.40, .201), (.50, .204), w=.020), dict(b=-.004, th=.03, r=.004, low=.212)),
            ('rim', 'gloss_black', frame(M, .012), dict(b=-.001, th=.04, r=.003)),
            ('blade', 'satin', line(*curve([(0, .222), (.25, .222), (.38, .226), (.46, .238), (.50, .252)]), taper=(.012, .012, .012, .004)), dict(b=-.004, th=.010, r=.004)),
            ('line', 'satin_dark', line(*curve([(0.000, 0.6185), (0.100, 0.6191), (0.200, 0.6209), (0.276, 0.6230)]), w=.008), dict(b=-.003, th=.008, r=.003))]

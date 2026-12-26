"""The coupe's face, read off photographs (CARS_LOG.md)."""
from face import *
DEPTH = dict(ugrille=.080, mouth=.070, fog=.050); FOG = []
def pieces(C):
    U, M, V = C('ugrille'), C('mouth'), C('fog')
    return [('fins', 'gloss_black', cols(U, .036, .011, lean=.25), dict(b=.008, th=.04, r=.003)),
            ('ribs', 'grille', cols(M, .20, .007), dict(b=.022, th=.03)),
            ('surround', 'gloss_black', frame(U.buffer(.010), .017), dict(b=-.003, th=.04, r=.005)),
            ('bars', 'grille', rows(M, .040, .013), dict(b=.008, th=.03, r=.003, slant=.4)), ('low_rim', 'gloss_black', frame(M, .009), dict(b=-.001, th=.03, r=.003)),
            ('fins_side', 'gloss_black', sym(unary_union([LineString([(.60, .272), (.84, .345)]).buffer(.007), LineString([(.655, .345), (.84, .415)]).buffer(.007)])).intersection(V), dict(b=.012, th=.03, r=.003)),
            ('vent_rim', 'gloss_black', frame(V, .009), dict(b=-.002, th=.04, r=.003)),
            ('lip', 'gloss_black', line(*curve([(0, .197), (.35, .197), (.52, .199), (.66, .206)]), taper=(.030, .030, .028, .010)), dict(b=-.004, th=.03, r=.004, low=.214))]

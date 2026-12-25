"""The van's face, read off photographs (CARS_LOG.md)."""
from face import *
DEPTH = dict(ugrille=.090, mouth=.070, fog=.045); FOG = [(.735, .4205, .036)]
def pieces(C):
    U, M, V = C('ugrille'), C('mouth'), C('fog')
    return [('wings', 'plastic_sm', rows(U, .100, .056, z0=.712, bow=-.050), dict(b=-.001, th=.05, r=.008, slant=.2)),
            ('net', 'grille', net(U, .030, .017, .0065), dict(b=.024, th=.02)),
            ('rim', 'plastic_sm', frame(U, .014), dict(b=-.004, th=.05, r=.005)),
            ('bars', 'grille', rows(M, .036, .015, bow=-.02), dict(b=.010, th=.03, r=.004, slant=.4)), ('low_rim', 'plastic_sm', frame(M, .010), dict(b=-.003, th=.03, r=.003)),
            ('fog_rim', 'plastic_sm', frame(V.buffer(.012), .014), dict(b=-.006, th=.04, r=.005))]

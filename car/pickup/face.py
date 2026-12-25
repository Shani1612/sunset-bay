"""The pickup's face, read off photographs (CARS_LOG.md)."""
from face import *
DEPTH = dict(ugrille=.110, mouth=.070, fog=.050); FOG = [(.742, .600, .037)]
def pieces(C):
    U, M, V = C('ugrille'), C('mouth'), C('fog'); pl = box_(-.245, 0.555, .245, 0.645)            # the plate stands over the mouth: nothing behind it
    return [('bars', 'satin_dark', rows(U, .1130, .040, z0=.768), dict(b=.004, th=.04, r=.006, slant=.35)),
            ('net', 'grille', net(U, .044, .024, .0075), dict(b=.014, th=.03)),
            ('surround', 'satin', frame(U.buffer(.012, join_style='mitre'), .018), dict(b=-.004, th=.035, r=.006)),
            ('bars_low', 'grille', rows(M, .038, .016).difference(pl), dict(b=.015, th=.03, r=.004, slant=.4)), ('low_rim', 'plastic_sm', frame(M, .010).difference(pl), dict(b=-.002, th=.03, r=.003)),
            ('fog_rim', 'plastic_sm', frame(V, .009), dict(b=-.003, th=.04, r=.003))]

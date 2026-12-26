"""The off-roader's face, read off photographs (CARS_LOG.md)."""
from face import *
DEPTH = dict(ugrille=.080, mouth=.080, fog=.045); FOG = [(.632, .678, .024)]; STRIP = 'plastic_sm'
def pieces(C):
    U, M, V, B = C('ugrille'), C('mouth'), C('fog'), box_
    slots = MultiPolygon([B(s * y - .017, 1.078, s * y + .017, 1.092) for y in np.arange(.025, .42, .05) for s in (1, -1)])
    return [('grid', 'grille', net(U, .042, .047, .0095, 'box'), dict(b=.004, th=.035, r=.0025)),
            ('surround', 'satin_dark', frame(U.buffer(.024, join_style='mitre'), .024).union(B(-.444, 1.068, .444, 1.102)).difference(slots), dict(b=-.004, th=.03, r=.004)),
            ('slots', 'void', slots.buffer(.002), dict(b=-.001, th=.004)),
            ('grid_low', 'grille', net(M, .052, .040, .0095, 'box'), dict(b=.006, th=.035, r=.0025)),
            ('low_rim', 'plastic', frame(M.buffer(.010, join_style='mitre'), .010), dict(b=-.003, th=.03, r=.003)),
            ('panel', 'satin_dark', poly((0, .600), (.418, .600), (.418, .846), (0, .846), r=.012), dict(b=-.004, th=.012, r=.004)),
            ('skid', 'satin', poly((0, .322), (.20, .322), (.225, .308), (.300, .308), (.325, .322), (.420, .322), (.438, .362), (0, .362), r=.004), dict(b=-.005, th=.03, r=.004, low=.342)),
            ('fog_rim', 'gloss_black', frame(V, .008), dict(b=-.002, th=.04))]
def back_pieces():
    return [('skid', 'satin', poly((0, .412), (.20, .412), (.222, .398), (.285, .398), (.307, .412), (.355, .412), (.415, .492), (0, .492), r=.004), dict(b=-.007, th=.03, r=.004), 0),
            ('bar', 'gloss_black', poly((0, 1.118), (.335, 1.118), (.335, 1.170), (0, 1.170), r=.006), dict(b=-.007, th=.02, r=.004), 1)]

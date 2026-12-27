"""The small city car: five doors, three cylinders across the bay, front drive."""
SPEC = dict(
    at=dict(front=1.200, rear=-1.200, yf=.695, yr=.698),
    tyre=dict(r=.288, half=.0975, rim=.2032, text='195/45 R16  84V'), rim=dict(style='twin', bolts=4), brake=dict(front=(.121, .018, .066), rear=(.112, .010, .062)),
    engine=dict(cyl=3, lay='cross', name='1.0'), drive='front', front='strut', rear='beam', kind='city',
    fit=dict(x=[(-2.055, -1.640), (-1.65, -1.500), (-1.0, -.885), (-.30, -.27), (.58, .505), (.72, .650), (1.0, .880), (1.65, 1.525), (2.055, 1.775)], y=[(0, .90)],
             z=[(-1.95, [(.20, .285), (.45, .480), (.70, .700)]), (-1.325, [(.143, .200), (.316, .288), (.90, .880)]), (-.6, [(.143, .200), (.36, .365), (1.0, 1.0)]), (.6, [(.143, .200), (.36, .365), (1.0, 1.0)]), (1.325, [(.143, .195), (.316, .288), (.853, .765)]), (1.95, [(.143, .215), (.33, .36), (.75, .735)])]),
    move={'chassis/radiator_support': (0, 0, -.012), 'chassis/bonnet_latch': (0, 0, -.012), 'body/gate_strut_L': (0, -.012, 0), 'body/gate_strut_rod_L': (0, -.012, 0), 'body/gate_strut_R': (0, .012, 0), 'body/gate_strut_rod_R': (0, .012, 0), 'exhaust/front_pipe': (0, 0, .035), 'exhaust/flex': (0, 0, .035), 'engine/air_duct': (-.12, 0, 0), 'exhaust/rear_silencer': (.13, 0, .02), 'exhaust/tail_pipe': (.06, 0, .02), 'exhaust/tip': (.03, 0, .02)}, drop=('chassis/spare', ), coach=dict(rear_glass='glass_tint', plate_f=.462, antenna=('rod', -1.35, .24), plate_on='gate'),
    cab=dict(front=(-.27, .49), rows=[('bench', -1.02, .50, .90)], boot=(-1.13, -1.62, .50, .88), shelf=(-1.52, .90)))

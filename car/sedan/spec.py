"""The family sedan: four doors and a boot, four cylinders across the bay, front drive, multi-link behind."""
SPEC = dict(
    at=dict(front=1.350, rear=-1.350, yf=.766, yr=.770),
    tyre=dict(r=.317, half=.1085, rim=.2159, text='225/45 R17  91W'), rim=dict(mat='alloy_cut', inner='alloy_pit', style='ten', bolts=5),
    engine=dict(cyl=4, lay='cross', name='1.8'), drive='front', front='strut', rear='multilink', kind='sedan',
    fit=dict(x=[(-2.055, -2.18), (-1.65, -1.70), (-1.0, -1.02), (-.30, -.30), (.58, .60), (.72, .745), (1.0, 1.02), (1.65, 1.68), (2.055, 2.06)], y=[(0, .985)],
             z=[(-1.95, [(.20, .285), (.45, .47), (.70, .70)]), (-1.325, [(.143, .188), (.316, .322), (.90, .88)]), (-.6, [(.143, .194), (.36, .36), (1.0, .96)]), (.6, [(.143, .177), (.36, .36), (1.0, .96)]), (1.325, [(.143, .182), (.316, .322), (.853, .79)]), (1.95, [(.143, .234), (.33, .36), (.75, .70)])]),
    move={'chassis/radiator_support': (-.110, 0, -.012), 'chassis/bonnet_latch': (-.075, 0, -.012)},
    coach=dict(back='lid', lamp_back=.09, plate_on='gate', wiper_r=0, antenna=('fin', None), grilles=dict(mouth='fine', mouth_mat='gloss_black')),
    cab=dict(front=(-.27, .47), rows=[('bench', -1.10, .47, .97)], boot_well=.085, tub_x=-1.16, boot=(-1.36, -2.10, .505, .82), shelf=(-1.75, .90)))

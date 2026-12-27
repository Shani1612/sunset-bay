"""The family estate, a taxi too: the sedan's running gear, a long roof with rails and a back door."""
SPEC = dict(
    at=dict(front=1.350, rear=-1.350, yf=.766, yr=.770),
    tyre=dict(r=.317, half=.1085, rim=.2159, text='225/45 R17  91W'), rim=dict(mat='alloy_cut', inner='alloy_pit', style='twin', bolts=5),
    engine=dict(cyl=4, lay='cross', name='1.8'), drive='front', front='strut', rear='multilink', kind='wagon',
    fit=dict(x=[(-2.055, -2.16), (-1.65, -1.70), (-1.0, -1.02), (-.30, -.30), (.58, .60), (.72, .745), (1.0, 1.02), (1.65, 1.68), (2.055, 2.06)], y=[(0, .985)],
             z=[(-1.95, [(.20, .262), (.45, .47), (.70, .70)]), (-1.325, [(.143, .182), (.316, .322), (.90, .88)]), (-.6, [(.143, .181), (.36, .37), (1.0, .97)]), (.6, [(.143, .181), (.36, .37), (1.0, .97)]), (1.325, [(.143, .181), (.316, .322), (.853, .79)]), (1.95, [(.143, .23), (.33, .36), (.75, .70)])]),
    move={'chassis/radiator_support': (-.110, 0, -.012), 'chassis/bonnet_latch': (-.075, 0, -.012)},
    coach=dict(rear_glass='glass_tint', lamp_back=.09, plate_on='gate', antenna=('fin', None), grilles=dict(mouth='wide', mouth_mat='gloss_black'), sensors=(.52, .56),),
    cab=dict(front=(-.27, .48), rows=[('bench', -1.08, .48, .97)], tub_x=-1.14, boot=(-1.32, -2.10, .50, .88), shelf=(-1.72, .92), taxi=(.02, 0)))

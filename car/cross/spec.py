"""The compact crossover: a tall hatchback on bigger wheels, black cladding round it, rails on the roof."""
SPEC = dict(
    at=dict(front=1.315, rear=-1.315, yf=.780, yr=.785),
    tyre=dict(r=.334, half=.1075, rim=.2159, text='215/55 R17  94V'), rim=dict(style='twin', bolts=5),
    engine=dict(cyl=4, lay='cross', name='1.6'), drive='front', front='strut', rear='beam', kind='cross',
    fit=dict(x=[(-2.055, -1.98), (-1.65, -1.64), (-1.0, -.985), (-.30, -.30), (.58, .60), (.72, .735), (1.0, .99), (1.65, 1.64), (2.055, 2.01)], y=[(0, 1.0)],
             z=[(-1.95, [(.20, .365), (.45, .58), (.70, .80)]), (-1.325, [(.143, .266), (.316, .334), (.90, .96)]), (-.6, [(.143, .262), (.36, .46), (1.0, 1.08)]), (.6, [(.143, .258), (.36, .46), (1.0, 1.08)]), (1.325, [(.143, .235), (.316, .334), (.853, .92)]), (1.95, [(.143, .325), (.33, .47), (.75, .85)])]),
    move={'chassis/radiator_support': (-.075, 0, -.03), 'chassis/bonnet_latch': (-.075, 0, -.03)},
    coach=dict(rear_glass='glass_tint', plate_on='gate', mouth_d=.12, mouth_ribs=5, antenna=('fin', None), rails=(-1.52, -.06, .024), rail_in=.018, grilles=dict(ugrille='comb', ugrille_mat='gloss_black', ugrille_trim='chrome', mouth='fine'), sill_z=.31, sill_mat='plastic', plate_f=.52, sensors=(.60, .64)),
    cab=dict(front=(-.27, .57), rows=[('bench', -1.05, .57, .98)], tub_x=-1.11, boot=(-1.28, -1.95, .62, 1.0), shelf=(-1.62, 1.02)))

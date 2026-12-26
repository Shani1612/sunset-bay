"""The big 4x4: seven seats on a ladder frame, a four in line along the car, four driven wheels, wishbones in front, a solid axle on coils behind."""
SPEC = dict(
    at=dict(front=1.425, rear=-1.425, yf=.826, yr=.826, floor=.52),
    tyre=dict(r=.412, half=.1325, rim=.2286, text='265/70 R18  116T'), rim=dict(mat='alloy_dark', style='six', bolts=6), brake=dict(front=(.169, .032, .082), rear=(.168, .018, .084)),
    engine=dict(cyl=4, lay='long', name='2.8 D', dx=-.10, shift=(0, 0, .02)), drive='four', front='wishbone', rear='coil', frame='ladder', kind='suv',
    gearbox=dict(x=.86, z=.66, L=.68), truck=dict(z=.53, nose=2.20, tail=-2.38, yr=.50, spare=(-2.02, 0, .56), exhaust=(1.30, -.25, .72), steer=(.66, .36, 1.02)),
    move={'glass/rear_window': (.004, 0, 0), **{'engine/' + k: (0, 0, .085) for k in ('radiator', 'ac_condenser', 'fan_shroud', 'fan_motor', 'fan')}, 'engine/radiator_hose_upper': (0, 0, .05), 'chassis/spare_wheel': (0, 0, .03)},
    real=dict(clearance=(.18, .30)),
    fit=dict(x=[(-2.055, -2.40), (-1.65, -1.78), (-1.0, -1.10), (-.30, -.34), (.58, .52), (.72, .66), (1.0, 1.02), (1.65, 1.76), (2.055, 2.13)], y=[(0, 1.05)],
             z=[(-1.95, [(.20, .48), (.45, .74), (.70, 1.0)]), (-1.325, [(.143, .33), (.316, .412), (.90, 1.14)]), (-.6, [(.143, .44), (.36, .66), (1.0, 1.20)]), (.6, [(.143, .44), (.36, .66), (1.0, 1.20)]), (1.325, [(.143, .33), (.316, .412), (.853, 1.10)]), (1.95, [(.143, .46), (.33, .60), (.75, 1.06)])]),
    coach=dict(deflector=0, rbumper='plastic', tail_lip=.14, rear_glass='glass_tint', rail_mat='gloss_black', clad_low=(-1.84, .45), step=(-2.30, .672), plate_on='gate', mirror_r=.016, spoiler_z=1.772, roof_z=1.722, antenna=('fin', -1.72), gate_in=.084, rail_in=.117, rail_w=.042, steps=(-.90, .90, .845, .388), step_h=.034, rails=(-1.965, -.214, .058, 1.931), grilles=dict(ugrille='slats', ugrille_mat='gloss_black', ugrille_trim='satin', mouth='comb'), sill_z=.39, sill_mat='plastic', plate_f=.725, sensors=(.60, .58)),
    cab=dict(front=(-.30, .82), rows=[('bench', -1.12, .84, 1.04), ('two', -1.80, .86, .36)], boot=(-2.08, -2.36, .72, 1.18), tub_x=-1.36))

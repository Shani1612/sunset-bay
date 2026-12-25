"""The van: a closed box with a sliding door on the right and two doors behind, two seats in front of a bulkhead, a diesel along the car, driven behind."""
SPEC = dict(
    at=dict(front=1.600, rear=-1.600, yf=.830, yr=.830),
    tyre=dict(r=.340, half=.1125, rim=.2159, text='225/55 R17C  109T'), rim=dict(style='steel', bolts=5), brake=dict(front=(.150, .028, .074), rear=(.150, .011, .064)),
    engine=dict(cyl=4, lay='long', name='2.0 D', dx=.0, shift=(.05, 0, .06)), drive='rear', front='strut', rear='multilink', kind='van',
    gearbox=dict(x=1.22, z=.46, L=.62),
    fit=dict(x=[(-2.055, -2.44), (-1.65, -1.925), (-1.0, -1.275), (-.30, .36), (.58, 1.02), (.72, 1.16), (1.0, 1.275), (1.65, 1.925), (2.055, 2.33)], y=[(0, 1.06)],
             z=[(-1.95, [(.20, .36), (.45, .56), (.70, .80)]), (-1.325, [(.143, .290), (.316, .342), (.90, .98)]), (-.6, [(.143, .300), (.36, .53), (1.0, 1.26)]), (.6, [(.143, .280), (.36, .53), (1.0, 1.26)]), (1.325, [(.143, .245), (.316, .342), (.853, 1.02)]), (1.95, [(.143, .26), (.33, .42), (.75, .98)])]),
    move={'chassis/sill_inner_L': (0, 0, .012), 'chassis/sill_inner_R': (0, 0, .012), 'chassis/radiator_support': (-.05, 0, -.03), 'chassis/bonnet_latch': (-.05, 0, -.03)},
    coach=dict(back='barn', bumper='plastic', mirror='plastic_sm', hood_x=1.5, door_n=.5, barn_h=1.02, slide=(-1.08, .085), rail_z=1.115, rglass_x=.6, antenna=('rod', 1.02, .30), grilles=dict(ugrille='slats', ugrille_mat='plastic_sm', ugrille_trim='satin', mouth='comb'), sill_z=.27, plate_f=.565, plate_y=.365, plate_on='gate', wiper_r=0, sensors=(.52, .56), hlamp=1.86),
    cab=dict(front=(.40, .74), rows=[], wall=(-.05, .56), cargo=(-.06, -2.47, .60), back=-.05))

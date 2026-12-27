"""The sports coupe: two doors, a six in line along the car, driven behind, low and wide."""
SPEC = dict(
    at=dict(front=1.3705, rear=-1.3705, yf=.785, yr=.790),
    tyre=dict(r=.319, half=.1125, rim=.2286, text='225/40 R18  92Y'), rim=dict(mat='alloy_cut', inner='alloy_pit', style='ten', bolts=5), brake=dict(front=(.174, .030, .076), rear=(.165, .020, .066)),
    engine=dict(cyl=6, lay='long', name='3.0 T', dx=.0, shift=(-.10, 0, .0)), drive='rear', front='strut', rear='multilink', kind='coupe',
    gearbox=dict(x=.86, z=.35, L=.64),
    fit=dict(x=[(-2.055, -2.17), (-1.65, -1.6955), (-1.0, -1.0455), (-.30, -.25), (.58, .53), (.72, .652), (1.0, 1.0455), (1.65, 1.6955), (2.055, 2.06)], y=[(0, 1.0)],
             z=[(-1.95, [(.20, .26), (.45, .45), (.70, .66)]), (-1.325, [(.143, .176), (.316, .319), (.90, .85)]), (-.6, [(.143, .160), (.36, .33), (1.0, .92)]), (.6, [(.143, .160), (.36, .33), (1.0, .875)]), (1.325, [(.143, .176), (.316, .319), (.853, .77)]), (1.95, [(.143, .19), (.33, .34), (.75, .68)])]),
    move={'body/splitter': (0, 0, -.012), 'chassis/undertray_front': (0, 0, -.026), 'chassis/radiator_support': (-.110, 0, -.012), 'chassis/bonnet_latch': (-.110, 0, -.012)},
    coach=dict(rear_glass='glass_tint', plate_f=.452, back='lid', cowl_x=.66, lamp_back=.06, plate_on='gate', wiper_r=0, antenna=('fin', None), grilles=dict(ugrille='vert', ugrille_mat='gloss_black', ugrille_trim='satin', mouth='comb'), head=dict(eyes=2, led=1), sensors=(.50, .54)),
    cab=dict(front=(-.26, .42), rows=[('two', -.95, .42, .345)], tub_x=-1.02, boot=(-1.28, -2.02, .46, .82), shelf=(-1.48, .89), boot_well=.085))

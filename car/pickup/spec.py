"""The pickup: a double cab and a bed on a ladder frame, a diesel along the car, four driven wheels, wishbones in front, a solid axle on leaf springs."""
SPEC = dict(
    at=dict(front=1.545, rear=-1.545, yf=.770, yr=.775, floor=.50),
    tyre=dict(r=.373, half=.1325, rim=.2159, text='265/60 R17  108H'), rim=dict(style='six', bolts=6), brake=dict(front=(.159, .028, .082), rear=(.148, .018, .080)),
    engine=dict(cyl=4, lay='long', name='2.4 D', dx=-.10, shift=(0, 0, .02)), drive='four', front='wishbone', rear='leaf', frame='ladder', kind='pickup',
    gearbox=dict(x=1.00, z=.62, L=.68), truck=dict(z=.47, nose=2.33, tail=-2.62, yr=.52, spare=(-2.20, 0, .60), tip=(-2.44, .52, .43), skid=.070, exhaust=(1.42, -.25, .70), steer=(.90, .36, 1.00)),
    real=dict(clearance=(.18, .31)),
    fit=dict(x=[(-2.055, -2.40), (-1.65, -1.87), (-1.0, -1.22), (-.30, -.03), (.58, .76), (.72, .90), (1.0, 1.22), (1.65, 1.87), (2.055, 2.33)], y=[(0, 1.0)],
             z=[(-1.95, [(.20, .46), (.45, .66), (.70, .80)]), (-1.325, [(.143, .33), (.316, .373), (.90, 1.00)]), (-.6, [(.143, .47), (.36, .66), (1.0, 1.20)]), (.6, [(.143, .47), (.36, .66), (1.0, 1.20)]), (1.325, [(.143, .30), (.316, .373), (.853, 1.08)]), (1.95, [(.143, .40), (.33, .55), (.75, 1.00)])]),
    move={'chassis/skid_plate': (0, 0, .014), 'body/plate_front': (-.012, 0, 0), 'body/mouth': (0, 0, -.004), 'body/mouth_trim': (0, 0, -.002), 'chassis/radiator_support': (-.08, 0, -.04), 'chassis/bonnet_latch': (-.08, 0, -.04)},
    coach=dict(front_x=2.14, step=(-2.675, .812), back='bed', rglass_x=2.0, bed=(-2.62, -1.045), bed_z=(.82, 1.312), bed_y=.715, house=(.56, .24), hlamp=1.768, antenna=('rod', .55, .28), grilles=dict(ugrille='bold', ugrille_mat='gloss_black', ugrille_trim='satin', ugrille_rim=.0075, ugrille_back=1, mouth='comb'), skid=(2.40, .452, 2.03, .345, .47), sill_z=.47, bumper='paint', rbumper='satin', step_bumper=dict(z=.70, lo=.590, mid=.732, hi=.802, cut=.40, half=.870, out=.004, plate=.660), step_h=.085, steps=(-1.02, 1.043, .830, (.398, .352)), roof_z=1.74, ugrille_d=.12, mouth_d=.05, fog_c=(.742, .600, .037), plate_f=.60, sensors=(.60, .62)),
    cab=dict(front=(.00, .80), rows=[('bench', -.635, .82, .98)], belt_r=-.89, wall=(-.955, .56), back=-.95))

"""The lamps of the estate car, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up, over the lamp's bounding box."""
FRONT = dict(mask=.030, rim=.010, depth=.20, bb=True, steps=[([(.0, 0), (.47, 0), (.43, 1), (.0, 1)], -.012, .003)], parts=[
    ('guide', dict(pts={'from': (.52, .44), 'to': (.975, .97), 'inset': .015}, r=.0046, b=.011, rnd=.006, chm='chrome')),
    ('proj', dict(st=(.600, .42), r=.030, b=.034, yaw=10, name='low_projector', ring='chrome')),
    ('proj', dict(st=(.725, .59), r=.024, b=.032, yaw=12, name='high_projector', beam='high', ring='chrome', cut=False)),
    ('guide', dict(pts={'from': (.47, .70), 'to': (.90, .98), 'inset': .012}, r=.0030, b=.012, mat='L_ind#', name='indicator', rnd=.004)),
    ('blade', dict(pts=[(.08, .42), (.28, .48), (.44, .54)], w=.004, b=.014, name='blade')),
])
REAR = dict(mask=.022, rim=.008, depth=.12, bb=True, parts=[    # on the body's side
    ('guide', dict(pts={'from': (.42, .98), 'to': (.08, .03), 'inset': .015, 'long': 1}, r=.0046, b=.011, mat='L_tail', name='tail', rnd=.008, chm='chrome')),
    ('guide', dict(pts=[(.26, .62), (.86, .76)], r=.0058, wide=1.7, b=.014, mat='L_brake', name='brake', chm='chrome')),
    ('field', dict(poly=[(.17, .26), (.74, .44), (.76, .60), (.24, .48)], b=.026, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.26, .40), (.70, .51)], n=6, r=.006, b=.022, mat='L_ind#', name='indicator', cup=False)),
])
GATE = dict(mask=.022, rim=.007, depth=.10, bb=True, parts=[    # on the tailgate
    ('guide', dict(pts={'from': (.94, .97), 'to': (.79, .04), 'inset': .013, 'long': 1}, r=.0042, b=.011, mat='L_tail', name='tail', rnd=.008, chm='chrome')),
    ('guide', dict(pts=[(.24, .58), (.86, .68)], r=.0052, wide=1.6, b=.014, mat='L_brake', name='brake', chm='chrome')),
    ('field', dict(poly=[(.42, .20), (.76, .20), (.80, .47), (.42, .43)], b=.024, mat='reflector', name='reverse_reflector')),
    ('dots', dict(pts=[(.48, .32), (.74, .34)], n=4, r=.006, b=.020, mat='L_rev', name='reverse', cup=False)),
], zones=[([(.40, .165), (.775, .165), (.82, .51), (.40, .465)], 'lens')])

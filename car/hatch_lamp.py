"""The lamps of the hatchback, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up, over the lamp's bounding box."""
FRONT = dict(mask=.030, rim=.009, depth=.20, bb=True, steps=[([(.0, 0), (.47, 0), (.45, 1), (.0, 1)], -.012, .003)], parts=[
    ('guide', dict(pts={'from': (.47, .10), 'to': (.975, .96), 'inset': .0135}, r=.0044, b=.011, rnd=.006, chm='chrome')),
    ('proj', dict(st=(.615, .49), r=.030, b=.034, yaw=10, name='low_projector', ring='chrome')),
    ('proj', dict(st=(.748, .64), r=.023, b=.032, yaw=12, name='high_projector', beam='high', ring='chrome', cut=False)),
    ('guide', dict(pts={'from': (.50, .69), 'to': (.90, .96), 'inset': .012}, r=.0030, b=.012, mat='L_ind#', name='indicator', rnd=.004)),
    ('blade', dict(pts=[(.09, .39), (.27, .43), (.44, .48)], w=.004, b=.014, name='blade')),
])
REAR = dict(mask=.022, rim=.008, depth=.12, bb=True, parts=[    # on the body's side
    ('guide', dict(pts={'from': (.32, .98), 'to': (.05, .07), 'inset': .014, 'long': 1}, r=.0044, b=.011, mat='L_tail', name='tail', rnd=.008, chm='chrome')),
    ('guide', dict(pts=[(.26, .66), (.84, .77)], r=.0054, wide=1.7, b=.014, mat='L_brake', name='brake', chm='chrome')),
    ('field', dict(poly=[(.13, .25), (.58, .29), (.71, .51), (.21, .47)], b=.026, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.23, .36), (.58, .41)], n=5, r=.006, b=.022, mat='L_ind#', name='indicator', cup=False)),
])
GATE = dict(mask=.022, rim=.007, depth=.10, bb=True, parts=[    # on the tailgate
    ('guide', dict(pts={'from': (.95, .97), 'to': (.80, .05), 'inset': .012, 'long': 1}, r=.0040, b=.011, mat='L_tail', name='tail', rnd=.008, chm='chrome')),
    ('guide', dict(pts=[(.30, .655), (.88, .735)], r=.0042, wide=1.2, b=.014, mat='L_brake', name='brake', chm='chrome')),
    ('field', dict(poly=[(.42, .385), (.80, .385), (.84, .575), (.42, .55)], b=.024, mat='reflector', name='reverse_reflector')),
    ('dots', dict(pts=[(.48, .47), (.77, .48)], n=4, r=.006, b=.020, mat='L_rev', name='reverse', cup=False)),
], zones=[([(.40, .35), (.80, .35), (.855, .61), (.40, .585)], 'lens')])

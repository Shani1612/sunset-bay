"""The lamps of the family sedan, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up."""
FRONT = dict(mask=.030, rim=.010, depth=.20, bb=True, steps=[([(.0, 0), (.50, 0), (.45, 1), (.0, 1)], -.012, .003)], parts=[
    ('guide', dict(pts={'from': (.545, .45), 'to': (.985, .86), 'inset': .015}, r=.0046, b=.011, rnd=.006, chm='chrome')),
    ('cubes', dict(a0=(.645, .49), a1=(.835, .71), n=3, size=(.046, .034), b=.030, yaw=12)),
    ('guide', dict(pts={'from': (.50, .75), 'to': (.93, 1.), 'inset': .012}, r=.0030, b=.012, mat='L_ind#', name='indicator', rnd=.004)),
    ('blade', dict(pts=[(.10, .52), (.30, .56), (.47, .62)], w=.004, b=.014, name='blade')),
])
REAR = dict(mask=.022, rim=.007, depth=.12, bb=True, parts=[    # on the body's side
    ('guide', dict(pts={'from': (.18, 1), 'to': (.07, .07), 'inset': .013, 'long': 1}, r=.0042, b=.011, mat='L_tail', name='tail', rnd=.006, chm='chrome')),
    ('field', dict(poly=[(.17, .54), (.66, .56), (.60, .78), (.21, .80)], b=.026, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.24, .67), (.56, .67)], n=6, r=.005, b=.022, mat='L_ind#', name='indicator', cup=False)),
    ('guide', dict(pts=[(.15, .28), (.70, .42)], r=.0052, wide=1.7, b=.014, mat='L_brake', name='brake', chm='chrome')),
])
GATE = dict(mask=.022, rim=.006, depth=.10, bb=True, parts=[    # on the boot lid
    ('guide', dict(pts={'from': (.95, 1), 'to': (.90, .02), 'inset': .013, 'long': 1}, r=.0042, b=.011, mat='L_tail', name='tail', rnd=.006, chm='chrome')),
    ('guide', dict(pts=[(.004, .612), (.50, .614)], r=.0036, b=.009, mat='L_tail', name='tail')),
    ('field', dict(poly=[(.68, .18), (.90, .18), (.925, .46), (.65, .46)], b=.026, mat='reflector', name='reverse_reflector')),
    ('dots', dict(pts=[(.71, .32), (.88, .32)], n=5, r=.006, b=.022, mat='L_rev', name='reverse', cup=False)),
    ('guide', dict(pts=[(.62, .64), (.925, .68)], r=.0052, wide=1.7, b=.014, mat='L_brake', name='brake', chm='chrome')),
], zones=[([(.67, .15), (.905, .15), (.935, .49), (.635, .49)], 'lens')])

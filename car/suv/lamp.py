"""The lamps of the off-roader, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up, over the lamp's bounding box."""
FRONT = dict(mask=.034, rim=.010, depth=.20, bb=True, steps=[([(0, 0), (1, 0), (1, .235), (0, .235)], -.018, .003)], parts=[
    ('guide', dict(pts=[(.765, .895), (.075, .895), (.060, .60), (.075, .315), (.765, .315)], r=.0046, b=.011, rnd=.010, chm='chrome')),
    ('cubes', dict(a0=(.185, .605), a1=(.645, .605), n=3, size=.072, tall=.92, b=.032, yaw=3)),
    ('field', dict(poly=[(.835, .29), (.835, .90), (.905, .90), (.955, .66), (.955, .29)], b=.024, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.885, .40), (.885, .80)], n=3, r=.009, b=.020, mat='L_ind#', name='indicator', cup=False)),
    ('fins', dict(pts=[(.06, .12), (.94, .12)], n=3, gap=.010)),
], zones=[([(.805, .245), (.805, .985), (.925, .985), (.985, .64), (.982, .245)], 'lens_amber')])
REAR = dict(mask=.026, rim=.009, depth=.13, bb=True, parts=[
    ('guide', dict(pts={'from': (.30, .99), 'to': (.22, .99), 'inset': .018, 'long': 1}, r=.0050, b=.011, mat='L_tail', name='tail', rnd=.010, chm='chrome')),
    ('field', dict(poly=[(.17, .70), (.17, .90), (.52, .90), (.70, .78), (.75, .70)], b=.028, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.26, .79), (.58, .77)], n=3, r=.010, b=.024, mat='L_ind#', name='indicator', cup=False)),
    ('guide', dict(pts=[(.17, .61), (.80, .61)], r=.0070, wide=2., b=.016, mat='L_brake', name='brake', chm='chrome')),
    ('guide', dict(pts=[(.17, .51), (.83, .51)], r=.0070, wide=2., b=.016, mat='L_brake', name='brake', chm='chrome')),
    ('field', dict(poly=[(.17, .29), (.86, .29), (.86, .42), (.17, .42)], b=.028, mat='reflector', name='reverse_reflector')),
    ('dots', dict(pts=[(.28, .355), (.74, .355)], n=4, r=.008, b=.024, mat='L_rev', name='reverse', cup=False)),
    ('fins', dict(pts=[(.17, .17), (.86, .17)], n=5, gap=.009)),
], zones=[([(.15, .27), (.88, .27), (.88, .44), (.15, .44)], 'lens')])

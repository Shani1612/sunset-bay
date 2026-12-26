"""The lamps of the off-roader, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up, over the lamp's bounding box."""
FRONT = dict(mask=.034, rim=.010, depth=.20, bb=True, steps=[([(0, 0), (1, 0), (1, .235), (0, .235)], -.018, .003)], parts=[
    ('guide', dict(pts=[(.765, .895), (.075, .895), (.060, .60), (.075, .315), (.765, .315)], r=.0046, b=.011, rnd=.010, chm='chrome')),
    ('cubes', dict(a0=(.185, .605), a1=(.645, .605), n=3, size=.072, tall=.92, b=.032, yaw=3)),
    ('field', dict(poly=[(.835, .29), (.835, .90), (.905, .90), (.955, .66), (.955, .29)], b=.024, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.885, .40), (.885, .80)], n=3, r=.009, b=.020, mat='L_ind#', name='indicator', cup=False)),
    ('fins', dict(pts=[(.06, .12), (.94, .12)], n=3, gap=.010)),
], zones=[([(.805, .245), (.805, .985), (.925, .985), (.985, .64), (.982, .245)], 'lens_amber')])
REAR = dict(mask=.024, rim=.009, depth=.13, bb=True, parts=[                # two red blocks, a clear band between them
    ('guide', dict(pts=[(.40, .60), (.14, .60), (.14, .93), (.56, .93), (.82, .80), (.82, .60), (.40, .60)], r=.0056, b=.011, mat='L_tail', name='tail', rnd=.010, chm='chrome')),
    ('guide', dict(pts=[(.40, .09), (.14, .09), (.14, .41), (.86, .41), (.86, .09), (.40, .09)], r=.0056, b=.011, mat='L_tail', name='tail', rnd=.010, chm='chrome')),
    ('guide', dict(pts=[(.23, .765), (.72, .765)], r=.0080, wide=2.6, b=.016, mat='L_brake', name='brake', chm='chrome')),
    ('guide', dict(pts=[(.23, .25), (.77, .25)], r=.0080, wide=2.6, b=.016, mat='L_brake', name='brake', chm='chrome')),
    ('field', dict(poly=[(.13, .47), (.47, .47), (.47, .54), (.13, .54)], b=.028, mat='reflector', name='reverse_reflector')),
    ('field', dict(poly=[(.50, .47), (.86, .47), (.86, .54), (.50, .54)], b=.028, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.20, .505), (.42, .505)], n=3, r=.007, b=.024, mat='L_rev', name='reverse', cup=False)),
    ('dots', dict(pts=[(.56, .505), (.80, .505)], n=3, r=.007, b=.024, mat='L_ind#', name='indicator', cup=False)),
], zones=[([(.11, .455), (.89, .455), (.89, .555), (.11, .555)], 'lens')])

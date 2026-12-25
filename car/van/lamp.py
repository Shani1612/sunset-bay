"""The lamps of the van, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up, over the lamp's bounding box."""
FRONT = dict(mask=.034, rim=.010, depth=.21, bb=True, finish='lamp_silver', parts=[
    ('guide', dict(pts={'from': (.20, .66), 'to': (.95, .99), 'inset': .018}, r=.0052, b=.011, rnd=.010, chm='chrome')),
    ('bowl', dict(st=(.285, .355), wd=.128, ht=.112, b=.030, yaw=6, r=.42, name='low', beam='low', facets=.016)),
    ('bowl', dict(st=(.535, .515), wd=.100, ht=.080, b=.030, yaw=8, r=.42, name='high', facets=.014)),
    ('field', dict(poly=[(.68, .50), (.82, .60), (.86, .76), (.70, .70)], b=.030, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.725, .61), (.80, .68)], n=2, r=.010, b=.024, mat='L_ind#', name='indicator', cup=False)),
])
REAR = dict(mask=.024, rim=.008, depth=.12, bb=True, parts=[
    ('guide', dict(pts={'from': (.60, .99), 'to': (.90, .02), 'inset': .015, 'long': 1}, r=.0046, b=.011, mat='L_tail', name='tail', rnd=.010, chm='chrome')),
    ('field', dict(poly=[(.22, .71), (.66, .71), (.60, .86), (.50, .86), (.22, .76)], b=.026, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.36, .745), (.54, .79)], n=2, r=.009, b=.022, mat='L_ind#', name='indicator', cup=False)),
    ('guide', dict(pts=[(.22, .63), (.68, .63)], r=.0070, wide=1.9, b=.016, mat='L_brake', name='brake', chm='chrome')),
    ('guide', dict(pts=[(.22, .55), (.70, .55)], r=.0070, wide=1.9, b=.016, mat='L_brake', name='brake', chm='chrome')),
    ('guide', dict(pts=[(.22, .47), (.72, .47)], r=.0070, wide=1.9, b=.016, mat='L_brake', name='brake', chm='chrome')),
    ('field', dict(poly=[(.21, .28), (.76, .28), (.75, .40), (.21, .40)], b=.026, mat='reflector', name='reverse_reflector')),
    ('dots', dict(pts=[(.34, .34), (.62, .34)], n=2, r=.009, b=.022, mat='L_rev', name='reverse', cup=False)),
    ('fins', dict(pts=[(.22, .15), (.76, .15)], n=5, gap=.010)),
], zones=[([(.18, .265), (.79, .265), (.78, .415), (.18, .415)], 'lens')])

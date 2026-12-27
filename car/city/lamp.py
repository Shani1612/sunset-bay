"""The lamps of the small city car, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up, over the lamp's bounding box."""
FRONT = dict(mask=.032, rim=.009, depth=.19, bb=True, steps=[([(.0, 0), (.36, 0), (.36, 1), (.0, 1)], -.014, .003)], parts=[
    ('guide', dict(pts={'from': (.02, .62), 'to': (.985, .97), 'inset': .015}, r=.0044, b=.011, rnd=.006, chm='chrome')),
    ('guide', dict(pts=[(.665, .66), (.655, .42), (.545, .07)], r=.0044, b=.011, rnd=.02, chm='chrome')),
    ('proj', dict(st=(.515, .56), r=.030, b=.034, yaw=8, name='low_projector', ring='chrome')),
    ('bowl', dict(st=(.475, .27), wd=.082, ht=.060, b=.030, yaw=8, r=.28, name='high', facets=.012)),
    ('guide', dict(pts=[(.06, .58), (.31, .60)], r=.0034, b=.014, mat='L_ind#', name='indicator')),
])
REAR = dict(mask=.022, rim=.008, depth=.12, bb=True, parts=[
    ('guide', dict(pts=[(.44, .90), (.63, .87), (.66, .52), (.52, .27), (.08, .07)], r=.0050, b=.011, mat='L_tail', name='tail', rnd=.016, chm='chrome')),
    ('field', dict(poly=[(.27, .40), (.265, .47), (.525, .47), (.53, .42), (.40, .28)], b=.028, dire=1, mat='reflector', name='reverse_reflector')),
    ('field', dict(poly=[(.26, .50), (.24, .62), (.36, .74), (.52, .72), (.525, .50)], b=.028, mat='reflector', name='brake_reflector')),
    ('dots', dict(pts=[(.32, .555), (.47, .555)], n=3, r=.0065, b=.021, mat='L_brake', name='brake', cup=False)),
    ('dots', dict(pts=[(.33, .645), (.47, .645)], n=3, r=.0065, b=.021, mat='L_brake', name='brake', cup=False)),
    ('dots', dict(pts=[(.36, .41), (.45, .41)], n=2, r=.008, b=.024, mat='L_rev', name='reverse', cup=False)),
    ('guide', dict(pts=[(.745, .86), (.80, .66), (.80, .60)], r=.0060, wide=1.8, b=.014, mat='L_brake', name='brake', chm='chrome', rnd=.01)),
    ('guide', dict(pts=[(.44, .16), (.62, .26), (.78, .40)], r=.0060, wide=1.6, b=.014, mat='L_brake', name='brake', chm='chrome', rnd=.01)),
    ('field', dict(poly=[(.74, .43), (.90, .45), (.90, .62), (.86, .76), (.75, .54)], b=.026, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.81, .48), (.86, .64)], n=3, r=.007, b=.022, mat='L_ind#', name='indicator', cup=False)),
], zones=[([(.235, .37), (.225, .485), (.558, .485), (.56, .41), (.42, .245)], 'lens')])

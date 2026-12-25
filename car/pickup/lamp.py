"""The lamps of the pickup, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up, over the lamp's bounding box."""
FRONT = dict(mask=.032, rim=.010, depth=.21, bb=True, steps=[([(.60, .62), (1.1, .62), (1.1, 1.1), (.60, 1.1)], -.012, .003)], parts=[
    ('guide', dict(pts={'from': (.055, .55), 'to': (.80, .55), 'inset': .016}, r=.0050, b=.011, rnd=.010, chm='chrome')),
    ('proj', dict(st=(.525, .385), r=.038, b=.036, yaw=6, name='low_projector', ring='chrome')),
    ('bowl', dict(st=(.275, .37), wd=.112, ht=.088, b=.030, yaw=4, r=.34, name='high', facets=.014)),
    ('field', dict(poly=[(.665, .24), (.735, .40), (.755, .60), (.665, .60)], b=.030, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.695, .38), (.710, .53)], n=2, r=.009, b=.026, mat='L_ind#', name='indicator', cup=False)),
    ('blade', dict(pts=[(.08, .625), (.58, .665), (.78, .82), (.93, .90)], w=.007, b=.012, name='blade')),
])
REAR = dict(mask=.026, rim=.009, depth=.13, bb=True, parts=[
    ('guide', dict(pts={'from': (.17, .97), 'to': (.05, .06), 'inset': .017, 'long': 1}, r=.0052, b=.011, mat='L_tail', name='tail', rnd=.010, chm='chrome')),
    ('guide', dict(pts=[(.17, .66), (.46, .66)], r=.0070, wide=2., b=.023, mat='L_brake', name='brake', chm='chrome')),
    ('guide', dict(pts=[(.16, .57), (.56, .57)], r=.0070, wide=2., b=.023, mat='L_brake', name='brake', chm='chrome')),
    ('guide', dict(pts=[(.15, .48), (.66, .48)], r=.0070, wide=2., b=.023, mat='L_brake', name='brake', chm='chrome')),
    ('field', dict(poly=[(.13, .27), (.82, .27), (.76, .40), (.14, .40)], b=.028, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.26, .335), (.66, .335)], n=3, r=.010, b=.024, mat='L_ind#', name='indicator', cup=False)),
    ('field', dict(poly=[(.11, .10), (.74, .10), (.82, .20), (.12, .20)], b=.028, mat='reflector', name='reverse_reflector')),
    ('dots', dict(pts=[(.24, .15), (.66, .15)], n=3, r=.009, b=.024, mat='L_rev', name='reverse', cup=False)),
], zones=[([(.09, .08), (.76, .08), (.85, .22), (.10, .22)], 'lens'), ([(.105, .25), (.86, .25), (.79, .42), (.115, .42)], 'lens_amber')])

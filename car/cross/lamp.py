"""The lamps of the crossover, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up, over the lamp's bounding box."""
FRONT = dict(mask=.030, rim=.009, depth=.20, bb=True, steps=[([(.0, .505), (1, .60), (1, 1), (0, 1)], -.012, .0025)], parts=[
    ('guide', dict(pts=[(.075, .475), (.17, .665), (.62, .765), (.80, .865), (.965, .965)], r=.0046, b=.010, rnd=.010, chm='chrome')),
    ('guide', dict(pts=[(.735, .56), (.70, .40), (.60, .20), (.50, .135)], r=.0042, b=.011, rnd=.02, chm='chrome')),
    ('cubes', dict(a0=(.325, .255), a1=(.545, .325), n=3, size=(.054, .047), tall=.80, b=.030, yaw=8)),
    ('guide', dict(pts=[(.16, .565), (.60, .665), (.84, .82)], r=.0034, b=.012, mat='L_ind#', name='indicator')),
    ('blade', dict(pts=[(.27, .475), (.70, .545)], w=.005, b=.013, name='blade')),
])
REAR = dict(mask=.024, rim=.008, depth=.12, bb=True, parts=[
    ('guide', dict(pts={'from': (.36, .99), 'to': (.06, .03), 'inset': .016, 'long': 1}, r=.0050, b=.011, mat='L_tail', name='tail', rnd=.010, chm='chrome')),
    ('guide', dict(pts=[(.40, .87), (.84, .87)], r=.0060, wide=1.7, b=.014, mat='L_brake', name='brake', chm='chrome')),
    ('field', dict(poly=[(.13, .47), (.145, .56), (.43, .56), (.42, .47)], b=.026, dire=1, mat='reflector', name='reverse_reflector')),
    ('field', dict(poly=[(.16, .59), (.20, .70), (.32, .80), (.46, .80), (.435, .59)], b=.026, mat='reflector', name='brake_reflector')),
    ('dots', dict(pts=[(.22, .645), (.40, .645)], n=4, r=.0060, b=.020, mat='L_brake', name='brake', cup=False)),
    ('dots', dict(pts=[(.29, .735), (.42, .735)], n=3, r=.0060, b=.020, mat='L_brake', name='brake', cup=False)),
    ('dots', dict(pts=[(.22, .515), (.36, .515)], n=2, r=.008, b=.022, mat='L_rev', name='reverse', cup=False)),
    ('field', dict(poly=[(.12, .16), (.13, .40), (.40, .42), (.32, .24)], b=.026, mat='reflector', name='indicator_reflector')),
    ('dots', dict(pts=[(.17, .29), (.32, .33)], n=3, r=.007, b=.022, mat='L_ind#', name='indicator', cup=False)),
], zones=[([(.115, .45), (.135, .575), (.447, .575), (.438, .45)], 'lens')])

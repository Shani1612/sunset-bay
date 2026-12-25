"""The lamps of the coupe, read off photographs (CARS_LOG.md). (s, t): s from the middle of the car out, t up, over the lamp's bounding box."""
FRONT = dict(mask=.032, rim=.008, depth=.20, bb=True, parts=[
    ('guide', dict(pts=[(.575, .68), (.560, .155), (.275, .145), (.185, .385), (.065, .40)], r=.0046, b=.011, rnd=.008, chm='chrome')),
    ('guide', dict(pts=[(.915, .82), (.905, .50), (.815, .185), (.640, .165)], r=.0046, b=.011, rnd=.008, chm='chrome')),
    ('cubes', dict(a0=(.415, .43), a1=(.735, .50), n=2, size=.066, tall=.94, b=.032, yaw=8)),
    ('guide', dict(pts={'from': (.20, .66), 'to': (.84, .94), 'inset': .010}, r=.0028, b=.011, mat='L_ind#', name='indicator', rnd=.004)),
    ('blade', dict(pts=[(.07, .485), (.24, .555)], w=.005, b=.013, name='blade')),
])
REAR = dict(mask=.026, rim=.009, depth=.13, bb=True, cover='lens_smoke', parts=[
    ('guide', dict(pts=[(.055, .56), (.24, .74), (.46, .84), (.68, .66), (.72, .36), (.66, .17), (.50, .155)], r=.0070, wide=1.7, b=.014, mat='L_tail', name='tail', rnd=.010, chm='chrome')),
    ('guide', dict(pts=[(.14, .47), (.40, .60), (.58, .50)], r=.0060, wide=1.6, b=.016, mat='L_brake', name='brake', chm='chrome', rnd=.010)),
    ('field', dict(poly=[(.42, .22), (.60, .24), (.62, .40), (.50, .42)], b=.028, mat='reflector', name='reverse_reflector')),
    ('dots', dict(pts=[(.50, .31), (.57, .32)], n=2, r=.008, b=.024, mat='L_rev', name='reverse', cup=False)),
    ('guide', dict(pts=[(.19, .25), (.36, .27)], r=.0060, wide=1.4, b=.016, mat='L_ind#', name='indicator', chm='chrome')),
    ('field', dict(poly=[(.82, .34), (.94, .36), (.92, .62), (.82, .62)], b=.022, mat='reflector', name='side_reflector')),
], zones=[([(.80, .30), (.965, .32), (.94, .66), (.80, .66)], 'lens_red')])

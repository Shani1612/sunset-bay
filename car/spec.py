"""What differs from car to car in the systems they share. The environment variable CAR names the car; the hatchback is the default, and every
number here is its own. Another car's car/<name>/spec.py has a dict SPEC with what it changes.

The shared systems (wheels, brakes, suspension, engine, gearbox, exhaust, floor, cabin) are all built in the hatchback's frame ('hatch space': axles at
x = +-1.325, wheel plane .775, hub .316) in the sizes asked for here, and fit.py then sets them into the car."""
import os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); CAR = os.environ.get('CAR', 'hatch')
SPEC = dict(
    tyre=dict(r=.3185, half=.1085, rim=.2286, text='225/40 R18  92W'),                  # outer radius, half the section's width, bead seat radius
    rim=dict(style='five', mat='alloy_cut', inner='alloy_pit'),                                                             # five | twin | ten | six | mesh | steel
    brake=dict(front=(.140, .022, .074), rear=(.131, .010, .072)),                      # disc radius, thickness, hat
    engine=dict(cyl=4, lay='cross', name='1.6'), drive='front',                         # cross | long; front | rear | four
    front='strut', rear='beam',                                                         # strut | wishbone; beam | multilink | trailing | leaf | coil
    frame='unit',                                                                       # unit | ladder
    seats=dict(rows=2), kind='hatch')


def load(name):
    r = {k: dict(v) if isinstance(v, dict) else v for k, v in SPEC.items()}; p = os.path.join(HERE, name, 'spec.py')
    if os.path.exists(p):
        s = importlib.util.spec_from_file_location('spec_' + name, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        for k, v in m.SPEC.items(): r[k] = dict(r[k], **v) if isinstance(v, dict) and isinstance(r.get(k), dict) else v
    elif name != 'hatch': raise SystemExit('no such car: ' + name)
    return r


C = load(CAR); HATCH = CAR == 'hatch'

"""The car's own main points (for the systems built straight in its frame): axles, wheel planes, hub height, clearance."""
from spec import C
A = C.get('at', {}); XF, XR = A.get('front', 1.325), A.get('rear', -1.325); YF, YR = A.get('yf', .775), A.get('yr', .775); RW = C['tyre']['r']; FL = A.get('floor', .198)      # FL: the floor's height

import numpy as np
# the hairline: the height above which there is hair, by the depth y; >0 inside
def line(x,y,z):
    Y=[-.150,-.128,-.115,-.103,-.092,-.082,-.072,-.060,-.045,-.032,-.018,.0,.05]
    Zl=[1.755,1.756,1.753,1.742,1.722,1.692,1.672,1.706,1.712,1.706,1.665,1.624,1.608]
    return z-np.interp(y,Y,Zl)+.004+.0016*np.sin(x*150+.6)+.0009*np.sin(x*410)*(y<-.09)
def soft(x,y,z,w=.005):
    t=np.clip((line(x,y,z)+w)/(2*w),0,1);return t*t*(3-2*t)

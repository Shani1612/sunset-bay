"""Where each gun's two hands begin, and what has to touch what, for hold.py. The gun's axes: x the muzzle, y up, z the shooter's right; metres."""
import numpy as np
from hold import frame, solve, NAMES
I = lambda f: list(range(NAMES.index(f) * 4, NAMES.index(f) * 4 + 4)) if f != 'thumb' else list(range(16, 21))
ALL = sum((I(f) for f in NAMES), []); D3 = [i for f in ['middle', 'ring', 'pinky', 'thumb'] for i in I(f)]


def right(slope, at, bend, thumb, tang, side, tpt, yaw=.30):
    """a pistol grip: the web of the thumb under the tang, three fingers round the front, the first along the frame (side: where its tip lies), then on the trigger"""
    def f(H, F, face, k): return min((g(H, F, face, y, t) for y, t in ((yaw, .1), (yaw, .5), (yaw + .2, -.4))), key=lambda S: S[0]['cost'])
    def g(H, F, face, yaw, across):
        h = np.array([np.cos(slope), -np.sin(slope), 0]); h = h * np.cos(yaw) + np.array([0, 0, 1.]) * np.sin(yaw) * 1; fr = frame(h, [np.sin(slope), np.cos(slope), 0], H.det)
        if fr[2][2] > 0: fr[2] *= -1; raise SystemExit('the palm looks out')
        X = np.zeros(21); X[0:4] = [.12, .10, .05, .02]
        for i in range(1, 4): X[i * 4:i * 4 + 4] = [*bend, 0]
        X[16:21] = thumb; X[19] = across; c = (np.array(at), np.array([.098, 0, .024]))
        W = [(H.pad[q, 1], .0, .8, None) for q in ('middle', 'ring', 'pinky')] + [(H.pad[q, 2], .0, 1., None) for q in ('middle', 'ring', 'pinky')] + [(H.pad['thumb', 2], 0, .7, None), (H.pad['thumb', 2], 0, .45, np.array(tpt))] + [(H.palm, .0, 1.1, None), (H.web, 0, .55, np.array(tang))]
        tip = H.pad['index', 2]; S = solve(H, F, fr, c, X, W + [(tip, 0, .5, np.array(side))], ALL, log='right')
        c2 = (S['w'], np.zeros(3)); S2 = solve(H, F, S['Q'].T, c2, S['X'], [(tip, 0, 1.2, face + [0.0035, 0, 0.002])], I('index'), wr=60, log='trigger'); S2['w'] = S['w']; S2['Q'] = S['Q']; return S, S2
    return f


def neck(hero, npc, web=(-.030, .030, .004)):
    """a stock with no pistol grip: the palm on its right side, level, so that the forearm comes from below as on a rifle (never from over the top);
    hero, npc: the slope of the hand, of its knuckles, the turn inward, and the palm's place"""
    def f(H, F, face, k):
        s1, s2, yaw, at = hero if H.hero else npc; tip = H.pad['index', 2]
        def g(across):
            fr = frame([np.cos(s1) * np.cos(yaw), np.sin(s1) * np.cos(yaw), np.sin(yaw)], [np.sin(s2), np.cos(s2), -.15], H.det); X = np.zeros(21); X[0:4] = [.12, .10, .05, .02]
            for i in range(1, 4): X[i * 4:i * 4 + 4] = [.85, .95, .5, 0]
            X[16:21] = [.1, .1, .1, across, 0]; W = [(H.pad[q, 1], 0, .8, None) for q in ('middle', 'ring', 'pinky')] + [(H.pad[q, 2], 0, 1., None) for q in ('middle', 'ring', 'pinky')]
            W += [(H.pad['thumb', 2], 0, .7, None), (H.pad['thumb', 2], 0, .3, np.array([.01, .036, -.016])), (H.palm, 0, 1.1, None), (H.web, 0, .45, np.array(web)), (tip, 0, .6, np.array([.085, .022, .016]))]
            return solve(H, F, fr, (np.array(at), np.array([.098, 0, .024])), X, W, ALL, wr=6, log='right')
        S = min((g(t) for t in (.1, -.4)), key=lambda S: S['cost'])
        S2 = solve(H, F, S['Q'].T, (S['w'], np.zeros(3)), S['X'], [(tip, 0, 1.2, face + [0.0035, 0, 0.002])], I('index'), wr=60, log='trigger'); S2['w'] = S['w']; S2['Q'] = S['Q']; return S, S2
    return f


def under(at, h=(.50, .30, .80), a=(1, 0, -.45), bend=(.75, .75, .4), thumb=(.1, .1, .1, .2, 0), tpt=None, stay=1):
    """the left hand under a fore-end: the palm beneath it, the fingers up its right side, the thumb up the left"""
    def f(H, F, face, k):
        fr = frame(h, a, H.det); X = np.zeros(21)
        for i in range(4): X[i * 4:i * 4 + 4] = [*bend, 0]
        X[16:21] = thumb; c = (np.array(at), np.array([.095, 0, .026]))
        W = [(H.pad[q, 2], 0, .9, None) for q in NAMES] + [(H.pad[q, 1], 0, .5, None) for q in NAMES[:4]] + [(H.palm, 0, 1.2, None), (H.pad['thumb', 2], 0, .45, np.array(tpt))]
        return solve(H, F, fr, c, X, W, ALL, wr=stay, log='left')
    return f


def over(at, h=(.84, -.34, .42), a=(.34, .94, 0), bend=(.9, .95, .5), thumb=(.1, .1, .05, -.1, 0), tpt=None):
    """a pistol's other hand: its palm on the grip's free side, the fingers over the right hand's, the thumb forward under the slide"""
    def f(H, F, face, k): return min((g(H, F, hh, t) for hh, t in ((h, .1), (h, .5), ((.70, -.34, .62), .1))), key=lambda S: S['cost'])
    def g(H, F, h, across):
        fr = frame(h, a, H.det); X = np.zeros(21)
        for i in range(4): X[i * 4:i * 4 + 4] = [*bend, 0]
        X[16:21] = thumb; X[19] = across; c = (np.array(at), np.array([.088, 0, .022]))
        W = [(H.pad[q, 2], 0, 1., None) for q in NAMES] + [(H.pad[q, 1], 0, .6, None) for q in NAMES[:4]] + [(H.palm, 0, 1.2, None), (H.pad['thumb', 2], 0, .45, np.array(tpt))]
        return solve(H, F, fr, c, X, W, ALL, log='left')
    return f


def magazine(h=(.15, .45, .85), a=(1, .1, 0), up=.25):
    """the left hand on a loose magazine, from below"""
    def f(H, F, V, k):
        lo, hi = V.min(0), V.max(0); low = V[V[:, 1] < lo[1] + .03]; c0 = np.array([(low[:, 0].min() + low[:, 0].max()) / 2, lo[1] + (hi[1] - lo[1]) * up, 0]); fr = frame(h, a, H.det); X = np.zeros(21)
        for i in range(4): X[i * 4:i * 4 + 4] = [.75, .7, .35, 0]
        X[16:21] = [.1, .1, .1, .2, 0]; W = [(H.pad[q, 2], 0, 1., None) for q in NAMES] + [(H.palm, 0, .8, None)]; return solve(H, F, fr, (c0 + [0, 0, -.012], np.array([.104, 0, .02])), X, W, ALL, log='magazine')
    return f


TH = (.1, .1, .1, .15, 0)
HOLDS = {
    'pistol': dict(R=right(.10, (-.008, -.006, .004), (.85, .95, .5), (.1, .1, .1, .55, 0), (-.036, .030, .0), (.070, .030, .016), (.020, .030, -.020), yaw=.20), L=over((.006, -.024, -.034), tpt=(.058, .032, -.022)), mag=magazine()),
    'smg': dict(R=right(-.18, (-.002, -.002, .004), (.85, .95, .5), TH, (-.030, .034, .0), (.075, .040, .018), (.020, .030, -.020)), L=under((.150, .030, 0), tpt=(.160, .068, -.030), stay=4), mag=magazine()),
    'rifle': dict(R=right(-.12, (-.004, -.002, .004), (.85, .95, .5), TH, (-.030, .038, .0), (.085, .058, .016), (.026, .030, -.016)), L=under((.262, .062, 0), tpt=(.285, .092, -.028), stay=2), mag=magazine(up=.3)),
    'shotgun': dict(R=neck((.25, .12, .05, (-.01, -.014, .018)), (.12, 0, .15, (-.01, -.012, .016))), L=under((.322, -.006, 0), tpt=(.340, .026, -.026), stay=2))}

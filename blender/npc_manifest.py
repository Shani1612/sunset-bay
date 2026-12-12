"""The game's list of the city's people, from export_player.py --npc's reports.

    python3 blender/npc_manifest.py city/assets/npc

writes city/assets/npc/npcs.json: per person (by file name) their sex, height,
hip height (for the car seat), where to seat them (on a bench, a chair, a lounger), the metres and seconds of their Walk and Run
cycles (the game times the animations to the walking speed) and hair colour
(linear RGB), and their shoe's fit (blender/shoe_frames.py's shoes.json, in the same folder: the game draws
the sneakers' pattern by it). A person whose report has failed checks is left out.
"""
import sys, os, json, glob

d = sys.argv[1] if len(sys.argv) > 1 else 'city/assets/npc'
# accepted, as for the player: at the wheel the thighs press the shirt's hem into the jeans' waist, under
# the car's door (city/index.html seats drivers inside the car body)
ACCEPTED = {('Drive', 'TShirt>Jeans')}
# accepted up to a limit (mm), on LOD0 only (LOD1's check, at 1 cm, must still pass): while getting up from a fall,
# kneeling, the jeans' hem dips into the shoe's collar for a moment (the shoe is drawn over it, and it lasts ~1 s)
ACCEPTED_MM = {('GetUp', 'Jeans>Shoe_L'): 10.0, ('GetUp', 'Jeans>Shoe_R'): 10.0}
out = {}
SHOES = json.load(open(os.path.join(d, 'shoes.json'))) if os.path.exists(os.path.join(d, 'shoes.json')) else {}
for rp in sorted(glob.glob(os.path.join(d, '*_report.json'))):
    R = json.load(open(rp))
    if 'npc' not in R:
        continue
    nid = R['npc']['id']
    if not os.path.exists(os.path.join(d, nid + '.glb')):
        continue
    bad = []
    for table in ('checks', 'checks_lod1 (1 cm)'):
        for anim, found in R.get(table, {}).items():
            for k, v in found.items():
                lim = ACCEPTED_MM.get((anim, k)) if table == 'checks' else None
                if lim is not None and isinstance(v, dict) and v.get('worst_mm', 1e9) <= lim:
                    continue
                if (anim, k) not in ACCEPTED:
                    bad.append('%s %s %s %s' % (table, anim, k, v))
    if bad:
        print('left out', nid, bad[:4])
        continue
    n = R['npc']
    out[nid] = {k: n[k] for k in ('sex', 'height', 'hip', 'walk', 'run', 'hair')}
    out[nid]['seat'] = R.get('seat')               # (where to seat them: on a bench or a chair, on a lounger)
    if nid in SHOES:
        out[nid]['shoes'] = {s: {'at': SHOES[nid][s]['fit']['at'], 'q': SHOES[nid][s]['fit']['q']} for s in 'LR'}
        out[nid]['shoes']['lift'] = SHOES[nid]['lift']
    else:
        print('no shoe fit for', nid, '(blender/shoe_frames.py)')
json.dump(out, open(os.path.join(d, 'npcs.json'), 'w'), indent=1, sort_keys=True)
print('npcs.json:', len(out), 'people:', ', '.join(sorted(out)))

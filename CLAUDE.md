# Sunset Bay: notes for a new session

A browser open-world game: `city/index.html` (three.js r128, one big script), models built in Blender by
`blender/make_*.py` into `city/assets/*.glb`. The history of every stage is in `README.md`; read only the part you need.

## Working rules
- Reply to the user in Hebrew. Keep reports short: a few lines and a few screenshots.
- Original designs only: no brands, real logos or real emblems.
- Budget: under 900 draw calls and about 4 ms of JS per frame (`cg_perf.js`).
- Never commit `.claude/settings.local.json`. Don't put model names or the user's details in repo files.
- Commit and push after each working step.

## Next stage
S4 (v32): the airport and a flyable light plane. The plan is in the plan file, if one is attached, or in the README's
"Plan" notes. First re-pick the airport's site: the north interchange (z ≈ −2438) and the diner (x 968–1062,
z −2424..−2360) now sit inside the originally planned area (x 900–1500, z −3150..−700).
After S4: E4 (a country town, moving life), then E5 (materials, bug sweep).

## Test tools (`tools/test/`)
Run these once:
- `tools/test/setup.sh`, which fetches three.js and makes a `bvenv` with bpy;
- `python3 -m http.server 8765` from the repo root, in the background.

Every script takes the tools directory as its first argument (`D=tools/test`), and needs
`NODE_PATH=/opt/node22/lib/node_modules`:

| Command | What it does |
|---|---|
| `python3 tools/test/syn.py city/index.html` | Syntax check; prints `0` when the script is OK |
| `node tools/test/cg_quick.js $D` | Load the game and time a tick; expect `errors []` |
| `node tools/test/cg_perf.js $D` | Draw calls and JS time for three views |
| `node tools/test/cg_view2.js $D OUTDIR 'name\|[x,y,z]\|[tx,ty,tz]\|fov' ...` | Screenshots at 768×432 (set `W` and `H` for bigger ones). Takes about 25 s a view. Output goes to `$D/OUTDIR`. |
| `tools/test/q.sh 'return ...'` | Evaluate code in the running game, with `g` the game and `h=g.hw` |

The test expressions (run them through `cg_eval.js` as `JSON.stringify(<file contents>)`; the last two need `h=g.hw`):

| File | What it checks |
|---|---|
| `grass_audit_expr.js` | No grass on roads; expect `hits {}` |
| `train_test.js` | Trains run and the level-crossing gates work |
| `ride_test.js` | Riding the passenger train |
| `hit_test.js` | A train hitting the player's car |
| `ic_traffic.js` | Traffic through the interchanges |
| `rw_soak.js` | Traffic at the road works |

**Blender:** `tools/test/bvenv/bin/python blender/make_X.py [--renders DIR]`.

## Publishing
The artifact is https://claude.ai/artifact/1tgbCpF4tCBQo7dKWxQDtQ.

1. Build the page: `python3 city/build_page.py city/index.html PUB/index.html`.
2. Turn each changed model into text. Use `npx @gltf-transform/cli copy` to take Draco compression off, then
   `base64 -w0 X.glb > PUB/assets/X.glb.txt`.
3. Check it: serve PUB on port 8766 and run `node tools/test/cg_built.js $D`. Expect `errors []`.
4. Publish with `root=PUB`. Send only the changed `assets/*.glb.txt` files in `files`, with `contentType: text/plain`;
   the files already published stay. List the published files first, and never use `overwrite_unread`.

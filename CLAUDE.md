# Sunset Bay: notes for a new session

A browser open-world game: `city/index.html` (three.js r128, one big script), models built in Blender by
`blender/make_*.py` into `city/assets/*.glb`. The history of every stage is in `README.md`; read only the part you need.

## Working rules
- Reply to the user in Hebrew. Keep reports short: a few lines and a few screenshots.
- Original designs only: no brands, real logos or real emblems. (One exception the user asked for: the robberies' money is a real one-dollar bill, `city/assets/tex/dollar.jpg`.)
- Budget: under 900 draw calls and about 4 ms of JS per frame (`cg_perf.js`).
- Never commit `.claude/settings.local.json`. Don't put model names or the user's details in repo files.
- Commit and push after each working step.

## Where things stand
Done up to v48: the airport and flyable plane (S4, v32–v40), weather and post-processing (v41), realism passes
(v42–v45), the country town "עמק השיבולים" with farm-road traffic (v46), all 8 NPC types (v47), a bug sweep (v48), the bigger town (v49) and fixes for the airport's lights, phone memory and the
gravel roads' junctions (v50), the highway exits and the H2/H6 interchange (v51–v55), and v56: phone
performance, rideable jet skis and night fireworks, and v57: robberies (shops, a cash van, pickpockets, hideouts), with a cash register modelled in Blender whose drawer opens in a hold-up (v57e), and bigger, more detailed shops (10 m deep rooms) with the hands posed from the bind pose (v57g). v58: supermarkets, shoppers who go in and buy, shelves taller than people with wide aisles, 13 m deep rooms, and streets 21 m wide (`ROAD=10.5`).
v64: the user's own people, officers and player (`blender/import_user_people.py`).
Then a modular people system and a new player (`blender/people/`, notes in `city/CLAUDE.md`).
Tel Aviv (`?city=tlv`, notes in `city/CLAUDE.md`): real scale, then Dizengoff Center from the user's photos
(`blender/make_dizengoff.py`) and a city bus (`blender/make_bus.py`).
Each one has a section in `README.md`. No stage is planned next; ask the user.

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
| `jetski_test.js` | Riding a jet ski (run it as it is, not stringified) |
| `rob_test.js` | Robberies: shop, hideout, cash van, busted, pickpocket (run it as it is) |

**Blender:** `tools/test/bvenv/bin/python blender/make_X.py [--renders DIR]`.

## Publishing
The artifact is https://claude.ai/artifact/1tgbCpF4tCBQo7dKWxQDtQ.

1. Build the page: `python3 city/build_page.py city/index.html PUB/index.html`.
2. Turn each changed model into text. Use `npx @gltf-transform/cli copy` to take Draco compression off, then
   `base64 -w0 X.glb > PUB/assets/X.glb.txt`.
   The people (`assets/npc/*.glb`) have no Draco: base64 them as they are. The copy step drops their all-zero morph
   targets' sparse block, and three.js r128 then reads those targets as null and the person fails to load.
3. Check it: serve PUB on port 8766 and run `node tools/test/cg_built.js $D`. Expect `errors []`.
4. Publish with `root=PUB`. Send only the changed `assets/*.glb.txt` files in `files`, with `contentType: text/plain`;
   the files already published stay. List the published files first, and never use `overwrite_unread`.

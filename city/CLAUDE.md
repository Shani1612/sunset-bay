# Tel Aviv map: notes for a new session

The game runs in Tel Aviv with `?city=tlv`, or when "תל אביב" is chosen on the start screen. That choice is
kept in `sessionStorage` as `sb-city`, and the page loads again. The map is real Tel Aviv at 1:1, from
OpenStreetMap. The game is all in `city/index.html` (three.js r128).

**Fixed rules**
- Every Tel Aviv change goes behind the `TLV` constant.
- No API key goes into any file of the game or `assets`.
  - GovMap's key is read only from the environment variable `GOVMAP_TOKEN`.
  - Code and comments give only the variable's name, never a value.
- The map's credit is shown on screen (`.tlvAttr`): "מפה: © OpenStreetMap contributors (ODbL)".
- Reply to the user in Hebrew, with short reports and a few screenshots. Budget: under 900 draw calls and about
  4 ms of JS per frame.

## How the map is loaded and built

### 1. The data, offline (`tools/tlv/`, Node 18, no packages)
| File | What it does |
|---|---|
| `common.mjs` | The areas (`core`: Dizengoff and the centre, about 2.5×3 km; `full`: bigger), the Overpass query, and the 10 streets that must be inside |
| `origin.json` | Point zero: Dizengoff Square (lat0/lon0, metres per degree). Axes as the game's: x east, z south, y up |
| `fetch-signs.mjs [--area core]` | Turn restrictions and sign nodes into `raw-signs-core.json` (read by `build.mjs` if present). Overpass wants a `User-Agent` header |
| `fetch.mjs [--area core]` | One Overpass query into `raw-core.json`. If Overpass can't be reached, it saves `query-core.txt` for overpass-turbo.eu, and the export is saved by hand as `raw-core.json` |
| `build.mjs [--area core]` | Turns `raw-core.json` into `city/assets/tlv/*.json.txt`. It prints `TLV_SHORE_X` and counts |

`raw-*.json` and `bbox-*.json` are in `.gitignore`. Rebuild with: `node tools/tlv/fetch.mjs --area core && node tools/tlv/build.mjs --area core`.

**What `build.mjs` does**
- buildings, with height and floors (`lv`);
- the road graph: nodes and edges;
- each edge's cross-section, fitted to the gap to the building fronts:
  - lanes `lw`, parking `pl/pr`, bike lanes `cl/cr`, sidewalk `sl/sr`, front garden `gl/gr`, half a median `ml/mr`;
  - two parallel one-ways become a dual carriageway;
- signals, crossings (`k`: signals/marked/unmarked), signs, footpaths (`walk`), rails;
- the coast, water, beach and parks;
- trees and points of interest.

**Its output**, in `city/assets/tlv/`, plain JSON with a `.txt` suffix:
- `index.json.txt`: the area, the tile list (250 m, or four of 125 m when a tile is over 400 KB), the coast, water,
  beach, parks and `shoreX`;
- `roads.json.txt`: `nodes`, `edges`, `signals`, `crossings`, `signs`, `walk`, `rails`, in integer decimetres;
- `t_I_J.json.txt`: each tile's buildings, trees and points of interest.

### 2. In the game (`city/index.html`)
| Where | What |
|---|---|
| About line 224 | `const TLV` (the address or `sb-city`), the start screen's city buttons, `TLV_SHORE_X` |
| About line 2146 | Loading `index` and `roads` into `TLVD` before `manager.onLoad` |
| `buildWorld` (`if(TLV){tlvWorld();...}`) | Builds Tel Aviv: `tlvWorld()` |
| `tlvWorld` | `tlvCoast` → `tlvRoads` → `tlvRoadMeshes(tlvGround())` → `tlvProps` |
| `tlvTiles` / `tlvBuildings` / `tlvDetail` | Building tiles load within 900 m (one a frame, the nearest first) and are let go past 1300 m. A far mesh (over 25 m) beyond 600 m. Detail (balconies, pilotis, awnings, ACs) is built within 250 m, over several frames |
| `tlvStyle` / `tlvMat` | The building's style from its data: Bauhaus, tower, public, service. A shader draws windows and shutters with no extra draw calls |
| `tlvCrossings` | One list of crossings (`TLVR.xs`, `e.xs`): snapped to the junction mouth, the two carriageways lined up, no overlaps |
| `tlvRoads` | The big part: asphalt, junctions, sidewalks, curbs, medians and islands, paint. Details below |
| `tlvGround` / `tlvRoadMeshes` | Ground, lawns and the meshes from the buckets (`road`, `walk`, `curb`, `park`, `white`, `zebra`...), by 500 m cells (`TLVR.cells`) |
| `tlvSignTex` / `tlvSignMeshes` | Road signs (no entry, one-way, turn restrictions, stop), placed in `tlvProps` |
| `tlvProps` | Lamps, trees, median rows, bins, hydrants, benches, traffic lights (`light()`, `tlvLight(e,end)`) |
| `TLVT`, `tlvLife` (every 0.5 s) | `tlvTraffic`/`tlvDrive` (cars in lanes, lights, give way), `tlvParkedCars`, `tlvPeds`/`tlvPedRun`/`tlvPedEnd` (people on the sidewalks and crossings) |
| `tlvGroundY`, `tlvCollide`, `tlvCarHit` | Height (bridges, sidewalks, sand), collision with buildings |
| `tlvMapTile` / `tlvMapLayer` | The map and minimap |
| `tlvCellsVis` | Street-cell draw distance by quality: `[1100,950,800,650,500][QI]`, ×0.7 on a phone |
| `TLV_ROAD_GLSL` | The asphalt shader: lane wear (attributes `lane`, `laneE`), patches, cracks, manholes |
| `frameRate` | Automatic quality: when the frame is slow, it drops at once (two levels, or to the last) |

**Inside `tlvRoads`**
- The road grid `TLVR.rq` (16 m cells, `tlvRqAdd`, `tlvRoadAt`, `tlvOnOther`). Each quad has a kind:
  `'r'` asphalt, `'j'`/`'c'` junction, `'x'` crossing, `'l'` landing, `'g'` median asphalt, `'w'` corner.
- Junctions: a piece shorter than its two trims plus 8 m is `e.inJ`. A union-find joins such pieces into one
  junction. Its outline is the outer ends by angle, with a Bezier curb between them, cut with
  `THREE.ShapeUtils.triangulateShape`. When that fails, it falls back to polygons per node (`TLVR.jfb`).
  `'j'` with `jd≤2` is just a bend.
- Sidewalks: tested every 1.5 m, and kept off other roads. Rounded corners.
- Medians: islands with a round nose and lawn, `'g'` asphalt between them, and the gap between two carriageways
  that part filled in.
- Paint: lane lines that stop at the stop line, arrows, and crossings and stop lines in the `zebra` bucket.

## Real scale: 1 unit = 1 m (checked)
- **Roads** (`build.mjs`): lanes 3.25 m (3.4 on primary and secondary roads, 3.5 on motorways), never below 3.25 m
  (`LW_MIN`/`LW_MAX`); a `width` tag is split into lanes within 3.25–3.5 m. Side streets: 1 lane each way with parking.
  Primary and secondary roads, Ibn Gabirol and Dizengoff (by name): at least 2 lanes a direction. Ayalon: 4–5 lanes
  a direction. Sidewalks 2–4 m (1.5 m only where the buildings leave no room; `prof.tight`), and anything wider goes
  to a front garden. Medians come from the real gap between the two carriageways (Rothschild 8–19 m).
- **People:** the user's models are 1.9 m tall. The game draws everyone at 1.75 m (`PEOPLE_S`, `peopleReal`,
  `peopleRealInfo`: the nodes under the scene are scaled, and the hip, the strides and the seat's drops go with them).
  The on-foot camera looks at the shoulders (1.45 m).
- **Cars:** 4.05–4.65 × 1.75–1.86 m, which is right.
- **Buildings:** a storey is 3 m (`FL` in `build.mjs`; `tlvStyle` counts 3.0 m storeys, 3.4 for offices); doors 2.1 m
  (the kit's `Entrance` and `ShopFront`, and the shader's shop doors).
- **Speeds:** walking 1.4 m/s (5 km/h), running 4.17 m/s (15 km/h). City cars keep the street's `maxspeed`, or
  50 km/h when the street has no tag.

## Dizengoff Center (from the user's 16 photos)
- `blender/make_dizengoff.py` → `city/assets/dizengoff.glb` (about 49k triangles, a baked atlas) and
  `city/assets/tlv/dz.json.txt`: `hide` (the 5 OSM ids it replaces: both blocks, the two bridges, the tower),
  `foot`/`h` (the walls the player bumps into; they leave the arcades and the ground-floor atrium open) and `gate`.
- It's built from the OSM outlines at real size: building A west of Dizengoff Street, building B east of it, two
  bridges over the street, the round tower and the roof car parks. `tools/tlv/dz_views.json` has a camera for each
  of the user's photos (u01–u16); the renders are in `blender/renders/dizengoff/`.
- In the game: `DZG` and `TLVDZH` in `city/index.html`. Materials named `*Lit` glow at night (`TLVS.dzL`).
- The interior (the user's staged rebuild, in progress). The model and the game meet on these names:
  - `*_Bake` materials: Cycles light baked in (warm 3000K strips, the shops' spill, AO). The game draws them unlit
    (`MeshBasicMaterial`) with no shadows. `dz_floor_Bake` also reflects a cube map taken once from `DZ.atrium`
    (`tlvDzNear`, reflectivity 0.06).
  - Interior meshes `DZ_<part>_<zone>` (by building, level and 28 m stretch) so frustum culling works. Only `DZ_fac*`
    and `DZ_roof*` cast shadows.
  - `SHOPIN_n` (a shop's fit-out) is drawn within 35 m; beyond that `SHOPFAR_n`, a baked picture behind the glass.
  - `INST_type` prototypes are drawn as `InstancedMesh` at `DZ.inst[type]` (`[x,y,z,yaw,scale]`); a phone gets every
    other plant.
  - In `dz.json.txt`, beside `hide`, `foot` and `h`:
    - `y0`: each footprint's floor, so a wall upstairs doesn't stop the player downstairs (`tlvSolid`'s 4th argument,
      checked in `tlvCollide`);
    - `levels`: the upper floors' walkable outlines with holes, used by `tlvGroundY`, which picks the highest within
      0.6 m above the feet;
    - `ramps`: escalators and stairs, added to the bridge segments `TLVR.br`;
    - `walk` (nodes `[x,y,z]` and edges), `spots` (`window`, `seat`, `counter`) and `shops`: the shoppers
      (`tlvMallPeds`, `mallNext`, `DZM`). There are 50 within 160 m (30 on a phone), with a shop assistant at every
      `counter`.
- Performance (stage 0): the facade kit (`tlvKitRebuild`) is drawn only within `KIT_R` (110 m, 70 on a phone),
  rebuilt every 20 m. It was 12.8M triangles a frame; now it's 1.7–2.2M.
- The test machine has no GPU (SwiftShader), so its fps counter shows 0–2 everywhere. Measure draw calls and triangles
  instead (`$SP/dzperf2.js` style: frustum-visible meshes × instances).
- Where: Dizengoff Street between King George and Tchernichovsky, about (60–200, 200–370), south-east of
  Dizengoff Square.

## The people: a modular system (`blender/people/`)
- One base body per sex on the game's skeleton. Each person is a mix of top, bottom, shoes, hair, beard, hat, bag and
  glasses, drawn from a 24-bit seed (`ppLook`, always the same person for the same seed; multiplayer sends only the seed).
  `ppMerge` joins the parts into one geometry per LOD and drops the skin under the clothes.
- In the game: `PPL`, `PPC` (dyes), `PPW` (how often each part is worn), `ppMat` (6 shared materials, one cloth atlas),
  `ppNPC`, `ppCrowdGeo`/`drawCrowd` (the far crowd, instanced). A phone loads the `pp_*_s.jpg` textures.
- Files: `assets/people/{M,F}.glb` (skeletons and clips), `parts.bin` (all the parts), `assets/tex/pp_*.jpg`. The police
  keep their own models (`assets/npc/p_pol*.glb`); `f_u*`/`m_u*` are no longer loaded (their list for `rigs.py` is
  `user_people.json`).
- Sources, all CC0: MakeHuman's data and MPFB2 (`fetch.sh`), Poly Haven's fabrics (`fabrics.py`).
- Build, with `PEOPLE_WORK` a scratch folder and the test game closed (memory):
  - people: `fetch.sh` → `bodies.py` → `wardrobe.py M|F` → `atlas.py` → `rigs.py M|F` (copy `out/{M,F}.glb` to
    `assets/people/`) → `pack.py` → `arms.py` on `M.glb` and `F.glb` (last: `pack.py` copies them again);
  - the player: `build.py` → `tex.py` → `hair.py` → `exp.py` → `slim.py` → `arms.py city/assets/player.glb`. `exp.py`
    takes the clips from the older `player.glb` (commit `cd0f86e`), saved as `$PEOPLE_WORK/player_src.glb`.
- `relax.py`: the resting fingers. `arms.py`: the arms' rest by the body; it runs once per file.
- Only ten people walk the city (the user's choice): `PP_TEN` lists their seeds, and `ppLook` turns any other seed into
  one of them. Changing `PPW`, `PPC` or the order of `ppLook`'s draws changes how these ten look. The police stay apart.
- Faces: `FACE` in `bodies.py` holds each sex's base features (lids, nose, chin, lips), and `fa`/`fb`/`fc` the variety
  (the women have their own `fa` and `fb`). After changing them: `bodies.py`, `wardrobe.py`, `atlas.py skin`, `pack.py`,
  then `git checkout` the two GLBs (`pack.py` overwrites them, and the head doesn't change them).
- Known: `bob02`'s fringe still covers part of an eye (now rare), and the hair's front edge is a cut line up close.
- The artifact holds at most 256 MB a version and is close to it: take unused files out before adding big ones.

## Tills, sellers and fingers
- `blender/make_tills.py` → `city/assets/tills.glb`: nine tills (street shops 101-106, mall shops 14, 19, 20) and the
  hand props. In the game: `TILL_DEF` ... `tillFrame` (the till, screen and sounds; `tillServe` a customer, `tillIdle`).
- `blender/fix_hands.py` rebuilt the fingers of `player.glb` and `npc/*.glb` (LOD0): separate, 3 bones each, cleanly
  weighted; `extras.tip`/`tipR` on the last bones is the fingertip's ball. Run it on models without `asset.extras.hands`;
  look at the result with `blender/hand_check.py`. After importing new people, run it again.
- Fingers close about their bone's +x. `gripSet` takes minus the bend from a straight finger (`fingerRest().flex` is the
  bind pose's own bend). `tillFingers` puts every fingertip on a real key (`T.miss` logs the error in mm, under 10).
- Holding things: `HOLDS` says how each item is held (`key` note and card, `pinch` slip, `coin`, `hook` bag, `palm`).
  `gripMake` solves it once per body and hand from its own bones: fingers closed, thumb pressed against them, and the
  item's place in the hand bone's frame (`miss` = the thumb's error in mm). Targets: `tgKey`, `tgPinch`, `tgHook`
  (`p` = where the item is, not the hand). `tillHeld` places an item, `tillBag` hangs the bag from one hand or both.
- The bag (`BAG`, `shopperGeo('bagBody'|'bagLoop')`) has two hinged handles; after paying it stays in the right hand.
- `stPay` first walks the customer to 0.34 m from the counter: from the queue's spots the hands didn't meet.
- People's clips have no finger tracks (except Jab, Cross, Guard, Phone, SitPhone); only the nearest 2 sellers within
  13 m are posed.
- `tools/test/live.js` keeps one game page open for `curl` tests (`/eval`, `/shot`, `/def`, `/errors`, `/quit`); one
  instance only (10 GB).

## Buses
Five real ones, built part by part in `bus/` (`make.py`, `lods.py`; viewer `bus/bus_viewer.html`; story in `BUSES_LOG.md`) →
`city/assets/bus/<bus>_lod{0,1,2}.glb.gz`. The lines and stops: `tools/tlv/bus_lines.py` (from OpenStreetMap) →
`assets/tlv/bus.json.txt`. In the game: `BUSM`, `busTraffic` (a timetable by hour and day, `?day=0..6`), `busStep` (the stop:
kneel, doors, people), `busVisual` (levels), `BUSW` (people waiting, pole signs, boards, riders), `BUSRIDE` (the player as
a passenger), `busHail` (a shared taxi stops for a wave). The published page packs them (`tools/test/pub.sh`), and the map's
squares into `assets/tlv/tiles.txt`.

## What works
- Buildings styled from their data: plaster and stone, deep windows with rooms behind and night lights, balconies,
  shops with lit interiors and signs, entrances, parapets and roof gear (`tlvMat`, `tlvBuildings`, `tlvDetail`).
- The facade kit from Blender (`blender/make_tlvkit.py` → `assets/tlvkit.glb`), instanced by `tlvKitRebuild`; a
  quarter of the houses sandy yellow.
- Building heights (`tools/tlv/build.mjs`, `heightOf` / `estimate`): the `height` tag, else `building:levels` × 3 m
  + 1 m. With no data (5121 of 6674), the storeys come from the kind and footprint (old blocks 3–4, bigger
  footprints 6–9, no towers without data), pulled half way to the median of known blocks within 70 m; fountains and
  monuments get their own small heights. The game styles a building as a tower only above 31 m (`tlvStyle`).
- The red bike tracks and cycleways are not drawn (taken off at the user's ask). The promenade's own track is, dark grey (`D.trk` in `beach.json.txt`).
- Riders and those lying on the beach have no clips: `city/beach/ride.js` sets the body against the machine or the ground every frame (`RIDE.pose`, `RIDE.lie`).
  Swimwear: `blender/people/swim.py` adds it to `parts.bin` (run it again after any rebuild of the parts).
- Landmarks from Blender (`blender/make_tlvlandmarks.py`; outlines and heights from Overpass by
  `tools/tlv/fetch-landmarks.mjs` → `tools/tlv/landmarks.json`):
  - `assets/tlvlm.glb` (world coordinates): the Azrieli towers with the mall (x≈1660, z≈360, east of the map),
    Shalom Tower (−421, 1498), and the paved square under the Jaffa clock;
  - `assets/tlvlmd.glb` (baked atlas): the Jaffa clock tower (−1682, 2513, south of the map), the fire-and-water
    fountain in Dizengoff Square (9, −21), and the promenade's pergolas, benches and lamps, placed from
    `assets/tlv/lm.json.txt` (`places`), which also lists the OSM buildings to hide (`hide`) and the collision
    outlines (`foot`, `h`);
  - in the game: `tlvLandmarks()` at the end of `tlvWorld`; the towers' windows glow at night (`TLVS.lmE`), and
    the clock tower and the fountain are floodlit (their own material copy, lit by its map: `TLVS.lmF`).
  - Compared with Wikimedia Commons photos (thumbnails from upload.wikimedia.org, 960px; the API rate-limits
    hard, so one request a minute): the clock tower (tall shaft, green gabled roof with the clocks), Azrieli
    (silver grid to a flat top) and Shalom (a blank band and a glazed top storey). The square's photos (Dizengoff
    Square category) show it only from afar; the fountain and the promenade are still from written descriptions.
  - Not done: the ground around Jaffa is outside the map's data (empty). The Azrieli towers in `tlvlm.glb` are the old ones: the game drops them (see "Azrieli").
- Real road widths, parking, bike lanes, sidewalks, front gardens, medians, bridges, the coast and beach.
- Junctions as one surface with rounded corners, and crossings cleaned up across the whole map.
- Things on the street, traffic lights, moving cars, parked cars, people who cross at crossings.
- Driving and walking, collision, the map, automatic quality on a phone, and the start-screen city button.

## What's left
- Boulevard crossing pairs: a few are still slightly out of line (`xMisaligned` in the audit).
- Remaining audit counts (`tools/test/tlv_audit_expr.js`): `xNoCurb_*` about 50, `paintInJ` about 38,
  `zebraInJ` 15, `carStuck` near the start, and 31 junctions on the fallback.
- None of these run in Tel Aviv yet: robberies, police, trains and planes, missions/jobs, shops and shoppers
  (`if(!TLV)` in the frame loop).
- The `full` area (bigger than `core`) hasn't been built into the game.
- Performance on a real phone: to be checked with the user.

## Tests
- Start the server with `python3 -m http.server 8765` from the repo root, and set `NODE_PATH=/opt/node22/lib/node_modules`.
- `node tools/test/tlv_test.js SP OUTDIR 'name|[x,46,z+14]|[x,0,z]|50' ...` loads Tel Aviv (about 5 minutes) and
  takes shots (about 2.5 minutes each).
  - Env: `W`, `H`, and `PRE`, an expression run first, for example the audit.
  - Hide the welcome message: `PRE="document.getElementById('msg').style.opacity=0;"`.
- Junctions to check:
  - (39,98) island;
  - (58,190) box with an island;
  - (389,-20) five roads;
  - (-25,-213) signals;
  - (562,1118);
  - (-103,-2) box.
- Publishing is as in the root `CLAUDE.md`. The page is built with `city/build_page.py`, and `assets/tlv/*`
  only if the data changed.

## The run, the player's build, the sellers' feet, the map
- `blender/people/run_clip.py REC.bvh START LENGTH file.glb ...` puts a recorded stride (CMU motion capture, free to use:
  16_45, frame 30, 84 frames) in as the `Run` clip and writes `asset.extras.run=[metres, seconds]`; the game reads it for
  the people (`T.vRun`), and `HERO_V.Run` is the player's. A new clip needs both, or the feet slide.
- `blender/people/bulk.py file.glb [amount]` gives muscle to the skin and clothes together. Once per file (`extras.bulk`).
- `sellTo(T,x,z,...)` walks a seller to a place in the till's frame; `SELL` holds each shop's places. `stPay` calls them
  back first (`sellAway`). `typeZ` is how far back they stand to type, by the length of their arms.
- `ceilFix`: four street shops' glb have a ceiling whose triangles are all index 0; it is put together on loading.
- three.js r128's textures have no `userData` (it threw on phones and no detailed shop loaded there): use a plain field.
- The big map (`BM`, `mapOpen`): M or a tap on the small map. It reads far tiles' files for itself (`t.mapJ`) and drops them on closing.

Checks of the Center: `CTR_AUDIT=1` with `blender/center/make_outside.py` (runs `audit.py`: open edges), `tools/test/ctr_block.py` (what one can walk to on each floor, blocked doors), `tools/test/mall_walk.js` and `gates_test.js` (in the running game), `ctr_tour.js` (pictures as the player sees them). `links.py` builds the bridges' insides, `make_light.py` bakes the light.

## The big map
The game's own scene from above (`mapOpen`, `mapFrame`, `mapDraw`; notes in `MAP3D_LOG.md`). Alone the game waits, and the street's cars and
the clock are put back on closing (`mapSnap`, `mapBack`). After a change to the traffic, the camera, the fog or the shadows run
`tools/test/map3d_test.js` (expect `same: true`) and `map3d_perf.js`, both in the page.

## Azrieli and the Ayalon (x 1160 to 2600, z -950 to 1720)
Sources, measures and decisions are in `AZRIELI_LOG.md`. `tools/tlv/azrieli.py` (shapely, overturemaps) adds the streets, buildings, the sunken
Ayalon (-6.5 m), Begin's underpass, lots, trees and train tracks to `roads.json.txt` and `index.json.txt`, always from the base commit named in it,
and writes `az.json.txt`, `azs.json.txt` (solids) and the `az_I_J` tiles. Then `blender/make_azrieli.py` makes `azrieli.glb`: `AZF_*` always
drawn, `AZN_<i>` a 300 m stretch drawn near by (a phone adds them only on arrival). In the game: the `AZ` block (`azFacade` draws the fronts in
metres, `azIn`, `azTick`, `azTrains`, `azNight`, `azSolids`). The model goes to the front of `WARM`: without it the Ayalon's bed is a hole.
`e.lo` marks a low road, `e.yp` a height profile, `e.yl` a slip road with a profile that is no tunnel. After a change run
`tools/test/az_drive.js` in the page: a car down every lane and a person along every pavement.

## Signals, lamp posts and the road's paint
- `blender/make_signals.py` makes `city/assets/signals.glb`: the signals (a round post, or a fluted one with an arm over the lanes on a street of
  two lanes and more), the heads for people on foot with their button, and the lamp posts. The lens names (`LensRed` and so on) are what the game lights.
- The markings come from `roads_steps.py` (step `marks`) as `[kind, street, points]`; a kind's width, dash and gap are in `TLV_PAT`. Kind 5 is a bus
  lane's single yellow line, 10 its double one. Of the arrows, `y` is a yellow one and `d` a diamond.
- What is read from the aerial picture point by point is in `tools/tlv/paint/`: `hashalom.json` (rectangles, a painted nose, lines `instead` of some
  of the survey's) and `islands.json`. No file there may go to `tools/tlv/survey/`, which needs an area.
- The Ayalon's cars are counted apart from the streets' (`tlvTraffic`: `NM`, `RM`), to 650 m on a computer.
- `tools/test/roads_all.sh LOGDIR` builds and checks the roads detached (about 25 minutes); `tools/test/azr_plot.py` draws a place with its faults in
  red; `tools/test/pub.sh` builds the published page's folder.

## The sea front (Jaffa to the Yarkon)
- `city/beach/beach.js` places everything along the shore from `assets/tlv/beach.json.txt` (made by `tools/tlv/beach.py` from the map's data).
- Every thing that stands there is modelled in Blender: `blender/make_seafront.py --rocks DIR` with `blender/seafront/*.py`, into `assets/seafront.glb`
  (`name` near, `nameL` far, `name_g` what glows at night, `name_w` panes). `--only a,b --renders DIR --out X.glb` to try a few. Colours are kept as their root in bytes (`tools/test/glb_bytes.py`).
- The photographed materials are one strip of layers, `beach/make_tex.py`. What was built, from which photographs and under which licence: `BEACH_LOG.md`.
- The built page may hold 256 MB in all: `tools/test/pub.sh` packs it; sum the files before an update.
- Footprints: `BCH.steps` (beach.js) puts one where a foot bone comes to rest on bare sand; the relief is baked by `blender/make_footprints.py` into `assets/beach/steps.jpg`.

## The Carmel Market
- `tools/tlv/carmel.py` (shapely) decides where every stall, front, sheet, cable and lane goes, from the map's houses and `carmel_reg.json` (counts and kinds from the
  city's registry) into `assets/tlv/carmel.json.txt`. A stall never stands before a shop's door (`DOOR`) or a lane's mouth.
- The models are `blender/make_carmel.py` with `blender/carmel/*.py` into `assets/carmel.glb` (`--heaps` bakes the heaps of goods again; `--only a,b --renders DIR`).
- `city/carmel/carmel.js` (`CML`) puts it up: opening hours, goods, light, the crowd, the lanes. The near pieces are filled a little every frame (`fill`).
- Pictures: `PTS=city/carmel/points.json node tools/test/gfx_shots.js tools/test OUT all day,eve,night`. Sources, tables and decisions: `CARMEL_LOG.md`.

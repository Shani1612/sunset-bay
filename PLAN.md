# Sunset Bay: next stage

Done and published through v31 (commit 9a001bf): bigger city, police, railway, P1 polish, P2 interchanges and
roadside places. History is in README.md. Next: S4 (v32). After it: E4 (country town, moving life), E5 (materials,
bug sweep).

## S4 (v32): airport and flyable plane

**Conflict to resolve first:** since this was written, the north interchange (z ≈ −2438.5, road x 546–954) and the
diner zone (x 968–1062, z −2424..−2360) landed inside Region A below. Re-pick the airport rectangle by script
(clear of `ICS`, `RSZ`, the railway's airport station at z −400..−200, the river, the farmsteads), or shift the
runway south of z −2300.

**Where.** Region A, x 900–1500, z −3150..−700, inside `CTRY`, so physics heights work.
- The runway runs north-south at x≈1300, 2400 × 45 m, with a parallel taxiway at x≈1210 and 4 links.
- The terminal and apron are at x 950–1180, z −1050..−700, with the rail station north of them.
- An access road goes from the CZ country road. The second police station is on that access road.
- `terrRaw` levels the whole rectangle to one height, with blended edges, like the plaza levelling.
- In `FARM.out`, the area removes the x=950 and x=1350 farm roads and their farmsteads there; the power lines and
  windbreaks skip it.
- A perimeter fence with a gate.

**Models.** `blender/make_airport.py` → `airport.glb`, original designs:
- a terminal with glass and 4 jet bridges;
- a control tower;
- 2 hangars;
- a fuel farm;
- runway lights, PAPI lights and a windsock;
- ground vehicles: a baggage tug with carts, a fuel truck and a stairs truck.

Runway and taxiway markings are painted on a texture.

`blender/make_planes.py` → `planes.glb`, original designs and a fictional airline livery, each with an `L` version:
- a twin-jet narrow-body (about 38 m);
- a regional turboprop (about 27 m);
- a single-engine light plane (about 8.5 m).

The light plane has a hi model with a cockpit, working controls and a propeller.

**AI planes.**
- A scheduler runs about 4 airliners through these phases:
  1. approach on a 3° glide slope from 10 km out;
  2. flare, touchdown and rollout;
  3. runway exit, then taxi to a gate;
  4. a 60–90 s turnaround with the ground vehicles;
  5. pushback, taxi and line-up;
  6. take-off roll, rotation and climb-out;
  7. leave beyond 10 km.
- Ground paths are polylines followed by arc length. A runway lock lets only one plane use it at a time.
- Taxiing planes stop for the player or a car ahead, like `hwClear`.
- On the ground the planes are solid boxes; in the air, contact with the player's plane is a crash.
- Engine sound and landing lights.

**The flyable light plane.** It is parked by a hangar; the player enters it with F, like a car. The flight model is
arcade but grounded:
- thrust, lift ∝ v²·CL(α) with a stall, drag;
- pitch, roll and yaw rates;
- ground roll with brakes and nose-wheel steering.

**Plane controls.**
- **Keyboard:** W/S throttle, arrows pitch and roll, A/D rudder, B brakes, F to get out (on the ground only).
- **Touch:** the left stick does pitch and roll, the right side gives throttle buttons.

**HUD:** speed, altitude and a throttle bar.

**Ground and collisions.**
- Ground height comes from `countryY`, `landY` beyond `CTRY`, and the sea.
- A hard impact or hitting a building's solid below its top is a crash: an effect, then a respawn at the hospital
  or the station, like a knockout.
- At the world edges a soft turn-back.

**Interplay.** Police can't chase a plane in the air, but landing while wanted resumes the chase. The trains, the
police and the planes all run on the minimap; there are minimap icons for the stations, the airport and the
railway.

**Verify:**
- Autopilot scripts for the AI planes complete land → gate → take off for 15 minutes with no conflicts.
- A scripted player flight: take off, circle the city, land on the runway.
- A crash test.
- `cg_perf` measured over the airport.
- Screenshots: the terminal with planes, a landing, the cockpit view, the city from the air.

## Engineering rules (every stage)

- **Rendering and perf:**
  - Everything is instanced and distance-culled, with hi/L LOD.
  - Under 900 draw calls and under 4 ms of JS per frame. Measure triangles.
  - New solids use `addLine`/`addPost` with height ranges.
- **Checks:** every view is checked at terrain height; `syn.py` runs after each edit; `cg_built` on the published page
  shows `errors []`.
- **Content:** original designs only, no brands or real emblems.
- **Repo hygiene:**
  - No model identifiers and none of the user's details in repo files.
  - Never commit `.claude/settings.local.json`.
  - New models are added to `build_page.py`.
- **Per stage:**
  - a README section;
  - a commit on `claude/something-amazing-20xmuv`, ending with the session's `Co-Authored-By`/`Claude-Session`
    lines, then a push;
  - publish to https://claude.ai/artifact/1tgbCpF4tCBQo7dKWxQDtQ (root `$SP/pub2`, list the files first, never
    `overwrite_unread`, verify the sha prefixes);
  - a Hebrew report with screenshots.

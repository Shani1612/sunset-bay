# Eight more cars: log

The hatchback (its own history: `CAR_LOG.md`) and eight more cars made the same way: real parts, a real drawing, a silhouette checked in numbers.

## Part 0: what the cars share
- `car/spec.py` holds every size and choice the shared systems take, with the hatchback's as the default; `car/<name>/spec.py` changes them for one car.
  `CAR=<name> python car/build.py` builds that car; with no `CAR` it is the hatchback.
- Shared, with parameters: the wheel and tyre (`wheels.py`: diameter, width, rim size, six styles of rim), brakes (`brakes.py`), the engine (`engine.py`: 3, 4 or 6
  cylinders, across or along the car), the front struts, twin beam, steering (`suspension.py`), gearbox across the car (`drivetrain.py`), exhaust, floor and cabin,
  materials and motion. New: `rear.py` (multi link, semi trailing arms), `truck.py` (ladder frame, wishbones, solid axle on leaves or coils), `drive.py` (gearbox along
  the car, propeller shaft, final drives, transfer case).
- The shared systems are built once in the hatchback's own frame and `fit.py` sets them into each car: small parts and whole assemblies are moved, long ones stretched.
- Checked: the hatchback's file is the same to the byte after the change (642 parts, 2,537,808 triangles, same md5), so its silhouette is the same too.

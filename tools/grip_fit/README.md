# Grip of the shovel motions (2026-12-22)

How the hand values in `..\cdr_build_dig.py` were found. `<dir>` = any empty folder for the results (forward slashes); Blender = `external\blender\blender.exe --background --python <script> -- ...`.

1. `1_vanilla_arms.py -- <dir>/st2.json` (Blender): arm and hand rotations of all vanilla stalker motions. They show: the elbow turns around one hinge only (`HINGE`), the forearm never twists.
2. `2_fist_shapes.py -- <dir>/hv.pkl` (Blender), then `python 3_fit_shaft.py <dir>/hv.pkl`: vanilla fists, and where a shaft of this thickness lies in them (`FIST`, `SHAFT`).
3. `4_shaft_path.py -- <dir>/d2.json` (Blender), then `python 5_arm_tables.py <dir>`: `<dir>/tables.txt` = `ELBOW_R`, `TURN_L`, `ELBOW_L` for the builder: wrist and shoulder as near to vanilla poses as possible.
   Run it again after a change of the keys. `GRIP_R`, `GRIP_L`, `TURN_R` stand in the script too (`GRr`, `GRl`, `PR`): keep them equal to the builder's.

Looking at it: `preview.py -- <pitch up> <yaw left> <out.png>` (0 0 = as built; 40.6 14 = what the engine's sight did in run 20261222-154229), `preview_hands.py -- 0 0 <out.png>` = hands from near; frames in the environment variable `FR` ("14,36,60").

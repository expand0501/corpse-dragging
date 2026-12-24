# Grip of the shovel motions (2026-12-22)

How the hand values in `..\cdr_build_dig.py` were found. `<dir>` = any empty folder for the results (forward slashes); Blender = `external\blender\blender.exe --background --python <script> -- ...`.

1. `1_vanilla_arms.py -- <dir>/st2.json` (Blender): arm and hand rotations of all vanilla stalker motions. They show: the elbow turns around one hinge only (`HINGE`), the forearm never twists.
2. `2_fist_shapes.py -- <dir>/hv.pkl` (Blender), then `python 3_fit_shaft.py <dir>/hv.pkl`: vanilla fists, and where a shaft of this thickness lies in them (`FIST`, `SHAFT`).
3. `4_shaft_path.py -- <dir>/d2.json` (Blender), then `python 5_arm_tables.py <dir>`: `<dir>/tables.txt` = `ELBOW_LOW`, `ELBOW_TOP` for the builder: a wrist that bends little (`comfort` in `opt.py`), then a shoulder near vanilla poses.
   Run it again after a change of the keys. The grips stand in the script too (`GRIPS`): keep them equal to the builder's `UNDER`, `GRIP_TOP`, `TURN_TOP`; the lower hand's place comes from the keys.
4. `6_wrist_check.py -- <dir> <folder> <file.omf>` (Blender): wrist, forearm and elbow of every motion in a built omf against human limits. Run it after every export.

Looking at it: `preview.py -- <pitch up> <yaw left> <out.png>` (0 0 = as built; 40.6 14 = what the engine's sight did in run 20261222-154229), `preview_hands.py -- 0 0 <out.png>` = hands from near; frames in the environment variable `FR` ("14,36,60").
5. `7_rest.py -- <dir>/rest.json` (Blender), then `python 7_pose_search.py <dir> [thumb turn turn_low]`: searches body, shovel and both arms together for each phase, so that both wrists stay
   nearly straight and the shaft clear of the trunk. The keys of 2026-12-23 come from it. Use it instead of turning a wrist by hand. The whole bend of the wrist counts (`bend`, first value): flexion and
   sideways alone miss a hand folded back by 150 degrees.

`8_cross_arms.py <dir> [r turn, l turn]`: hand turn and elbows of `cdr_cross_0`, from `<dir>/cross.json` (`cdr_build_cross.py -- dump` writes it to `external\out\cross\fit`); needs `st2.json`, `hv.pkl`, `d2.json` in `<dir>`.

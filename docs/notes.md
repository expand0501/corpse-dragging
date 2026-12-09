
## Drag animation: starting point (2026-12-09)

- Expand chose: edit a vanilla walk in Blender (not from scratch, not vanilla-only).
- `external\list_motions.py` lists the motions of `stalker_animation.omf` (1075). Candidates: `norm_walk_back_0` (26 frames, full-body backward walk), `cr_walk_back_0` (crouch, 55), `dmg_norm_walk_back_0` (wounded, 40); torso-only layers `norm_torso_N_walk_0/1` (26/40 frames).
- Plan: copy `norm_walk_back_0`, pose both arms forward and down (holding the wrists), lean the spine slightly, keep the leg keys; export as a new motion into `meshes\actors\modded_stalker_animations\`.
- Playing it: `npc:add_animation(name, hand_usage, use_movement_controller)` (see `state_mgr_animation.script` line ~364); with movement controller true the root motion moves the NPC, so check it follows the scheme's path. Alternative: a torso-only motion layered over the engine's backward legs.

### Blender pose loop (2026-12-09)

- `external\build_drag.py` copies `norm_walk_back_0` to `cdr_drag_walk_0`, applies `external\drag_pose.json` (`hold` = constant Euler degrees per bone, `add` = offset on existing keys) and renders preview PNGs (`out\prev_side_*.png`, `prev_front_*.png`; camera views the character from behind in "front"). Run: `blender.exe --background --python build_drag.py` (add `-- export` for the .omf).
- Arm bone Euler axes (ZXY) are NOT intuitive and differ left/right: right upperarm X -40 lifts the arm sideways, Z +40 lets it hang; left upperarm all zeros still shows the arm raised sideways. Mapping them by trial is slow; borrow arm poses from a vanilla motion with both hands forward instead.
- No .omf has been exported yet and nothing is in `src\`.

### First drag motion built (2026-12-09)

- Arm pose borrowed from vanilla `metering_anomalys_0_idle_0` (standing, both hands together in front at waist height; found with `external\scan_hands.py`: hands forward of the chest, below it, close together, pelvis standing height). Applied as constants to all clavicle/upperarm/forearm/hand/finger bones of `norm_walk_back_0` (`build_drag.py`, key `hold_from` in `drag_pose.json`). Legs and spine keep the vanilla backward walk. No lean yet.
- Output: `src\gamedata\meshes\actors\modded_stalker_animations\cdr_drag.omf`, one motion `cdr_drag_walk_0`, 26 frames, 282 curves (re-imported to check). Not wired into any script, not tested in game.
- Exporter gotcha: the armature's `xray.motions_collection` lists the motions to export by name (1661 entries after importing); remove the others and rename the entry to the new action's name, otherwise the .omf is empty (913 bytes).

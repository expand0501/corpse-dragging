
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

## Designs, session 8 (2026-12-10)

Expand 2026-12-10: heavy-body refusal and two-NPC drag dropped: one NPC drags every corpse, the giant included, no MCM
setting for it. Tiny-mutant carry (C) approved as written below; no code yet in session 8.
Tags: **MCM** = player setting, **fixed** = script constant (named file).

### C. Tiny mutants (tushkano, rat): carry instead of drag (approved; coded in session 9, removed in session 10: postponed)
- MCM switch "Carry small mutants" (`carry_tiny`), default on; off = tiny bodies stay (today's rule).
- Rule: the helper walks to the body, crouches ~1.5 s (**fixed**), the body disappears; it walks (light speed) to the
  drop spot, crouches ~1.5 s, the body appears on the ground in front of it. Loot stays on the body. Drag animation
  setting does not apply. Interrupted while carrying: the body appears at the NPC's feet.
- How the body "disappears": `obj:force_set_position(pos, true)` moves a ragdoll (xray-monolith
  `script_game_object3.cpp` `ForceSetPosition`, verified in source; in the 2026.5.5 baseline: to check). Options:
  (a) move it to the drop spot at pickup but under the ground 2 m, then up at the drop (unknown: does a ragdoll
  under the terrain fall out of the world?); (b) keep it in place and move it at the drop (no disappear: visible until
  the NPC kneels at the drop). Needs one in-game test before choosing; proposed (a) with a test, (b) as fallback.
- Cost: no per-frame work (two teleports per carry).
- Session 9 probe (autotest `probe_hide`, run 20261210-131251, PASS): (a) works. With `enable = true` the sunk body
  falls to the level floor (bottom of the level box - 30 m, `PHShell.cpp` only disables it there) and can be lifted
  back (0.12 m off); with `enable = false` a ragdoll at rest stays exactly 2 m down (chosen). The server position
  follows the hidden position, so a save while carrying needs the put-back record.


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

## Two-NPC giant drag (approved by Expand 2026-12-12, session 12)

Reverses the 2026-12-10 "two-NPC drag dropped" decision. Tags: **MCM** / **fixed** (named file).
- Bodies: the pseudogiant only (**fixed**, `cdr_bodies`). Every other body: one NPC, unchanged.
- Switch "two NPCs drag a pseudogiant" (`team_giant`), default on (**MCM**). Off = one NPC drags the giant, as in 0.3.0.
- On: the giant is dragged only once two free helpers of that camp are found at the same check. With one free
  helper nobody is reserved: that NPC goes on with its own business; the body is checked again by every idle NPC's
  check (~1 s each). No time limit: a camp that never has two idle NPCs at once leaves the giant where it lies.
- Both called at once (team formed, each joins on its own next check, 6 s to join); each walks to a spot at one foot
  (legs only, Expand 2026-12-12); the grab starts when both are there (20 s wait limit, **fixed** `cdr_scheme`).
- Interruption of either NPC, or one never arriving: the body is dropped and both are released. The limit of
  simultaneous drags (`max_drags`) counts the team as one; one team at a time.
- Walking: same movement state for both (the leader's); the leader keeps the path to the drop spot, the follower
  is sent every second to a point beside the leader; the one ahead waits when they drift apart (**fixed**).
- Pull: still one `actor_on_update` callback (Expand's per-frame OK covers two draggers, 2026-12-12); the chest
  servo pulls to the point between both hands; each dragger has its own grip servo on a body part on its side.
- Motions: the leader (left of the body) plays the right-hand motion; the follower (right of the body) a mirrored
  left-hand copy (`cdr_build_drag.py -- left`).
- Not done (Expand 2026-12-12): single-NPC giant fixes (multi-part pull, angular damping); a video of the bug is
  not needed now (two NPCs may stop the rolling).

## Designs, session 8 (2026-12-10)

Expand 2026-12-10 (reversed for the giant 2026-12-12, above): heavy-body refusal and two-NPC drag dropped: one NPC drags every corpse, the giant included, no MCM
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

## State detail (moved from `CLAUDE.md` 2026-12-13, unchanged text)

- **Pull model 3** (`cdr_pull`): one `actor_on_update` callback registered at the grab, removed in `stop()`; velocity
  servo on the held part (`bip01_spine1`): GAIN 5/s, VMAX 3 m/s, TAU 90 ms, accel cap 45 m/s2 x strength; limb damping
  relative to the held part (LIMB_TAU 600 ms). With the animation the pull point follows the dragger's `bip01_r_hand`,
  and a **grip servo** (2026-12-10) lifts the collar part (nearest element to `bip01_neck`, else spine2) to just under
  the hand (35 % of the mass, ramped in over 1.2 s); the chest hangs behind the hand along the path at the collar-chest
  length, >= 0.25 m behind the feet, >= 0.55 m from the NPC axis, <= 0.45 m high; fallback point 0.45 back / 0.28
  right when the hand is > 0.6 m off (stale bone off screen). The lift starts once the chest has moved 0.5 m (in
  practice 0.4-0.5 s after the grab). Body rows (fixed, script): `BODY_DEFAULT` fills `STALKER` (grip share 0.25) and
  `MUTANT` (default force 0.5, limb_tau 300, grip share 0.5, hang 0.7 x collar length; psy dog, snork, bloodsucker
  force 1; burer grip share 0.35; giant grip share 0.35, `min_r` 1.2 m chest clearance from the NPC axis, default 0.55).
  Bones: first found of `GRAB_BONES` / `GRIP_BONES`; every bone check goes through `cdr_settings.bone_id` (`get_bone_id`
  gives 65535 for a missing bone); `get_element_by_bone_id` is not used (crash, comment in `start`).
  The servo sizes its force for at most 12x the element's own mass (`SHARE_MAX`, else light parts shake). Until the NPC has turned to
  its path after the grab, the pull point uses the travel direction, not the facing.
- **Grab** (`cdr_scheme`, Expand 2026-12-10: overlap at the grab allowed, no long slide): the NPC walks to a point 0.7 m
  from the collar toward the drop point (fallbacks `APPROACH_TRY`: 1.2 m, then +-0.6 / +-1.0 rad off that line; else
  the body vertex) and grabs within 1.0 m of the collar on that side. At the approach point with the collar > 2.5 m
  away the body is given up ("body out of reach": bloodsucker ragdoll far from its object). No 1 m closer to the collar
  in 10 s of walking (stand time not counted until the NPC has walked once; an approach time-out counts too) = "no way to the body" (an anomaly field across the way): that NPC is
  kept off that body for 120 s and another helper takes it (`cdr_scheme` `STALL_*`, `cdr_bodies.mark_no_way`). `cdr_scheme` calls `cdr_pull.start` and `cdr_pull.steer`. Gap results: `docs\history.md` "Grip servo".
- **Drag motion v2** `cdr_drag_pull_0` in `cdr_drag.omf` (`tools\cdr_build_drag.py`, checks `tools\cdr_verify_omf.py`):
  `cr_walk_fwd_0` legs, chest turned 45 deg right + 46 deg lean, right arm back and down, speed 0.55 (NPC moves 0.5:
  slight foot sliding, Expand: OK). Played with `add_animation(ANIM, true, false)` in the drag phase; the NPC walks
  forward looking along its path; a model without the motion falls back to the backward walk (one `[CDR]` warning).
- `cdr_scheme`: drag state `sneak_no_wpn`; with animation off, `look_position` = body (backward walk); vanilla meet
  action yields to a drag; looters kept away by `corpse_already_selected`.
- **Speed copies** `cdr_drag_speeds.omf`: the v2 pose at other rates; `cdr_scheme` plays the copy nearest to the state's ltx
  speed (a script motion has its own fixed rate).
- **Two-NPC giant drag** (sessions 12-27, unversioned, per session in `docs\history.md`): `cdr_bodies` teams (`needs_team`, `pick_team`,
  `cancel_team`; one-drag rule keyed by body id). `cdr_scheme`: `team_join`, `team_feet_points` (spots at each foot `LEG_TRY`, grab only
  within `FOOT_GRAB_DIST`), pose with the back to the body before the grab (`pose_step`), both stand until the feet are lifted (`lift_step`),
  then a turn around the held chest when the way is > 30 deg off the feet (`plan_turn`, `turn_step`; no room = straight on). Long turns
  go the negative way round first (`TURN_OTHER`). `follower_send`, leader waits <= 4 s; a waiting member stands in its own state
  (`STANDS`: in the walking state it turned on the spot); stuck-body stop (`LAG_*`). `cdr_route`: wide way search before the grab (cost
  OK'd by Expand 2026-12-12), the drag ends at its last cell. `cdr_pull`: draggers `DR`, row `TEAM_LEGS`, `hold_chest`, `hold_point`, each
  foot follows its own hand (`foot_feed`): the toes are put in the hand (`wrist_point`, `DROOP`), kept off the helper (`toe_push`,
  `WRIST_CLEAR`), pull before lift at the force cap (`LIFT_MAX`), stronger pull while a foot trails (`LEGS_LAG`). MCM `team_giant`.
  Left-hand motions `cdr_dragl*.omf` (`cdr_build_drag.py -- left`). Autotest: `team_gigant*`; `mutant_gigant` = switch off.
  Final version, runs 20261213-031327 and -032240: 6 of 6 drags delivered, overlap 50 part-frames in all (before 554 in 4), hand to foot
  0.38 m (before 0.42; 0.35 without the drag where the giant rolled over). Known issues: contact at the first step 0.45-0.75 m (wanted 0.4); in long
  turns the positive way the giant can roll onto its back, one foot in the air out of reach; no room to turn with the way back over the
  body = the pair drifts apart; an object the AI map does not show can stop the giant (dropped after 5 s).

## Small mutants in the hand (approved by Expand 2026-12-13, held by the tail; first runs: `docs\history.md` "Session 28")

Expand 2026-12-13: the body stays visible in the NPC's hand; per-frame work OK'd for up to 5 moved bodies together.
Tags: **MCM** = player setting, **fixed** = script constant (named file).
- Switch "Carry small mutants" (`carry_tiny`), default on (**MCM**). On: tushkano and rat are carried as below. Off: they stay
  where they lie, as in 0.3.0. Mod off: nothing happens.
- Excluded: the karlik (dwarf). It has the tushkano class but its own section and model (`m_tushkano.ltx` `[karlik]`): never
  carried (**fixed**, `cdr_bodies`).
- Same rules as a drag: who helps, wait times, drop spot, loot stays, the same limit (`max_drags`).
- Pickup: the helper walks on until the tail is within 1 m or it stands, kneels ~1.5 s, then the body rises into the right hand
  (**fixed**, `cdr_scheme`). Own kneel state `cdr_kneel`: vanilla's `search_corpse` also loots the corpse chosen by vanilla.
- Walk: upright calm walk `walk_noweap` (1.1 m/s in both builds) without a drag motion (**fixed**). The "drag animation"
  switch and the "heavy" checkboxes do not apply.
- Hold: by the tail (Expand 2026-12-13), at the farthest tail bone that keeps the nose off the ground (**fixed**, `cdr_carry` `TAIL_BONES`,
  `HANG_MAX`): `bip01_tail2` for the normal tushkano, `bip01_tail1` for the normal rat. The pull strength slider does not apply.
- Before the kneel a posture pending in the state manager is dropped (`drop_posture`), or the carrier sits down after it.
- Put down: kneels at the drop spot, lets go 0.6 s after the hand is down, at the latest 4.5 s after the kneel was asked for (**fixed**, `cdr_scheme` `LAY_MS`, `LOWER_MS`).
- Interrupted (as for a drag) or body caught: it falls from the hand where the NPC is; normal retry rules.
- Save / level change: no put-back record should be needed, the body is never hidden (inference, to test).
- Code: own module `cdr_carry` (tail servo to the knuckles `bip01_r_finger1`, trunk servo straight below it, torque that turns the trunk head
  down with its side to the leg (`turn`, only while the hand is up), weight relief on the other parts, which get the trunk's asked speed and turn and are
  pushed outward within `CLEAR` of the carrier's middle; the tail beyond the fist is pushed toward the body's back and down), `cdr_scheme` `carry_pickup` / `carry_step` (phases pickup, carry, putdown), `cdr_bodies.is_tiny`.
- Models (read from the vanilla ogf files 2026-12-13): every tushkano and rat model has physics on `bip01_tail` to `bip01_tail4`;
  tail1 -> pelvis ~0.24 m (tushkano), ~0.21 m to the spine (rat, whose pelvis has no shape). World gravity 19.62 m/s2.
- The trunk of the tushkano (thighs to neck) is one rigid part; a force acts at its middle and cannot turn it, hence the torque
  (`apply_torque`; without it in the engine the body just hangs unturned).
- Swing (session 31): the speed asked leads by `LEAD_MS` of its own change and the place asked trails by `TRAIL_MS`; asking for the hand's own place as well as its
  speed makes the body overshoot (x1.25). Change these together: they were fitted to the time constants `SMOOTH_MS`, `ROOT_TAU_MS`, `LIMB_TAU_MS`.
- Which way round: always belly backward (`SIDE` -1); belly forward, the paws caught on the ground and tilted the body.
- Pickup: while the carrier kneels only the tail goes to the fist (`GRIP_MS`, `GRIP_MAX`), the body lies. It rises over `RAMP_MS` once the hand is above `LIFT_UP` (at the latest
  `LIFT_WAIT` after the grip).
- Swivel: a hind leg of the tushkano can rest spread sideways and cannot be pushed out of that pose, so the body is turned about the vertical (`swivel_for`, at most
  `SWIVEL_MAX`) until no part reaches more than `REACH` toward the carrier. Debug line: `swivel`. All **fixed**, `cdr_carry`.
- Unknown: the hand bone going stale off screen.

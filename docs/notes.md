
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

## Corpse burning (design for 1.1.0, Expand 2026-12-18; steps 1-7 coded, state: `docs\history.md`)

Feature inside Corpse Dragging (not a separate add-on). Earlier plan with campfire objects and fixed pyres everywhere
is void (handoff 2026-12-17/18). Settled below = Expand's answers (first and second round, 2026-12-18); still open:
the list of exclusion zones and bases with fixed burn spots (Expand sends it later; not blocking the MVP).

### Flow
1. Burning on (master switch **MCM**, default **on**; off = the mod behaves as 1.0.0).
2. Where: the drop spot outside the base, as today. Bases listed with fixed burn spots (ltx, **fixed**, list from Expand
   later) send the body there; a drop spot inside a base exclusion zone (ltx, **fixed**, list later) moves to that base's
   burn spot. A spot under a roof or in a building: the next drop spot is tried (Expand 2026-12-18).
3. Existing fire nearby: only a fire within N m of the normal drop spot (N **MCM**, default 15 m); the body is dragged to
   the fire's edge and thrown onto the pile. Throw class is its own setting, not the drag "heavy" checkbox: checkbox
   "light to throw" per body type (**MCM**), default light = dogs, cats, rat, tushkano; every other type heavy,
   stalkers included (Expand 2026-12-18). Light = the dragger throws alone. Heavy = two NPCs toss it, dragger at the
   collar end, helper at the feet end. Helper: a free NPC nearby, same filters as draggers; search radius **MCM**
   (default 25 m), wait **MCM** (default 40 s). No helper = no toss: the body stays where it was dragged (inside the
   merge radius the fire spreads to it, else the dragger pours and lights its own fire).
   Never tossed (**fixed**, script): pseudogiant, boar, flesh, chimera, kikimora; handled like "no helper". Kikimora = lurker
   (clsid `lurker_s`; MVP order note).
4. No fire nearby: the dragger takes a fuel can (attached visual, no inventory item), pours (stream particle at the spout,
   per frame OK'd by Expand), lights. Fire starts at once, no waiting for a pile.
5. Merge radius (**MCM**): a body dropped or thrown within it is not poured again; the fire spreads to it after a short
   delay (**fixed**). Spreading also reaches bodies already lying within the radius. Outside it = own new fire, poured again.
6. Fire: own zone section inheriting `campfire_base` (engine burn damage to anyone in it, `ignore_nonalive = false`); fire
   radius **MCM**, set at spawn: `alife_create` then `utils_stpk.get_anom_zone_data` / `set_anom_zone_data` on the new
   server object, `shapes[1] = {shtype = 0, offset, center, radius}` (verified in code: base GAMMA does this in
   `drx_da_main.script` 1231-1243 and `campfire_placeable.script` `spawn_anomaly_campfire`, the latter for a zone of
   section `campfire`, radius 0.85; not yet tested by us in game); light, shadowed **MCM**;
   **big** heavy black smoke particle; never a `campfire` object (NPCs must not gather). Max burning fires **MCM**.
7. Body: inventory destroyed; charred textures (`get_shaders` -> `<name>` charred copy if `getFS():exist`, else generic;
   untested on a ragdoll and across save/load); burn time **MCM** -> ash pile, ash time **MCM** -> gone. Online only;
   offline timer, stage applied on return; saved.
8. Every body type burns: stalkers, mutants, pseudogiant, tushkano, rat (Expand 2026-12-18).
9. Hand-warming (new motion): the burner stays at the fire a random 20-90 s (**fixed**), never longer than the fire
   lasts, and may leave earlier (Expand 2026-12-18);
   plus up to N idle base NPCs within ~20 m (switch and N 0-3 **MCM**; radius **fixed**), never combat/guards/traders/
   story/draggers. Any call (drag, job, combat) ends it. Final rule (Expand 2026-12-19): switch off = the burner walks home at once and nobody joins;
   on (default) = the burner stays, up to N (0-3, default 2) join. Coded: `cdr_warm.script`.

### New motions
Pour from fuel can, light, one-man throw (light body), two-man toss (collar end + feet end), hand-warming.

### Risks / unverified
- Lifting a body ~1 m onto a pile with the `cdr_pull` servos; heaviest tossed body is the bloodsucker (150 kg) by two
  NPCs; may look fake.
- Ragdoll pile stability (fallback: freeze a body once it settles).
- `set_shader` on a ragdoll and after load.
- Per-frame cost: pour particle only while pouring; toss servo only during the toss (same budget as drags).

### MVP order
Step 1 coded 2026-12-18, not run in game: `cdr_burn.script` (zone `cdr_fire` in `configs\mod_system_cdr_fire.ltx`, radius set at spawn, smoke `explosions\expl_car_smoke_big`, game-time stages, saved in m_data; `cdr_bodies.check_body` skips a burning body), MCM `burning`, `fire_radius`, `burn_time`, `ash_time`, `fire_shadow`; offline `tests\unit\burn_test.lua` (8 pass), autotest `burn`. Expand 2026-12-18: defaults fire radius 1.5 m (0.5-3), burning 3 min (1-15), ash 10 min (1-60) kept; shadows **on**; light size (`fire_light_range`, 1-8 m, default 3) and brightness (`fire_light_brightness`, 0.1-2.0, default 1.0 = campfire) **MCM**, live on Apply; the light is a `script_light` (`docs\history.md` "Burning: Expand's answers"). Ash pile: own model built 2026-12-18 (`cdr_ash`, tools `cdr_ash_texture.py` + `cdr_build_ash.py`; `docs\history.md` "Ash pile model"), not seen in game yet. Kikimora = the lurker (Russian name "Кикимора", e.g. UDE_RUS `st_dyn_news_lurker_7`, ZCP MCM label; class SM_CHIMS like the chimera): sections `m_lurker_e`, `lurker_1/2/3_weak/normal/strong`; match by clsid `lurker_s` (already in `BODY_TYPES`). Inference from text, gamma-locator 2026-12-18.
**Out of order (2026-12-18):** the logic of steps 3 and 4 below (who lights, spreading/merge + cap) was coded before step 2 (charred swap)
and before the pour and light motions. Expand had answered only single points of the proposal (loot window OK, roof ray OK, "the NPC pours gasoline, then
lights the body") and had planned this for later; he said it need not be removed. Still to do, in the planned order: step 2 charred swap, step 3
pour and light motions, step 5 onward. Everything below not marked "Expand OK" is Claude's proposal, not confirmed.
**Step 2 coded 2026-12-18** (Expand: "Do it"), offline tests pass, not run in game: details `docs\history.md` "Charred skins".
**Step 3 coded 2026-12-18** (Expand: "code next part"), offline tests pass, not run in game: details `docs\history.md` "Pour and light motions".
Coded ahead, offline tests pass, not run in game:
- The dragger lights the body after the drop (`cdr_scheme` `dropped`, `burn_step`, phase `burn`); a fire never starts by itself.
  Final version (Expand 2026-12-18): he pours gasoline, then lights it. Now only the places for both motions exist: he walks out of the fire radius
  (+1 m), turns to the body for 1 s, lights it. Pouring belongs before the walk out, lighting into `BURN.look_ms`. Not clear in 10 s,
  combat or the player opening the body: it stays unburned. Values **fixed** (`BURN`).
- `merge_radius` **MCM** 1-6 m, default 3: inside it nobody lights, the body catches fire after 5 s (`SPREAD_MS`, **fixed**); bodies already
  lying there too (one look at the game's list of dead bodies per fire), never story, task-target, quest-item or just dragged ones.
- `max_fires` **MCM** 2-50 (Expand 2026-12-19: minimum 2, because with 1 a body next to the only fire never burns; the hint warns of FPS drops), default 4, counts bodies burning on the player's level. At the limit a body stays unburned; next to a fire it waits for
  a free slot while that fire burns. When the fire beside it ends and frees a slot, the waiting body is lit then (Expand 2026-12-19; `heirs` in `cdr_burn`).
- A drag that meets a fire within 6 m of its drop point ends at the fire's edge (**fixed**).
- Loot window open at the end of the burning time: the body burns on until it closes (Expand OK).
- Roof: one 20 m ray up per drop point, kept per AI cell, only with burning on (Expand OK). Roofed points go last; a team does not get them at all
  while an open one exists (its point is chosen by the feet and the wide way, not by the order). All roofed = dropped, not burned.
  Plants (`PLANT_WORDS`) are no roof: the material names are a guess, debug logs them ("over drop point").
Fire zone + damage + smoke + ash stages (debug spawn) -> charred swap (2-3 mutants, 1 stalker) -> pour and light ->
spreading/merge + cap -> one-man throw -> two-man toss -> hand-warming -> rest of the art.

## Animation (moved from CLAUDE.md 2026-12-19)

- `.omf` in `meshes\actors\modded_stalker_animations\` is added to models that use `stalker_animation.omf`
  (engine `SkeletonAnimated.cpp`). A script animation takes the whole body (only the head layer stays engine-driven);
  it does not path-find.
- Blender rebuilds allowed within Expand's limits (torso <= 90 deg from feet, head <= 90 from torso, arm <= 15 deg
  behind the side plane); keep them reversible: versioned motion names + a short description each.
- Tools (git-ignored): `F:\Claude Code\external\` = portable Blender 5.3 + blender-xray 2.47.0, unpacked actor meshes.
  Round trip verified 2026-12-09: import with `import_bone_parts=True`; before export give every action the same slot
  name, or all frames export as one static pose.

## Corpse burying (design 2026-12-22, prototype in 1.4.0)

Built: `cdr_bury.script` (rules, digging, graves, save), phase "bury" in `cdr_scheme`; motions `cdr_dig.omf` (`tools\cdr_build_dig.py`: dig 4.2 s loop with the
left foot on the blade (1.4.1: `STEP`, `step_to`; the foot follows the blade as the hands reach it), pat, bowed head; prints the shovel's offset); mounds `cdr_mound1-3` (`tools\cdr_build_mound.py`, vanilla texture `grnd\grnd_land_01`); earth particle
`tools\cdr_dirt_particle.py`. Tilt of the mound from AI map heights, no rays. Differs from the design: no separate patch of dug soil (sounds: vanilla footsteps on
earth until 1.5.0). The physics boxes of the mounds lie 0.6 m below the ground (1.5.0; at the surface, 2 cm thin, they threw the body out: run 20261222-154229): nothing touches them. Stage 1 is a heap on the trunk, higher than a lying body.

Sight and spine (engine, verified 2026-12-22: `sight_manager.cpp` `process_action`, `stalker_animation_callbacks.cpp`): during a script motion the engine still turns
`bip01_spine1` and `bip01_spine2` by half each of (sight angle - body angle), pitch and yaw. `state_mgr` measures `look_position` from the NPC's **feet**, so a target
1.2 m up and 1.4 m away bends the trunk back by 40 degrees. A motion shows as built only with the sight level and straight ahead: `cdr_scheme.sight_ahead`.
`to_spot` (tosses, throws) still aims 1.2 m up: those motions look as Expand saw them in game with that bend; do not level them without a new look. The burial's spots carry `level = true`: `to_spot` then aims at foot height (run 20261223-002044: he looked at the sky while turning).
Grip: fingers = a vanilla fist (left hand on a rifle's front grip), thumbs toward the blade; elbow only around its hinge, forearm never twisted (measured in all vanilla
stalker motions). How the values were found and how to redo them: `tools\grip_fit\README.md`. The shovel is rigid on the right hand (end of the shaft).
Hands (Expand 2026-12-23, replaces the change of grip, which turned the wrist by 180 degrees): LEFT hand low, under the shaft, palm up, all the time; RIGHT hand at the end, coming from the right side, fingers below the shaft too (not above it).
The shaft therefore stays slanted (at least 30 degrees off the vertical), its end before the right side of the chest; left foot in front and on the blade.
Human limits, not only vanilla poses, decide the arms (vanilla poses alone allowed a wrist bent 90 degrees): sideways 30, flexion 60, forearm between palm down and palm up.
`tools\grip_fit\6_wrist_check.py` measures a built omf. Dig, pat, bowed head: whole bend at most 54 degrees, sideways up to 41.
The lower hand's place is a key column (0.92-0.95 m from the tip; top hand 1.19), 60 % of the lean comes from the hips (`HIP`), the hips run 3 frames ahead (`LEAD`).

Stuck at the cross (run 20261223-002044; inference from the baseline engine, not proven): the cross is an AI obstacle, but the masked AI map cells (`ai_obstacle::inside`: the box, half a cell
more, any corner of a cell) reach over the NPC's own cell 0.54 m behind it. `can_build_restricted_path` then finds no way out of the masked cells and the old path, straight through the cross, stays.
Hence act `away` in `cdr_bury`: at least 1.6 m from the cross before the job ends.

Cross (2026-12-22): `cdr_cross.omf` (`tools\cdr_build_cross.py`, 8 s: three pushes, head down at 4.7 s). The NPC stands beyond the head end, facing the mound; the cross is an attachment
until 2.9 s, then the world object takes its place at the same point. Saved flag `cross_due`: a cross nobody has set (interrupted, offline, no way) is put there by the 1 s check. Without the
model the NPC bows its head with the shovel (`cdr_mourn_0`). Line (1.5.1): `cdr_lines.script`, one list per voice (words: `docs\grave-lines.md`), each recording checked by its length (voice mods replace files under the same name). Played by the NPC's own
sound player: `add_sound(name without number, 64, talk, priority 2, mask 1, own key)`, `play_sound(key, 0, 0, 0, 0, place)`, `remove_sound(key)` at once (the started sound is a copy, `sound_player.cpp`). `place` counts the
files that exist, from 0; the engine reports name + place + 1 to `on_phrase_callback`, which NPC Subtitles turns back into the file. A single file as its own "name" would be reported as `idle_1` + `1` = `idle_11`: wrong text.
The vanilla theme `tolls` is combat shouting ("Атас, пацаны!"), not used. No vanilla theme is about graves.

Design:

Hostile = to the faction of the NPC that does the work, not to the player (**fixed**). Mutant, zombified, hostile stalker: burned.
Neutral or friendly stalker: buried, never thrown on a fire or lit by one. Switch "burying" **MCM**, on: off = everyone is burned as now.
Burning off: hostiles and mutants only dragged out, others still buried. Both off: drag only. No soft ground: the body is left there, not burned.
Interrupted: the mound stays, somebody finishes it later. Loot goes with the body (**fixed**). Grave 30 min (**MCM**). Digging 40 s (**MCM**, Expand).
The engine cannot open the ground: the NPC throws earth on the body from beside it, a mound grows in 3 stages (own models) over a flat patch of dug
soil, the body is released under the last one; then pat, bowed head, cross. Prototype first (arms sticking out, slopes).
- Digging motion: none exists (vanilla, base GAMMA, installed): own, in Blender. Shovel: vanilla `dynamics\workshop_room\lopata.ogf`.
- Since 2026-12-24 the model ships as `meshes\dynamics\cdr\cdr_cross.ogf` (copy of the file below, permission: Expand).
- Cross (Expand: the one with the gas mask): `dynamics\decor\grave1.ogf` of "385- Even More Hideout Furnitures - facelessez" (base GAMMA, enabled in
  both profiles), checked by its shape; used from that mod, not copied; missing = mound only. No oxygen tank on it.
- Digging sound: own files since 1.5.0, see "Sounds".

## Sounds (2026-12-24, 2026-12-25)

Sources, all CC0 on Freesound, downloaded by Expand to `D:\Gamma Files\Sounds`: 503672 (stab), 384361 + 384362 (lift, throw, land), 325268 (pat, cross).
707535, picked for the throw, is not used: it holds hard shovel hits over loud background noise (spectrogram). In 384361/2 the earth slides off the spade 0.35-0.5 s before it
falls, the same order and nearly the same gap as in the game (`LAND_MS` 420). Cuts and loudness: `SOUNDS` in the tool. Expand approved the preview by ear (2026-12-24).
Sound comment: 2-40 m, game type 0, so NPCs do not react. Script: `play_no_feedback` (two diggers at once, volume, pitch +-8 %). The cross pushes still wait for the NPC's update.
Per frame: Expand's OK 2026-12-24 for the digging and for a thrown body in the air (landing sound).

Drag, throw, burning (2026-12-25; sources, all CC0; in brackets the spare picks, not downloaded): drag 380699 (813533), landing 504626 (853591), fuel 464577 (770039), match 423811
(237390), fire catches 186374 (412558; the recording itself is overdriven at its loudest point), fire burns 563766.
- Drag and fuel: the recordings hold only 0.55 s and 1 s of good sound, so the tool lays short pieces from random places over each other (`TEXTURES`): 6 s loop, 2.7 s pour + last drops.
- Scrape: `cdr_sound.drag`, called by the drag's frame callback, works every 100 ms; volume and pitch by the body's smoothed speed (silent below 0.1 m/s, full from 1.1). A body carried in the hand makes none.
- Thud: `cdr_sound.fall` from `cdr_burn.throw_body` (every way of throwing): first ragdoll part falls faster than 1.5 m/s, then slower than half its fastest fall = landed. Volume by mass (full from 80 kg, at least 0.4).
- Match: fist runs along the box at frames 18-22 of `cdr_light_0` (`BURN.strike_ms` 600); the engine's own start delay does the waiting, no per-frame check. Catch: with the fire itself (`cdr_burn.start`), also when it spreads.
- Crackle: `idle_sound` of `[cdr_fire]`, replaces the campfire's `ambient\fire2`; the engine loops and stops it with the zone. No script, so no MCM volume. The zone's other campfire sounds (blowout, hit, entrance) are untouched.

## Burnt ground: the wall marks, replaced the same day (2026-12-25, engine source read; one big mark seen in game: cut off, run 20261225-083620; many marks seen in run 20261225-103420)

- **A big mark is cut off along straight lines** (seen in the run). The engine spreads a mark from the triangle it hits only over triangles that share a whole edge; the collision ground has many edges that do not match up. `tools\cdr_mark_sim.py` (replay of the engine code on `level.cform` of Cordon; run from the workspace root, unpack the level to `external\unpacked\l01_escape` first): at half side 3 m the median mark reaches about 30 % of its area around the test place and 50 % over the level, at 0.8 m about 87 % and 95 %. The shader is not the cause: it discards the neutral rim.
- So many small marks (Expand's yes 2026-12-25): `wallmarks_manager():place`, section `cdr_scorch`, golden-angle spiral. First 31 of the game's `wm\wm_grenade`: straight edges in game (runs 20261225-103420, -110728). Now 150 of our own (`tools\cdr_scorch_texture.py`: loose, weak grains, a cut through them hardly shows), half side 0.167 x and outermost centre 0.78 x the fire radius. Replayed at the three worst of 60 places on Cordon: faint lines left (`reports\cdr-scorch\proposal.png`).
- One ray per mark (Expand's OK 2026-12-25: about 150 per fire, 150 after a load), at most 5 per 1 s check. Any object in the way but the body or pile = that mark is missing. Marks are not saved: `mark_step` prints them again after a load, at full strength. A fire placed anew starts again there with what is left of the 150.
- The engine fades a mark evenly over its whole life (no "stay, then fade") and cannot remove one. A new one replaces an old one only when their centres are within 2 cm; others multiply and get darker where they overlap.
- Dark grass: not possible without our own copy of `deffer_grass`, which Screen Space Shaders and Atmospherics both ship; detail meshes are baked into the level.
- Hidden grass: zone `cdr_grass` (`bend_grass_idle_*`, read by `CCustomZone::Load`). `deffer_grass.vs` moves a vertex by closeness x strength x its height over the blade's origin x (1 - height distance to the zone / radius): 0.6 of it down, up to 2.0 sideways. The grass meshes reach below their origin, so a zone on the ground throws the roots up as streaks (run 20261225-103420). Hence the zone hangs 3.1 m up, just above its 3 m radius: roots stay, tips sink (run 20261225-105344). Height and radius belong together (`GRASS_HEIGHT`, ltx). Strength grows by about 1 per second and starts at 0 again after the zone was out of view (seen, run 20261225-110728). The radius is fixed: a fire above about 1.8 m keeps some grass at its rim. Up to 15 benders at once, shared with walking NPCs and anomalies, in view and within `ssfx_int_grass_params_1.w` (25 m by default) of the player. Its shape lies 3 m under the ground; restrictor type none, so NPCs do not avoid it (constructor read). Own zone and not `cdr_fire`: the grass would stand up for a moment when the fire turns to ash.

## Flames in front of the body (1.5.1, 2026-12-25)
- The game's `particle.ps` (soft particles) fades a flame over about 0.9 m in front of any surface. 0.3 m before a body about 2 % of its light is left, so only the flames with nothing close behind them are seen: the fire seems to burn behind the body.
- `cdr_flame` (r3) has no depth test: a flame is full in front of a surface and fades out over 0.45 m behind it (`THROUGH`), so it shows on every side of a thick body. Price: a fire right behind a thin wall shows faintly through it. Its first version kept the true depth with a 0.12 m fade: the near shoulder of a boar stayed bare (run 20261225-210011; the boar model's back lies 0.46 m from the bone `bip01_spine2`, measured; side flames stand 0.52 m from it). Own vertex shader, so that a replaced `particle.vs` does not matter. The glow keeps `particles\alpha_add`: a big soft picture would show a hard edge on the ground. DX9: `r1`/`r2` use the game's own shader with its long fade (never run).
- Burer, chimera and pseudogiant have bones of their own (`hip`, `chest` or `spine_1`, `head` or `head_boss`): `FLAMES` and `LONG_AXIS` list them; never seen in game.
- `start_particles` is not used any more: mutant flames now trail a thrown body by up to 1 s, as a stalker's do.

## Burnt ground without wall marks (2026-12-25, engine source and Cordon's collision ground read; seen in game the same day)
- Why marks are cut (verified in the source, replayed offline on `level.cform`, `reports\cdr-tune\cform.py`): `RecurseTri` walks from triangle to triangle over shared edges. Much of Cordon's ground is two-sided, so four triangles share an edge; `calc_adjacency` keeps one neighbour per side, often the underside, and there the walk ends. About 55 % of the marks (0.25 m) at random places on the map lost more than 3 % of their picture. Up to 6 x more room around the soot did not help (`cover.py`).
- Way out: a flat, still particle with a shader of our own that has `wmark(true)`. The engine draws it in the wall mark pass (`mapWmark`, `r_dsgraph_render_wmarks`; Quark 1.5.5 too), so it darkens the ground before the light, like a mark, but no triangle cuts it. The pixel shader reads the real surface from `$user$position` and projects the soot on it; more than about 0.35 m off the layer's plane nothing is burnt.
- Twelve layers of rising size, added one after another: grows, ends softly. No rays for the marks (150 fewer per fire). `set_direction(ground normal)` lays a layer on a slope.
- In `cdr_burn` (`ground_step`): layers live in `live[n].ground`, are not saved, and all due ones are laid at once after a load. 21 effect files (half size 0.186 x 1.16^(n-1) m) cover every radius of the MCM option. A layer fades in (about 1.5 s) but goes at once when stopped, so the end goes layer by layer, largest first.
- Limits: DX11/DX10 only (`shaders\r3`). On DX9 a missing shader is fatal while particles load, so `r1` and `r2` have one that draws nothing (blend zero/one; written after vanilla `particles_xadd.s`, never run). Everything low on the patch darkens too: full up to 12 cm over the layer's plane, gone at 36 cm. The filters below keep it off people, bodies and the ash pile.
- What the soot leaves out (2026-12-25, sources read; seen in game the same day on Quark with Atmospherics). The pixel shader can read more than the place: `$user$position` also holds the surface's direction (xy, `gbuf_unpack_normal`) and a material number (w).
  - Things with bones, Atmospherics 2.69 SSS24 (both engines): `$user$ssfx_motion_vectors`.z = -0.7 (`ATMOS_MAT_SKINNED`, set in `deffer_model_*.vs` for `SKIN_1` to `SKIN_4`). Takes in people, boots, bodies. A model with every vertex on one bone is drawn as `SKIN_0` and gets no tag, so the ash piles' vertices are written as two-link (same bone twice, weight 0; `two_links` in `cdr_build_ash.py`). Other one-bone things (most dropped items, crates) stay untagged.
  - Screen Space Shaders without that tag, modded exes: `$user$heat`. Living people are warm by themselves; the charred body and the pile get `obj_hotness` 0.02 (`shader_bus.set_object`, Shader Bus 5+). Quark draws the heat picture only for night / heat vision and thermal scopes, and the last one stays in it: seen as clean, pile-shaped holes beside the pile after `r__heatvision` 1, 0 and a camera move (`reports\corpse-dragging-shots\20261225-old-heat-picture.png`). The shader reads it only when `bus_cdr_heat`.x is 1; `cdr_burn` sets that, but not when the table `quark_lua` exists. The installed Quark exe does have `shader_bus` (version 7), although the saved 1.5.5 source has none.
  - Quark without Atmospherics' tag, and vanilla shaders: neither mark, everything low darkens as before.
  - Steep surfaces: none under 0.05, all over 0.3 (cosine to the layer). Grass (tags -0.5 to -0.55) is excepted.
  - Expand saw a hard line where the ash pile met the soot, and a dirt pile that was black almost to its top (our own `cdr_mound` of a grave being dug: one bone, so untagged). Since then (seen in game 2026-12-25): what has bones is not skipped but fades from sooted on the ground to clean at 9 cm (`RIM`), only where it lies about level; what is neither grass nor terrain (tags -0.5 to -0.55, -0.1 to -0.3) is sooted fully to 4 cm and not at all from 12 cm (`RISE`). Grass and terrain keep 12 / 36 cm. Without Screen Space Shaders there are no tags (`SSFX_MV_LOADED` not defined): everything keeps 12 / 36 cm. Known: some loose leaves and chips on the ground stay light inside the patch.
  - Not usable: the material number. Atmospherics with PBR on writes the same one (step 29 of 31) for every surface.
  - A lower height limit was dropped: grass would keep green tips over black ground (Expand 2026-12-25).

## Dig from the clip (2026-12-23)

The digger stands side-on (`FACE` -65 degrees in the motion), digs in front of himself and throws to his left, onto the body straight ahead of the NPC. Shovel scale 0.75 (1.46 m).

| s | Body | Hands |
|---|---|---|
| 0-1.3 | blade set down, weight on the right foot, left foot onto the blade | both on the upright shaft from the side, thumbs up |
| 1.3-2.8 | foot and body weight press the blade in | same |
| 2.9-3.6 | foot comes down, wide stance | left holds, RIGHT turns over the end (thumb toward the blade) |
| 3.6-4.2 | bend in the hips, handle down to the right hip | right holds, LEFT takes the shaft from below |
| 4.2-5.3 | lever, lift, stand up, weight on the right foot | same |
| 5.3-6.3 | weight to the left, hips and chest turn, throw (5.77) | same |
| 6.6-7.7 | back | right changes, then left |

The shovel changes its bone 4 times per dig and per pat: `SWAPS` in `cdr_bury.script` holds the builder's `SWAP` lines (time, hand, offset). After every new export copy these lines, the lengths, `STAB_MS`, `THROW_MS` and `PATS` into the script.
Both hands hold still for some frames around each change, because the script may be a few frames late. Final times: dig 8167 ms (throw 5933), pat 5267, bowed head 4000; the table above is about 0.2 s early from 3.7 s on.
Earth on the blade: `cdr_soil.ogf` is made in the shovel model's space, so it takes the shovel's offset and scale (`LIFT_POS`, `LIFT_ROT`, `SHOVEL_SCALE`); `LOAD_MS` must lie between the second and third change of hands, while the blade is in the ground.
65 s of digging are 8 strokes, one for each of the 8 mounds; never fewer (lower values saved by older versions count as 65).
Arms: `solve()` chooses palm angle and elbow per frame by dynamic programming (wrist, forearm turn, elbow, reach); `-- plan` prints them without building.

## The grave cross as an obstacle (2026-12-23, engine source read, nothing tried in game)

Expand: stalkers do not walk around the cross; they are to walk around it (not pass through).
- `CPhysicObject::is_ai_obstacle` is true by default. A walking stalker (`stalker_movement_manager_obstacles`) takes physics objects near its next 1 s of path
  (sphere test on `Position` and `Radius`, `moving_objects_static.cpp`), blocks the AI-map cells under the model's bone boxes and rebuilds the path.
- `grave1.ogf`: bone `link` has a box with half sizes 0.14 x 0.60 x 1.10 m, `link1` an empty one. Not the obvious cause.
- The new path is dropped without a message when the search does not reach the destination within 4096 nodes (`can_build_restricted_path`).
- Live session 2026-12-23 (`claude_test`, Quark, one stalker sent across with `cdr_scheme.to_spot`, open ground; control without a cross passed 0.22 m from the spot):
  - walked around the cross in every pass where the destination lay a few metres or more beyond it: three yaws, sunk 0.4 m, with `cdr_mound3`, routes of 30-60 m
    (closest 0.9-1.95 m, the 0.9 when starting 0.5 m from it).
  - destination 0.3 m past the cross or on it: did not arrive, went on far past or away (once each). That the obstacle path fails there and the old path is kept: inference.
  - not tried: the real grave's surroundings (walls, car), combat or running only, several stalkers at once, a cross that appears on a path already walked.

## Player burns a body, first person (PLAN 2026-12-26, for 2.1.0; approved by Expand 2026-12-26; hands and can accepted 2026-12-31, second clip with a falling stream waits for the verdict; no script yet)

Removed 2027-01-02 (2.1.0-test10): Gasoline Trails does it. Files: commit `bb22c96`.

Expand 2026-12-26: burning first (fuel and match scene plus the player's burn action), no burying yet.

### Flow: two steps, no key of its own (changed 2026-12-26: Expand does not want another key bind)
The fire hurts anyone within `fire_radius`, and `cdr_burn.near_player` keeps fires `fire_radius` + 1 m (2.5 m by default) away from the player. So pouring (close) and lighting (from a distance) are two steps.
1. **Pour**, body under the crosshair within 2 m, started either way:
   - modifier + use key (default Alt + F); plain F loots as before;
   - "Pour on body" in the right-click menu of the fuel item (inventory; the window closes first).
   Weapon away, can in the hands, stream, can away, weapon back. One use of fuel is taken when the stream ends. The body is now soaked.
2. **Light**, soaked body under the crosshair, `fire_radius` + 1 m up to 6 m away, either way:
   - the same modifier + use key: strike and throw a match (one match taken at the throw);
   - **smoking** (Expand 2026-12-26): when the smoking animation ends, the dropped cigarette lights the body. No match needed.
   Then `cdr_burn.start`. Flames, spread, ash, burnt ground: as today.
- Match, too close: message "Step back", nothing used. Cigarette, too close: the body lights once the player has stepped back, within 15 s, else not.
- **Walls**: only the body under the crosshair counts (`level.get_target_obj()`, the engine's own first hit), never "the nearest within 2 m". A wall in between is hit first, so no menu entry and no pouring.
- Only a soaked body can be lit, so smoking next to a corpse does nothing by itself.
- Soaked for 10 min of game time, saved. Meanwhile no NPC drags, loots or buries the body.
- A fire within `merge_radius`: no fuel needed, the body catches fire from it (`on_drop` does that already); message.

### Refused, with a short message, nothing used
Story, task-target or quest-item body (`cdr_bodies.is_quest`); body already burning, ash or in a grave; body being dragged by an NPC; under a roof; `max_fires` reached; a living stalker within the fire radius + 1 m (step 2); no fuel or no match; hands busy (`game.hud_motion_allowed()` false); player in dialogue, a menu, on a ladder or in a vehicle.
Loot burns with the body, as for the NPCs (**fixed**).

### Settings
| What | Default | Where |
|---|---|---|
| Player can burn bodies (`player_burn`) | on | **MCM** |
| Modifier for the use key (`player_burn_mod`): Shift, Ctrl, Alt | Alt | **MCM** |
| A cigarette lights a soaked body (`smoke_ignite`) | on | **MCM** |
| Fuel and a match (or a cigarette) are always needed | | **fixed** |
| Fuel `kerosene`, `explo_jerrycan_fuel`; fire `matches`, `box_matches`; one use each (`utils_item.discharge`) | | **fixed** |
| Distances, soaked time, motion timing | above | **fixed** |

Rule per switch (Expand's yes 2026-12-26):
| `enabled` | `burning` (NPCs) | `player_burn` | Result |
|---|---|---|---|
| off | any | any | nobody burns |
| on | on | on | both |
| on | on | off | NPCs only, as 2.0.1 |
| on | off | on | player only; a fire does not spread to other bodies |
| on | off | off | nobody burns |

Row 4 needs a change: `cdr_burn.start` and `on_drop` refuse when `burning` is off; that check has to know who asks.

### Animation (verified in the engine baseline and vanilla files)
- `game.play_hud_motion(2, section, "anm_...", false, 1)` plays both hands plus one item model from `item_visual`. One model per call: can and match are two sections, `cdr_hud_can` and `cdr_hud_match`.
- All 116 vanilla hand models load `anomaly_weapons\hud_hands_animation\*.omf`, so one own `cdr_hud_hands.omf` there reaches every outfit; no vanilla file replaced. Unknown: hand models that GAMMA or other mods replace.
- The item model must be a skinned, animated `.ogf` (the engine casts it to an animated model), so the vanilla can `kanistra.ogf` needs a converted copy with an own `.omf`.
- Hand skeleton: `l_`/`r_` clavicle, upperarm, forearm, forearm_twist, hand, finger0; `bip01_l_`/`bip01_r_` finger1-4; `lead_gun`. Not the stalker skeleton: `cdr_pour_0` and `cdr_light_0` serve as timing and pose reference only.
- Motions: can up, tilt, pour with a slow sweep, tilt back, away (about 6 s); box and match up, strike, flame, underhand throw (about 3.5 s). The match: Expand 2026-12-31 wants the motion of Animated Campfire Ignition 2.1, see below.
- Sounds: `cdr_fuel_1`, `cdr_strike_1`, `cdr_catch_1` exist.

### Script: new `cdr_player.script`
- `on_before_key_press`, use key plus modifier, only with `actor_menu.is_hud_free()`: `flags.ret_value = false` stops the engine's own use (looting). Same way as Loot Claimed Corpses (`lcbo_main`); test both together, and DotMarks, which has its own use key callbacks. Block only when the target is a body that can be poured on or lit, else the key does what it always did.
- Modifiers: Shift + F is the engine's own body dragging (`CActor::ActorUse`, `DIK_LSHIFT`), Ctrl is crouch in Expand's binds, so Alt is the default; the hint says that Shift replaces dragging for bodies one can burn. The engine uses people within 2.0 m.
- Item menu: DLTX `use10_functor` / `use10_action_functor` = `cdr_player.menu_pour` / `cdr_player.pour_from_menu` on both fuel items. Vanilla has ten slots; ZoneCars takes 4 on the jerry can and says cooking and repair use the lower ones. Before coding: check slot 10 on both items in the active profile.
- Smoking: `actor_on_item_use` with a smoke item, then wait until the hands are free again, then light. FDDA Redone calls it at the moment the item is eaten, well before its animation ends (`liz_fdda_redone_consumables`), so the callback alone is too early. No fixed time either (Expand 2026-12-26): FDDA Redone's "enjoy" entry, or Shift while using, plays a longer `_alt` animation. The wait ends only when the hands are free, and a body that was soaked when the smoking began stays soaked until then. Test the short and the long one. Smoke items: detected from their config as in `psy_relief` (`use_sound` inv_smoke, `required_tool` box_matches). Unknown: whether `game.hud_motion_allowed()` marks the end for plain Anomaly's own smoking animation too, and whether every smoking animation shows a drop.
- Scene: `level.disable_input()`, weapon and detector away, motion, then everything back. The end is timed by the length `play_hud_motion` returns; length 0 (motion missing) = no scene, the step just happens.
- One `finish()` gives back input, slot and detector. Called at the end, on a hit, on death, on `actor_on_net_destroy`, and by a time limit. Interrupted before the stream ends or the match is thrown: nothing used.
- Stream: view is locked, so the particle is placed once at the spout; no following.

### Costly methods (Expand's OK 2026-12-26)
1. An `actor_on_update` callback registered only while a scene runs (about 6 s and 3.5 s), and one check every 0.2 s from smoking until the hands are free (only while a soaked body exists).
2. One roof ray (`cdr_bodies.is_roofed`, result cached per place) per pour on a body.

### Order of work
1. **Look test**: hand rig in Blender from `wpn_hand_01.ogf`, pour motion, preview sheet for Expand. Stop here if it does not look right.
2. Can model with its motion; both sections; seen in game (launch asked first).
3. Match motion and model.
4. `cdr_player.script`, switch rules, item menu, smoking, MCM and texts (English, Russian).
5. Autotest scenarios: pour and light by key and by menu; a body behind a wall; plain F still loots; Shift + F still drags; lit by smoking, near and far, with FDDA Redone and without; each refusal; hit during each scene; save and load while soaked; every row of the switch table.
6. `gamma-reviewer`, build 2.1.0.
7. UI Patches by Expand (own version, own session): icon for the menu entry. One row in `mod_menu_cmoei_icons.ltx`, `cdr_player.menu_pour = ui_cmoei_...` (keyed by function name, like `vehicle_service.menu_refuel`); `ui_cmoei_fuel` exists, a new picture (body and drop, or flame) goes at the end of `NAMES` in `tools\make_icons.py`.

### Look test (2026-12-26, Blender only)
- `tools\cdr_build_pov.py` (`-- sheet` pictures, `-- clip` frames; into `external\out\pov`), clip `reports\cdr_pov_pour_look_test.mp4`. No `.omf` written yet.
- 6 s: can up by 0.7 s, stream 1.4 to 4.8 s with two sweeps, down from 5.3 s. View 45 degrees down, `hud_fov` 0.58 and 0.45.
- The can lies across the view, spout to the right. Pouring straight ahead was tried first: the can then hides the hands, the spout and the stream.
- Right fist: vanilla knife fist rigid on the middle bar; left palm under the lower corner. Can at 0.58 of the model (0.35 m, a 10 litre can); larger hides the body.
- Open for step 2: the model's cap is shut while it pours (needs an own open cap in the converted model); the stream is a plain tube in the preview.
- **Verdict 2026-12-31:** hands and can are OK; the stream was wrong: aimed at the body with forward speed, it must fall almost straight down.
- Second clip `reports\cdr_pov_pour_look_test_2.mp4`: fuel leaves the lip at 0.4 m/s the way the can points, then falls freely (0.7 m down, about 0.15 m sideways). Right elbow
  moved out (`ELBOW_R`), else the forearm hides the falling stream; right wrist bend 14 to 34 degrees while it is in view.
- For the script: the fuel lands about 0.3 m ahead of the player, so the 2 m pour distance above misses the body. Expand 2026-12-31: pour only right next to the body
  (further away a hint says to step closer). The particle must point down in the world, not along the view, and not at the body as `cdr_fuel` does for an NPC.

### Seen in game (2026-12-31, `Claude Test`, Quark, runs 20261231-012041, -012354, -013029; suite cdr2, scenario `pov_pour`)
- Hands and can look as in Blender, first try. Files: `cdr_hud_can.ogf` (`tools\cdr_build_can.py`: open lid, dark mouth), `cdr_hud_hands.omf` (`cdr_build_pov.py -- export`,
  motion `cdr_hud_pour`), section `cdr_hud_can` (`mod_system_cdr_hud.ltx`). The can hangs on the bone `lead_gun`, so all offsets stay 0.
- Stream: own particle `cdr_pour_hand`, `set_hud_mode(true)`, moved every frame to the spout (table printed by the export) with 0.4 m/s along the can. Drawn in the view of the
  world it is hidden behind can and arm. In the view of the hands its drops came out again below the body: life cut to 0.28 s, seen in game: no stray drops, fades out on body or ground, a little lumpy (run 20261231-014357).

## Decisions in detail (moved from CLAUDE.md 2026-12-29, unchanged text)

Design approved by Expand 2026-12-09.

| Part | Rule | Setting |
|---|---|---|
| Mod on/off | on by default | **MCM** |
| Who drags | the idle NPC of that camp nearest to the body, also in a camp hostile to the player (Expand 2026-12-17; no vision check, chosen from `smart.npc_info`); never companions, traders / service NPCs (trader class or community, logic with `trade` or `level_spot`), story NPCs, `remark` jobs; a job's `corpse_detection_enabled = false` is not respected: guards drag too (Expand 2026-12-17) | **fixed** (script) |
| Which bodies | dead stalkers (zombified = stalkers) **and mutants** inside a base or camp; never story or task-target bodies or bodies with a quest item (Expand 2026-12-17); tushkano, rat: carried in the hand by the tail, not dragged (Expand 2026-12-13; switch `carry_tiny` **MCM**, default on; off = they stay; karlik never); poltergeist: never (object removed at death, Expand 2026-12-10) | **fixed** (script) |
| Wait | 60 s for a body that still has items or that nobody has opened or looted yet, also with an empty inventory (Expand 2026-12-27; `death_dropped` unset), or a mutant not skinned yet (saved flag `looted`; tushkano and rat too; Expand 2026-12-17), from death or from the player closing its loot window; opened empty and skinned bodies go after 5 s (fixed settle time) | **MCM** (60 s) |
| Loot | stays on the body (with burning on it goes with the body) | **fixed** |
| Drop spot | reachable point just outside the camp (beyond the camp radius; since 1.5.0 one slider each, defaults of Expand 2026-12-22: faction bases 50 m, camps 50, campfires 30; `cdr_bodies.camp_kind`, bases listed in `misc\cdr_bases.ltx`; **MCM** 5-50), soft ground first; a body dropped there is done until the next load; with burning on, spots outside other camps (radius + fire radius) come first, the others only when there are none (Expand 2026-12-19), and a living stalker or the player within the fire radius + 1 m holds the match (Expand 2026-12-19) | **fixed** (script); off-road **MCM** |
| Interruption | mod switched off, dragger recruited as companion, combat, danger, dragger hurt, a wounded friend it goes to help (an item it sees does not end the drag, it is picked up afterwards; Expand 2026-12-27), a caught body that can't be freed (one dragger: the NPC stops and frees it, 6 s without progress = let go; another direction next time, left alone after 3 failed drags, until a load; Expand 2026-12-27), or the player opens the body's loot window (stalker) or skinning window (mutant, `ui_mutant_loot`): body dropped. Start only (1.2.1, Expand 2026-12-20): no drag starts while a living enemy (relation enemy: stalker, mutant but not tushkano/rat, the player) is within `combat_radius` of the NPC (`hostile_near` in `cdr_bodies`, answer cached 2 s per NPC) | switch `combat_check` (on), `combat_radius` (40 m, 10-100) **MCM**; rest **fixed** |
| Simultaneous drags (Expand 2026-12-13) | slider 1-5, default 2, all camps together, hand carries included, no per-camp cap; a two-NPC team counts as one and only one team works at a time; each drag reserves its drop point (others > 4 m away) | slider **MCM** (`max_drags`); rest **fixed** (script) |
| Two NPCs drag a pseudogiant (Expand 2026-12-12) | on: the giant waits until two free helpers are found at once (nobody reserved meanwhile), both called, grab when both arrived, either interrupted = both drop it; off, or drag animation off (Expand 2026-12-17): one NPC as in 0.3.0. Giant only. Each NPC stands at the feet with its hand on its foot from the first moment (Expand 2026-12-12). Legs only (Expand 2026-12-12, session 24): a foot that cannot be reached = the giant stays, next try after 120 s; no collar hold. Design: `docs\notes.md` "Two-NPC giant drag" | switch **MCM** (default on, kept on by Expand 2026-12-13); rest **fixed** |
| Zone-limited NPCs (`out_restr` / `def_restr`: Skadovsk, Yanov, `jup_b41`, `pri_a16`) | an NPC without a drop point is kept off the body 120 s, another is called; all limited = the body stays, readme says so, limits never lifted (Expand 2026-12-17) | **fixed** |
| Offline bodies | nothing happens | **fixed** |
| Pull strength | default 1.0, slider, global for all body types | **MCM** |
| Drag animation | `cdr_drag_pull_0` on (default); off = engine backward walk facing the body | **MCM** |
| Drag speed (Expand 2026-12-10) | crouch walk slower than calm walk (Expand's build): light = crouch run (`sneak_run_no_wpn`), heavy = crouch walk (`sneak_no_wpn`), animation on or off. Otherwise (base GAMMA): animation on: light = crouch walk, heavy = calm walk `walk_noweap` with the crouched drag motion; animation off: every body crouch walk. Speeds from the dragger's `movement_speeds` section (read only, cached); no per-NPC speed control exists, a script animation does not change the speed (engine, verified) | class per type **MCM** (checkbox "heavy", `cdr_settings.BODY_TYPES`; no checkbox = light); speeds **fixed** (movement state) |
| Throw onto a fire (`docs\notes.md` "Corpse burning") | a body whose usual drop point lies within `throw_radius` of a burning fire goes onto it. Light types: one NPC, `cdr_heave_r_0`/`_l_0` (beside the body, scruff and rump, swung sideways); tushkano and rat: flung from the hand, `cdr_fling_0` (Expand 2026-12-19). Other types: two NPCs, `cdr_toss_r_0`/`_l_0` (helper at the feet). Never: pseudogiant, boar, flesh, chimera, kikimora. No place, motion or helper: thrown without the motion (light) or lit as usual | `throw_radius` (15, 0 = off), `toss_radius` (25), `toss_wait` (40 s), per-type "light" checkbox (dog, pseudodog, cat) **MCM**; motions, servo **fixed** (`cdr_toss.script`, `cdr_scheme` `HEAVE_MS`, `FLING`) |
| Body let go outside its camp and not lit yet (Expand 2026-12-27) | let go between the camp radius and the drop point: another idle NPC of the camp lights or buries it where it lies (inside another camp: left to that one; burning and burying off: it stays; to be buried but on a road or under a roof: it stays). At the drop point: its NPC was interrupted or went offline before the match and no fire is near: another idle NPC of the camp comes and lights it, 5 s later (after the player opened it: the MCM wait), also after a load; saved. Nobody comes: roof, limit of fires, somebody stands there, no way out, body moved over 8 m, five NPCs in vain | **fixed** (`cdr_unlit.script`, `cdr_scheme` `light_job`) |
| Fire keeps stalkers out (Expand 2026-12-19) | a stalker within 8 m of a fire's edge gets the fire zone as in-restriction, off again beyond 11 m or when the fire ends (`cdr_burn.guard_scan`) | **fixed** (script) |
| Flames (Expand 2026-12-22, -25) | Cinematic VFX's, without its smoke and time limit; every body: own effects around it (`FLAMES` in `cdr_burn`), beside the torso 0.32 m from the middle, per mutant 0.12-0.75 m (`SIDE`), moved once a second; own shader `cdr_flame` shows them through the body, fading over 0.45 m (`THROUGH`; the game's own hides them; DX9 keeps it); our smoke stays | **fixed** (script, `tools\cdr_flame_particle.py`) |
| Charred skin (Expand 2026-12-25) | dark after 10 s, one skin for the whole fire; the red-cracked stage is out for now (`cdr_char*_hot.dds` unused) | **fixed** |
| Burnt ground, hidden grass (Expand 2026-12-25) | 12 flat effects with an own shader (`cdr_ground_01..21.pe`, `shaders\r3\cdr_ground.*`; `r1`/`r2` draw nothing), small to large (0.35 to 1.2 x `fire_radius`), all there at 60 % of `burn_time`, gone again over the last 25 % of `ash_time`; no rays of their own; no soot on people, bodies, graves and steep surfaces, a soft edge on the ash pile; grass pushed into the ground until the ash is gone (needs the interactive grass of Screen Space Shaders). `docs\notes.md` "Burnt ground without wall marks" | follows `fire_radius`, `burn_time`, `ash_time` **MCM**; rest **fixed** (`GROUND_*`, `LAYER*`; same numbers in `tools\cdr_ground_decal.py`; ltx `cdr_grass`) |
| Warm hands at the fire (Expand 2026-12-19) | on: the NPC that lit the body stays 20-90 s, up to N idle NPCs of its camp join, the nearest first, from at most camp radius + drop distance (= the middle of the camp), less when the fire would be out before they arrive (`reach`, **fixed**; Expand 2026-12-27, before: 20 m), never guards, traders, story NPCs, companions, draggers; a drag, combat or the fire's end stops it; no drag slot. Off: it walks home at once, nobody joins | `warm_hands` (on), `warm_guests` (2, 0-3) **MCM**; rest **fixed** (`cdr_warm.script`) |
| Burying (Expand 2026-12-22) | neutral and friendly stalkers (to the working NPC's faction) buried, others burned; `cdr_bury.script`, rules per switch at `verdict`. Graves of one camp side by side, 3 m apart (Expand 2026-12-24, `cdr_row.script`); dug place sinks away 30-60 s after the body is covered (`PIT_FADE`) | `burying` (on), `dig_time` (65 s, 65-120), `grave_time` (30 min) **MCM**; rest **fixed** |
| Sounds (Expand 2026-12-24) | own files `sounds\cdr\` (`tools\cdr_build_sounds.py`), player `cdr_sound.script`: burial by the ms of the motion (`CUES` in `cdr_bury`); drag scrape by body speed, landing thud, fuel, match, catch; the fire's crackle is the zone's `idle_sound`. `docs\notes.md` "Sounds" | `sounds` (on), `sound_volume` (100 %) **MCM**, not for the crackle; timing **fixed** |
| Line at the grave (Expand 2026-12-25) | a list per voice, approved by Expand: `docs\grave-lines.md`, code `cdr_lines.script`; a recording of another length (voice mods) is not said; no line installed = silence, only the bowed head; spoken by the NPC itself (lips, NPC Subtitles) | **fixed** (script) |
| Per-mutant pull settings | one fixed table by class id, if tests show a type needs it | **fixed** (script) |

"Heavy" defaults (Expand 2026-12-10): heavy = boar, chimera, pseudogiant only; every other type is light; a mutant class without a checkbox is light.

- Per-frame ragdoll pull approved, only while a drag or carry is running, for up to 5 bodies at once (Expand 2026-12-13); also while a toss (2026-12-18) or a one-NPC throw (2026-12-19) runs.
- Clipping (Expand 2026-12-10): no overlap of NPC and body, except some margin at the grab (better than sliding the body to the NPC)
  and, as a last resort, a small occasional one between the hand and the part it holds. The probe "part-frames inside 0.3 m" counts every part.
- No custom engine: the engine's NPC capture has no script export, so the drag is forces on the ragdoll.
- Bodies found through death callbacks, not scans.

### State of the scripts

Values and reasons: `docs\notes.md` "State detail".

- **Pull model 3** (`cdr_pull`): one `actor_on_update` callback from the grab to `stop()`; velocity servo on `bip01_spine1`, limb damping,
  with the animation a grip servo that lifts the collar to the dragger's `bip01_r_hand`. Per-body rows (**fixed**, script): `BODY_DEFAULT`,
  `STALKER`, `MUTANT`, `FIT`. Every bone check goes through `cdr_settings.bone_id` (a missing bone gives 65535); never use
  `get_element_by_bone_id` (crash).
- **Grab** (`cdr_scheme`): from a point 0.7 m from the collar toward the drop point (fallbacks `APPROACH_TRY`), within 1.0 m. No progress
  (`STALL_*`) = that NPC is kept off the body for 120 s (`cdr_bodies.mark_no_way`), another helper takes it.
- **Drag motion v2** `cdr_drag_pull_0` in `cdr_drag.omf` (`tools\cdr_build_drag.py`, checks `tools\cdr_verify_omf.py`). A model without the
  motion, or animation off = backward walk facing the body. The speed copy (`cdr_drag_speeds.omf`) nearest to the state's ltx speed is played.
- The vanilla meet action yields to a drag; looters are kept away by `corpse_already_selected`.
- **Two-NPC giant drag**: `cdr_bodies` teams (`needs_team`, `pick_team`, `cancel_team`),
  `cdr_scheme` (`team_*`, `pose_step`, `lift_step`, `plan_turn`, `turn_step`, `follower_send`), `cdr_route` (wide way search before
  the grab, cost OK'd by Expand 2026-12-12), `cdr_pull` (draggers `DR`, row `TEAM_LEGS`, `foot_feed`). Left-hand motions
  `cdr_dragl*.omf` (`cdr_build_drag.py -- left`). Autotest: `team_gigant*`; `mutant_gigant` = switch off.
  Known issues: `docs\notes.md` "State detail", end of "Two-NPC giant drag".

#### Expand's verdict on the pour in game (2026-12-31): "Why so far away from the corpse?"
- Verified in the clip: the test placed the player 0.36 m from the hips, but the body lies about 0.5 m away in the first play and about 0.9 m in the slow one (reckoned from its place on the screen). So the fuel ran into the grass. Inference: the engine pushes the player off the body after `set_actor_position`. `pov_pour` now logs the real distance (`DATA placed`, `DATA pouring`); not played yet.
- Run 20261231-020021 (`Claude Test`) never reached the save: `owc_scope_groups.script` (GAMMA Overhaul for Attachable Tacticoolness) stops the game with `wpn_svd_cyclops: scope_status must be 2`. That weapon comes from the Brotherhood patch, which was not loaded in the last good run (014357). Not our mod.

#### Match motion: Animated Campfire Ignition 2.1
- Hands `hand_ignit` (106 frames, 3.5 s) and box `itm_ignit` on section `tch_matches_fire_start_hud_anm`, `anm_show`; that mod plays it at `hud_fov 0.6` with a camera motion, one sound and a script light. Box out, match out, strike at 2.7 s, flame at 2.9 s, the burning match falls at 3.2-3.3 s: it fits a body as it is. Preview: `external\out\pov\match.py`, `reports\cdr_pov_match_look_test.mp4`.
- Expand 2026-12-31: has permission, the files go into Corpse Dragging with credit. Copied with own names (inside the files too, same length), so both mods can be installed: `cdr_hud_hands_match.omf` (motion `cdr_hmatch`), `cdr_hud_match.ogf`, `textures\cdr\cdr_matchbox.dds`, `cdr_match_flame1.seq` + `match_flame\`, `sounds\cdr\cdr_match_hand.ogg`, `anims\camera_effects\cdr\cdr_match.anm`; section `cdr_hud_match`. The author's name for the credit is still missing (not in the archive). Test scenario `pov_match`; not played yet.
- Item models: the engine puts the model's root bone on the item's own place; in Blender set the root bone's pose to `MATRIX_BONE` before judging the grip.

#### Distance solved, match seen in game (2026-12-31, open game, runs 20261231-021841 and -022140)
- Measured: plain `set_actor_position(pos)` leaves the player 0.10 to 0.66 m from the hips and lets them slide to 0.42-0.72 m. `set_actor_position(pos, true, false)` (no collision correction) with the feet on the ground: 0.34 m in every sample. The fuel lands on the body.
- `pov_match` with our own copy: 3535 ms, hands, box and match sit right at the player's own hands view (0.58), no `hud_fov` change needed.
- Slow play beside the original (run -022336): same pictures; the flame shows, but only for about 0.2 s at normal speed, then the match falls unlit. Open: keep a flame on it until it lands.
- Still to do: a normal launch (these were open games).

#### Wet fuel on body and ground (Expand 2026-12-31: "Body and ground", the body's part is lost when it is dragged)
- `cdr_ground.ps` already finds the real surface behind each pixel (position picture); bodies are left clean only by its `bones` branch. A second shader of that kind (`cdr_wet`) can darken body and ground alike and add a sheen from the surface's normal. Its blend multiplies the picture by 0 to 2, so the sheen can at most double the brightness (inference: enough outdoors, weak in the dark).
- Built: `tools\cdr_wet_patch.py` -> `cdr_wet` (darkens) and `cdr_wet_gloss` (adds gloss: the wall mark pass writes to the colour picture, whose alpha is the gloss). Each is one square that faces the camera; the patch grows with the particle's alpha. Compiled outside the game with `d3dcompiler_47.dll`.
- Open games 20261231-023621, -024027, -024518: works on ground, grass and body. Placed at the hips it was lost when a looter changed the body's clothes (it falls anew), so it goes where the stream lands. The first strengths (dark 0.5, even gloss 0.45) cancelled each other on clothes; then gloss only in glints was tried.
- Gloss compared live (open game 20261231-152158, noon shade, evening, lamp): glints look like camouflage spots in the shade; even gloss looks wet as soon as the darkening is strong enough (applied twice); 0.96 looks like plastic. Now dark twice and even gloss 0.60, seen in open game 20261231-152839: soaked look on clothes, darker ground. FPS with and without the patch, 6 times 3 s each: 102.9 and 105.7, difference within the spread of the samples. Expand has not judged it yet.
- Match flame `cdr_match_hand`: needs `particles\alpha_add` (the picture's colour fills the whole square); its path follows the match to the end (seen, run -152158). Rate 40 flickered, 150 at 0.05 s left a trail of up to four flames; now 300 at 0.025 s, **not seen in game yet**.
- The patch lies in the world: it does not follow a soaked body that is dragged away.
- Other way: `set_shader` on the body with its own texture (as the charred skin does): follows the body, but wets whole parts evenly and must suit every outfit's shader.

## Cigarette animations to be remade (Expand, 2026-12-31; built for 2.1.0-test6)

Expand, after the clip of 2.1.0-test5: "Nah, we need to remake those cigarette animations". What is wrong (Expand, same day): "Cigarette is throwed to the side instead of the body in front". So the throw at the end is to be remade: the cigarette flies forward to the body.

What test5 shows: FDDA Redone's hand flicks the cigarette, which flies off to the left; our ember flies from the hand to the body at the same time. So two things leave the hand in two directions.

| What | Verified 2026-12-31 |
|---|---|
| Short smoke | hands `asnen_cigarette` (593 frames), cigarette `cigarette` in `cigar1.omf`; leaves the fingers at about frame 575 |
| Long smoke (Shift or "enjoy") | hands `hands_asnen_cigarette_long` (1343), cigarette `cigarette_long` (1344); leaves at about frame 1317 |
| Speed | both played at 2 (60 frames a second): 9.9 s and 22.4 s |
| Files | FDDA Redone (`447-`): `zzzzzzzzzzzzzzz_anens_cig.omf` (hands), `wpn_eat\injectors\cigar1.omf` (cigarette, bone 1 = `cig_body` moves); older copies in "Asnen's and Grok's Better Cigarettes Animations" |
| Who plays it | FDDA Redone, `liz_fdda_redone_consumables` through `lam2`; Corpse Dragging only reads its time (`cdr_player` `flick_time`) |

Open, for the brief:
- Only next to a soaked body (my recommendation) or always? Always would change FDDA Redone's animation for every smoke, not a thing Corpse Dragging does today.
- Changing a file of FDDA Redone or Asnen's animations: the authors' permission and credit, as for Animated Campfire Ignition; a replaced file also conflicts with those mods. An own motion for the throw, played after or in place of the end of theirs, avoids both.
- The ember effect: keep it as the glowing tip of the flying cigarette (my recommendation; the match does the same since test4) or drop it?
- Without FDDA Redone there is no cigarette in the hand: the ember alone, as now?

**Built for 2.1.0-test6 (Expand 2026-12-31):** the new throw only next to a soaked body, other smokes keep the side flick; the flight worked out for each body; the switch of cigarettes hidden below the picture (Expand's idea).
- 0.82 s before the end of FDDA Redone's motion `cdr_player` plays section `cdr_hud_cig` over it (0.567 s, so `lam2` ends as always and the weapon comes up no later). Nothing of FDDA Redone is patched or copied.
- Why 0.82: after the last puff its hand goes down to the lower edge; its cigarette is out of the picture from about 0.85 to 0.8 s before the end (short and long smoke, measured in Blender). Tried first: 0.55 s with our cigarette taking over in the fingers. In game (run 20261231-191803) it floated above the hand: the engine blends the bone `lead_gun` otherwise than the preview.
- Hand `cdr_hcig`: frames 82-98 of our match throw (Animated Campfire Ignition 2.1, permission given), accrue 8 = 0.125 s from pose to pose. Its item is `cdr_cig_none.ogf`, too small to be seen: without an item FDDA Redone's would stay.
- Cigarette `cdr_cig.ogf`: own model, 4 cm, what is left of FDDA Redone's at the end.
- From 0.167 s on it flies through the world (`level.add_attachment`, moved per frame) from below the lower edge of the hands' view: `HAND`, divided by `world_scale()`, so it is seen at the same place. Way and speed as the ember's, 6 m/s and an arc; it turns over 620 degrees a second; the ember sits on the lit end.
- Tools: `tools\cdr_build_cig.py` (`clip`, `long`, `export`), `cdr_cig_preview.py`, `cdr_cig_texture.py`.

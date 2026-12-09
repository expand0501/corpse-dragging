# Corpse Dragging - history

## Grip decision 2026-12-10 (working copy after 0.2.5, unreleased)

Profile Claude Test, Quark, live link. Runs 20261210-021125 and 021837 (`drag_face_s10` x2): 4/4 PASS, no Lua errors.
- Held part: the chest (`bip01_spine1`), pull point 0.35 m above the dragger's feet, 0.6 m in front of its facing (it walks backward looking at the body); the old point was behind the path direction and put the body to the side of the NPC (inference, Expand's clip). Pull point filtered with a 150 ms time constant (takes the step bob out). Expand (clip 02.13.48): jitter much better, body lies with legs trailing, 'works'; side offset was still too large before the facing-based point; after it 'fine for now' (not re-judged in detail).
- Debug jitter metric (log): 1.2-2.0 m/s per frame before the filter, peak 0.9 after; it does not match what Expand sees.
- Earlier grips (legs: leg jitters; forearms: hands jitter; 0.8 m pull point with the chest: body sat up) are dropped.
- Two launches died at load (log frozen ~676 KB) with Blender open; a later launch with Blender small loaded fine (cause unverified).
- Open: 0.2.6 checks (`mutant,interrupt,ground,open_window,wait_loot`, use-key dialog with a dragger), then bump/build. Next session: NPC arm animation (`cdr_drag.omf`).

## Drag pose on cr_walk_back_0 + autotest 2026-12-10 (working copy after 0.2.5, unreleased)

- New `cdr_drag.omf`, motion `cdr_drag_walk_0` = `cr_walk_back_0` (55 frames, leg keys kept), both arms aimed straight, forward and 45 degrees down by assigning pose-bone matrices (`externaluild_drag.py`, key `aim` in `drag_pose.json`), then held constant; hands/fingers/clavicles from `jup_b217_guide_stand`. Lessons: bone Y is NOT the limb direction in this rig (aim the vector bone head -> child head); the motion is yawed ~33 degrees in armature space, so forward = perpendicular of the hip line (r_thigh - l_thigh), not foot -> toe. Previews (side/back) look natural, no twisted torso or head. `verify_omf.py`: 55 frames, 282 curves. Expand has not seen it in game.
- Autotest `drag_face_anim` (MCM animation true, strength default): run 20261210-022415, profile Claude Test, save claude_test, Quark: PASS 8/8 (grabbed 40.8 s, dropped 64.1 s after the kill, body left camp), no Lua errors of ours. BUT the facing numbers are NOT what animation-off gave (verified from the FACE lines): speed 0.5 m/s (was 0.95), body_vs_move ~0 for most of the drag (NPC body faces its walking direction, i.e. legs play the backward cycle while the body moves forward; was 180), body_vs_corpse swinging -180..180, head_yaw -51..50 (within 80). So with a script animation playing, the engine's backward-facing state (sneak_no_wpn + look_position) is lost: cause unknown (inference: script animation replaces the legs/body orientation logic; `use_movement_controller` true froze the NPC earlier). Not fixed, 0.2.6 not bumped.
- Expand's clip of run 022415 (02.26.39): NPC body parts twisted at very unnatural angles relative to each other: the full-body script motion fights the engine facing (verified in the clip, see FACE numbers). His rule: only a small change to the existing animation (hands a little forward and down), nothing else. Engine facts (source `xray-monolith`, verified by reading): a script animation (`add_animation`) replaces torso, legs and global layers; only the head layer stays engine-driven (`m_script_bone_part_mask` = all parts except the head part, not settable from Lua), so a script animation cannot be limited to the arms. The animation-off look he accepted is the engine's own legs+torso layers; a small arm change to it would need the engine's own motion names (unknown which: log needed) overridden through `modded_stalker_animations` (whether a same-named motion there wins over the vanilla one is unknown, `SkeletonAnimated.cpp` just loads extra .omf into further slots).
- Next ideas: check in a clip whether it looks like moonwalking; try animation only for the arms (torso-only motion layer over the engine legs), or play the animation with movement controller and a different movement mode; decide the MCM `animation` default (consider off until facing is solved).

## Autotest 2026-12-10 (animation, working copy after 0.2.5, unreleased)

Profile Claude Test, save claude_test, engine Quark, build = live link to `src\gamedata`. Automatic runs only; not tested by Expand.
Expand's gameplay clips (2026-12-10 00:05, 00:19) found the 0.2.5 animation wrong:
- Legs and torso 180 degrees apart: base motion `norm_walk_back_0` was a backward walk (inference). Now `cr_walk_fwd_0` (forward crouch walk), arms from vanilla `jup_b217_guide_stand` (hands low in front). Hands behind the NPC gripping the body were tried (numeric joint search) and dropped: no usable result.
- NPC walked in place: `add_animation(ANIM, true, true)` (movement controller on) froze it, dragger speed 0.00 after the grab (verified by log). Now `add_animation(ANIM, true, false)`.
- Two earlier runs (000247, 001730) ended because Expand closed the game after recording (not a mod fault).
- Run 20261210-002959: basics PASS 10, drag PASS 8 (grabbed 5.1 s, dropped 14.1 s after the kill), disabled PASS 1, drag_walker FAIL 0: `lost the drag ... another action took over (phase approach)`, takeover state `meet=true`. Classified as inference: the walker dragger met the player while approaching (other scheme, before any animation plays); the mod restarted `goes to body` at once. Passed in 20261209-224553; not repeated since. No Lua errors of ours.
- Repeat of `drag_walker` (same build): run 20261210-003857 animation ON 0/3 (one `time limit` at 60 s without arriving, two `lost the drag ... phase drag`, `meet=true`); run 20261210-004434 animation OFF (new runner scenario `drag_walker_noanim`) 1/3 PASS, two `lost the drag ... phase drag`, `meet=true`. Verified: the `meet` takeover (vanilla greeting scheme preempts the drag when the walker dragger nears the player) happens with the animation off, so it is not caused by the animation; it is the "walker lost its drag" open item and was never fixed, the earlier PASS was luck. Unknown: the single `time limit` failure (animation on, n=1).
- **Fix (Expand chose "block meet", 2026-12-10):** `cdr_scheme.configure_actions`: dropped our `meet = false` precondition and added the vanilla meet action (`xr_actions_id.stohe_meet_base + 1`) to the actions that yield to a running drag. Verified: run 20261210-005059, `drag_walker` x4 PASS 4/4 (8 checks each, grabbed and dropped, no `takeover state`, no Lua errors of ours). Not checked: talking to the dragger with the use key while it drags.
- Runner fix: `mcm_tree` expected 6 options, now 7 (test bug).
- Untested: look of the final pose in game (Expand to judge), other stalker models, mutant/interrupt/ground/open_window/wait_loot with the new motion.

## Autotest 2026-12-09 (suite `cdr`, tools\autotest\suites\cdr.md)

Profile Claude Test, save claude_test, engine Quark, build = live link to `src\gamedata` (0.2.3 plus uncommitted fixes below).
Not tested by Expand; automatic run only.

Findings:
- **Bug, fixed in the working copy (needs 0.2.4):** `level.pick_material` takes 4 arguments; `is_road` passed 3. Every
  drop-point check failed inside the evaluator ("evaluator [eval_corpse_dragging] returns value with not a bool type!",
  hundreds of lines) and no drag could start. Fix: pass `nil` as 4th argument. Verified: after it, drags start and finish.
  0.2.3 as built in `dist\current` still has the bug.
- **Bug, fixed in the working copy:** `[CDR]` log lines were mangled (`(%d)` literal): the engine `printf` fills only the
  first `%s`. `cdr_settings.warn/log` now format with `string.format` first.
- Ground material: the only name seen on the test spot is `materials\earth`. `ROAD_WORDS` is still a guess; real
  road/pavement names need a play session on a paved camp (collect the `[CDR] ground material` lines).
- Verified by autotest (real idle stalker as dragger, fake camp centred on the victim, radius 8 m): drag start after the 5 s
  settle, grab, drop 18 m from the camp centre; dog body dragged without inventory error; loot window opened during the
  drag drops the body with the `[CDR] ... gave up ... player opened the body` line; delay (25 s) and loot-window wait
  respected; `enabled=false` does nothing.
- **Drag loss traced and fixed in the working copy (verified by trace + autotest `drag_walker`):** a real `walker` stalker lost the
  action right after `goes to body`. Trace: `corpse_exist` was true (the body still has loot) and the running action was
  id 142 = `xr_actions_id.corpse_exist` (vanilla looting, `xr_corpse_detection`): our action required `corpse_exist = false`,
  so the planner switched to looting. Fix: that precondition removed, action weight 0.1. The same looting explains the
  `loot_stays` differences (NPCs loot the body; the mod never touches inventories).
- **Walker NPC never walked (verified by trace):** movement type stayed `stand` for 60 s with our action active. Fix:
  `state_mgr.set_state(npc, "walk_noweap")` is re-sent every second during the approach (it was only sent once).
- After the fixes: all 9 scenarios PASS in the full run 20261209-224553 except `wait_loot` (see below); `drag_walker` (stalker 47880,
  scheme walker) completed start, grab, drop 12 m out, loot unchanged. A takeover once happened ~9 s into a drag before the
  state refresh (cause not captured); debug mode now logs `takeover state:` with the evaluators at that moment.
- `wait_loot`: in 3 repeats 1 PASS (started 25.4 s after the kill), 2 UNCLEAR (body looted empty by vanilla looting at 21-22 s, and an
  empty body goes after the 5 s settle: not a mod fault). The runner reports UNCLEAR for that case.
Untested: real camp (`props.base` / campfire), fully paved camp fallback, off_road=false ordering, combat interruption,
simultaneous drags, the look of the drag.

### Engine facing test 2026-12-10 (run 20261210-011513, profile `Claude Test`, save `claude_test`, Quark)
Scenario `drag_face` (animation off, drag state `sneak_no_wpn` + `look_position` = body): 8/8 PASS, no Lua errors from us.
- Steady drag (11 s, speed 0.95 m/s): body heading vs movement direction 180 degrees (walks backward), vs direction to the corpse 17-39 degrees, head yaw -46..-57 (limit 80). Verified from log numbers.
- Logged `mental_state`=0 and `body_state`=0 during the drag, i.e. not danger/crouch as set: the state may not be applied, so what makes the body face the corpse is unknown (inference). Whether the legs play a backward cycle or the forward cycle slides backward: not judged, needs Expand's clip.
- Squad/other-NPC reaction to the danger state: not observed or checked in this run (unknown).

### Corpse jiggle experiments 2026-12-10 (Quark, profile `Claude Test`, `drag_face*`)
Expand's clips: the facing works, the corpse jiggles badly. Debug log `[CDR] pull:` (mean per-frame change of the held part's velocity) stayed 4-6 m/s per frame (peaks 10) in every variant:
- damping 12 -> 20: no improvement (run 012418: 2.5-8.5; 012732 with lift 0.8 m + limb damping: 4-10).
- strength 0.5: body snagged and the drag was abandoned; 1.0: ~6; 2.0: 4-10. Jitter does not follow strength, so it is not the spring overshooting (inference).
- upward force 7.5 m/s2 on every part: no change (~5); that run's `loot_stays` FAIL (14 -> 1 items) is another NPC looting the body, cause not traced (unknown).
All experiments reverted; only the debug metric stays. Open: source of the jiggle unknown (ground contact, joint limits, NPC collision, a mod touching the shell?); get_linear_vel jitter may also be partly measurement noise. The drag state `sneak_no_wpn` stays (works).

Run 20261210-014002 (damping 20, pull point 0.8 m / trail 0.6 m, limb damping 3, forearm held by position match): `drag_face_s10` (strength 1.0) PASS 8/8; `drag_face` (2.0) 7/8, `loot_stays` FAIL = item count 10 at grab, 18 after (it went UP: another script adds or the counter is unreliable; mod never touches inventories; earlier 14 -> 1 case is the same class; cause unknown). Expand's clip of the strength 1.0 run in the sweep (013021): whole body drags normally, only the held leg jitters, body too far from the NPC -> fixed by holding a forearm and trail 0.6 (his verdict on this build pending). `[CDR] pull` jitter metric stays 3-7 and does not match what he sees: judge by clips. Approach-phase takeover (`another action took over`) hit 3 of ~9 launches, cause not captured.

Expand 2026-12-10: strength 1.0 jittered less than 2.0 (run 014002) -> MCM default strength 1.0 (autotest `defaults_unchanged` updated). Camp NPCs were looting the original body spot while it was dragged (vanilla `xr_corpse_detection` goes to a stored vertex and loots the corpse remotely; `death_manager.create_release_item` also adds items): the drag now sets the vanilla flag `db.storage[body].corpse_already_selected` for its duration (cleared in `end_job`), and `cdr_bodies.check_body` skips bodies another NPC has selected. Run 014638 `drag_face_s10` x2 PASS; the looter case itself is not automated (needs Expand's check in play).

Run 020037 (both forearms held, share of force, strength 1.0): `drag_face_s10` x2 PASS 8/8, no script errors, log `holding 2 part(s): forearms`. Expand's request 2026-12-10: pull by both forearms (done, his clips to judge the jitter) and the NPC extends both hands forward and down towards the corpse (NOT done: needs the animation rebuilt on `cr_walk_back_0` with aimed arm bones; plan below).

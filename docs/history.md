# Corpse Dragging - history

## Mutant types with animation off 2026-12-10 (working copy after 0.2.5, unreleased)

Profile Claude Test, save claude_test, Quark, live link. Automatic run 20261210-033924 (`mutant_boar`, `mutant_flesh`, `mutant_bloodsucker`, new fixed-victim scenarios; `mutant_dog` also added): PASS 3/3, no Lua errors of ours (the 2 distinct Lua errors / 3 FATAL blocks in the log are base GAMMA's, e.g. `dotmarks_on_before_secondary_action`). Not tested by Expand.
- Verified: the earlier "mutant dragger walks forward, speed 0.5" was a TEST ARTIFACT. Expand's saved MCM had `corpse_dragging/animation = true` and the `mutant*` scenarios do not override it, so the script animation was on (same FACE numbers as run 022415: speed 0.5, body_vs_move ~0). His clips of run 032749 (03.29-03.32) showed the standing twisted-torso dragger for that reason. With `animation = false` in his MCM: speed 0.95-0.97, body_vs_move 171-180 for boar, flesh and bloodsucker, i.e. the engine backward walk as with stalker bodies.
- Verified: all three skeletons have `bip01_spine1`: log `pull: holding 1 part(s): the chest of 13 / 11 / 13 elements`.
- Test bug to fix: the `mutant*` scenarios (and others without an `animation` entry) depend on the saved MCM value; pin `animation=false` in the runner's SCM table.
- Unknown: the two intermittent `mutant` failures (runs 024345, 025921) were measured with the same saved value (animation on?) and are not yet explained; the earlier `body_vs_move ~0` fix in `cdr_pull.update` (pull point behind the NPC when it walks forward) stays valid for the animation-on case.
- Untested: dog victim since the MCM change; repeats of the intermittents; looks of the three runs (Expand's clips).

## Mutant drag: body run over by the NPC 2026-12-10 (working copy after 0.2.5, unreleased)

Profile Claude Test, save claude_test, Quark, live link.
- Expand's clip (02.37.46): the dragged dog hung at the dragger's legs, overlapping them. First guess (dog shorter than a stalker, longer pull distance 0.9 m) was wrong: logged reach 0.75 m dog vs 0.62 m stalker, and trail 0.6 / 0.9 gave the same picture.
- Verified by the new `FACE` lines in `mutant` plus the `pull: chest in the NPC frame` log: the mutant dragger walks FORWARD (`body_vs_move` ~0, faces away from the corpse, speed 0.5 m/s), the stalker dragger walks backward facing the body (`body_vs_move` 180, speed 0.95). The pull point was placed in front of the NPC's facing, i.e. on the forward path: the NPC ran over the dog (chest 0.15-0.45 m ahead, body root 0.1-0.4 m behind the NPC's feet). Why the mutant case walks forward is unknown.
- Fix `cdr_pull.update`: the pull point goes in front of the facing only when the facing is against the path (dot < 0); otherwise it goes behind the NPC along the path. Run 20261210-031635 (`mutant`, PASS 2/2): chest ~1.0 m and root 1.5-1.65 m behind the NPC, side offset 0-0.4 m; screenshots taken live during the drag show the dog trailing on the ground clear of the legs. Stalker regression check: run 20261210-032048 (`drag_face_s10`, PASS 8/8): `body_vs_corpse` ~0, `body_vs_move` 180, speed 0.9 m/s, chest 1.4 m ahead, same as before.
- Mutants also get force x0.5 and limb damping 8 (`MUTANT_FORCE`, `MUTANT_LIMB_DAMPING`): the dog's chest ran 1.4-3.4 m/s with jitter 3-5 m/s per frame at full force, 0.5-1.0 m/s and 2.1-2.8 after. Not tested separately from the direction fix: unknown whether they are still needed.
- Mutant failures seen on the way (2 of 7 runs, causes not traced, no Lua error of ours): `interrupted (enemy, danger, wound or surge)` (run 024345) and `time limit` with a second dragger that never grabbed (run 025921). UNCLEAR.
- Debug logging added: `pull: chest in the NPC frame ...` (chest and body root relative to the NPC), runner `mutant` writes `FACE` lines (shared `face_sample`). Expand has not seen the final look.
- Computer use: the game is granted under the name `AnomalyDX11AVX.exe` only while the process runs (tier full); request it ~1 min after launch, the drag starts ~2.5 min after launch.

## Grip decision 2026-12-10 (working copy after 0.2.5, unreleased)

Profile Claude Test, Quark, live link. Runs 20261210-021125 and 021837 (`drag_face_s10` x2): 4/4 PASS, no Lua errors.
- Held part: the chest (`bip01_spine1`), pull point 0.35 m above the dragger's feet, 0.6 m in front of its facing (it walks backward looking at the body); the old point was behind the path direction and put the body to the side of the NPC (inference, Expand's clip). Pull point filtered with a 150 ms time constant (takes the step bob out). Expand (clip 02.13.48): jitter much better, body lies with legs trailing, 'works'; side offset was still too large before the facing-based point; after it 'fine for now' (not re-judged in detail).
- Debug jitter metric (log): 1.2-2.0 m/s per frame before the filter, peak 0.9 after; it does not match what Expand sees.
- Earlier grips (legs: leg jitters; forearms: hands jitter; 0.8 m pull point with the chest: body sat up) are dropped.
- Two launches died at load (log frozen ~676 KB) with Blender open; a later launch with Blender small loaded fine (cause unverified).
- Open: 0.2.6 checks (`mutant,interrupt,ground,open_window,wait_loot`, use-key dialog with a dragger), then bump/build. Next session: NPC arm animation (`cdr_drag.omf`).

## 0.2.6 checks 2026-12-10 (working copy after 0.2.5, unreleased)

Profile Claude Test, save claude_test, Quark, live link. Run 20261210-023537 (`mutant,interrupt,ground,open_window,wait_loot`): all 5 PASS (2/2/3/3/2 checks). The 5 engine FATAL blocks in the log are base GAMMA's (`dotmarks_on_before_secondary_action doesn't exist`, verified by triage); no Lua error from a `cdr_*` script (only the load lines match). Automatic run only; not tested by Expand. Untested: use-key dialog with a dragger (needs Expand in play).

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

## Mutant pull force 1.0 tried 2026-12-10 (run 20261210-034737, profile `Claude Test`, save `claude_test`)
- Change under test: `MUTANT_FORCE` 0.5 -> 1.0 (animation option already removed). Launch stopped by Expand after `mutant_boar` (PASS 2/2) and the start of `mutant_flesh`; `mutant_bloodsucker` not run.
- Expand's verdict from two clips (03.49.51, 03.51.44): too much jitter. Verified from the log: chest speed 8-12 m/s, jitter 4.3-8.6 m/s per frame, held part up to 2.3 m from the anchor, chest at times 1.4 m behind the NPC.
- Result: `MUTANT_FORCE` back to 0.5. Verified: force 1.0 does not fix the distance. Open: the mutant hangs 1.3-1.6 m (chest) from the dragger at force 0.5. Inference (untested): shorten the mutant pull point (`TRAIL` 0.6) or scale it by the chest-to-root distance; `mutant_dog` x10 for the intermittent `mutant` failures not run.
## Mutant pull point 0.3 m, run 20261210-035658 (profile `Claude Test`, save `claude_test`, working copy after 0.2.5)
- Change: `MUTANT_TRAIL = 0.3` (mutants only; stalkers keep `TRAIL` 0.6), `MUTANT_FORCE` 0.5, limb damping 8. First launch 20261210-035348 crashed on the first drag frame: my edit dropped the `local SMOOTH_MS` line (Lua error `cdr_pull.script:110`, global `SMOOTH_MS` nil); fixed, `mod-check` does not catch undefined globals.
- Result: `mutant_boar`, `mutant_flesh`, `mutant_bloodsucker` PASS 3/3 (2 checks each). Speed 0.95-0.96, body_vs_move about 180 (backward walk). Verified from the `[CDR] pull` lines: steady-state chest 1.0-1.2 m in front of the NPC (before: 1.3-1.6, run 033924), body root about 2.0-2.2 m (before: 2.1-2.5). Held part 0.55-0.6 m from the anchor while walking. Jitter metric in the log: boar and bloodsucker 0.1-1.4 m/s per frame, flesh 2.5-5.7 m/s (not compared with the 0.5 force / 0.6 m run, unknown).
- Open: Expand has not judged the look (no clips of this run). The root stays about 2 m away; a bigger body has a longer chest-to-root offset, so shortening `MUTANT_TRAIL` further moves only the chest. `mutant_dog` x10 for the intermittent `mutant` failures still not run.

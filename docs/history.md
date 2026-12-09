# Corpse Dragging - history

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

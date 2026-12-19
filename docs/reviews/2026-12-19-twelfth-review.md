# Twelfth code review 2026-12-19 (whole mod, version 1.1.1)

Mod: Corpse Dragging 1.1.1, commit 5ea22ac, clean working copy. Date: 2026-12-19. MO2 profiles looked up in the index: `Claude Test` (active) and `G.A.M.M.A`.
Read in full: `cdr_bodies`, `cdr_burn`, `cdr_carry`, `cdr_fuel`, `cdr_mcm`, `cdr_route`, `cdr_settings`, `cdr_toss`, `cdr_warm`, `mod_system_cdr_fire.ltx`, the English readme. `cdr_scheme`: all but lines
640-760 (turn of the giant). `cdr_pull`: ownership and start / stop only. No game launch, no mod code changed.
Status: findings 1-3 and both nits fixed offline (unit tests `review 12-1`..`12-3`, not seen in game). "Reproduced" = an offline probe with the fake worlds of `tests\unit` (not added to the tests).

The fixes of the eleventh review are in the code. Findings 1 and 2 concern burning only (new in 1.1.0); finding 1 comes from the bystander check added for the eleventh review.

## Findings

1. **NPCs that warm their hands keep a body thrown onto their fire from burning** (medium; reproduced offline, not seen in game; default settings).
   - Trigger: a body is thrown or tossed onto a fire, or dropped near it, while NPCs warm their hands there, and it lands a little towards one of them.
   - Cause: [spread](../../src/gamedata/scripts/cdr_burn.script#L461) does not light a body while a living stalker is within fire radius + 1 m of **the body** (2.5 m). The warming places are about
     2.9 m from the fire's **centre** ([RING](../../src/gamedata/scripts/cdr_warm.script#L9)), the host may stay from 2.5 m on. An NPC at 2.9 m blocks every body that lies more than 0.4 m off the centre on its side.
   - Reproduced: NPC 2.9 m from the centre. Body 0.6 m off the centre towards it: not lit in 50 s. Body in the centre, or 0.6 m off on the far side: lit after 5 s.
   - Consequence: the body lies in the flames unburned until the NPC leaves (20-90 s) or the fire is out; only then does it burn. `cdr_warm` already makes an NPC leave when it stands at the
     edge of a new fire (`EDGE`, 0.1 m), so the wait is not needed for NPCs standing outside the new fire.
   - Fix: in `bystander`, an NPC with a place at a fire (`cdr_warm`) counts only within the fire radius + `EDGE`, not + 1 m. Sitting, sleeping and trading NPCs stay protected as now.
   - Check: unit test with the numbers above; in game a second body thrown while two NPCs warm their hands.

2. **A body can turn to ash while the player is still searching it** (low to medium, rare; only with a non-default option of FDDA Redone; crash = inference).
   - FDDA Redone (wins in both profiles) plays a search animation before the loot window. Its option "random search time" (off by default) allows up to 20 s.
   - Cause: [is_open](../../src/gamedata/scripts/cdr_bodies.script#L262) says "open" for 3 s after the use key, then "not open" until the window really shows (reproduced: true at 2.9 s, false at 3.1 s and 8 s).
     [tick](../../src/gamedata/scripts/cdr_burn.script#L484) asks only `is_open` before it releases the body.
   - FDDA takes the body's game object when its waiting phase starts and hands it to the loot window at the end without looking again (`liz_fdda_redone_body_search.script`, `a_on_enter_anon_1`, `a_on_execute_anon_1`; verified).
     If the body is released in between, the window gets a destroyed object. The engine then works with a null object (`script_game_object.cpp`, `object()`): a crash is possible, not proven.
   - The sixth review's finding 4 is the same gap for drags; there only the drag started too early. Releasing the object is new in 1.1.0.
   - Fix: before the release, also hold the body while it is the last one used and `OPEN_LATE_MS` (25 s) is not over and no window has been closed since. It then burns at most 25 s longer. Dragging keeps its 3 s.
   - Check: unit test for the hold. In game: that option at 20 s, use a burning body about 8 s before its end. No crash in one run would not prove much: the timing has to hit.

3. **A small body whose carrier is interrupted just before the fling stays unburned at the fire** (low; reproduced offline).
   - Trigger: combat, danger or the player's use key in phase `fling` before the release (at most about 3.4 s), or in `putdown` at the fire.
   - Cause: [end_job](../../src/gamedata/scripts/cdr_scheme.script#L450) gives the body to the fire beside it (`let_go`) for `toss`, `heave` and `burn`, not for these two phases.
     Reproduced for `fling`: the job ends, nothing is thrown, `let_go` is not asked, and a free NPC does not take the body 200 s later (it lies outside the camp). `putdown`: code reading.
   - Consequence: a rat or tushkano lies beside the fire for good (unless it is within the merge radius when a fire starts). The changelog promises that an interrupted throw leaves the body to the fire.
   - Fix: `unburned = true` also for `fling` and `putdown` when `job.throw` is set, `job.drop_i == 1` and `job.flung` is not set.
   - Check: unit test, combat 0.5 s into the fling: `let_go` is asked.

## Nits

- `tools\__pycache__\*.pyc` (2 files) are still in git and `.gitignore` has no line for them (open since the ninth review).
- `CLAUDE.md` is out of date: heading "State (1.0.0 stable)", "Burning (1.1.0, uncommitted)", and the table row "Loot: stays on the body" (with burning on it is gone with the body). 12.9 KB, above the 12 KB warning.

## Checked without a finding

- Death of a dragger: the engine keeps updating the planner of a dead stalker (`ai_stalker.cpp`, `Think`), so the action is finalized and claims are released (inference from the code).
- Claims, calls, teams, tosses, places at a fire and frame callbacks over interruption, going offline, switch off and level change.
- Tables changed while they are walked; save data and its version; fires on another level; ids used again by another object.
- Carry, toss and way search: guards, removal during the frame loop, limits per frame.
- Nothing replaced or patched: no other mod in `Claude Test` ships a `cdr_*` file, so no check against `gamma-dev2` was needed beyond that.
- `tools\mod-check.ps1`: 0 errors, 3 warnings (upvalues 55 / 51 / 55 of 60). `tools\lua-test.ps1`: 3 files, 0 failed; none covers the findings above.

## Not covered

Anything in game; the per-frame tuning of `cdr_pull`; `cdr_scheme` 640-760; Python tools, models, motions, textures; the Russian texts; the built ZIP.

## Recommended order

1 first (default settings, the normal scene at a fire), then 2 and 3, each with a unit test, as 1.1.2. Then one autotest launch together with the burning checks still open (`docs\test-list-1.1.0.md`).

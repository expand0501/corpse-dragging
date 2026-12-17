# Sixth code review 2026-12-17 (whole mod, commit 126d98a + the uncommitted fixes of the fourth and fifth review)

Source reading, static checks, configs and kept autotest logs; no launch, no mod code changed. All seven scripts read in full. Vanilla =
`reference\anomaly-1.5.3`, engine = `reference\repos\xray-monolith-baseline`. MO2 profiles checked through the index: `Claude Test` (active) and
`G.A.M.M.A`. Line numbers = working copy.
Status: Expand 2026-12-17: fix all. 1, 2, 4 and the time limit and Discord texts from 5 coded the same day; offline tests pass (`tests\unit\helpers_test.lua`), nothing
run in game. 1, all NPCs limited: bodies stay, readme line. 3: declined, guards may drag. Open: the version number, due with the next build. Line numbers below = before the fixes.

No crash, save or lost-item problem found. Findings 1, 3 and 4 are older than the uncommitted changes; 2 is older too, but the fifth review's timer fix adds
to it.

## Findings

1. **Zone-limited NPCs: no drag at all in several big bases, and one such NPC blocks the body for the whole camp** (medium to high; code and configs verified,
   effect in play is inference).
   - Cause: `drop_vertices` (`cdr_bodies` 499-532) keeps only points the NPC may enter (`npc:accessible`, the engine asks the NPC's zone limits). The points lie
     5-50 m beyond the camp radius. An NPC whose job has an `out_restr` zone may not go there, so it gets no point. Then `cdr_scheme` 878 calls `skip_failed`: the body is
     left alone by everybody for 120 s. After that the same nearest NPC is chosen again. Nothing is written to the log, not even with debug on.
   - Where: these bases give every general job the limit (`def_restr`, vanilla `gulag_general.script` 328 and following): Skadovsk
     (`zat_stalker_base_smart`), Yanov (`jup_a6`), the bunker by Yanov (`jup_b41`), the laundromat (`pri_a16`). The winning files in both profiles (G.A.M.M.A. NPC Spawns) and
     `dev2` have it. Single jobs with `out_restr` exist in other bases (swamps, Cordon, Yantar).
   - Consequence: where all jobs are limited, nobody drags anything. Where some are, a free NPC never gets the body while a limited one is nearer.
     Same kind of fault as finding 4 of the third review, which was fixed for the way to the body only.
   - The two-NPC drag: `team_join` (791-803) asks only the member that joins first, and gives up the body for 120 s as well. The other member's limits are never asked.
   - Not seen in tests: all 3043 kept `approach: path` lines have `out []`.
   - Unknown: the size of those zones. Inference: smaller than the drop ring, which is at least 55 m from the camp's middle (80 m by default).
   - Fix: with no drop point, `mark_no_way(body, this NPC)` instead of `skip_failed`, plus one debug line; another NPC is then called. For a team: points both may enter,
     and the NPC without any is kept off, not the body.
   - Decision for bases where every job is limited: leave it and say so in the readmes (recommended), or lift the limit during a drag
     (`remove_restrictions` / `add_restrictions`: engine-owned state, and the NPC keeps the wrong limits if it goes offline or is saved in mid-drag).
   - Check: two idle NPCs, the nearer one given an `out_restr` zone around the camp: the other one must take the body. Then one body in Yanov with debug on.
2. **An NPC on a `remark` job does not go back to its place** (low to medium; code verified, effect in play is inference).
   - `is_idle_helper` (`cdr_bodies` 231) refuses `camper` and `sleeper`, not `remark`. Such an NPC has dragged before (run 163727, `remark@dealer`, refused since then only as a trader).
   - Vanilla `xr_remark` has no path, and its `initialize` sets neither place nor state: it sets its pose once, when the section starts. After a drag the NPC stays at the
     drop point in the state the drag left (crouched) until its logic changes section.
   - The fifth review's fix (`act_cdr:initialize`, `cdr_scheme` 1112-1113) also drops the `remark` callback when the drag starts before the pose is reached. Its "animation ended"
     signal then never comes, and a section waiting for it stays stuck. `walker`, `patrol` leader and `animpoint` set themselves up again and are not affected.
   - `remark` is mostly used for scripted scenes and for guards threatening the player, so a drag also breaks into those.
   - Fix: refuse `remark` in the same line. Check: `is_idle_helper` is false for an NPC on such a section; it stays at its place with a body next to it.
3. **Guards leave posts the game tells them to keep** (low; verified, needs a decision). Vanilla marks jobs whose NPC must not walk off to bodies with
   `corpse_detection_enabled = false` (221 logic files, for example the Skadovsk, Yanov and Bar outpost guards and the outposts' machine gunners). The mod does not read it. So a
   gate guard or gunner can leave for minutes. The setting is already parsed per NPC (`db.storage[id].corpse_detection.corpse_detection_enabled`, a condition list).
   Options: respect it (guards stay; fewer helpers, in some bases perhaps none), or leave it and note the rule in `CLAUDE.md`. Recommended: leave it, unless guards walking off
   bothers you in play: many ordinary seats in Yanov carry the same mark, so it would cost most helpers there.
4. **A slow body search can lose the protection of an open loot window** (low; code verified, only with a non-default option). After the use key the mod waits 3 s for the
   window (`OPEN_GRACE_MS`, `cdr_bodies` 255). FDDA Redone (in both profiles) plays a search animation first. With its option "random search time" (off by default, up to 20 s) the
   window can come later. An NPC's check in between clears `open_id` (256), and `on_mode_changed` (557) then ignores the window: the body can be dragged
   away while it is open. Fix: keep the last used body's id and let mode 4 set `open_shown` for it, also after the grace time.
   Check: that option at 10 s, empty body, idle NPC beside it.
5. Small (verified):
   - The Discord descriptions still describe 0.3.0 (known, next release).
   - The working copy still says 0.3.0, which is already built: a new version number is due before the next ZIP.
   - A drag that hits its time limit inside the camp gets no 120 s rest (`cdr_scheme` 860, `failed` = false), unlike every other failed drag; the same body can be started again at once.

Order of work: 1, 2, 4, then the decisions in 1 and 3. After that one test launch for the fourth, fifth and sixth review together: nothing from them has run in game yet.

## Checked without a finding

- The uncommitted diff line by line: `send_to`, the dropped wait timer (walker, patrol leader, animpoint), `needs_team`, `may_work`, `has_loot`, quest item test, `IsStalker` test, `on_mutant_use`,
  switching the mod off in mid-drag.
- Campfire Expanded's `xr_walker.script` (wins in `Claude Test`): same `initialize` as vanilla, so the walker sets its timer again after a drag.
- `looted` with Hunting Kit Rework (wins in both profiles) and FDDA's skinning: the window is shown before the animation, so `is_mutant_open` works.
- State swap in `cdr_pull`, removal during the frame loops, carry servo, way search, claims, calls, teams, helper offline, pose, lift, turn, end paths.
- `tools\mod-check.ps1`: 0 errors, 3 warnings (upvalues: `carry_frame` 55, `act_cdr:execute` 55, `pull_frame` 51). CRLF; 59 text ids in both languages; defaults and MCM tree match.
- No engine, vanilla or GAMMA file replaced, no function patched.

## Not covered

Anything in game, the size of the zones in finding 1, animation files, dev tools and the runner, a ZIP (this state was never built), frame times, base GAMMA in play.

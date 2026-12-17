# Eighth code review 2026-12-17 (all uncommitted work after commit 126d98a)

Mod: Corpse Dragging, version 0.3.0 in the working copy (already built: the next build needs a new number). MO2 profiles checked
through the index: `Claude Test` (active) and `G.A.M.M.A`. Scope: the whole uncommitted diff of `cdr_bodies` and `cdr_scheme` (fixes of the
fourth to seventh review, the seventh review's own fixes not reviewed before), the vanilla code it touches, the MCM strings that changed,
`cdr_settings` and `cdr_mcm` in full. Vanilla = `reference\anomaly-1.5.3`; `state_mgr`, `xr_walker`, `utils_item.has_quest_item` are not
overridden in either profile nor in `gamma-dev2`. No launch.
Status: Expand 2026-12-17: fix both. Finding 1 and the `send_to` nit coded the same day (unversioned, after 0.3.0); unit tests 11 of 11 pass;
nothing run in game. Line numbers below = before the fixes.

No crash, save or lost-item problem found. The seventh review's fixes (`OPEN_LATE_MS`, the pair without common drop points) are correct.

## Findings

1. **Fixed (unversioned).** **A pair for the pseudogiant in which a member's model lacks the drag motion pulls by the chest only** (low; code path verified,
   how many GAMMA stalker models lack `stalker_animation.omf` is unknown).
   - Since today `needs_team` asks for two NPCs only with the drag animation on, because the feet are held by the hands of that motion
     ([cdr_bodies.script:145-151](../../src/gamedata/scripts/cdr_bodies.script#L145)). The same state also arises with the animation on: a
     member whose model has no `cdr_drag*` motion falls back to the backward walk in the drag phase
     ([cdr_scheme.script:1623-1631](../../src/gamedata/scripts/cdr_scheme.script#L1623); during the pose step it is only marked ready, 353).
     It then calls `steer` with `with_reach = false`, `target` returns no trusted hand without `dr.reach`
     ([cdr_pull.script:747](../../src/gamedata/scripts/cdr_pull.script#L747)), and the foot grip servo is skipped for that member (1009-1011).
   - Consequence (inference): that foot is not held; the giant goes lopsided or snags, the drag ends as failed, the body rests 120 s, and the
     same two nearest NPCs are called again. No crash.
   - Smallest fix: in the missing-motion branch, when `job.team` is set, end the team (`abort`, not failed) and `mark_no_way(body, this NPC)`
     so the next pair is formed without it. A single drag keeps today's fallback.
   - Check: unit test with a team member whose `add_animation` leaves `animation_count() == 0`: the team ends, that NPC is kept off the
     body, the body is not skipped. In game it needs a stalker model without the motion (none known): inconclusive without one.

## Nits

- **Fixed (unversioned)**, except the approach (1382): it sends through `send_to_nearest_accessible_vertex`, which `send_to` does not replace. Three "stand still" sends still bypass `send_to` and keep whatever path type the NPC has
  ([cdr_scheme.script:320](../../src/gamedata/scripts/cdr_scheme.script#L320), 1052, 1095), and `wait_at_foot` (258-261) and the approach
  (1382) repeat its path-type test by hand. The cause (the walker's wait timer) is now cleared in `act_cdr:initialize`, so this is
  consistency only: use `send_to` in all five.
- `CLAUDE.md` is 12.2 KB, above the ~10 KB target (just under the 12 KB `docs-check` warning).
- `tests\` is untracked: commit it with the fixes it covers.

## Checked without a finding

- `act_cdr:initialize` clearing `state_mgr.callback`: vanilla `state_manager:set_state` keeps the old callback when a state brings none,
  so a walker's `move_mgr:time_callback` could fire mid-drag. `action_walker_activity:initialize` calls `reset_scheme` → `move_mgr:reset`
  when the walker takes over again; `xr_animpoint` re-sets its `turn_end_func` on every reach (`position_riched`); `remark` and
  `sleeper` are no helpers. Nil-guarded.
- `utils_item.has_quest_item`: returns nil for non-stalkers (no `iterate_inventory` on a monster); placed after the loot wait, a body with a
  quest item is re-checked every 30 s.
- `has_loot` for mutants: `se_load_var(id, name, "looted")`; with `delay = 0` no wait. `on_mutant_use` restarts the wait only for tracked
  bodies.
- `needs_team` keeps a called team a team body after the setting changes; `pose_step` and the grab use the motion for a team regardless
  of the setting, consistent with that.
- `nearest_helpers` skips camp mutants (`IsStalker`); companion test now in `may_work`, so a recruit mid-drag ends the job.
- Mod switched off mid-drag: `end_job` stops pull and carry; a called team that never joined is dropped by `live_team` once the mod is on
  again.
- Drag or carry out of time = failed (120 s rest), approach out of time = `mark_no_way` only.
- `team_join` without common points: drop vertices are searched at most three times per pair formation; every NPC is asked at most once
  per 120 s (`NO_WAY_MS`).
- `on_unregister` clears `open_id`; `on_mode_changed` treats a mode-4 window more than 25 s after the use as another container.
- MCM strings EN/RU match the new rules (unskinned mutant wait, giant with the animation off).
- `tools\mod-check.ps1 corpse-dragging`: 0 errors, the 3 known upvalue warnings. `tools\lua-test.ps1 corpse-dragging`: 10 of 10 pass.

## Recommended order

Finding 1 (small, `cdr_scheme` only, one unit test), the `send_to` nit with it; then commit the fixes with `tests\`; then the planned
single test launch for reviews 4-8 and a new version number.

## Not covered

Anything in game; `cdr_pull`, `cdr_carry`, `cdr_route` beyond the lines named (unchanged since the sixth review read them in full);
which GAMMA stalker models lack the drag motion.

# Seventh code review 2026-12-17 (fixes of the sixth review, commit 126d98a + uncommitted work)

Version in the working copy: 0.3.0 (already built: the next build needs a new number). MO2 profiles: none needed (no finding depends on
another mod's file). Scope: the code the sixth review's fixes added or changed (`cdr_bodies` `is_open`, `drop_vertices`, `is_idle_helper`;
`cdr_scheme` `team_join`, `eva_cdr:evaluate`), their callers and the cases they meet; engine `xray-monolith-baseline`, vanilla
`reference\anomaly-1.5.3`. The rest of the mod was read in full by the sixth review the same day and has not changed since.
Status: Expand 2026-12-17: fix both. 1 and 2 coded the same day (unversioned, after 0.3.0), unit tests 10 of 10 pass; nothing run in game. Line numbers below = before the fixes.

No crash, save or lost-item problem found. Both findings are new with the sixth review's fixes (regressions of small scope); neither needs a
particular load order.

## Findings

1. **Fixed (unversioned).** **A use that never opened a loot window protects that body later, when any container opens** (low; code path verified, how often the
   window fails to open after the use key is unknown).
   - Cause: since the fix of finding 4, `open_id` is kept after the grace time ([cdr_bodies.script:255-257](../../src/gamedata/scripts/cdr_bodies.script#L255)).
     It is cleared only by the next use of a body, by closing a mode-4 window, or when the body leaves the game. `on_mode_changed`
     ([558-568](../../src/gamedata/scripts/cdr_bodies.script#L558)) sets `open_shown` for whatever `open_id` holds when mode 4 opens.
   - Mode 4 is not only a body: the engine has five menu modes, and an inventory box (stash, car trunk of ZoneCars) opens in
     `mmDeadBodySearch` too (`UIActorMenu.cpp` `SetMenuMode`, `SetInvBox`; verified).
   - Trigger: the player presses use on body A and no window follows (search animation cancelled, a mod refusing the search; unknown which
     cases exist in GAMMA), then minutes later opens a stash or trunk.
   - Consequence: A counts as open while the stash is open. If A is being dragged then, the dragger drops it (`act_cdr:execute`,
     [cdr_scheme.script:1197](../../src/gamedata/scripts/cdr_scheme.script#L1197)); when the stash closes and A still has loot, its 60 s wait starts again.
     No crash, only a dropped drag or a delay.
   - Smallest fix: an upper limit for the late window, longer than FDDA's random search time (20 s at most), e.g. `OPEN_LATE_MS = 25000`:
     `is_open` clears `open_id` when the window has not shown by then, and `on_mode_changed` sets `open_shown` only within that time.
     One more case in `tests\unit\helpers_test.lua`: use, no window, stash opened after 30 s = body not open.
   - Check in game: use a body, cancel the search, wait 30 s, open a stash while an NPC drags that body: the drag must go on. Inconclusive:
     a body whose window opens normally.
2. **Fixed (unversioned).** **Team of two whose members have drop points of their own, but none in common: the body is skipped and the same pair is called again**
   (low; code verified, the case is inference and rare: it needs two helpers with different `out_restr` zones).
   - [cdr_scheme.script:791-810](../../src/gamedata/scripts/cdr_scheme.script#L791): `limited` stays false when each member alone has points, so the
     body gets `skip_failed` (120 s) and nobody gets `mark_no_way`. After 120 s `pick_team` ([cdr_bodies.script:425](../../src/gamedata/scripts/cdr_bodies.script#L425))
     takes the same two nearest NPCs again; another pair is never tried while these two are free.
   - Fix: in that case `mark_no_way` the member with fewer points of its own (or the second member) instead of skipping the body, as for a
     limited member.
   - Check: unit test with two members whose ring points do not overlap: one member is kept off, the body is not skipped.

## Known, not a finding

- The readmes, `CHANGELOG.md` and the Discord texts say bodies may stay in Skadovsk and Yanov. That every NPC there is zone-limited (and
  the zones are smaller than the drop ring) is still inference: the in-game check in the handoff settles it.
- `cdr_scheme.script:889` evaluates `npc:out_restrictions()` also with debug off: once per NPC and body per 120 s, negligible.

## Checked without a finding

- Single helper without a drop point (`eva_cdr:evaluate` 887-891): `mark_no_way` + `release`; `nearest_helpers` and the fallback branch of
  `pick` both skip the blocked NPC, so `drop_vertices` runs once per NPC and body per 120 s, not every check. `out_restrictions` and both
  `accessible` overloads are exported by the baseline engine (`script_game_object_script3.cpp` 234-238).
- `team_join`: member offline (`drops` nil, loop runs 0 times), limited member kept off without skipping the body, team cancelled before
  `finish`.
- `needs_team` with a live team: `check_body` drops a team that ran out of joining time before `needs_team` is asked, and `cancel_team`
  removes the entry, so a body cannot stay a team body after the setting changed.
- `has_loot` for mutants: vanilla `ui_mutant_loot` saves `looted` true at the use and false when loot is left; `se_load_var` signature matches.
- Time limit: drag or carry out of time = 120 s rest; approach out of time = `mark_no_way`; a team's second member ends with `failed` false
  through `team.cancelled`.
- `remark` refused in `is_idle_helper`; companion test moved into `may_work`, also ending a running drag.
- `tools\mod-check.ps1 corpse-dragging`: 0 errors, 3 known upvalue warnings. `tools\lua-test.ps1 corpse-dragging`: 8 of 8 pass.

## Recommended order

1, then 2 (both small, `cdr_bodies` / `cdr_scheme` only), with a unit test each; then the planned single test launch for reviews 4-7.

## Not covered

Anything in game; the rest of the mod beyond the sixth review's reading; which GAMMA mods can refuse a body search after the use key.

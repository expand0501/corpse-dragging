# Fifth code review 2026-12-17 (whole mod, commit 126d98a + the uncommitted fixes of the fourth review)

Source reading, static checks and kept autotest logs; no launch, no code changed. All seven scripts read in full. Vanilla =
`reference\anomaly-1.5.3`, engine = `reference\repos\xray-monolith-baseline`. MO2 profiles checked through the index: `Claude Test`
(active) and `G.A.M.M.A`. Line numbers = working copy.
Status: Expand 2026-12-17: fix 1, 2, 5, 6. Coded the same day, static checks and an offline test (1, 2), nothing run in game. From 6 still open: the weak
pull of a helper without the motion, the Discord descriptions (next release). 3 and 4: behavior kept, readmes corrected (Expand 2026-12-17). Line numbers below = before the fixes.

No crash, save or lost-item problem found. The fourth review's fixes 1-5 do in the code what they say; none has run in game yet.

## Findings

1. **A dragger on a walker job can turn back to its post in mid-drag and take the body with it** (medium; mechanism verified in the code and
   seen twice during the approach, effect in a drag is inference).
   - Cause: a stalker standing at its walker point has a timer in the state manager (`move_mgr:update_standing_state`, 10 s by default).
     `state_manager:set_state` replaces that timer only when the new call brings its own (`state_mgr.script` 424), and our calls never do. So it
     runs on after the NPC leaves for the body. When it fires away from the last point of the path: `move_mgr:time_callback` -> `reset` ->
     `setup_movement_by_patrol_path` -> `set_path_type(patrol_path)`. The engine then ignores `set_dest_level_vertex_id`.
     This is the cause of the "path type turned to patrol" noted as unknown in `docs\history.md` (sessions 15 and 26).
   - Seen: runs `20261213-121238` and `20261217-134525`, scheme walker, `path 2` about 5 s into the approach, back to `path 1` a second later,
     because the approach sets it back (`cdr_scheme` 1353).
   - Gap: the approach, the wait at the foot, the pose and the hand carry (1088) set it back; the drag does not. 1573 (single dragger and leader),
     1123-1155 and 1396 (follower) only send a destination.
   - Consequence: when the approach is shorter than the rest of the timer, it fires during the drag. The NPC walks toward its post and counts as
     making progress; there it stands, every drop point is used up (8 s each), then "no way out" and 120 s of rest for the body. Short approaches
     are normal in real camps; most test approaches were longer than 10 s.
   - Fix: in the drag phase set `level_path` back before each send, as the carry does (one line, leader and follower), and drop the old timer in
     `act_cdr:initialize` (`state_mgr.callback = nil` of that NPC; the walker scheme sets a new one when it takes over again).
   - Check: `drag_walker` with the victim 3-5 m from a walker that has stood at its point for a few seconds, drop distance 30; log the path type
     during the drag. Inconclusive if no path type 2 shows up in either version.
2. **The wait does not restart reliably after the skinning window** (low; verified). For a stalker the menu callback restarts it
   (`cdr_bodies` 561). For a mutant only `is_open` does (251), so only when an idle NPC happens to check that body while the window is open:
   not while all drags are taken (`pick` 459-461 skips the body), not while the body is in its rest time (322), not for a window open for under
   about a second. A partly skinned mutant can then be taken right after the window closes; hint and readmes promise the full wait.
   Fix: also set `dead_since` in `on_mutant_use` (547), only for a body not delivered. The time then counts from opening at the latest.
   Check: limit 1, one drag running, open and close the window of an unskinned mutant older than 60 s, let the drag end.
3. **The player's own body dragging (Shift + use) is not considered** (low; code and engine verified, needs a decision). The engine lets the player
   hold a body (`ActorInput.cpp` 569-583). The mod does not know: an NPC can grab a body the player is moving, or take it at once after it was
   put down, because the wait counts from death. The engine has no script getter for it, only the question `_G.CActor__OnBeforePHCapture`
   before the grab; no public callback for it was found in the local copies.
   Options: leave it and say so in the readme (recommended), or look for a public hook in the newer modded exes.
4. **"Non-hostile" is not in the code** (low; verified). `CLAUDE.md` and both readmes say the helper is a non-hostile NPC. `is_idle_helper` (227)
   only asks for no current enemy, so NPCs of a camp hostile to the player drag too while they have not noticed the player. That looks right
   for the feature; then the word should go from the texts. If hostile camps should not drag, the test is missing. Needs a decision.
5. **Mutants in the camp's NPC list count as possible helpers** (low, rare; list verified, case in play is inference). `smart.npc_info` also holds
   mutants that arrived there (`smart_terrain.script` 376), and `is_idle_helper` has no `IsStalker` test. A calm mutant nearest to the body is
   called, never comes, and costs 6 s; as one of a giant's pair it costs a round. Then it is kept off for 120 s. Fix: `IsStalker(n)` in
   `nearest_helpers` (403).
6. Small (verified):
   - `[CDR] ground material ...` (`cdr_bodies` 489) is written without the debug switch: a development line. Use `log`.
   - The Russian MCM texts mix "NPC" and the Cyrillic form of it.
   - Known from the fourth review, still open: a helper whose model lacks the motion pulls a giant with the weak share; Discord descriptions.

Order of work: 1, 2, 5, then the decisions 3 and 4, then 6. Findings 1-5 are older than the uncommitted changes; 2 matters more since
unskinned mutants wait.

## Checked without a finding

- The uncommitted diff: `needs_team` with a running team and a changed setting; `enabled` off during a drag, a carry and a team; recruiting in mid-drag;
  `has_quest_item` on mutants (returns at once, no inventory call); common PDAs are not quest items.
- `looted` in Hunting Kit Rework (winner in both profiles): set to true when the window opens, back to false when it closes with loot left, so `has_loot`
  is right at both times; vanilla looters write "true".
- State swap of several drags in `cdr_pull`, removal during the frame loop, callback registration, carry servo, way search and its vertex checks, claims,
  calls, teams, helper offline, end paths.
- `tools\mod-check.ps1`: 0 errors, 3 warnings (upvalues: `carry_frame` 55, `act_cdr:execute` 55, `pull_frame` 51). CRLF, ASCII scripts, cp1251 Russian text,
  59 text ids in both languages.
- No engine, vanilla or GAMMA file replaced, no function patched: no file conflict in either profile.

## Not covered

Anything in game (the fourth review's fixes included), animation files, dev tools and the runner, a ZIP (this state was never built), frame times, a real
camp, base GAMMA in play.

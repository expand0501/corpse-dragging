# Third code review 2026-12-13 (whole mod, uncommitted working copy after 0.3.0; source and kept logs only, no launch)

Status: Expand 2026-12-13: fix all. 1-6 coded 2026-12-13 (`docs\history.md` "Session 34"); 1-4 checked offline with stubs, nothing run in game yet. All seven scripts read in full; engine = `reference\repos\xray-monolith`, vanilla = `reference\anomaly-1.5.3`.

1. **A helper that is busy can end another NPC's drag** (medium; path verified in the code, not seen in a kept log). `cdr_bodies.is_idle_helper`
   does not ask whether the NPC is gathering an item or helping a wounded one, but the action needs `xr_gather_items.evaid` and
   `wounded_exist` false (`cdr_scheme` `configure_actions`). So the evaluator creates the job, and the action cannot start. Only
   `execute` calls `touch`, so after 3 s (`STALE_JOB_MS`) another NPC may begin with another body. When the first one gets going, `execute`
   does not check that the drag is still its own: `cdr_pull.start` stops the other pull, the other NPC gives up, and its `end_job` stops the
   new pull too. Both bodies are dropped and left for 120 s. Needs two bodies in one camp.
   Fix: `touch` returns false when another body has the drag, and `execute` then ends its job without a cool-off; `is_idle_helper` refuses an
   NPC with `gather_items.selected_id` or `help_wounded.selected_id` (vanilla `xr_corpse_detection` does the same).
   Check: two bodies, the first helper's action held back for 5 s.
2. **A helper that does not come is chosen again and again** (medium; verified in the code, first round seen in run `20261213-083802` #3). When a
   team's joining time ends (`live_team`), nothing is noted about the missing member, so the next check forms the same pair. The same with
   one helper: the claim (`ASSIGN_MS`) runs out and goes to the same nearest NPC. If that NPC never answers, the body stays.
   Fix: `mark_no_way(body, missing NPC)` in both cases. Why the helper did not answer in that run: unknown.
   Check: a second helper whose evaluator is held back; a third one must be taken.
3. **A giant can stay blocked until the next load** (medium effect, rare; verified in the code and engine). An NPC that goes offline gets no action
   `finalize` (`CAI_Stalker::net_Destroy`), so `end_job` never runs. One helper offline: the other one ends the team. Both at once (one
   squad, the player walks away): the team stays in `teams` with both joined; `pick_team` returns nothing for them and `check_body` refuses
   everybody else. Fix: on `npc_on_net_destroy` cancel that NPC's team and free its body (also ends the 150 s claim of a single helper).
   Check: send both helpers offline during the approach, bring them back.
4. **One NPC without access blocks the body for the whole camp** (low to medium, verified). `check_body` calls `skip(id, 30 s)` when `npc:accessible`
   fails, but that depends on the NPC's own zone limits. Effect: delays, 30 s each time such an NPC asks first. Fix: only `return`.
5. **The "another action took over" line cannot name the cause** (low, verified). `finalize` does not log two of the action's own conditions,
   `xr_gather_items.evaid` and `sidor_wounded_base`. In all 4 kept cases every logged value, `corpse` included, is false, so the guess "vanilla
   corpse evaluator" in `CLAUDE.md` has no support there. Fix: log both.
6. Before a release: `README_EN.txt` / `README_RU.txt` still say one NPC per body and never tushkano or rats; `CHANGELOG.md` has no entry for the
   carry, the two-NPC drag and the longer limits. Comments: the one for `nearest_helpers` sits above `mark_no_way` (`cdr_bodies` 292), the one at
   `cdr_carry` 62 belongs to no line, `cdr_pull` 130 says `F_FX` / `F_FZ` are cleared in `stop()` (they are not; harmless).

Checked without a finding: carry servo, its cleanup and end paths, pull servo and team grip, way search, turn and lift steps, time limits, death of a
dragger (the engine still finalizes the action), player opening the body, defaults and MCM tree, every MCM text id in eng + rus.
Not covered: animation files, dev tools, base GAMMA in game, a real camp, frame-time measurements.

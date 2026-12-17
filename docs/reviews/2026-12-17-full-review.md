# Fourth code review 2026-12-17 (whole mod, commit 126d98a, clean tree = working copy after 0.3.0)

Source reading and static checks only: no launch, no code changed. All seven scripts read in full. Vanilla = `reference\anomaly-1.5.3`, engine =
`reference\repos\xray-monolith-baseline`. MO2 profiles checked through the index: `Claude Test` (active) and `G.A.M.M.A`.
Status: Expand 2026-12-17: fix them. 1-5 coded the same day (3: an unskinned mutant waits too, tushkano and rats included), static checks only, nothing run
in game. 6: readmes and the comment fixed; Discord descriptions open until the next release. Left from 1: a helper whose model lacks the
motion still drags in a pair with the weak pull (known only once the motion fails to play). Line numbers below = commit 126d98a.

No crash, save or lost-item problem found.

1. **Two NPCs with "Drag animation" off never hold the giant's feet** (medium; code path verified, effect in play is inference).
   `cdr_pull.target` (743-788) returns a hand only with the drag motion (`dr.reach`). Without it `F_HAND` is false, so neither foot servo
   runs (1010-1013). The chest then gets only the team row's share (`TEAM_LEGS` chest 0.2, force 0.75), because that row expects the feet to do
   the pulling; `G.lag` stays 0, so the share does not grow either. The pull is about 0.15 of the body mass against 0.5 for one NPC
   (`MUTANT` row, before the cap per part). Expected: the giant lags, the pair stops, the body is dropped and skipped for 120 s. The same happens
   when a helper's model lacks the motion. The approved rule "hand on the foot" is not met in this mode either.
   Not covered by tests: every `team_gigant*` scenario sets the animation on.
   Fix: `needs_team` also asks for the animation setting, so with it off one NPC drags the giant as with the switch off. This is a
   gameplay rule between two MCM switches: needs Expand's yes, and a line in the `team_giant` hint (eng + rus).
   Check: `team_gigant` with the animation off, before and after. Inconclusive if the pair never reaches the grab.
2. **Switching the mod off does not drop a body already being dragged** (medium; verified). The MCM hint (eng + rus) promises it, but
   `eva_cdr:evaluate` returns from its job branch (`cdr_scheme` 839-857) before the only test of `enabled` (859). The drag runs to its end.
   Fix: in the job branch, end the job without a cool-off when `enabled` is off (`end_job` already handles teams and carries).
   Check: turn it off in mid-drag, single and team; the existing `disabled` scenario only proves that nothing starts.
3. **A mutant that was not skinned yet is taken after 5 s** (medium; verified in the code, needs a decision). `has_loot` (`cdr_bodies` 263-268)
   returns false for every mutant, so the 60 s wait never applies. Both readmes say the wait leaves time to loot "or butcher" the body.
   The player can still open the window during the drag and the body is let go. Either the readmes drop "or butcher", or an unskinned mutant waits too
   (vanilla and the installed Hunting Kit Rework mark a skinned one with the saved flag `looted`; tushkano and rats to be decided as well).
   Check for the second choice: unskinned waits, skinned goes after 5 s.
4. **Bodies with quest items are treated differently before and after a load** (low; verified). `on_death` (529) tracks every body, while
   `note_known_bodies` (438) reads vanilla's release list, which leaves out bodies with quest items or a `known_info` section. So such a body
   is dragged up to 80 m away in the session it died in, and never after a load. Loot stays on it. `is_task_target` knows only
   hostages and bounties. Fix: `check_body` also skips a body for which `utils_item.has_quest_item(body)` is true.
5. **An NPC recruited as a companion in mid-drag finishes the drag** (low; code verified, whether the dialog can be reached in play is unknown).
   `is_idle_helper` refuses companions, but a running job only asks `may_work`. Fix: end the job when `npcx_is_companion` is set.
6. **Texts and comments** (low; verified).
   - `docs\discord_en.md` and `discord_ru.md` still describe 0.3.0 (one NPC per body, tushkano and rats never): update with the next release.
   - Readmes: "another one tries after 2 minutes" is not exact. When one NPC finds no way, another may take the body at once and only the first is kept
     off for 2 minutes; after a snag or an unreachable body everybody waits 2 minutes.
   - `cdr_bodies` 287: the comment of `check_body` sits above `is_looting`.

Maintainability, no action needed now: `act_cdr:execute` is about 440 lines with 55 of 60 upvalues (`carry_frame` 55, `pull_frame` 51), so helpers are
already module globals for that reason. The next feature there should first split the team branch out.

Suggested order: 2, 1, 3 (after the decision), 4, 5, 6.

Checked without a finding:
- `tools\mod-check.ps1`: 0 errors, 3 warnings (the upvalue counts above).
- Engine functions used for the pull and the way search exist in the baseline; CRLF, ASCII scripts, cp1251 Russian text.
- No engine, vanilla or GAMMA file is replaced and no function patched, so there is no file conflict in either profile and nothing to compare with `dev2`.
- Claims, calls, teams and their end paths; several drags at once (state swap in `cdr_pull`); callback registration during a frame; helper offline;
  loot window callbacks on the first and later uses of a body; way search, turn, lift, carry; MCM tree against the defaults.

Not covered: anything in game, animation files, dev tools and the autotest runner, a ZIP (no build of this state), frame times, a real camp whose NPCs may be
zone-limited to it, base GAMMA in play.

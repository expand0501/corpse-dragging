# Tenth code review 2026-12-19 (whole mod, weight on the uncommitted fixes of the ninth review)

Mod: Corpse Dragging, commit 342bba1 + uncommitted changes (1.1.0 work in progress; `mod.json` still says 1.0.0). Date: 2026-12-19. MO2 profiles looked up in
the index: `Claude Test` (active) and `G.A.M.M.A`. Read in full: `cdr_bodies`, `cdr_burn`, `cdr_fuel`, `cdr_mcm`, `cdr_scheme`, `cdr_settings`, `cdr_toss`, `cdr_warm`,
`mod_system_cdr_fire.ltx`; `cdr_pull`: its change for 1.0.0 ("Fit"), which no earlier review covered, and the per-frame function. No game launch, no mod code changed.
Status: findings 1-4 and the first three nits fixed offline 2026-12-19 (unit tests `review 10-1` to `10-4`; finding 2: `thrown` sets `heirs` only within the merge radius of a fire record, so a body that fell short stays unlit); not seen in game. The release list is open. "Reproduced" = an offline probe with the fake worlds of `tests\unit` (not added to them).

No crash, save corruption or loss of a living NPC found. The seven fixes of the ninth review do what they say; finding 4 is a gap one of them leaves.

## Findings

1. **A body can be thrown at a fire up to 15 m away: it falls short and stays unburned** (medium; code path verified, parts reproduced, not seen in game).
   - Trigger: the dragger gets stuck on its way to the fire (less than 1 m in 8 s) and `next_drop` moves on to the next drop point. `find_work` puts the place at the fire first in
     the list, so the next one is normally the usual drop point, which by definition lies up to `throw_radius` (15 m, MCM up to 40) from the fire's edge.
     The second trigger: the chosen fire burns out on the way while another one burns within that radius.
   - Cause: `job.throw` / `job.toss` stay set, and [dropped](../../src/gamedata/scripts/cdr_scheme.script#L1271) asks only for a fire within `throw_radius` of the body. The same
     test stands in `heave_step` (1337), `toss_begin` (1423), `toss_step` (1504). `one_spot` and `spots` have no upper distance either. Only `fling_begin` checks `drop_i`, and the
     small body it puts down instead is then thrown from the ground by `dropped`.
   - Consequence: the NPC (or two) plays the whole throw towards a distant fire. The speed is capped at 11 m/s, so the body lands at most about 5.6 m away (calculated from
     `throw_body`: aimed at 15 m it lands after 3 m). Outside the merge radius `spread` drops it from the waiting list; it is marked delivered, so nobody lights it.
   - Fix: one fixed limit for all of them, for example the fire's edge within 4 m of the body (normal throws start about 1-3.5 m from it); no fire that near = `light_after`,
     the body is poured and lit as usual.
   - Check: unit test with `drop_i = 2` and the fire 13 m away: `threw` nil, phase `burn` (now: thrown, job over). In game: block the way to the fire.

2. **A body thrown just as the fire burns out is never lit** (low to medium; reproduced).
   - Once the motion runs, nobody checks the fire again (`toss_step` 1492, `heave_step` 1326, fling 1385). If it turns to ash in those 5 s (toss), 2.2 s (one NPC) or 0.9 s (small
     body), the body lands on the ash. The new rule for waiting bodies (`heirs`) does not help: `ended` was already read, before the body was on the waiting list.
   - With 3 min burning time that is up to about 3 % of the tosses. A throw that ends before the fire does is handled correctly (also reproduced).
   - Fix: [thrown](../../src/gamedata/scripts/cdr_burn.script#L341) also sets `heirs[id] = true`: a thrown body is always lit.
   - Check: unit test, the fire turns to ash, then `thrown`: the body burns 5 s later (now it does not).

3. **An NPC that goes offline while it throws alone leaves the frame callback running** (low; reproduced).
   - The ninth review's clean-up (`end_tosses_of`, [cdr_bodies.script:666](../../src/gamedata/scripts/cdr_bodies.script#L666)) goes through the two-man tosses of `cdr_bodies`.
     A one-NPC throw is only in `cdr_toss`, so nobody calls `cdr_toss.stop`. `actor_on_update` stays registered until the level is left or another throw of that body
     (cheap: it returns at once). The body stays delivered and unburned.
   - Fix: a function in `cdr_toss` that ends every toss with this NPC, called from `end_tosses_of`.
   - Check: unit test, `npc_on_net_destroy` in phase `heave`: no `actor_on_update` left.

4. **A body whose dragger is interrupted while pouring or lighting is forgotten by a fire beside it** (low, rare; missing call reproduced, whole chain inference).
   - Since fix 1 of the ninth review `may_burn` refuses a claimed body, and `spread` then removes it from the waiting list for good. If another body catches fire beside it during the
     pouring, that fire's only look for bodies finds it claimed. Combat or the player's loot window then ends phase `burn`, and [end_job](../../src/gamedata/scripts/cdr_scheme.script#L449)
     asks `on_drop` again only for `toss` and `heave`.
   - Without a fire beside it, staying unburned after an interruption is the documented rule (`docs\notes.md`) and not meant here.
   - Fix: the same `on_drop` call for phase `burn` while `job.lit` is not set.
   - Check: unit test, combat while pouring: `on_drop` is asked (now it is not).

## Nits

- A guest called to a fire that finds no free place there ([cdr_warm.script:115](../../src/gamedata/scripts/cdr_warm.script#L115)) still counts towards `warm_guests`; nobody is called instead.
  The same for a called guest that goes offline (`forget`). Fix: take 1 off `visits[...].n`.
- `char_step` (223) and `hold_burning` work by body id while the fire burns. Released by another mod and the id given to a living NPC, that NPC gets the charred skin (same section
  only) or the loot block. Very unlikely; an `alive()` test in both closes it, as `release` already does.
- 23 of the 26 `mod-check` warnings are "undefined variable" for `cdr_toss` / `cdr_warm` in `cdr_scheme`: add the `luacheck: globals` line `cdr_bodies` has, or real warnings drown in them.
- `act_cdr:execute` has 55 of 60 upvalues: new code there has to stay in global functions, as now.

## Before the release of 1.1.0 (still open from the ninth review)

- `src\README_EN.txt` says "Loot stays on the body" and "nothing is saved in your save file": both wrong with burning on (default). The ninth review names the Russian readme, `README.md`
  and the Discord texts too; burning, throwing and hand-warming are missing from the English readme.
- `tools\__pycache__\*.pyc` (2 files) are in git. Version number in `mod.json`, `cdr_settings`, readmes.
- `CLAUDE.md` is 12.5 KB, above the 12 KB warning of `docs-check`.

## Checked without a finding

- Ninth review fixes: claim test in `may_burn`, waiting list after an interrupted toss, clean-up for two-man tosses, `engaged` with tosses, `dead_only` release, AI vertex of the ash, slot
  handed over when a fire ends (`ended` / `heirs`), including clearing when the check stops.
- `max_fires` 2-50: same limits in MCM and `cdr_settings`.
- "Fit" in `cdr_pull`: values per body, not shared between drags; square root never of a negative number; correction term limited and reset when the hand is lost; off for teams.
- Jobs: a warming NPC called away, a helper whose dragger is gone, the player opening the body in every phase, switch off, time limits of the phases against each other.
- Loot block value 65535 on burning bodies against vanilla `xr_corpse_detection`: skipped by looters, restored every second.
- The index shows no other mod shipping a `cdr_*` file in `Claude Test`. Both languages have 112 string ids, none twice.
- `tools\mod-check.ps1`: 0 errors, 26 warnings. `tools\lua-test.ps1`: 3 files, 0 failed; none covers the findings above.

## Not covered

Anything in game; `cdr_carry`, `cdr_route` and the rest of `cdr_pull` (unchanged since the sixth review); Python tools, models, motions, textures; wording of the Russian strings; the mod's
callers in `gamma-dev2`.

## Recommended order

1 and 2 (bodies visibly going wrong), then 3 and 4, each with its unit test; nits with them; then one autotest launch with the checks still open from steps 6 and 7; then the release list.

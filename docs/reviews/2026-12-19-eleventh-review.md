# Eleventh code review 2026-12-19 (whole mod, after the fixes of the tenth review)

Mod: Corpse Dragging, commit 342bba1 + uncommitted changes (1.1.0 work in progress; `mod.json` still says 1.0.0). Date: 2026-12-19. MO2 profiles looked up in the
index: `Claude Test` (active) and `G.A.M.M.A`. Read: all eleven scripts (`cdr_pull`, `cdr_carry`, `cdr_route` for lifecycle and guards, not their tuning),
`mod_system_cdr_fire.ltx`, the uncommitted diff, the MCM hints of the burning options. No game launch, no mod code changed.
Status: findings 1-5 and the nits fixed offline the same day (not seen in game); 4 as decided by Expand: a bystander check before the match and in the spread, and no drop points in other camps while burning is on. "Reproduced" = an offline probe with the fake world of `tests\unit\burn_test.lua` (not added to the tests).

No crash, save corruption or item loss outside the intended burning found. Tenth review: fixes 1, 3 and 4 do what they say, except that fix 4 shares the limit of finding 1 below;
fix 2 works only for part of the throws (finding 2).

## Findings

Findings 1-3 have one cause: the merge radius (3 m, MCM 1-6) is measured from the fire's **centre**, but bodies are brought to the fire and thrown by their distance from its **edge**
(`THROW_NEAR` 4 m, toss place 1.1 m outside, fire radius 1.5 m, MCM 0.5-3).

1. **A throw that is interrupted can still leave the body unburned beside the fire** (medium; `on_drop` result reproduced, the whole chain is code reading, not seen in game).
   - Trigger: combat, danger or the player's loot window ends phase `toss`, `heave` or `burn` before the body is thrown or lit.
   - [end_job](../../src/gamedata/scripts/cdr_scheme.script#L470) then calls `cdr_burn.on_drop` and ignores its answer. [on_drop](../../src/gamedata/scripts/cdr_burn.script#L363) puts the
     body on the waiting list only within the merge radius of the centre. Farther away it returns true ("the dragger has to light it"), and nobody does: the body is already delivered.
   - Toss: the body lies 1.1 m outside the edge, so with a fire radius of 2 m or more it is 3.1 m or more from the centre: outside (reproduced for 2, 2.5 and 3; 1.5 is fine).
   - One-NPC throw: the NPC stops 1.0 m outside the edge, up to 0.8 m earlier, the body trails behind it. That is about 3-4 m from the centre with the **default** settings (inference from
     the distances), so the default is affected too.
   - Consequence: the body stays unburned until the next load. The same failure as finding 2 of the ninth review, whose fix covers only the near half.
   - Fix: one function in `cdr_burn` for a body let go at a fire: always on the waiting list and in `heirs` when a fire's edge is within the throw limit. Use it in the `toss` / `heave` case of `end_job`.
     An interrupted pouring with no fire near stays unburned, as documented.
   - Check: unit test with the real `cdr_burn`: fire radius 2, body 3.1 m from the centre, toss interrupted: the body burns later.

2. **The fix for a fire that burns out during the throw misses many throws** (low to medium, rare; reproduced).
   - [thrown](../../src/gamedata/scripts/cdr_burn.script#L341) compares the body's place with the fire when the body **leaves the hands**, not where it lands. Its comment ("a body that fell short is not") means the landing.
   - Reproduced, fire already ash at the release, body landing 0.5 m from the centre: released 2.6 m from the centre = lit; 3.3 m = never lit; fire radius 2 and 3.1 m = never lit;
     merge radius 2 and 2.6 m = never lit. A fire that turns to ash after the release is handled correctly at every distance.
   - Fix: `thrown` only notes that the body was thrown; `spread` compares the places 5 s later, when the body lies, with all fire records (ash included).
   - Check: extend the unit test `review 10-2`: release 3.3 m away, landing in the fire.

3. **With a small "Fire spreading distance" a body lying in the flames does not catch fire** (low; reproduced).
   - Merge radius 1 m, fire radius 1.5 m: a thrown body that lands 1.3 m from the centre is inside the burning zone and is dropped from the waiting list. MCM allows 1 m against a fire radius of up to 3 m.
   - Fix: [near_fire](../../src/gamedata/scripts/cdr_burn.script#L242) and the two comparisons in `spread` use at least the fire's own radius. Or measure the setting from the edge: then the default needs a new
     value and the hint one word (Expand's decision).

4. **A fire can be lit on or beside an NPC that has nothing to do with it** (low to medium; missing check verified, harm in play is inference).
   - Before the match [burn_step](../../src/gamedata/scripts/cdr_scheme.script#L1702) checks only the dragger and the second helper of a giant. `cdr_burn.start` and `spread` check nobody.
   - Drop points only have to lie outside their **own** camp; the rule allows one inside another camp. Sitting, sleeping or trading NPCs there do not walk out of a zone that appears on them; the avoidance flag
     only steers NPCs that move. The player gets no warning either, but sees it.
   - The planned exclusion zones (`docs\notes.md`, "Corpse burning", point 2) would cover listed bases, not every camp.
   - Fix: when the job starts to light (not per frame), one `level.iterate_nearest` around the body; a living stalker within the fire radius + about 1 m = wait until `burn_until`, then leave the body unlit.
     This is a new object query and needs Expand's OK (skill `gamma-code-rules`). Whether drop points in another camp are refused while burning is on is a gameplay decision.
   - Check: unit test with a living bystander; in game a standing NPC at the drop point.

5. **"Throwing distance" 1 m never throws a heavy body, 2-3 m often not a light one** (low; 1 m by arithmetic, 2-3 m inference).
   - [throw_fire](../../src/gamedata/scripts/cdr_scheme.script#L1271) takes the smaller of 4 m and the MCM value. The setting means "how far the usual drop point may be from the fire"; after the drag the body lies 1.1 m
     (toss) or about 1.5-2.5 m (one NPC) from the edge. The body is dragged to the fire and then not thrown.
   - Fix: use `THROW_NEAR` alone; the setting being 0 is already handled by `can_throw` / `can_toss`.

## Nits

- [heave_step](../../src/gamedata/scripts/cdr_scheme.script#L1347), `toss_step` (1514) ask whether **any** fire is near but throw at the one stored at the start (`heave_f`, `t.f`). With two fires side by side and the stored
  one burnt out, the body flies onto its ash. Compare the stored fire's `stage`, or check that it is the one returned.
- Comments that no longer stand above their function: `dropped` ([1267](../../src/gamedata/scripts/cdr_scheme.script#L1267), now above `THROW_NEAR`), `home_route` (1597, now above `ring_vertex`). The headers of
  `cdr_burn` and `cdr_fuel` still say "draft, MVP step".
- `act_cdr:execute` and `carry_frame` have 55 of 60 upvalues: new code there goes into global functions, as now.

## Before the release of 1.1.0 (still open from the ninth and tenth review)

- `src\README_EN.txt` still says "Loot stays on the body" and "nothing is saved in your save file": both wrong with burning on (default). Burning, throwing and hand-warming are missing. The Russian readme, `README.md`
  and the Discord texts: as listed in the ninth review, not read again.
- `tools\__pycache__\*.pyc` (2 files) are in git and not in `.gitignore`.
- Version in `mod.json`, `cdr_settings`, readmes. `CLAUDE.md` 12.5 KB (limit 12).

## Checked without a finding

- Ownership: claims, teams, tosses, places at a fire and frame callbacks over interruption, death, going offline, switch off and level change.
- Tables changed while they are walked: only removals, or additions to another table.
- Save data: plain tables with a version; visuals restart after a load; a fire on another level keeps its own vertex.
- `cdr_pull`: swapping the state of several drags (a failed start, or one drag ending while others run, leaves the others whole).
- The loot block value 65535 against vanilla `xr_corpse_detection`. Neither profile has a script replacing that file, only settings (`450- Useful Idiots`, `311- NPC Stop Looting Dead Bodies`).
- `tools\mod-check.ps1`: 0 errors, 3 warnings (upvalues). `tools\lua-test.ps1`: 78 tests, 0 failed; none covers the findings above.

## Not covered

Anything in game; the pull, carry and throw tuning; Python tools, models, motions, textures; wording of the Russian strings; `gamma-dev2` beyond a search for the loot flag (no script there uses it).

## Recommended order

1-3 together (one place in `cdr_burn`), 5 and the first nit with them, each with a unit test; then Expand's decision on 4; then one autotest launch with the open checks of steps 6 and 7; then the release list.

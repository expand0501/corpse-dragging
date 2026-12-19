# Fourteenth code review 2026-12-19 (weight on the uncommitted fixes of the twelfth and thirteenth reviews)

Mod: Corpse Dragging, commit 5ea22ac + uncommitted changes (for 1.1.2; `mod.json` still says 1.1.1). Date: 2026-12-19. MO2 profile looked up in the index: `Claude Test` (active).
Read: the whole uncommitted diff with its tests; in full `cdr_bodies`, `cdr_burn`, `cdr_warm`, `cdr_toss`, `cdr_fuel`, `cdr_settings`, `cdr_mcm`, `mod_system_cdr_fire.ltx`, the English readme; most of `cdr_scheme`. No game launch, no mod code changed.
Status: both findings fixed in 1.1.2 (checked in the fifteenth review). "Reproduced" = an offline probe with the fake worlds of `tests\unit` (not added to the tests).

Both findings are in fixes made for the thirteenth review (13-1 and 13-2). The fixes 12-1, 12-3 and 13-3 do what they say.

## Findings

1. **Fix 13-1 has a gap: a burning mutant can still disappear during the skinning animation** (medium: rare, but a possible crash; the early release is reproduced, the crash is inference, as in 13-1).
   - Trigger: the player opens the skinning window of a burning mutant, keeps it open for more than about 10 s and closes it shortly *before* the burning time is over.
   - Cause: the 10 s hold counts from `mutant_ms`, "when its window was last seen open or used". Only [is_open](../../src/gamedata/scripts/cdr_bodies.script#L270) moves it on, and [tick](../../src/gamedata/scripts/cdr_burn.script#L491) calls `is_open` only once the burning time is over (`over and not ...`). Other callers skip a burning body. So until then `mutant_ms` stays at the use key.
   - Reproduced: used at 0 s, window closed at 58 s, burning time over at 60 s: released at 60 s, 2 s after closing. With `is_open` asked on every check: released at 67 s. The case 13-1 described (window still open when the time is over) is covered.
   - Who is affected: as in 13-1, only with FDDA Redone's skinning animation on (on in base GAMMA's saved values, off in Expand's current ones, according to 13-1; not looked up again).
   - Fix: in `tick`, call `cdr_bodies.is_open(f.body, now)` on every check of a burning body and keep the result, then use it in the `over` condition. One table lookup per fire per second.
   - Check: unit test with the numbers above. The present test "review 13-1" only covers the use key.
   - Unknown: how long the knife animation really lasts (speed 0.9 and up). If it is longer than 10 s, `MUTANT_HOLD_MS` is too short in every case.

2. **Fix 13-2 can light a body while the player is dragging it: a fire starts at the player's feet** (medium to low; the lighting is reproduced, the damage is code reading).
   - Trigger: the player drags a body (Shift + use) past a burning fire, within the merge radius (3 m by default), at the moment the fire looks again (every 5 s).
   - Cause: [spread](../../src/gamedata/scripts/cdr_burn.script#L433) sets `waiting[id] = now` and lights the body in the same check, with no delay. `may_burn` knows bodies moved by this mod's NPCs, not by the player, and [bystander](../../src/gamedata/scripts/cdr_burn.script#L387) counts living stalkers only, never the player.
     Before 13-2 a fire looked once, 5 s after its start, so this could only happen at that moment.
   - Reproduced: a body that moves towards a fire is lit in the same check that first finds it, while it still moves.
   - Consequence: a fire zone of 1.5 m appears on the body, 1-2 m from the player, without warning. The body and its loot are gone after the burning time, although the player only wanted to pass. The zone stays where it started when the body is dragged on.
   - Fix: in `spread`, treat the player like a bystander: while `db.actor` is within the fire radius + 1 m of the body, it waits 5 s and is looked at again (`near_fire` is asked again then, so a body carried past is forgotten). This also delays the lighting of any other body the player stands beside, so it needs Expand's OK.
     Alternative without that effect: `waiting[id] = now + SPREAD_MS` for bodies found by a later look. It only helps when the player is out of reach again after 5 s.
   - Earlier decision: a body the player drags is not protected from NPCs (readme only, Expand 2026-12-17). It was made for dragging, before burning existed; leaving this as it is, with a line in the readme, is the third option.
   - Check: unit test: body and player within 2.5 m of each other near a fire = not lit; player gone = lit; body carried out of reach = not lit.

## Nits

- `CHANGELOG.md`, 1.1.2, last line: "the two-NPC toss ... got smaller fixes" is wrong. Fix 12-3 is about a small body (tushkano, rat) whose carrier is interrupted before the fling.
- `docs\test-list-1.1.0.md`, step 7 (English and Russian): "Most bodies burning at once" = 1 cannot be set, the slider starts at 2.
- Version still 1.1.1 in `mod.json`, `cdr_settings` and the readmes: due before the build.

## Checked without a finding

- 12-1: an NPC on its way to a place counts like one that stands there; it leaves when a fire reaches its edge.
- 12-3: the body is offered to the fire after the claim is released; not after the fling itself.
- 13-3: the mark is cleared in `end_job`, when the NPC goes offline and after a load; a called toss helper never has it.
- A fire that turns to ash in the same check as its next look: bodies found then are lit as heirs, later ones are not.
- Bodies dragged, carried, tossed or called for by this mod's NPCs are not lit by the repeated look (claim or running job).
- Clean-up of fires, smoke, light, fuel can, tosses and places over interruption, going offline, save and load, level change.
- `tools\mod-check.ps1`: 0 errors, 3 warnings (upvalues 55 / 51 / 55 of 60). `tools\lua-test.ps1`: 3 files, 0 failed; none covers the two findings.

## Not covered

Anything in game; `cdr_pull`, `cdr_carry`, `cdr_route` and about 350 lines of `cdr_scheme` (team points, turn and route helpers), all unchanged since the thirteenth review read them; Python tools, models, motions, textures; the Russian texts; a built ZIP; base GAMMA's profile and `gamma-dev2` (the mod replaces no file).

## Recommended order

1 (one line and a test), then Expand's decision on 2, then the nits, all in 1.1.2 before it is built. Then the autotest launch with the burning checks still open.

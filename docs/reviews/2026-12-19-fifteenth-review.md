# Fifteenth code review 2026-12-19 (1.1.2 as committed and built, weight on the changes after the fourteenth review)

Mod: Corpse Dragging 1.1.2, commit f29578e, no uncommitted changes. Date: 2026-12-19. MO2 profiles: `Claude Test` (active) and `G.A.M.M.A` (only: is the flame particle mod enabled).
Read in full: `cdr_burn`, `cdr_warm`, `cdr_settings`, `cdr_mcm`, `mod_system_cdr_fire.ltx`, the script diff 1.1.1 -> 1.1.2; most of `cdr_bodies`, `cdr_fuel`, `cdr_toss`, `cdr_scheme`. No game launch, no mod code changed.
Status: 1 fixed in 1.1.3 (offline test only, not seen in game); 2 fixed in 1.1.3 (Expand: the zone waits; offline test only); nits fixed in 1.1.3 except `cdr_body_fire.pg` (deleting needs Expand's OK). "Reproduced" = an offline probe with the fake world of `tests\unit\burn_test.lua` (not added to the tests).

Both findings of the fourteenth review are fixed in the code (14-1: `is_open` is asked on every check; 14-2: the player counts in `spread`); its status line still says open.
No new crash or save problem found.

## Findings

1. **Every flame on a burning body goes out completely every 3 s and needs about 1.5 s to grow back** (medium: visible on every fire; cause verified in engine and particle files, the look itself not seen in game).
   - Cause: [flames_step](../../src/gamedata/scripts/cdr_burn.script#L625) restarts a flame with `stop()` and `play_at_pos()`. `stop()` is the hard stop: the engine sets the effect's particle count to 0 at once (`particle_manager.cpp`, `StopEffect`).
     The one flame effect that is enabled in `damage_fx\burn_creatures` (Particles Cinematic VFX, enabled in both profiles) then emits 12 particles per second that live 1.5 s, so it starts again from nothing.
   - Small animals have one flame (`FLAME_MAX_TINY`): their whole fire disappears each time.
   - On other bodies the half-period offset is meant to hide it, but it often fails. The check runs once a second, so 2.5 s becomes 3 s, and the offset of 1.25 s is lost in the rounding.
     Reproduced: when other fires or ash piles already keep the check running, and for a body lit by spreading, flames 1 and 2 restart in the same check every time (both at 3, 6, 9 s...; flame 3 alone). A first fire is spread evenly.
   - Fix: end the old flame softly and start a second one beside it: each flame keeps two particle objects and alternates; the new one plays, the old one gets `stop_deffered()` (already used in `cdr_fuel`) and burns out by itself.
     The old object must stay referenced until then, because the engine destroys its particles when Lua frees it. With the overlap the offset no longer matters.
   - Cost: up to twice the flame objects per body, the old ones for about 1.5 s of every 3 s.
   - Check: unit test that a restart never calls `stop()` on a playing flame; then a clip of a burning rat and of a body lit by spreading.
   - The offline test "each one is started anew..." counts the restarts only, so it passes today.

2. **A burning body the player drags puts the damage zone on the player when they pause** (low; reproduced; needs Expand's decision).
   - Trigger: the player drags a burning body more than 0.5 m and stops for about a second.
   - Cause: [move_fire](../../src/gamedata/scripts/cdr_burn.script#L592) places the zone anew unless somebody stands there, but `bystander` counts living stalkers only. Fix 14-2 added the player in `spread`, not here.
     Reproduced: player 1 m from the moved body, zone of radius 2 m placed there.
   - The changelog does say that the whole fire goes with the body, and the body visibly burns. So this may be wanted. If not: move the player check of `spread` into a small function and ask it in `move_fire` too; the zone then follows once the player steps away.

## Nits

- `cdr_burn` `FLAME_REPLAY_MS`: the comment and `docs\history.md` say 2.5 s, the real period is 3 s. `CHANGELOG.md` 1.1.2 says the flames "are started again when they end".
- `cdr_body_fire.pg` is used by nothing but is in the ZIP (known, deleting needs Expand's OK).
- [cdr_warm ask](../../src/gamedata/scripts/cdr_warm.script#L99): `free_why` walks the camp list and builds its text even with the debug log off (once per fire).
- `set_ticking(false)` clears every waiting table except `quick`.
- Stale text: `CLAUDE.md` "1.1.2 not built" and "nothing seen in game yet" (autotest runs of 1.1.2 exist), `docs\test-list-1.1.2.md` "Build is not made yet", the fourteenth review's status line.

## Checked without a finding

- Fire zone as in-restriction for stalkers: a released zone leaves a harmless empty restriction in the engine, and the script takes it off in the same check. Vanilla's `restrictor_manager` may remove it on a change of section; the next check puts it back.
- Ash not lit again (`burnt`), repeated look for bodies, waiting list, thrown bodies, fire slots, hold of a searched or skinned body.
- Drop points in other camps as a last resort; NPCs on their way home (`homing`), cleared at the job's end, offline and after a load.
- Debug output when an NPC loses its drag: evaluator ids only, no action id any more.
- Small body interrupted before the fling; `dropped` keeps it from being offered twice.
- Built ZIP `Corpse_Dragging_by_Expand_1.1.2.zip`: identical to `src\`.
- `tools\mod-check.ps1`: 0 errors, 3 warnings (upvalues 55 / 51 / 55 of 60). `tools\lua-test.ps1`: 3 files, 0 failed; none covers the two findings.

## Not covered

- Anything in game. The last recorded autotest run (`20261219-100004`) is older than the flame restart every 2.5 s, so that code is in the ZIP without a recorded run.
- `cdr_pull`, `cdr_carry`, `cdr_route` (unchanged since the thirteenth review read them); the first 300 lines and the team approach points of `cdr_scheme`.
- Python tools, models, motions, textures; the Russian texts; `gamma-dev2` (the mod replaces no file).

## Recommended order

1 with its unit test, then Expand's decision on 2, then the nits: all in a new version (1.1.2 is built). Then one autotest launch with pictures of the flames.

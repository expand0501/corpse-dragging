# Sixteenth code review 2026-12-19 (1.1.3, all scripts)

Mod: Corpse Dragging 1.1.3, commit f29578e + uncommitted changes (not built). Date: 2026-12-19. MO2 profile: `Claude Test` (active); base GAMMA `G.A.M.M.A` not run.
Read in full: all 11 scripts and the uncommitted diff with its tests. Partly: `mod_system_cdr_fire.ltx`, the English readme, the engine's particle code. No game launch, no mod code changed.
Status: findings 1 and 2 fixed in 1.1.3 and proven in game (`docs\history.md`, "Default GAMMA flames, sixteenth review"); finding 1 as proposed: the NPC gives up about 10 s after the pouring. Nits open, except the readme line. "Reproduced" = an offline probe with the fake world of `tests\unit\burn_test.lua` (not added to the tests).

Both findings of the fifteenth review are fixed in the code. No new crash or save problem found.

## Findings

1. **An NPC lights the body while the player stands on it** (medium; needs Expand's decision; older than 1.1.3).
   - Trigger: the player stands at a dead body while the dragger pours fuel and throws the match, with the loot window closed.
   - Cause: before the match, [burn_step](../../src/gamedata/scripts/cdr_scheme.script#L1727) asks only `bystander`, which counts living stalkers, never the player. `cdr_burn.start` does not ask either.
     The other two ways a fire zone appears, `spread` (14-2) and `move_fire` (15-2), do wait for the player (`near_player`).
   - Reproduced: player 0.5 m from the body: `on_drop` says yes, `bystander` says nobody, `start` lights it.
   - Consequence: the fire zone (1.5 m) appears on the player, who takes burn damage. The pouring (6 s) is a visible warning, so this is less sudden than 14-2 was. The damage itself is read from the configs, not seen in game.
   - Fix: make `near_player` public and ask it at the same place: `job.crowded = cdr_burn.near_player(body) or cdr_burn.bystander(...)`.
   - To decide: as with stalkers, the NPC would give up about 10 s after the pouring and the body would stay unburned. A player could so keep any body from burning by standing there.
   - Check: unit test as "review 11-4", with the player instead of a stalker.

2. **The ash pile can appear at the old place, metres from where the body burned** (low; reproduced; the standing case is new in 1.1.3).
   - Trigger: the player drags a burning body away and stays within the fire radius + 1 m of it until the burning time is over.
   - Cause: [move_fire](../../src/gamedata/scripts/cdr_burn.script#L608) now waits for the player, and [to_ash](../../src/gamedata/scripts/cdr_burn.script#L247) uses the fire's saved place. Before 1.1.3 this happened only while the body was still moving at the end, or with a stalker beside it.
   - Reproduced: body dragged 4 m, player beside it: the body is released there, the ash pile appears 4 m away.
   - Fix: the pile hurts nobody, so it needs no waiting. In `to_ash`, when the body is online, still the same one and more than `MOVED` from the fire, take its present place (position, vertex, ground height, tilt) first. The code for this is already in `move_fire`; move it into a small function both use.
   - Check: unit test with the numbers above; then the existing test "review 7" (fire on another level) must still pass.

## Nits

- [finalize](../../src/gamedata/scripts/cdr_scheme.script#L2356): an NPC that is called away on its walk home, after it lit the body, logs "lost the drag of body ...: another action took over (phase burn)", also with the debug log off. Nothing was lost. Skip the line when `job.lit`.
- `near_player` and `bystander` use the present MCM radius, `move_fire` places the zone with the fire's own radius (`f.r`). They differ only when the radius is changed while a body burns.
- The readme says that nobody lights a fire where a living stalker stands; it does not say what happens with the player. Add it after the decision on 1.
- `cdr_body_fire.pg` is used by nothing but is in `src\` (known, deleting needs Expand's OK).

## Checked without a finding

- Flame hand-over (15-1), against the baseline engine (`ParticleGroup.cpp`, `ParticleEffect.cpp`, `script_particles.cpp`): after `stop_deffered()` a group starts no further effects and ends by itself; `play_at_pos()` clears that state, so the object can be used again. Both objects of a flame are stopped when the fire ends and when the level is left.
- `set_ticking(false)` clears `quick`; `free_why` runs only with the debug log on.
- Pull, carry, toss and route callbacks: each is registered once and removed when its last body is gone, when an NPC or body goes offline, and on leaving the level.
- Claims, calls, teams, drop-point reservations and tosses on interruption, a late helper and going offline.
- Giant team: joining, pose, lift, turn, wide way, and the change of drop point.
- A body at the limit of fires stays unburned: intended, and said in the MCM hint.
- `tools\lua-test.ps1`: 3 files, 101 tests, 0 failed. `tools\mod-check.ps1`: 0 errors, 3 warnings (upvalues 55 / 51 / 55 of 60).

## Not covered

- Anything in game. The new flame hand-over and the waiting zone have no recorded run.
- Base GAMMA in game, `gamma-dev2`, Python tools, models, motions, textures, the Russian texts.

## Recommended order

Expand's decision on 1, then 1 and 2 with their unit tests and the log line, all still in 1.1.3 (not built yet). Then one autotest launch with pictures: a burning rat, a body lit by spreading.

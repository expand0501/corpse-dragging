# Ninth code review 2026-12-19 (burning, throwing, tossing, hand-warming: everything after 1.0.0)

Mod: Corpse Dragging, commit 342bba1 (1.1.0 work in progress; `mod.json` still says 1.0.0). Scope: the script changes since
1.0.0 (31cce8d): `cdr_burn`, `cdr_fuel`, `cdr_toss`, `cdr_warm`, `cdr_settings`, `cdr_mcm`, `cdr_bodies` in full, the diff of `cdr_scheme`,
`mod_system_cdr_fire.ltx`, the MCM string ids. Engine facts: xray-monolith baseline; vanilla 1.5.3. MO2 profiles looked up in the index:
`Claude Test` (active) and `G.A.M.M.A`. No game launch.
Status: findings 1-7 fixed offline on 2026-12-19 (unit tests `review 1`-`review 5` in `helpers_test.lua`, `review 6`/`7` in `burn_test.lua`; all 74 tests pass); not yet seen in game. The question for Expand and the release list are still open. "Reproduced" = an offline probe with the fake worlds of `tests\unit` (not added to them).

No crash found. `tools\mod-check.ps1`: 0 errors. `tools\lua-test.ps1`: all tests pass (none covers the cases below).

## Findings

1. **A body held for a toss can catch fire in the NPCs' hands** (medium; the missing guard is reproduced, the whole chain is inference).
   - `may_burn` ([cdr_bodies.script:330](../../src/gamedata/scripts/cdr_bodies.script#L330)) protects a body only while its drag reported in the last 3 s
     (`jobs`). The phases `toss` and `heave` never call `touch`, so the protection ends after 3 s; a toss waits up to `toss_wait` (40 s) and plays 6 s.
   - Trigger: another fire starts within the merge radius during that time (a body thrown on the pile before catches fire 5 s after it landed) and
     looks for bodies 5 s later. The held body lies 1.1 m outside the fire's radius, so it is in reach.
   - Consequence: the fire zone appears on the body between the two NPCs and stays there when the body is thrown.
   - Fix: `may_burn` also refuses a body with a live claim (`claim_npc[id]` and now < `claim_until[id]`); `toss_begin` and `heave_begin` set it.
     This covers the dragger that is pouring fuel too.
   - Check: unit test, body in phase `toss` for 3.5 s: `may_burn` false (now true). In game: two tosses onto one fire in a row.

2. **An interrupted toss or throw leaves the body unburned beside the fire until the next load** (medium; reproduced).
   - `dropped` marks the body delivered first. When combat, danger or the player's loot window then ends phase `toss` or `heave`, `end_job` only lets
     go: no `cdr_burn.on_drop`, no `thrown`, and no NPC takes a delivered body again. The fire's one look for bodies is over by then.
   - The MCM hint of "Fire spreading distance" promises that a body this near catches fire. A body that fell 1.1 m from the edge does not.
   - Fix: in the `toss` / `heave` branch of `end_job`, when the body was not thrown, call `cdr_burn.on_drop(body)`: near a fire it only puts the body on the waiting list.
     The list already waits for a closed loot window.
   - Check: unit test, combat in phase `toss`: the body is on the waiting list.

3. **NPCs that go offline during a toss stay "at another toss" until the next load** (medium; reproduced).
   - The engine runs no `finalize` for an NPC going offline, so `on_npc_offline` ([cdr_bodies.script:703](../../src/gamedata/scripts/cdr_bodies.script#L703))
     cleans up. It knows teams and claims, not `tosses`; `on_unregister` (723) does not clear them either.
   - Trigger: the player walks away while a toss waits or runs. Consequence: `toss_call` and `free_near` skip that helper for the rest of the session
     (no toss, no hand-warming), and the toss's `actor_on_update` callback stays registered (cheap, it returns at once).
   - Fix: in `on_npc_offline` end every toss whose leader or helper is this NPC (`tosses[body_id] = nil`, `cdr_toss.stop(body_id)`); in `on_unregister`
     the same for the body id. A leader killed on the spot is covered when its body goes offline; clear it in `on_death` as well to be exact.

4. **The same for hand-warming** (low; reproduced). `places` in `cdr_warm` keeps an NPC that went offline at a fire, `taken()` looks through the places of
   all fires, so that NPC is never a guest again before the next load, and its place stays occupied. Fix: one function in `cdr_warm` that removes an NPC from
   `places` and `called`, called from `on_npc_offline`.

5. **A toss helper is still offered other bodies** (low; reproduced). `engaged` ([cdr_bodies.script:410](../../src/gamedata/scripts/cdr_bodies.script#L410)) checks
   claims and teams, not tosses. The helper, when nearest, is called for another body, cannot come, blocks it for 6 s and is then kept off it for 120 s; a giant's team
   is formed with it and dropped. Fix: test `tosses` in `engaged`; the two hand-written loops in `free_near` and `toss_call` can then go.

6. **The end of a fire can delete a living NPC** (low probability, hard to recover; release of a living object reproduced, id reuse in play is inference).
   - `release` ([cdr_burn.script:163](../../src/gamedata/scripts/cdr_burn.script#L163)) checks id and section only. Vanilla `release_body_manager` releases all listed dead
     bodies before a level change while our fire record lives on; a new stalker of the same section (`sim_default_*`) that gets the freed id is released when
     the fire turns to ash. Vanilla checks `alive()` at the same place.
   - Fix: for the body, skip the release when the server object is alive. Unit test: living object with the body's id survives.

7. **An ash pile made while the player is on another level gets an AI vertex of the wrong level** (low; reproduced; effect in game unknown, probably none visible).
   `to_ash` ([cdr_burn.script:189](../../src/gamedata/scripts/cdr_burn.script#L189)) asks `level.vertex_id` with the other level's coordinates and uses `f.lv` only when that fails.
   Fix: always use `f.lv`.

## Question for Expand

- With `max_fires` = 1 (allowed in MCM) a body thrown onto the fire, or dropped beside it, never burns: it waits for a slot, the slot comes free only when that fire ends,
  and then no fire is near. The same happens at any limit when the fire next to the body is the one that ends first. `docs\notes.md` and a unit test describe this rule
  ("waits while that fire burns"), so it is not listed as a bug. Option: light the waiting body when the slot comes free by the end of the fire beside it.

## Before the release of 1.1.0

- `README.md`, both `src\README_*.txt` and both `docs\discord_*.md` say or imply that nothing is saved and bodies keep their loot. 1.1.0 saves fires (`m_data.cdr_burn`) and
  spawns zones and ash piles, and burning destroys the inventory. Removing the mod mid-playthrough should still load: the baseline engine skips saved objects of an unknown
  section with a log line (`alife_object_registry.cpp`, code read, not tried).
- `tools\__pycache__\*.pyc` are in git: remove them and ignore the folder.
- Version numbers (`mod.json`, `cdr_settings`, readmes).

## Checked without a finding

- Every engine function the new code calls exists in the baseline (attachments, `script_light`, shaders, anomaly flag, `iterate_nearest`, physics elements).
- Callbacks: the per-frame ones are registered only while something pours, burns or is tossed; changes to the tables during their loops only remove entries.
- Save and load: only plain tables; visuals restart on the first update; fires on another level show no smoke or light.
- `guard_scan` / `guard_release`: the flag is given back in the same check in which the last fire ends.
- Warming NPC called to a drag or toss: the job is replaced without a new `initialize`, place and motion are given up first.
- Fling, throw and toss failures (no motion, no place, no physics, fire gone) each end in "lit as usual" or a plain end.
- MCM: both languages have the same 112 string ids; every option has a title (the five `throw_*` ids without one have no option on purpose).

## Not covered

Anything in game; `cdr_pull`, `cdr_carry`, `cdr_route` (unchanged since the earlier reviews); the Python tools, models, motions and textures; the wording of the Russian strings.

## Recommended order

3, 4 and 5 together (one clean-up place), then 1, 2, 6, 7, each with a unit test; then one autotest launch with the open checks of steps 6 and 7.

# Thirteenth code review 2026-12-19 (whole mod, weight on the uncommitted fixes of the twelfth review)

Mod: Corpse Dragging, commit 5ea22ac + uncommitted changes (fixes for 1.1.2; `mod.json` still says 1.1.1). Date: 2026-12-19. MO2 profiles: `Claude Test` (active) and `G.A.M.M.A`.
Read in full: all eleven scripts, `mod_system_cdr_fire.ltx`, the English readme, the English MCM texts from "Burning bodies" on, the uncommitted diff with its tests. No game launch, no mod code changed.
Status: findings 1-3 and the nits fixed offline (Expand's OK for 2 given 2026-12-19; unit tests added, not seen in game). "Reproduced" = an offline probe with the fake worlds of `tests\unit` (not added to the tests).

The three fixes of the twelfth review do what they say. Finding 1 is the gap fix 12-2 leaves: it covers stalkers only, before the loot window opens.

## Findings

1. **A burning mutant can disappear while the player's skinning animation still uses it: possible crash** (medium: rare, but a crash; the early release is reproduced, the crash is inference).
   - Trigger: the player takes parts from a burning mutant and its burning time is over when the window closes, or ends during the knife animation that follows. Because the body is held while the window is open, the first case happens whenever the window stays open past the burning time.
   - Cause: [tick](../../src/gamedata/scripts/cdr_burn.script#L491) releases the body on its next check, at most 1 s after the window closes. `is_open` is false then, and [search_pending](../../src/gamedata/scripts/cdr_bodies.script#L277) only knows bodies used through `npc_on_use`, never mutants.
     Reproduced: window open at 100 s of a 60 s fire = body there; 1 s after closing = released.
   - FDDA Redone (`liz_fdda_redone_mutant_skinning.script`) keeps the mutant's game object and starts its knife animation after the window closes. It reads a bone at the start and places blood on the body at 35, 56, 73 and 77 % of the animation.
     The engine deletes the script object in `CGameObject::net_Destroy` (`GameObject.cpp`), so even FDDA's own check `target:id() == 65535` reads freed memory (verified in the baseline engine).
   - Who is affected: FDDA's skinning animation is on in base GAMMA's saved MCM values (`gamma-main`) and off in Expand's current ones, so a test with Expand's settings cannot show it.
   - Fix: remember when the mutant's window was last seen open or its use key pressed, and let `search_pending` also return true for about 10 s after that. Only the burning asks this, dragging does not change. The body burns a few seconds longer.
   - Check: unit test (window closed after the burning time: body still there at 1 s, gone after the hold). In game with FDDA skinning on: hold the window past the burning time, take a part, close. No crash in one run proves little; the log line "body is ash" must come after the animation.

2. **A body that comes to lie beside a fire more than 5 s after it was lit never catches fire from it** (low; reproduced).
   - Trigger: an NPC or mutant dies in or beside a burning fire (also from the fire itself), or the player drags a body to it (Shift + use).
   - Cause: [spread](../../src/gamedata/scripts/cdr_burn.script#L426) looks at the list of dead bodies once per fire, 5 s after its start. Only bodies brought by this mod's NPCs are added later. Reproduced: body beside the fire from the start = burning; from 8 s on = not burning after 40 s.
   - Consequence: the readme and the MCM hint say without a limit that a dead body this close catches fire, "also one that lies in the flames". Visible as an unburnt body lying in the fire. After a save and load the fire looks again, so it can burn then.
   - Fix: let each fire look again every 5 s (`l.scan_ms = now + SPREAD_MS`). Cost: the known dead bodies (a few dozen ids) per burning fire every 5 s, no new engine query type. This is a repeated scan and a visible change of behaviour, so it needs Expand's OK. Otherwise say in the readme that only bodies lying there when the fire starts catch fire.
   - Check: unit test with the numbers above.

3. **An NPC walking home from a fire can count as free when a second one leaves the same fire** (low; the overwritten claim is reproduced, the effect in play is code reading).
   - Cause: after warming its hands every NPC claims the same burning body ([warm_step](../../src/gamedata/scripts/cdr_scheme.script#L1746)) so that it is not called elsewhere, but [claim](../../src/gamedata/scripts/cdr_bodies.script#L199) holds one NPC per body. The second claim replaces the first. Reproduced: the first NPC is refused as a helper, and offered again once the second has claimed.
   - Consequence: the first NPC is called to a body or a toss while it cannot answer (it walks up to 40 s). A body waits 6 s longer and that NPC is kept off it for 2 minutes. A toss can wait its full 40 s and then be lit as usual.
   - Fix: do not use the body's claim for the way home. Keep a small table of NPCs on their way home in `cdr_bodies`, asked in `engaged`, cleared in `end_job` and when the NPC goes offline.
   - Check: unit test: two NPCs leave one fire, neither is offered by `free_near` until its job ends.

## Nits

- `cdr_warm`: the new `warming` repeats the loop in `taken`; `taken` can call it.
- `tests\unit\burn_test.lua`, test "review 12-1": the comment after `npc(w, 3.4)` is a leftover thought ("inside radius 2 + 0.1 only when seen from the body?").
- `CHANGELOG.md` has no 1.1.2 entry yet, and the version is still 1.1.1 in `mod.json`, `cdr_settings` and the readmes. Due before the build.

## Checked without a finding

- Fix 12-1: only NPCs with a place at a fire count less, sitting and trading ones stay protected. Fix 12-3: the body is offered to the fire only before the release, after the job's claim is gone.
- `cdr_scheme` 640-760 (turn of the giant), not read in the twelfth review: limits of the two ways round, blocked points, end of the arc.
- `cdr_pull`: swapping the state of several drags, failed starts, a drag that ends inside the frame loop. `cdr_carry`, `cdr_toss`, `cdr_route`, `cdr_fuel`: guards, clean-up, callbacks removed.
- Claims, teams, tosses and places over interruption, going offline, switch off and level change (apart from finding 3).
- The less common engine functions used (attachments, script light, shader swap, anomaly flag, material ray, torque) exist in the pinned baseline engine.
- `tools\mod-check.ps1`: 0 errors, 3 warnings (upvalues 55 / 51 / 55 of 60). `tools\lua-test.ps1`: 3 files, 0 failed; none covers the findings above.

## Not covered

Anything in game; whether the per-frame tuning looks right; Python tools, models, motions, textures; the Russian texts; a built ZIP; `gamma-dev2` (nothing is replaced or patched).

## Recommended order

1 first (crash), then 3, then Expand's decision on 2; each with a unit test, all in 1.1.2 with the fixes already made. Then one autotest launch with the burning checks still open (`docs\test-list-1.1.0.md`).

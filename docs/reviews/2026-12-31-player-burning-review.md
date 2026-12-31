# Corpse Dragging 2.1.0-test6: review of the player's burning

Date: 2026-12-31. State: commit `2f2dcb1`; scope: everything new since `v2.0.3` (`cdr_player` whole, the changes in six other scripts, configs,
their callers). MO2 profile: `Claude Test`. Method: two readings (line by line, event by event), 27 suspicions, each checked by a third
reading that tried to disprove it; offline probes, some with FDDA Redone's real scripts. No game run.

Verdict: **fix, then check.** Findings 1-4 are fixed in code with offline tests that failed before; not seen in game.

## Fixed

1. **High, reproduced: "Pour on the body" in the item menu never worked with FDDA Redone.** Its backpack motion loops while the inventory is open and
   ends only after it closed, so the hands were "not free" at the moment of the choice. Without a backpack it failed with a detector in the hand.
   Now the choice is remembered and the pouring begins when the hands are free, within 6 s. `cdr_player` `pour_from_menu`, `order_step`, `hands_free`.
   The autotest missed it: it calls the function without an open inventory.
2. **Medium, reproduced: without a smoke motion the ember flew 1.5 s after the cigarette was used.** Plain Anomaly, and FDDA Redone with joints, cigars
   and tobacco. The game's own effect plays no hand motion. Now its length is read from `plugins\actor_effects.ltx` (about 9.7 s), and no scene
   starts while such an effect of any item runs (it gives the keys back in the middle). `effect_ms`, `hands_free`, `smoke_step`.
3. **Medium, reproduced: the keys over a body beside a fire burned it for nothing,** also one the fire spares (a friend of whoever lit it). The question
   "may it burn" put the body on the fire's list. Now the player's question changes nothing. A body that fire will not take can be poured on and lit
   by the player as any other. `cdr_burn` `on_drop`, `is_reached`.
4. **Medium, by source (engine `PHShell.cpp:1256`), test with made-up places: burer, chimera and the big pseudogiant were looked for beside the body.** They have no `bip01`
   bones, and the object's own position lies a standing height off the root bone: "Step closer", a wrong step, and for all their fires, the NPCs' too,
   the damage zone beside the body. Now read from the bones they have. `cdr_burn` `fire_point`, `cdr_player` `BONES`. How far off it was in play is not measured.

## Known limits (low; not fixed)

- A match is used up for nothing when somebody steps up to the body during its 3 s, or when a dropped cigarette lights the body meanwhile (reproduced).
- The player dies while the match or cigarette is in the air: it hangs still on the death screen. If another mod prevents the death, the body burns (reproduced).
- A second smoke within 15 s of a cigarette dropped too near: the first is forgotten (reproduced).
- "Cigarettes light soaked bodies" switched off during a smoke still acts for that one (reproduced).
- A tiny psi hit that another mod cancels may break the pouring off (reproduced). A real hit does so on purpose.
- The bong counts as a cigarette (source).
- "Your hands are not free" while the weapon plays its idle fidget, after 20 s of standing still; the second press works (source).
- The last half step (up to 0.7 m) has no collision: through a thin low fence it is possible (source).
- A pseudogiant's team that was called just before the player pours counts as busy until the body is dry or ash (reproduced).
- An NPC only called to a body, not there yet: "Somebody is busy with this body", up to 6 s (reproduced).
- A looter can come during the pouring only with the game's "NPC loot distance" at 0 or 1 (source).
- FDDA Redone's option "allow skip abuse": the throw may play over the next item's motion (read).
- Switched off in the half second of a flight: the message is "This body must not be burned" (reproduced).

## Disproved

Drying after a load (the engine saves the ragdoll's bones), the roof judged at an old place, a missing empty canister (the game leaves none
either), the weapon coming up during the pouring.

## To check in the game

- Item menu from the real inventory, with a backpack, and with a detector in the hand.
- A dead chimera, burer and big pseudogiant: pouring and lighting; the fire's damage zone at the body.
- Save and load with a soaked body: no "it was moved" in the log.

## Not covered

Quark's source, `dev2`'s item scripts, other mods' key handlers, models, motions, particles, the wording of texts; the scripts of dragging and burying beyond
their calls into this feature.

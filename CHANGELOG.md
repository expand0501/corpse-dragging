# Changelog

## 1.1.0

Test build: burning dead bodies (switch in MCM, on by default).

- After an NPC has dragged a body out of the camp, it pours fuel on it and lights it. The fire burns for the set time, then an ash pile is left (own model per kind of body). Settings in MCM: burning time, ash time, fire radius, light, shadow, number of fires at once, spreading distance.
- A fire spreads to other dead bodies within the spreading distance, also to one that lies in the flames.
- A drop point near a burning fire: a light body is thrown onto it by one NPC (tushkano and rat are flung from the hand), a heavy body by two NPCs. A throw or toss that is interrupted leaves the body to the fire beside it.
- The NPC that lit the body warms its hands at the fire for a while; up to a set number of idle NPCs of its camp join (MCM).
- Nobody lights a fire where a living stalker stands within the fire radius + 1 m: the NPC waits until they leave, else the body stays unlit.
- With burning on, bodies are never dragged to a drop point inside another camp; if every point is in another camp, the body stays.
- Stalkers keep out of a burning fire.

## 1.0.0

First stable release. Changes since 0.3.0:

- The dragger's hand is closer to the part of the body it holds, for stalkers and most mutants.
- Several bodies can be moved at the same time. MCM option "Bodies moved at the same time" (1-5, default 2, all camps together). Each NPC heads for its own drop point. Two NPCs with a pseudogiant count as one, and only one such pair works at a time.
- Tushkano and rat bodies are no longer left lying: an NPC picks them up by the tail and carries them out of the camp in its hand. MCM option "Carry small mutants" (on by default); off = they stay. The karlik is never moved.
- A pseudogiant is dragged by two NPCs together, each holding one hind leg. The body waits until two NPCs of the camp are free at the same time. MCM option "Two NPCs drag a pseudogiant" (on by default); off = one NPC, as in 0.3.0.
- Time limits for the walk to the body and for the drag now grow with the distance and the NPC's speed (before: fixed 60 s and 90 s), so large camps and slow, heavy bodies are not cut off.
- Bodies that were already dead when the save was loaded are taken out too.
- A mutant whose skinning window you have open is left alone, like a stalker's body with its loot window open.
- A body dropped at its drop point is not picked up again by a neighbouring camp until the next load.
- A mutant that was not skinned yet now waits like a body with loot (60 s by default), so there is time to butcher it. A skinned one is taken after 5 s.
- With the drag animation off, one NPC drags a pseudogiant, also with "Two NPCs drag a pseudogiant" on.
- Bodies that carry a quest item are never moved.
- Fix: switching the mod off in MCM now drops a body that is being dragged.
- Fix: an NPC whose model lacks the drag animation no longer joins a pair for a pseudogiant (the pair could not hold the body); another pair is called.
- An NPC you recruit while it drags a body lets go of it.
- Fix: an NPC that had been standing at its post could turn back to it in the middle of a drag.
- Fix: the wait for a partly skinned mutant did not always start again after you had its skinning window open.
- Fix: a mutant living in the camp could be called as a helper; it never came and the body waited longer.
- Fix: an NPC that was gathering an item or helping a wounded one could be chosen, then end another NPC's drag when it got going.
- Fix: a called NPC that did not come was chosen again and again; now another one is called for the next 2 minutes.
- Fix: after a helper went offline on its way, the body could stay blocked (a pseudogiant until the next load).
- Fix: bodies could stay lying while free NPCs stood by, because a stalker had marked them for looting and never went. The mark now holds a body only while that stalker is on the way to loot it.
- Fix: one NPC that could not reach a body blocked it for the whole camp for 30 s.
- Fix: one NPC that may not leave the base (the game keeps it inside a zone) blocked the body for the whole camp; now another one is called. Where this holds for every NPC, as it may in Skadovsk or Yanov, bodies stay.
- NPCs in scripted scenes or fixed poses (`remark` jobs) no longer drag: they did not go back to their place afterwards.
- Fix: a loot window that opens late (FDDA Redone, random search time) did not protect the body.
- A stash or car trunk you open does not count as the loot window of a body you used earlier without it opening.
- A drag that runs out of time leaves the body alone for 2 minutes, like any other failed drag.

## 0.3.0 (prerelease)

0.2.6 was a test build and was never published; this entry covers everything since 0.2.5.

- New drag animation `cdr_drag_pull_0` (`cdr_drag.omf`, plus speed copies in `cdr_drag_speeds.omf`): the NPC crouches and walks forward, chest turned, pulling the body behind it with one hand. MCM option "Drag animation" (on by default); off = the engine's backward walk facing the body.
- New pull model: a velocity servo on the body's chest and a grip servo that lifts the collar to the hand. Far less jitter, the body no longer ends up in the NPC's legs.
- Mutants are dragged too, with a tuned pull per type: dog, pseudodog, psy dog, cat, snork, burer, controller, bloodsucker, psysucker, flesh, boar, fracture, lurker (kikimora), chimera, pseudogiant. Never dragged: tushkano, rat, poltergeist.
- Drag speed (MCM "Heavy bodies", one checkbox per type): a light body is dragged at a crouching run, a heavy one at a crouching walk. By default only boars, chimeras and pseudogiants are heavy. Speeds follow the dragger's own movement speeds, so the mod fits both base GAMMA and builds with changed NPC speeds.
- Default drop distance outside the camp is now 30 m (was 15 m).
- One NPC drags each body. Traders and other service NPCs (mechanics, medics, guides, companions) never drag.
- The NPC gives up a body it cannot reach (an anomaly field in the way, a body far from its object) and another NPC takes it after 120 s.
- A body that snags is dropped cleanly. The pseudogiant's limit is 5 m (its body trails far behind).
- Other NPCs no longer loot the body while it is dragged; a dead or offline looter no longer blocks a body.
- A dragger no longer loses its drag to the vanilla meet (greeting) action.
- Fix: crashes ("lua recovery" quits) right after a burer or chimera kill: a missing bone id was passed to the engine.
- Russian MCM: the lurker checkbox is now labelled "Snork" (as in the Russian game text).

## 0.2.5

- Drag animation: the dragger holds the body in front of it with both hands while walking backward (new motion `cdr_drag_walk_0` in `cdr_drag.omf`, built from the vanilla backward walk with the hands pose of a vanilla item-holding motion). First version, the look may need tuning.
- New MCM option "Drag animation" (on by default): off = plain backward walk as in 0.2.4.
- Not yet tested in game: whether the motion plays on every stalker model and follows the path.

## 0.2.4

- Fix: no drag could start in 0.2.3: the ground-material check called `level.pick_material` with 3 arguments instead of 4, so every drop-point check threw an error inside the scheme's evaluator.
- Fix: vanilla looting pre-empted the drag while the body still had loot; the scheme no longer requires `corpse_exist = false` and has a lower action weight.
- Fix: an NPC on a `walker` scheme stood still on the way to the body; the approach now re-sends the walk state.
- Fix: `[CDR]` log lines with several values printed only the first one.
- Debug log only: `takeover state:` line with the NPC's current action and evaluators when the drag starts.
- Tested by autotest only, not yet by hand in game. `ROAD_WORDS` is still a guess (only `materials\earth` seen).

## 0.2.3

- Drop spot off the pavement: one downward ray per candidate point (16, once per job start) reads the ground material; soft ground is preferred over asphalt / concrete. If every point is paved the nearest one is used. New MCM option "Drop bodies off the pavement" (on by default).
- The game's real material names are logged once each as `[CDR] ground material <name>`; the road word list in `cdr_bodies.script` (`ROAD_WORDS`) is a guess until Expand's test shows the names.

## 0.2.2

- No line of sight needed any more: for each tracked dead body in a camp, the idle NPC of that camp nearest to it (that can reach it) is chosen to drag it out.
- Fix: the error "IterateInventory non-CInventoryOwner" for mutant bodies (mutants have no inventory, so they count as empty).
- Drags that end early are now always logged with the reason (`[CDR] ... gave up / stopped / lost the drag`), also without the debug option.
- Limit: only bodies that died while the level was loaded are tracked (bodies from before a save load are not).

## 0.2.1

- A body that still has items waits (MCM, 60 s) from its death or from the moment the player closes its loot window; an empty body is dragged after a 5 s settle time with no wait.
- A body whose loot window is open is never dragged; if it is being dragged when opened, the dragger lets go.
- Removed the MCM option "leave a looted body alone" (replaced by the rules above).

## 0.2.0

- First real version: idle NPCs of a base or camp drag dead stalkers and mutants out of it and drop them beyond the camp edge. No custom animation yet.
- New GOAP scheme `corpse_dragging` (own scripts, no vanilla file replaced), pull physics from the 0.1 test, bodies and camp rules in `cdr_bodies`.
- MCM: on/off, wait before dragging, leave a looted body alone, drop distance, pull strength, debug log.
- Removed the numpad test script.

## 0.1.1

- Fix crash on grab: the Quark engine's physics_shell has no get_mass; the body mass is now summed from its elements.

## 0.1.0

- Temporary physics test: pull a dead stalker or mutant with numpad keys. Not the finished mod.

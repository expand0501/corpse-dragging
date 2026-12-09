# Changelog

## 0.2.6

- The NPC now walks backward facing the body (drag state `sneak_no_wpn` + `look_position`, head turn at most about 57 degrees) and pulls the body by both forearms (strength shared; default pull strength 1.0, less jitter than 2.0).
- Other NPCs no longer loot the body while it is dragged (vanilla flag `corpse_already_selected`).
- A dragger no longer loses its drag to the vanilla meet (greeting) action.
- MCM option "Drag animation" removed (Expand, 2026-12-10): the custom full-body motion overrides the engine's backward-facing and twisted the body, so only the engine's own backward walk is used. `cdr_drag.omf` is no longer played.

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

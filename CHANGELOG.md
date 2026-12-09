# Changelog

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

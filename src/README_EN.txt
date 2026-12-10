Corpse Dragging 0.3.0 by Expand

Idle NPCs of a base or camp drag dead stalkers and mutants out of it, drop them beyond the camp edge and go back
to what they were doing. Loot stays on the body. The dragger crouches and pulls the body behind it with one hand
(own animation, MCM option).

Rules, short:
  - Only a body lying inside a camp or base (a smart terrain marked as a base, or with a campfire) is dragged.
  - A body that still has items in it waits 60 s first (MCM), counted from its death or from the moment you close its
    loot window, so you can loot or butcher it. An empty body is dragged after a short settle time (5 s), no wait.
  - A body whose loot window you have open is never dragged; if it is being dragged when you open it, they let go.
  - One NPC drags each body: the free, non-hostile NPC of that camp nearest to it. Companions, traders and other
    service NPCs (mechanics, medics, guides) never drag.
  - Dead stalkers, zombies and mutants are dragged. Never: story NPCs, task targets, hostages, tushkano, rats,
    poltergeists.
  - A light body is dragged at a crouching run, a heavy one at a crouching walk (MCM, per type; by default only
    boars, chimeras and pseudogiants are heavy).
  - Combat, danger, a wound or a snagged body ends the drag. An NPC that cannot reach a body gives up; another one
    tries after 2 minutes.

Install: MO2, any priority.
Settings: MCM > Corpse Dragging (on/off, wait time, drop distance (30 m by default), off-pavement drop, drag
animation, pull strength, heavy body types, debug log).
Mid-playthrough: safe to add and remove; nothing is saved in your save file.

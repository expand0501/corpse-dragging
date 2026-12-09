Corpse Dragging 0.2.4 by Expand

Idle NPCs of a base or camp drag dead stalkers and mutants out of it, drop them beyond the camp edge and go back
to what they were doing. Loot stays on the body.

This version has no custom drag animation yet: the NPC walks with its normal animation, looking at the body.

Rules, short:
  - Only a body lying inside a camp or base (a smart terrain marked as a base, or with a campfire) is dragged.
  - A body that still has items in it waits 60 s first (MCM), counted from its death or from the moment you close its
    loot window, so you can loot or butcher it. An empty body is dragged after a short settle time (5 s), no wait.
  - A body whose loot window you have open is never dragged; if it is being dragged when you open it, they let go.
  - Story NPCs, task targets and hostages are never dragged. Companions never drag.
  - Combat, danger, a wound or a snagged body ends the drag.

Install: MO2, any priority.
Settings: MCM > Corpse Dragging (on/off, wait time, drop distance, pull strength, debug log).
Mid-playthrough: safe to add and remove; nothing is saved in your save file.

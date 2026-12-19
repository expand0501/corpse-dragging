Corpse Dragging 1.1.0 by Expand

Idle NPCs of a base or camp drag dead stalkers and mutants out of it, drop them beyond the camp edge and go back
to what they were doing. Loot stays on the body. The dragger crouches and pulls the body behind it with one hand
(own animation, MCM option).

Rules, short:
  - Only a body lying inside a camp or base (a smart terrain marked as a base, or with a campfire) is dragged.
  - A body that still has items in it, or a mutant not skinned yet, waits 60 s first (MCM), counted from its death or from the moment you close its
    loot window, so you can loot or butcher it. An empty or skinned body is dragged after a short settle time (5 s), no wait.
  - A body whose loot or skinning window you have open is never dragged; if it is being dragged when you open it, they let go.
  - A body you move yourself (Shift + use) is not protected: NPCs may still take it.
  - One NPC drags each body: the free NPC of that camp nearest to it. Companions, traders and other
    service NPCs (mechanics, medics, guides) never drag.
  - Up to 2 bodies are moved at the same time, in all camps together (MCM, 1-5).
  - A pseudogiant is dragged by two NPCs together, each holding one hind leg. It waits until two NPCs of the camp are
    free at the same time, so in a small camp it may stay where it lies (MCM; off, or drag
    animation off = one NPC drags it).
  - A tushkano or rat is picked up by the tail and carried out in the hand (MCM; off = it stays where it lies).
  - Dead stalkers, zombies and mutants are taken out. Never: story NPCs, task targets, hostages, bodies
    with quest items, poltergeists, karliks.
  - A light body is dragged at a crouching run, a heavy one at a crouching walk (MCM, per type; by default only
    boars, chimeras and pseudogiants are heavy).
  - In some bases the game does not let NPCs leave the base grounds (for example Skadovsk and Yanov). Bodies may stay
    where they lie there.
  - Combat, danger, a wound or a snagged body ends the drag. An NPC that finds no way to a body gives up and is not
    sent to it for 2 minutes; another one may take it at once. A snagged body is left alone for 2 minutes.

Install: MO2, any priority.
Settings: MCM > Corpse Dragging (on/off, bodies moved at the same time, wait time, drop distance (30 m by default), off-pavement drop, drag
animation, carrying small mutants, two NPCs for a pseudogiant, pull strength, heavy body types, debug log).
Mid-playthrough: safe to add and remove; nothing is saved in your save file.

Corpse Dragging 2.1.0-test1 by Expand

Idle NPCs of a base or camp drag dead stalkers and mutants out of it, drop them beyond the camp edge and go back
to what they were doing. The dragger crouches and pulls the body behind it with one hand (own animation, MCM option).
New in 1.1: the NPCs then burn the body (MCM, on by default). Loot stays on the body until it burns; with burning
off it stays for good.
New in 1.4: stalkers the NPC's faction is not hostile to are buried instead (MCM, on by default).

Rules, short:
  - Only a body lying inside a camp or base (a smart terrain marked as a base, or with a campfire) is dragged.
  - A body that still has items in it or that nobody has searched yet, or a mutant not skinned yet, waits 60 s first (MCM), counted from its death or from the moment you close its
    loot window, so you can loot or butcher it. A searched, empty body or a skinned one is dragged after a short settle time (5 s), no wait.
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
  - Combat, danger, a wound, a wounded friend to help or a snagged body ends the drag. An item it sees on the way is picked up
    afterwards. An NPC you talk or trade with is not sent to a body.
  - An NPC that finds no way to a body gives up and is not
    sent to it for 2 minutes; another one may take it at once. 
    A body that gets caught (gate, corner) is worked free: the NPC stops and pulls it back the way it came. If that fails, the
    body is left alone for 2 minutes and then dragged in another direction; after 3 failed drags it stays there until the next load.
  - Nobody starts dragging while a living enemy (a hostile stalker or mutant, or you if the NPC is hostile to you) is
    within 40 m of it, so camps do not tidy up in the middle of a firefight (MCM: switch and radius, 10-100 m).

Burying (MCM, on by default; off = everybody is burned):
  - Neutral and friendly stalkers are buried, seen from the faction of the NPC that does the work, not from yours. Enemies,
    zombified stalkers and mutants are burned.
  - The NPC digs beside the body for about 65 s (MCM) and throws the earth on it until a mound covers it. The body and
    everything on it are gone then, so loot what you want first. A cross with a gas mask is set on the grave.
    The grave stays 30 minutes (MCM).
  - No soft ground outside the camp: the body is only dragged out. An interrupted grave is finished later by another NPC of the camp.

Burning (MCM "Burn dragged bodies", on by default; off = these bodies are only dragged out):
  - The NPC pours fuel on the body it has left outside the camp and lights it. It burns 3 minutes (MCM), then an ash
    pile stays for 10 minutes (MCM). The body and everything on it are gone for good once it has burnt, so loot what
    you want before it has burnt down. A body whose loot window you have open is not lit. A body under a roof is not lit.
  - If the NPC is called away before it has lit the body, another NPC of the camp comes and lights it, also after a load. When
    five have come in vain, the body stays. The same for a body let go between the camp and its drop point: it is lit, or
    buried, where it lies (no grave on a road or under a roof: it stays there).
  - The fire hurts anyone who stands in it, you too (radius 1.5 m, MCM). Stalkers walk round it.
  - A dead body within 3 m of a fire (MCM) catches fire from it by itself, also one that lies in the flames.
  - The fire leaves burnt ground, and the grass around it sinks until the ash is gone (DirectX 10/11). Screen Space Shaders is
    recommended, not required: without it the grass stays and low things in the burnt patch get dark too.
  - At most 4 bodies burn at the same time (MCM). A high number costs FPS: every fire has flames, smoke and light.
  - When a fire already burns near the drop point (15 m, MCM), the NPC drags the body to it and throws it on. A light
    body is thrown by one NPC (by default dogs, pseudodogs and cats; MCM, per type), any other by two together: the
    dragger waits up to 40 s (MCM) for a free helper of its camp. Tushkanos and rats are flung from the hand.
    Pseudogiants, boars, fleshes, chimeras and kikimoras are never thrown: they are left outside and lit as usual.
  - The NPC that lit a body warms its hands at the fire for 20-90 s; up to 2 idle NPCs of its camp join, the nearest
    first, at most from the middle of the camp (MCM, 0 = nobody). Guards, traders and companions never join. Combat, danger or another body to drag ends it.
  - Nobody lights a fire where a living stalker or you stand in or at the edge of the fire radius: the NPC waits
    about 10 s for them or you to leave; if not, the body is left unburnt.
  - Bodies are dragged to a spot outside other camps. Only if every spot around the camp lies in another camp, one
    of those is used.
  - The fire light size, brightness and shadows are in MCM.

Burning a body yourself (MCM "You can burn bodies yourself", on by default; works also when the NPCs do not burn bodies):
  - Stand right next to a dead body, look at it and press Alt + use (MCM: Shift, Ctrl or Alt), or choose "Pour on the body"
    in the item menu of kerosene or a fuel canister. Takes one use of fuel. The use key alone searches the body as always.
  - Step back a few metres (about 2.5 m with the default fire radius) and press Alt + use again: you throw a match. The body
    must be in sight, at most 6 m away.
  - Or smoke instead: look at the soaked body when the cigarette is finished, and the one you drop lights it, no match needed
    (MCM). If you or somebody else stands too close, there are 15 seconds to step back.
  - The body stays soaked for 10 minutes of game time; nobody drags or loots it meanwhile. Moving it dries it.
  - Not for story, task and quest-item bodies, not under a roof. Being hit breaks it off, nothing is used then.

Credits: the grave cross model is by facelessez, from "Even More Hideout Furnitures"; used with permission. The flame textures and effects are from Particles Cinematic VFX, used with its author's permission. The matchbox, the flame and the hand motion of striking a match are from Animated Campfire Ignition 2.1, used with permission.

Install: MO2, any priority.
Settings: MCM > Corpse Dragging (on/off, bodies moved at the same time, wait time, drop distance for faction bases (50 m by default), camps (50 m) and campfires (30 m), off-pavement drop, drag
animation, carrying small mutants, two NPCs for a pseudogiant, pull strength, heavy body types; burying: digging time,
grave time; sounds: on/off, volume; burning: fire radius,
spreading distance, bodies burning at once, burning and ash time, warm hands, fire light; throwing: distance, helper,
light body types; debug log).
Mid-playthrough: safe to add. Fires, ash piles and graves are objects stored in your save. To remove the mod, switch burning
and burying off in MCM and wait until every fire, ash pile and grave is gone (up to 30 minutes; sleeping passes the time), then save
and remove it. With both off the mod saves nothing.

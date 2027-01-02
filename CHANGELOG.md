# Changelog

## 2.1.0-test9

- Fix: the MCM list of the key held to burn a body shows Shift, Ctrl and Alt instead of text ids.

## 2.1.0-test8

- New flames on burning bodies: upright tongues between the round flames, with a little blue low on the body.

## 2.1.0-test7

- Fix: with FDDA Redone, "Pour on the body" in the item menu works.
- Fix: "Your hands are not free" when FDDA Redone brought your detector back after you chose to pour from the item menu.
- Fix: a dead burer or big pseudogiant could answer "Step closer to the body" although you stood right next to it.
- Fix: for a burer, chimera or big pseudogiant the player's hints and the fire's damage zone are placed at the body, not beside it.
- Fix: without a smoke motion (plain Anomaly, joints, cigars, tobacco) the ember no longer flies before the smoke ends.
- Fix: asking to burn a body beside a fire no longer makes that fire burn it for nothing.

## 2.1.0-test6

- With FDDA Redone the cigarette at the end of a smoke is now thrown forward to the soaked body, turning over in the air with its tip glowing. Its way is worked out for where the body lies. Before, the hand flicked it to the side while an ember flew to the body. Every other smoke ends as FDDA Redone made it.

## 2.1.0-test5

- With FDDA Redone the ember now flies to the body the moment the fingers flick the cigarette away, in the short and the long smoke. Before, it came almost a second later.

## 2.1.0-test4

- Fix: the thrown match flies to the body in one curve. Before, it first began to fall at your feet and then changed its way.

## 2.1.0-test3

- At the end of a smoke a small ember now flies from your hand to the soaked body, and the body lights when it lands.

## 2.1.0-test2

- Fix: a second burning match no longer falls at your feet; only the match that flies to the body is seen.

## 2.1.0-test1

You can now burn bodies yourself, in first person.

- Stand right next to a dead body and press Alt + use, or choose "Pour on the body" in the item menu of kerosene or a fuel canister: you pour fuel on it, and body and ground get wet. No new key bind; the modifier (Shift, Ctrl, Alt) is in MCM.
- Step back and press the same keys: you strike a match and throw it. Or smoke: the cigarette you drop at the end lights the soaked body (MCM).
- Works also when the NPCs' burning is switched off; then your fire does not spread to other bodies.
- Three new settings: burning bodies yourself, the modifier, cigarettes light soaked bodies. "Enable corpse dragging" off switches this off too.

## 2.0.3

Player report: some bodies got caught (on a gate, for example) and the NPCs stopped dragging them.

- When a body gets caught, the NPC now stops and works it free: it is pulled with full force back along the way the NPC walked, then the drag goes on. Before, the NPC let go of it and walked away. After 6 s without progress it still lets go.
- After a failed drag the next NPC takes the body in another direction, if the camp has a drop point there.
- After three failed drags the body stays where it is, until you load a save. Before, the NPCs tried the same way again every 2 minutes.
- Two NPCs with a pseudogiant stop for a caught body as before; the limit of three drags counts for them too.

## 2.0.2

Fixes from a code review; checked with offline tests and in trial runs of an automatic game test (2026-12-27), not played by hand yet.

- When an NPC is called away after it dropped a body but before it lit it (combat, danger, a wounded friend, you opening the body, a load), another NPC of the camp now comes and lights it. Before, the body stayed there for good unless a fire burned beside it. When five NPCs have come in vain, it stays.
- The same when that NPC goes out of range: before, the body was forgotten until the next load.
- When a drag is interrupted between the camp and the drop point, another NPC of the camp now comes and lights or buries the body where it lies, also after a load. Before, it stayed there for good. On a road or under a roof no grave can be dug: a body to be buried still stays there.
- A dead stalker nobody has searched yet always waits the full time (MCM, 60 s), also when its inventory looks empty: the game makes part of the loot only at the first search. Before, such a body could be taken away after 5 s.
- NPCs come to warm their hands from farther away: the nearest free ones, at most from the middle of the camp (before: 20 m from the fire, but a body burns 30-50 m outside the camp, so hardly anybody came). Nobody sets off when the fire would be out before they are there.
- An NPC that sees an item while it drags a body goes on dragging and picks the item up afterwards; before, it dropped the body on the way. A wounded friend still goes first.
- An NPC you talk or trade with is no longer sent to a body.
- Camps on other maps no longer block drop points, so bodies are not taken farther than needed or left lying.
- Two bodies on their way to the same fire no longer get the same place beside it.
- Lurkers follow their own MCM option ("heavy") now, psysuckers theirs ("heavy" and "light"); before, those did nothing. Lurkers followed the chimera's, so they are dragged faster now by default, and their ash pile is the small one. In the Russian menu their "heavy" option was called "Снорки", now "Кикиморы".
- An NPC that puts down a tushkano or rat and lights it can no longer get stuck in its kneeling pose.

## 2.0.1

- NPCs pull a dead kikimora twice as hard, as hard as a snork. Before, it could stay where it lay while the NPC walked off without it, again and again (player report with a log). In automatic game runs the kikimora was dragged away every time; the player's own spot, a railway, could not be reproduced.

## 2.0.0

First release since 1.2.3: it also contains the unreleased 1.3.0 to 1.5.0, listed below. NPCs now bury neutral and friendly stalkers; enemies and mutants are still burned, with new flames, burnt ground and sounds of its own. Changes since 1.5.0:

- What an NPC says at the grave fits again in every voice: the lines were picked in one voice, and the same file names hold other words in the others ("Центр Зоны... Артефактов кот наплакал"). Every voice has its own list now; a voice without a fitting line only bows its head. A recording that a voice mod replaced with other words is not played.
- The line is spoken by the NPC itself now: its lips move, and NPC Subtitles shows the text.
- The flames of a burning body, stalker or mutant, stand around it and are seen in front of it too. Before, they stood inside it, and the game fades flames out close to a surface, so the fire seemed to burn behind the body. Flames now also show through the body they burn on (test runs 20261225-210011 and -211602; DX9 keeps the old fading).

## 1.5.0

Burial checked in an automatic game run (2026-12-22, 11 of 11 checks); the drop distances are not played yet.

- The drop distance has three sliders now: permanent faction bases, camps (villages, farms, buildings, outposts) and campfires. Defaults: 50 m, 50 m and 30 m (before: 30 m everywhere). A distance you had set before stays as the one for camps.
- The bases are listed in `configs\misc\cdr_bases.ltx`; other mods can change the list with DLTX.
- Burying: the growing mound no longer throws the body out of the grave, and the first earth lies on the body instead of under it.
- The grave mound no longer shows a straight, flat edge of earth where the ground dips (not checked in game yet).
- Burying (not checked in game yet): darker, freshly dug earth of our own (texture packs made it light); the mound grows in eight steps instead of three, one with every stroke; the earth slides off the blade and flies to the body as clods, crumbs and dust, with a small puff where it lands; the place the NPC digs at becomes a hollow with a loose rim; shovel, hands and forearms keep off the body while digging and patting.
- The digging time starts at 65 s now (before: 15 s) and is 65 s by default (before: 40 s), so that every step of the mound is seen; a lower value you had set counts as 65 s.
- An NPC that arrives at its place turned away by up to 26 degrees turns the rest: before, it stood there until its time ran out, so the cross was not set by hand and no line was said (not checked in game yet; also for throwing bodies onto a fire).
- Digging: the NPC bends over its work again. The game leaned its back by about 40 degrees toward its look target, so the blade never reached the ground and the foot missed it. New digging, patting and bowed-head motions, modelled on a video of a man digging: the NPC presses the blade in with its foot and body weight, changes its grip one hand after the other, levers the earth out, stands up and throws it on the body with a turn of hips and chest. Earth lies on the blade from the ground to the throw. One stroke takes 8 s instead of 4 s, so a grave takes about half as many strokes; the digging time as a whole stays as set (not checked in game yet).
- An NPC called away from a campfire puts away what it holds (roasting stick, food, guitar, radio) before it takes the body; before, the stick could stay in its hand (not checked in game yet).
- The NPC sets the cross itself: after the pats it walks to the head of the grave, takes the cross out from behind its hip, sets it into the ground with both hands, presses it in three times, rocks it to feel that it sits tight, bows its head and says a line. The NPC says one of 12 lines picked for graves, in its own voice; a voice without these recordings says the squad-death line. Before, the cross appeared by itself while the NPC was still digging. When the NPC is interrupted, the cross stands there all the same (not checked in game yet).
- The NPC no longer looks up at the sky before it digs and before it sets the cross, and it steps away from the cross afterwards instead of walking into it (not checked in game yet).

- The dead of one camp are buried side by side now, about 3 m apart, also when two are dragged out at once; when there is no room beside the graves, the old choice of a place applies (not checked in game yet).
- Burying has its own sounds: the blade going into the ground, the earth levered out, sliding off the shovel and falling on the body, the pats, the cross pressed in. They follow the motion exactly. Before, borrowed footstep and impact sounds were played. Timing checked in an automatic game run (2026-12-24).
- New sounds for the rest of the work: a dragged body scrapes over the ground (louder the faster it moves, silent when it rests), a thrown body lands with a thud, fuel splashes, the match is struck, the fire catches. A burning body has its own crackle instead of the campfire's. Timing checked in an automatic game run (2026-12-25).
- New MCM options for the sounds: "Sounds of the work" (on) and "Sound volume" (100 %). They do not change the crackle of a burning body.
- A burning body leaves burnt ground: it spreads from under the body while it burns and shrinks away as the ash goes. DirectX 10/11 only; DX9 shows no burnt ground. People, bodies, ash piles and graves stay clean when Screen Space Shaders is installed (Atmospherics makes it more exact); neither is required. Without Screen Space Shaders whatever is lower than about 35 cm in the patch gets dark. Checked in game on Quark with Atmospherics (2026-12-25), not on the plain modded exes.
- The grass around a fire sinks into the ground, except for low remains, until the ash is gone. Needs the interactive grass of Screen Space Shaders; without it the grass stays as it is. After you looked away it stands again and sinks anew within about half a minute.
- A burning stalker burns all over: head, back, arms and legs, with larger and slightly taller flames. Before, all flames sat on the hips as one.
- The charred skin no longer gets red cracks: the body keeps its first charred look until it is ash.
- A burning body that falls through the ground no longer takes its fire along: flames, smoke, light and ash stay on the surface (not checked in game yet).
- The shovel no longer turns over the digger's head after a throw.
- The NPC takes the shovel out from behind its hip and puts it away there, as it does with the cross (not checked in game yet).
- The dug place is low and wide with loose earth around it, runs on into the ground (no gap under it on uneven ground), and closes slowly: 30 seconds after the body is covered it sinks away within another 30 (not checked in game yet).
- An NPC with a long way to the head of the grave gets extra time to turn round there: it ran out in the middle of the turn, so the cross appeared by itself and no line was said (not checked in game yet).
- Fix from 1.2.3 (deadly ash piles), here for the grave mounds and the cross too: you and NPCs can walk through the cross now (not checked in game yet).
- The grave cross now comes with the mod (model by facelessez, from "Even More Hideout Furnitures", used with permission), so that mod is no longer needed.
- Fixes from a code review (not checked in game yet): a body you open while its grave is being finished is not taken from under the window; NPCs that cannot reach a grave or finish it no longer delete it or return every 20 s; NPCs from farther in the camp go on with a grave; a fire started by a thrown body spares friendly stalkers; a body whose grave is given up can be looted again; graves on other levels no longer count; the digger is not called away while it finishes.

## 1.4.1

Not played in game yet.

- Digging: the NPC sets the shovel down, puts its right foot on the blade and presses it into the ground before it lifts the earth. One stroke takes 4.2 s instead of 3.2 s; the digging time as a whole stays as set, with fewer strokes.

## 1.4.0

Prototype of the burying; not played in game yet.

- NPCs bury the bodies of stalkers their own faction is not hostile to: the NPC digs beside the body with a shovel for about 40 seconds, throws the earth on it, a mound grows over it in three stages, then it pats the mound and bows its head. A cross with a gas mask stands on the grave when "Even More Hideout Furnitures" is installed.
- Enemies, zombified stalkers and mutants are burned as before. A fire no longer spreads to a body that is to be buried, and nobody throws it on one.
- New MCM options: "Bury neutral and friendly stalkers" (on), "Digging time" (40 s), "Grave stays" (30 minutes).

## 1.3.1

- Fixed: for the first 15 seconds the game's own burning effect played on the body too (with Particles Cinematic VFX: a burst of black smoke that hid the new flames). The fire no longer puts it on bodies and no longer damages them.
- Larger flames on rats and tushkanos, whose fire was hardly visible.

## 1.3.0

- New flames on burning bodies: those of Particles Cinematic VFX, without the black smoke and without dying down after 4 seconds. They hang on the bones of the body, as on a burning stalker, start on the back and spread to one more bone each second, and move with the body.
- The charred skin has two stages: dark at first, then with red cracks from half the burning time on. Stalkers have larger cracks than before.

## 1.2.3

Hotfix built from 1.2.2 (branch `hotfix-1.2.3`).

- Fix: walking onto an ash pile could kill you and play loud collision sounds. Ash piles no longer collide with the ground, you, NPCs or mutants. Piles already in your save are fixed too.

## 1.2.2

- Fix: the enemy check added in 1.2.1 filled the console and log with red "CScriptEntity : cannot access class member Alive!" errors (it asked items, boxes and anomalies near the NPC whether they are alive). It now looks at the kind of object first. Nothing else changes.

## 1.2.1

- Fix: NPCs started dragging bodies in the middle of a firefight. Nobody starts a drag now while a living enemy (a hostile stalker or mutant, or you if the NPC is hostile to you) is within 40 m. A drag already under way is not affected.
- New MCM options: "No dragging near enemies" (on by default) and "Enemy check radius (m)" (40, 10-100).

## 1.2.0

Also contains the unreleased 1.1.0 to 1.1.2 (burning bodies), listed below.

- Fix: the flames on a burning body died down after a few seconds and left only smoke. They are now the default GAMMA flames and burn steadily until the ash; Particles Cinematic VFX no longer changes them.
- If you drag a burning body and stop beside it, the fire's damage zone, smoke and light move to the body only after you step away (fire radius + 1 m).
- Fix: an NPC lit a body while you stood on it. Now it waits about 10 s for you to step away (fire radius + 1 m), as it does for a stalker; if you stay, the body is left unburnt.
- Fix: if you dragged a burning body and stayed beside it, the ash pile appeared where the body had caught fire, not where it burned out.

## 1.1.2

Fixes to burning.

- Fix: crash "Cannot access planner evaluator for property id 88" on modded exes newer than 2026.11.27, when the debug log (MCM) was on and another action took an NPC away from its drag.
- Fix: with burning on, a camp whose surroundings all lie inside other camps never had its bodies dragged out. Spots outside other camps still come first; when there are none, the others are used, and the body is burned there too.
- The flames are the game's own burning-creature flames (the ones a burning NPC has), on up to 3 points of a body (1 on a small animal), one more each second; they follow the body and are started again every 3 s, until it turns to ash. If the body moves after it was lit, the whole fire goes with it.
- Fix: a body that had just turned to ash could catch fire once more, so its ash pile vanished early and the fire burned on.
- Fix: the smoke is a steady stream now, not bursts; it is lighter than before.
- Fix: the fire no longer flashes white every second.
- Stalkers plan their way round a burning body from about 8 m on (before, they noticed the fire only when they touched it).
- All ash piles are 50% bigger.
- A burning mutant is no longer removed while the skinning animation of FDDA Redone still uses it: it stays up to 10 s after you close its loot window.
- A body that comes to lie beside a burning fire later (an NPC dies there, you drag it over) catches fire too: each fire looks again every 5 s.
- Two NPCs walking home from the same fire both count as busy until they arrive (before, the first could be called while it could not answer).
- NPCs warming their hands at a fire no longer block a body that lies farther than the fire radius + 0.1 m; a small body (tushkano, rat) whose carrier is interrupted before the fling is offered to the fire; a burning mutant stays held until 10 s after its skinning window closed; a body the player drags past a fire is not lit beside him (twelfth to fourteenth review).

## 1.1.1

Readme only, no code changes: the readme describes burning, throwing, hand-warming and what to do before removing the mod (fires and ash piles are saved in the save file).

## 1.1.0

New: dead bodies are burned. MCM group "Burning bodies" (on by default; off = bodies are only dragged out, as in 1.0).

- After an NPC has dragged a body out of the camp, it pours fuel on it from a jerry can and lights it with a match. The body burns for 3 minutes (MCM), then an ash pile stays for 10 minutes (MCM). The body and everything on it are gone for good. Ash piles come in 10 shapes by kind of body.
- The fire hurts anyone who stands in it, you included (radius 1.5 m, MCM). Stalkers keep out of it. The fire has smoke and a light (size, brightness and shadows in MCM).
- A body is not lit while you have its loot window open, or under a roof.
- A dead body within 3 m of a fire (MCM) catches fire from it by itself, also one that lies in the flames. At most 4 bodies burn at once (MCM).
- A fire already burning near the drop point (15 m, MCM) gets the body: the NPC drags it to the fire's edge and throws it on. One NPC throws a dog, pseudodog or cat (MCM, per type), a tushkano or rat is flung from the hand, any other body is tossed by two NPCs (the dragger waits up to 40 s for a free helper). Pseudogiants, boars, fleshes, chimeras and kikimoras are never thrown. 
- A throw or toss that is interrupted (combat, danger, you open the body) leaves the body to the fire beside it; it burns later.
- The NPC that lit the body warms its hands at the fire for 20-90 s, up to 2 idle NPCs of its camp join (MCM). Guards, traders and companions never join.
- After the match the dragger walks round the fire towards its camp.
- Nobody lights a fire where a living stalker stands within the fire radius + 1 m: the NPC waits until they leave, else the body stays unburnt. The same check holds when a fire spreads to a body.
- With burning on, bodies are never dragged to a spot inside another camp. If every spot is in another camp, the body stays.
- The throwing distance (MCM) only decides which bodies are dragged to a fire; a body that lies within 4 m of a fire's edge is thrown whatever its value (0 = never).
- Fires and ash piles are saved in your save. To remove the mod, switch burning off and wait until they are gone.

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

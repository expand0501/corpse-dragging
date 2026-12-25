# Demo video: shot list

State: **draft, waiting for Expand's yes** (captions in both languages included). Scenes with camera and
captions not written yet; `zzz_claude_demo_cdr.script` holds the hand-filmed ones (end of this file). How demos are made: skill `gamma-demo`. About 75 s, Corpse Dragging 1.5.0.

Save `claude_test` (open ground); a camp is staged around the actors, the mod does everything else. The player is parked out
of the picture, Zone Incognito on for mutants.

| # | Shot | What happens | Light | Camera | s | English caption | Russian caption |
|---|---|---|---|---|---|---|---|
| 1 | `cdr_giant` | two stalkers grab a dead pseudogiant and drag it off | 12:00, clear | side, 6 m, goes with them | 15 | It takes two to drag a pseudogiant | Псевдогиганта тащат вдвоём |
| 2 | `cdr_drag` | a stalker takes a body by the collar and drags it out of camp | 12:00, clear | side, 3 m, low | 12 | NPCs drag bodies out of their camps | NPC оттаскивают тела из лагеря |
| 3 | `cdr_rat` | a stalker carries a dead rat by the tail | 12:00, clear | front, 2.5 m | 8 | Small mutants are carried by the tail | Мелких мутантов несут за хвост |
| 4 | `cdr_burn` | fuel, lighter, flames; cut to the burning body | 21:00, clear | fixed on the fire, slowly closer | 15 | Hostile bodies and mutants are burned | Враждебные тела и мутантов сжигают |
| 5 | `cdr_toss` | two NPCs swing a body onto the fire | 21:00, clear | side, 4 m | 10 | More bodies go onto the same fire | Новые тела бросают в тот же костёр |
| 6 | `cdr_bury` | digging, then the finished grave with its cross | 07:00, clear | fixed, then a slow glide to the cross | 15 | Friendly stalkers get a grave | Дружественных сталкеров хоронят |

Differs from the mod's defaults, for the post:
- Waiting time before a body is taken: 0 instead of 60 s.
- Drop distance shorter, so that a whole drag fits the shot.
- Digging time shorter than 40 s.

Not shown: warming hands at the fire, ash piles, MCM page.

## Filmed by hand (Expand 2026-12-25)

`demo.ps1 -Mod cdr -NoObs -TimeoutMin 60`: three scenes, scripted camera, no captions, no text, no keys (Expand has no numpad and no
free key). Space at the load prompt, black screen while the scene is set up (up to 2 min), then the scene plays and the next one loads by itself. One scene or a second take: `-Shot cdr_burn,cdr_burn`.

| Scene | Body | Hour | Ends |
|---|---|---|---|
| `cdr_drag` | loner, dragged out of the camp, left there | 12 | 10 s after the drop |
| `cdr_burn` | bandit, dragged out, fuel, match, fire | 19 | 90 s after the match |
| `cdr_bury` | loner, dragged out, grave and cross | 9 | 60 s after the body is covered |

Place (Expand 2026-12-25: a body is dragged out of a camp, not across a field): a Cordon camp with a wide clear way out (`CAMPS`: hill encampment first),
never the rookie village (fences). Its own stalkers, a novice squad is added when fewer than two are free; the body lies 5 m from the
fire. Camera: the camp, then beside the stalker, then fixed on the fire or the grave.

Not the defaults: waiting time 0 s, the camp's edge 12 m from its fire (real: about 50 m), drop distance 8 m, burning and burying off in
`cdr_drag`; stalkers ignore enemies. A fire is not lit while the player stands closer than its radius + 1 m. Hours 21-7 don't work: the stalkers go to sleep.

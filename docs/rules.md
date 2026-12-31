# Rules: what must always be true

Rule | kept by | from. Decisions behind them: `CLAUDE.md`. Checked by `tests\unit\` (offline).

1. A body type decides everything that depends on it (heavy, thrown or not, ash pile) through one lookup: section name first, class second | `cdr_settings.body_type` | 2.0.2, finding 2
2. Only camps of the level the player is on count when a drop point is chosen | `cdr_bodies.other_camps` | 2.0.2, finding 1
3. A trader, story NPC, companion, zombified, sleeping or hurt NPC, one in combat or near an enemy, or one talking with the player gets no job from us; guards do | `cdr_bodies.is_idle_helper` | 2.0.2, finding 3
4. No two bodies get the same place: every chosen spot (drop, throw, toss) is checked against the reserved ones | `cdr_bodies.drop_taken`; asked in `cdr_scheme` `throw_site` and the team's way, `cdr_toss.site` | 2.0.2, finding 4
5. A reservation lives as long as the job that needs it and ends with it | `cdr_bodies.finish` | 2.0.2
6. A motion of ours leaves the NPC's state manager free: its animation marker is cleared before the next state is set | `cdr_scheme` `end_state_motion` | 2.0.2, finding 5
7. A job has one way out, whatever ended it, also when its NPC goes offline (the engine calls no `finalize` then): hand empty, body released, unlit body noted | `cdr_scheme` `end_job`, `npc_offline` | 2.0.2
8. A wounded friend ends a drag, an item on the ground does not | `cdr_scheme.configure_actions` | decision 2026-12-27
9. A body taken out of its camp is lit, buried, or finally given up; an interruption or a load alone never leaves it | `cdr_scheme` `note_left`, `note_moving`, `light_job`; `cdr_unlit` (`owe`, `rest`, `forget`) | decision 2026-12-27
10. Every match, first or later, passes the same tests: burying verdict, fire limit, roof, nobody within the fire's radius | `cdr_bury.judge`, `cdr_bodies.may_burn`, `cdr_burn.on_drop` | design
11. While the player has a body open no NPC touches it, and afterwards the loot wait runs again | `cdr_bodies.is_open`; `cdr_unlit` `is_held` | design
12. How far an NPC goes for a job at a drop point follows the camp's radius and its drop distance, never a fixed number | `cdr_bodies.drop_ring`; used by `cdr_bury`, `cdr_row`, `cdr_unlit`, `cdr_warm.reach` | decision 2026-12-27
13. An NPC that found no way to a body is not sent to it again for 120 s | `cdr_bodies.mark_no_way`, `has_no_way` | design
14. Saved data holds numbers and strings only, never objects; an id counts only together with its section | `cdr_unlit` `load_state`, `find` | design
15. A stalker nobody has opened or looted counts as having loot and waits the full time, also with an empty inventory | `cdr_bodies` `has_loot` | decision 2026-12-27
16. A claim lives as long as the job that holds it: long walks renew it | `cdr_bodies.touch`; `cdr_scheme` `light_walk` | 2.0.2
17. A caught body is pulled only along the way its dragger walked, one point after the other, never straight at the hand | `cdr_pull.free_step` | 2.0.3
18. A failed drag counts, an interrupted one does not; the next goes another direction, after three the body stays until a load | `cdr_bodies` `note_stuck`, `is_tried`, `check_body`; called in `cdr_scheme` `end_job` | decision 2026-12-27

19. The player and the NPCs have a switch each; both are asked in one place. With the NPCs' burning off no fire spreads | `cdr_burn` `is_allowed`, `on_drop`, `start` | decision 2026-12-26
20. The use key is blocked only for a body the player burns or is told why not; in every other case it does what it always did | `cdr_player` `on_key` | decision 2026-12-26
21. A scene of the player (pouring, match) has one way out, which gives back the keys, the weapon and every effect | `cdr_player` `finish` | design 2026-12-26
22. Fuel is taken when the stream ends, a match when it is thrown; an interrupted scene takes nothing | `cdr_player` `pour_step`, `match_step` | decision 2026-12-26
23. Only a soaked body can be lit; match and cigarette pass the same tests | `cdr_player` `why_not_light` | decision 2026-12-26
24. While a body is soaked or being poured on, no NPC drags, loots, lights or buries it; when that ends it is free again | `cdr_player.is_held`, asked in `cdr_bodies.check_body`, `cdr_unlit` `may_light` (a fire near it still takes it); `cdr_player` `dry` | decision 2026-12-26

25. A scene of the player starts only when nothing else has the hands: no motion, no action of FDDA Redone, no effect of an item. A choice in the item menu waits for that, 6 s at most | `cdr_player` `hands_free`, `order_step` | review 2026-12-31, findings 1 and 2
26. The player's question whether a body may burn changes nothing; a body no fire will take may be burned by the player | `cdr_burn` `on_drop`, `is_reached` | review 2026-12-31, finding 3
27. Where a body lies is read from a bone it has, never from `position()` while it has one | `cdr_burn.fire_point`, `cdr_player` `near_point` | review 2026-12-31, finding 4

## State table: a body dropped to be burned

| State | NPC interrupted (combat, danger, wounded friend) | NPC dies or goes offline | Save and load | Player opens the body | Burning switched off | Body gone or id reused |
|---|---|---|---|---|---|---|
| Carried or dragged, inside the camp radius | dropped where it is, a new drag later | the same | a new drag after the load | dropped, wait runs again | dragged, not lit | job ends |
| Carried or dragged, outside it | another NPC lights or buries it where it lies; in another camp that camp drags it | the same | the same | dropped, the same after the loot wait | stays, nobody comes | taken off the list |
| Dropped, its NPC has not lit it yet | rests 5 s, then another NPC | the same | another NPC after the load | rests until closed + loot wait | stays, nobody comes | taken off the list |
| Waits for a throw onto a fire | reservation kept until the job ends, then as above | claim released, as above | as above | as above | as above | taken off the list |
| Another NPC is on its way to light it | rests 5 s, next NPC; after five in vain it stays | the same | the next NPC after the load | that NPC leaves, as above | it arrives and lights nothing | taken off the list |
| Burning | goes on without the NPC | goes on | `cdr_burn` restores the fire | loot window as in the readme | the fire that burns ends by itself | fire ends |

Final, nobody comes: a roof, a road (only a body to be buried), the limit of fires (when the NPC at the body meets it; a body that still waits is lit once a fire goes out), somebody stands there, no way out, moved more than 8 m, five NPCs in vain.

## State table: the player burns a body (2.1.0)

| State | Hit | Death or level change | Save and load | Switch off (`player_burn`, `enabled`) | Body gone or id reused |
|---|---|---|---|---|---|
| Chosen in the item menu, hands not free yet (6 s) | called off | gone | not saved | refused with a message | nothing |
| Pouring | `finish`, nothing taken, body dry | the same | not saved: nothing poured | goes on to its end | `finish` |
| Soaked (10 min of game time) | stays | stays | saved, the wet patch grows anew | dries at the next check | taken off the list |
| Soaked body moved over 1 m | dry again: its wet part is gone | | | | |
| Match in the hand | `finish`, no match taken | the same | not saved, the body stays soaked | the match falls, nothing burns | `finish` |
| Match in the air | lights the body all the same | hangs still on the death screen, gone with the load | gone, the body stays soaked | nothing burns | nothing burns |
| Smoking, a soaked body exists | goes on | ends | ends: no cigarette | nothing burns | nothing burns |
| Cigarette thrown, still in the hand (0.17 s) | goes on | gone | gone, the body stays soaked | flies, nothing burns | gone |
| Cigarette in the air | goes on | as the match | gone, the body stays soaked | nothing burns | nothing burns |
| Cigarette dropped too near | waits up to 15 s until the player, or whoever stands there, has left | ends | ends | nothing burns | ends |

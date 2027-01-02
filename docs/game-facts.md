# Game facts this mod relies on

Fact | source | mirror | date read. Read a line again when its source file changed.

## Camps and levels
- `sim_board` lists the smart terrains of the whole game, not of the level | `sim_board.script:96` | vanilla | 2026-12-27
- `simulation_objects.is_on_the_same_level(a, b)` compares two server objects; GAMMA's changed copy and `dev2` have it too | `simulation_objects.script:196` | vanilla, gamma-main, gamma-dev2 | 2026-12-27

## Mutant classes
- A lurker has the engine class of the chimera (`SM_CHIMS`) and its species | `m_lurker.ltx:61, 261` | vanilla | 2026-12-27
- A psysucker inherits the weak bloodsucker | `m_psysucker.ltx:4` | vanilla | 2026-12-27
- No class of their own is registered for either | `class_registrator.script:38-56` | vanilla | 2026-12-27

## State manager
- The animation marker is cleared only by the engine's animation callback or by `set_state(nil, true)` | `state_mgr_animation.script:120-197, 373-449` | vanilla | 2026-12-27
- The engine's `clear_script_animations` calls no callback, so the marker stays set | `stalker_animation_manager_inline.h:54` | xray-monolith-baseline | 2026-12-27
- The movement actions of the state manager need `animation_locked` = false: a marker left set holds the NPC in place | `state_mgr_goap.script` | vanilla | 2026-12-27

## Planner
- The item gathering scheme has evaluator and action id 90005 and is bound to every stalker except zombified ones, before other schemes are configured | `xr_gather_items.script:571-603`, `modules.script:140-170` | vanilla | 2026-12-27
- `manager:action(id)` with an unknown id gives the next higher action, or null (crash) when there is none: ask only for an action that is certain to exist | `action_planner_inline.h:148`, `problem_solver_inline.h:369-375` | xray-monolith-baseline | 2026-12-27
- The gather action also needs meet, enemy, danger, wounded_exist and abuse = false; alife, state_mgr+2 and the combat planner need gather = false | `xr_gather_items.script`, add_to_binder, configure_actions | vanilla | 2026-12-27
- A chosen item stays reserved for that NPC (`Items`) until its action ends or the item is gone | `xr_gather_items.script:222-232, 286, 519-525` | vanilla | 2026-12-27

## NPCs and bodies
- The planner of a dead stalker is still updated: its running script action gets `finalize` | `ai_stalker.cpp:1229, 1304-1340` | xray-monolith-baseline | 2026-12-27
- `npc_on_death_callback` comes only when the killer is a stalker or a mutant, not for an anomaly or fire | `xr_motivator.script:394-396` | vanilla | 2026-12-27
- `npc_on_net_destroy` comes before `db.del_obj`; the NPC's community can still be read then | `xr_motivator.script:226, 258`, `ai_stalker.cpp:833-834` | vanilla, xray-monolith-baseline | 2026-12-27
- On level unload the objects go before the server does: `alife()` still exists, a server object may be nil | `Level_network.cpp:31-46, 153-164` | xray-monolith-baseline | 2026-12-27
- An NPC that goes offline gets no `finalize` of its action; it is off the level's object list already when `npc_on_net_destroy` comes, its server object is still there | `CAI_Stalker::net_Destroy`, `CGameObject::net_Destroy`; `xr_motivator.script:215-247` | xray-monolith-baseline, vanilla | 2026-12-27
- A dead creature does not go offline by distance (it needs health > 0) | `CSE_ALifeCreatureAbstract::can_switch_offline` | xray-monolith-baseline | 2026-12-27
- Part of a stalker's loot is made at the first use of the body or when an NPC loots it; `death_dropped` is saved then | `death_manager.script:187-191`, `xr_motivator.script:411-413`, `xr_corpse_detection.script:504` | vanilla | 2026-12-27

## The player's hands and keys
(used by Gasoline Trails; here no longer since 2.1.0-test10)
- `game.play_hud_motion` returns the length in ms, 0 when section or motion is missing or the motion has no StopAtEnd flag (it then plays until replaced); `game.hud_motion_allowed()` is false while it plays and while an item is drawn or put away | `player_hud.cpp:2095-2160, 2447` | xray-monolith-baseline | 2026-12-31
- `game.play_hud_motion` over a running motion: its `item_visual` replaces the running one's item at once, with `bMixIn` the hands blend by the new motion's accrue; at its end `StopScriptAnim`. FDDA Redone's action (`lam2`) ends by its own timer and does not look at the motion | `player_hud.cpp:2095-2205, 2015`; `lam2.script` `actor_on_update` | xray-monolith-baseline | 2026-12-31
- `level.add_attachment(name, model)`: a model in the world; `set_position`, `set_rotation(h, p, b)` in degrees move it, its scale is ignored. A model without bone shapes gets no physics: one log line "Failed to create physics shell!", harmless | `script_attachment_manager.cpp:771-828, 946-1006`, `level_script.cpp:2632` | xray-monolith-baseline, Quark 1.5.5 | 2026-12-31
- `on_before_key_press` comes before the engine uses the key and also while input is disabled (third argument true) | `Level_input.cpp:160-197`, `level_input.script:10` | xray-monolith-baseline, vanilla | 2026-12-31
- `level.get_target_obj()` is the first thing on the camera's ray, whatever the distance: a body 40 m below counts (run 20261231-160500) | `level_script.cpp:2156` | xray-monolith-baseline | 2026-12-31
- FDDA Redone eats the item at about a third of its animation, `actor_on_item_use` comes then | `liz_fdda_redone_consumables.script:170-185, 312` | installed | 2026-12-31
- `use1`-`use10_functor` of an item section: called with the object, a text = the menu entry, false = none | `ui_inventory.script` `Name_Custom` | vanilla, UI Rework | 2026-12-31
- FDDA Redone eats an item `tm` s after its motion's start (`is_consumed` true just before); `lam2.get_current_action()` then gives `duration` and `tm` in seconds | `liz_fdda_redone_consumables.script`, `lam2.script` | FDDA Redone, run 20261231-171250 | 2026-12-31

- FDDA Redone's backpack motion loops while the inventory is open; the closing one starts on `lam2`'s next update after it closed. At the end of its queue weapon and detector come back 0.1 s later; `lam2.is_running()` is true until then | `liz_fdda_redone_backpack.script`, `lam2.script:191, 534-571` | installed | 2026-12-31
- The game's own effects of eaten, drunk and smoked items play no hud motion: weapon away at 0 ms, input enabled at 7681 and 9080 ms, weapon back at 9680 ms. Whether one runs can't be asked (`item_not_in_use` is a local) | `actor_effects.ltx:1083-1162`, `actor_effects.script:736, 1362` | vanilla | 2026-12-31
- `hide_weapon` / `restore_weapon` count per slot, a blocked slot is only remembered; `show_detector` ignores the block | `Inventory.cpp:583-587, 1547-1564`, `script_game_object_inventory_owner.cpp:1584` | xray-monolith-baseline | 2026-12-31
- No `actor_on_update` for a dead player | `bind_stalker_ext.script:80-83` | vanilla | 2026-12-31
- `position()` of a ragdoll is its root bone minus the standing height, not its middle | `PHShell.cpp:1256` | xray-monolith-baseline | 2026-12-31
- A ragdoll's bones are saved and restored: it does not fall anew after a load | `PHSkeleton.cpp:170-223, 246-270` | xray-monolith-baseline | 2026-12-31
- No NPC loots within `npc_loot_distance` of the player (default 5 m, GAMMA 12) | `xr_corpse_detection.script:285-307` | vanilla, gamma-main | 2026-12-31

## Dialogs
- Walking away does not end a dialog, and trading starts without ending it: `is_talking()` covers both | `UITalkWnd.cpp:206, 336-350` | xray-monolith-baseline | 2026-12-27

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

## Dialogs
- Walking away does not end a dialog, and trading starts without ending it: `is_talking()` covers both | `UITalkWnd.cpp:206, 336-350` | xray-monolith-baseline | 2026-12-27

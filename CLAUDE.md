# Corpse Dragging

Goal: NPCs drag dead bodies out of bases and camps, with their own drag animation.

## Decisions (design approved by Expand 2026-12-09)

| Part | Rule | Setting |
|---|---|---|
| Mod on/off | on by default | **MCM** |
| Who drags | the idle, non-hostile NPC of that camp nearest to the body (no vision check, chosen from `smart.npc_info`); never companions, traders, story NPCs | **fixed** (script) |
| Which bodies | dead stalkers **and mutants** inside a base or camp; never story or task-target bodies | **fixed** (script) |
| Wait | 60 s for a body that still has items, from death or from the player closing its loot window; empty bodies go after 5 s (fixed settle time) | **MCM** (60 s) |
| Loot | stays on the body | **fixed** |
| Drop spot | reachable point just outside the camp, 40 m limit | **fixed** (script) |
| Interruption | combat, danger, dragger hurt, snagged body, or the player opens the body's loot window: body dropped | **fixed** |
| Simultaneous drags | one | **fixed** (script) |
| Offline bodies | nothing happens | **fixed** |
| Pull strength | default 1.0 (Expand saw less jitter than at 2.0, 2026-12-10), slider | **MCM** |

- Per-frame ragdoll pull approved, only while a drag is running, for one dragger and one body.
- No custom engine: the engine's NPC capture has no script export, so the drag is forces on the ragdoll.
- Bodies found through death callbacks, not scans.

## State

0.2.5: drag animation wired in `cdr_scheme` (`add_animation("cdr_drag_walk_0", true, false)` - REMOVED 2026-12-10 by Expand: MCM `animation` and the `add_animation` code are gone, only the engine backward walk is used; `cdr_drag.omf` and its build scripts stay in the repo, unused). Working copy after 0.2.5 (unreleased, needs 0.2.6; 2026-12-10 evening: drag state `DRAG_STATE = "sneak_no_wpn"` + `look_position` makes the NPC walk backward facing the body (head <= 57 degrees, verified by log, Expand confirmed in clips); pull holds the chest (`cdr_pull` `GRAB_BONES = bip01_spine1`; Expand: least jitter, body lies legs trailing), pull point 0.35 m high / 0.6 m in front of the NPC's facing, filtered 150 ms, MCM `strength` default 1.0, damping 20, light limb damping (`docs/history.md` 'Grip decision'); looters kept away by the vanilla flag `corpse_already_selected`; mutant dragger walks forward, so the pull point goes behind it along the path unless it faces against its path (checked live for a dog and by `drag_face_s10`; mutants also get force x0.5 (1.0 tried 2026-12-10: far too jittery) / limb damping 8 / pull point 0.3 m (`MUTANT_TRAIL`, run 035658: chest 1.0-1.2 m from the NPC, Expand has not judged the look; `mutant_dog` x10 for the intermittent `mutant` failures still to run), `docs/history.md` 'Mutant drag'; `mutant` failed 2 of 7 runs for untraced reasons); open: arms reaching down to the corpse needs a new `cdr_drag_walk_0` on `cr_walk_back_0` (aim arm bones in Blender with matrix assignment, not Euler), then 0.2.6 checks and release): motion rebuilt on `cr_walk_fwd_0` (crouch walk) after Expand saw legs/torso 180 degrees apart and no movement; autotest `drag` passes with it, Expand has not yet judged the look. UNTESTED: other models that do not use `stalker_animation.omf`. Same working copy: vanilla meet action yields to a drag (decision: block meet). Details: `docs/history.md` 2026-12-10.
0.2.4: fixes only: `is_road` passes 4 args to `level.pick_material` (0.2.3 could never start a drag); scheme has no `corpse_exist = false` precondition (vanilla looting pre-empted it), weight 0.1, approach re-sends `walk_noweap`; log `printf` fixed. Autotest suite `cdr` passes except `wait_loot` (UNCLEAR). Not yet tested by Expand.
0.2.3: drop points sorted soft ground first (`is_road` in `cdr_bodies`, `level.pick_material`, MCM `off_road`); road word list is a guess, check the `[CDR] ground material` log lines.
0.2.2 (2026-12-09): vision check dropped, nearest idle NPC is assigned (`cdr_bodies.pick`); mutant `has_loot` error fixed; early drag ends always logged with `[CDR]`. Expand's test of 0.2.1: one NPC dropped the body after 1-2 m, cause unknown (no log lines, debug was off): re-test and read the `[CDR]` lines.
0.2.1 (2026-12-09; Expand chose the loot rule: wait only if loot is left, empty bodies at once, never while the loot window is open): first real version, no custom animation yet. Scripts: `cdr_settings` (defaults + MCM values),
`cdr_mcm`, `cdr_bodies` (camp test, body checks, claims, drop points, one drag at a time), `cdr_pull` (ragdoll pull),
`cdr_scheme` (GOAP scheme `corpse_dragging`, ids 7340101/7340102, loaded with `LoadScheme`).
Camp = NPC smart terrain with `props.base > 0` or a campfire; radius `smart.arrive_dist`. Drop = ring points at
radius + MCM distance, nearest to the body first, switched when the dragger moves < 1 m in 8 s.
Dragger looks at the body while walking (`look_position`): expected to use the engine backward legs, UNTESTED.

Pull test 0.1.1 (Expand, 2026-12-09, Quark engine): a stalker body and a giant both pulled fine; best strength 2.
Quark's `physics_shell` has no `get_mass`; sum `element:get_mass()` instead.

## Animation

- `.omf` in `meshes\actors\modded_stalker_animations\` is added to models that use `stalker_animation.omf`
  (engine `SkeletonAnimated.cpp`). A script animation takes the whole body, so the backward walk is one motion with
  root movement; it does not path-find.
- Tools (git-ignored): `F:\Claude Code\external\` = portable Blender 5.3 + blender-xray 2.47.0, unpacked actor meshes.

- Round trip verified 2026-12-09 (`externaloundtrip.py`: 47 bones, 4 motions, keys within 0.0006). Needed: import
  with `import_bone_parts=True`; before export give every action the same slot name, or all frames export as one
  static pose (the exporter assigns actions without their slot).

## Dependencies and conflicts

- None known yet.

## Related installed mods

- To fill in when NPC control is written.

## Open items

- 0.2.2 tested by Expand 2026-12-09: works. Drag stall of 0.2.1 gone.
- 0.2.4 untested by hand: real camp (`props.base`/campfire), fully paved camp, combat interruption, simultaneous drags; the walker losing its drag to the `meet` scheme is fixed in the working copy (meet action yields to a drag, Expand's choice 2026-12-10; `drag_walker` 4/4); check in play that the use-key dialog with a dragger still works. MCM debug description is slightly outdated (aborts are always logged).
- 0.2.3 test: do the logged ground materials match `ROAD_WORDS`; does the body leave roads.
- **0.2.6 decision (Expand, 2026-12-10):** MCM `animation` REMOVED (was default OFF): the full-body script motion overrides the engine backward facing and twists the body (clip 02.26.39; `drag_face_anim`: speed 0.5, body_vs_move ~0). A script animation cannot be limited to the arms (only the head layer stays engine-driven). Possible later route: override the engine's own legs/torso motions of the drag state through `modded_stalker_animations` (names unknown, whether a same-named motion wins is unknown). The aimed-arms pose (`cr_walk_back_0`, built by `externaluild_drag.py`) is not shipped; `cdr_drag.omf` in src is the older motion.
- Custom drag animation: `cdr_drag.omf` built (motion `cdr_drag_walk_0`, notes in `docs/notes.md`), wired in 0.2.5; open: Expand to judge the look of the crouch pose, and does every stalker model have the motion (it follows the path: autotest `drag`).
- Dead companions: the revival-system mod revives only the player, so no exclusion is needed.
- Public or private GitHub repository.

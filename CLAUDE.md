# Corpse Dragging

Goal: NPCs drag dead bodies out of bases and camps, with their own drag animation.

## Decisions (design approved by Expand 2026-12-09)

| Part | Rule | Setting |
|---|---|---|
| Mod on/off | on by default | **MCM** |
| Who drags | one idle, non-hostile NPC of that camp; never companions, traders, story NPCs | **fixed** (script) |
| Which bodies | dead stalkers **and mutants** inside a base or camp; never story or task-target bodies | **fixed** (script) |
| Wait | 60 s for a body that still has items, from death or from the player closing its loot window; empty bodies go after 5 s (fixed settle time) | **MCM** (60 s) |
| Loot | stays on the body | **fixed** |
| Drop spot | reachable point just outside the camp, 40 m limit | **fixed** (script) |
| Interruption | combat, danger, dragger hurt, snagged body, or the player opens the body's loot window: body dropped | **fixed** |
| Simultaneous drags | one | **fixed** (script) |
| Offline bodies | nothing happens | **fixed** |
| Pull strength | default 2.0 (found by Expand's test), slider | **MCM** |

- Per-frame ragdoll pull approved, only while a drag is running, for one dragger and one body.
- No custom engine: the engine's NPC capture has no script export, so the drag is forces on the ragdoll.
- Bodies found through death callbacks, not scans.

## State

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

- In-game test of 0.2.0: does the scheme start, does the NPC walk backwards, do gates and walls work.
- Custom drag animation (.omf) and whether a root-motion animation follows the engine path.
- Dead companions that the revival-system mod might revive: not excluded yet.
- Public or private GitHub repository.

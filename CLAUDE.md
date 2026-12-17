# Corpse Dragging

Goal: NPCs drag dead bodies out of bases and camps, with their own drag animation.

## Decisions (design approved by Expand 2026-12-09, updated 2026-12-10)

| Part | Rule | Setting |
|---|---|---|
| Mod on/off | on by default | **MCM** |
| Who drags | the idle NPC of that camp nearest to the body, also in a camp hostile to the player (Expand 2026-12-17; no vision check, chosen from `smart.npc_info`); never companions, traders / service NPCs (trader class or community, logic with `trade` or `level_spot`), story NPCs, `remark` jobs; a job's `corpse_detection_enabled = false` is not respected: guards drag too (Expand 2026-12-17) | **fixed** (script) |
| Which bodies | dead stalkers (zombified = stalkers) **and mutants** inside a base or camp; never story or task-target bodies or bodies with a quest item (Expand 2026-12-17); tushkano, rat: carried in the hand by the tail, not dragged (Expand 2026-12-13; switch `carry_tiny` **MCM**, default on; off = they stay; karlik never); poltergeist: never (object removed at death, Expand 2026-12-10) | **fixed** (script) |
| Wait | 60 s for a body that still has items or a mutant not skinned yet (saved flag `looted`; tushkano and rat too; Expand 2026-12-17), from death or from the player closing its loot window; empty and skinned bodies go after 5 s (fixed settle time) | **MCM** (60 s) |
| Loot | stays on the body | **fixed** |
| Drop spot | reachable point just outside the camp (default 30 m beyond the camp radius, **MCM** 5-50), soft ground first; a body dropped there is done until the next load, also when the spot lies in another camp | **fixed** (script); off-road **MCM** |
| Interruption | mod switched off, dragger recruited as companion, combat, danger, dragger hurt, snagged body, or the player opens the body's loot window (stalker) or skinning window (mutant, `ui_mutant_loot`): body dropped | **fixed** |
| Simultaneous drags (Expand 2026-12-13) | slider 1-5, default 2, all camps together, hand carries included, no per-camp cap; a two-NPC team counts as one and only one team works at a time; each drag reserves its drop point (others > 4 m away) | slider **MCM** (`max_drags`); rest **fixed** (script) |
| Two NPCs drag a pseudogiant (Expand 2026-12-12) | on: the giant waits until two free helpers are found at once (nobody reserved meanwhile), both called, grab when both arrived, either interrupted = both drop it; off, or drag animation off (Expand 2026-12-17): one NPC as in 0.3.0. Giant only. Must look natural (Expand 2026-12-12): each NPC stands at the feet with its hand on its foot from the first moment of the drag; never a grab from the head end or at a distance. Legs only (Expand 2026-12-12, session 24): a foot that cannot be reached = the giant stays, next try after 120 s; no collar hold. Design: `docs\notes.md` "Two-NPC giant drag" | switch **MCM** (default on, kept on by Expand 2026-12-13); rest **fixed** |
| Zone-limited NPCs (`out_restr` / `def_restr`: Skadovsk, Yanov, `jup_b41`, `pri_a16`) | an NPC without a drop point is kept off the body 120 s, another is called; all limited = the body stays, readme says so, limits never lifted (Expand 2026-12-17) | **fixed** |
| Offline bodies | nothing happens | **fixed** |
| Pull strength | default 1.0, slider, global for all body types | **MCM** |
| Drag animation | `cdr_drag_pull_0` on (default); off = engine backward walk facing the body | **MCM** |
| Drag speed (Expand 2026-12-10) | crouch walk slower than calm walk (Expand's build): light = crouch run (`sneak_run_no_wpn`), heavy = crouch walk (`sneak_no_wpn`), animation on or off. Otherwise (base GAMMA): animation on: light = crouch walk, heavy = calm walk `walk_noweap` with the crouched drag motion; animation off: every body crouch walk. Speeds from the dragger's `movement_speeds` section (read only, cached); no per-NPC speed control exists (verified) | class per type **MCM** (checkbox "heavy", `cdr_settings.BODY_TYPES`; no checkbox = light); speeds **fixed** (movement state) |
| Per-mutant pull settings | one fixed table by class id, if tests show a type needs it | **fixed** (script) |

"Heavy" defaults (Expand 2026-12-10): heavy = boar, chimera, pseudogiant only; every other type is light; a mutant class without a checkbox is light.
Reference weights (`ph_mass`, info only): dog 40, cat 50, stalker 80, bloodsucker 150, flesh 200, chimera 220,
boar 250, giant 1000 (Expand: not 5000).

- Per-frame ragdoll pull approved, only while a drag or carry is running, for up to 5 bodies at once (Expand 2026-12-13).
- Clipping (Expand 2026-12-10): avoid all overlap by default; overlap between NPC and body at the grab is allowed by
  some margin (better than sliding the body to the NPC). A small, occasional overlap between the dragger's hand
  and the body part it holds (collar/neck, the attachment point) is acceptable only as a last resort, when it is not
  easy to prevent; the rest of the body must stay out of the NPC. The probe "part-frames inside 0.3 m" counts every
  part, the held one included.
- No custom engine: the engine's NPC capture has no script export, so the drag is forces on the ragdoll.
- Bodies found through death callbacks, not scans.
- NPC walk speed: one fixed value per movement state from the `movement_speeds` ltx section, read once per section;
  no script call scales it per NPC; a script animation does not change it (xray-monolith, verified 2026-12-10).

## State (0.3.0 prerelease built 2026-12-10; 0.2.6 was a test zip, never published)

Values and reasons: `docs\notes.md` "State detail".

- **Pull model 3** (`cdr_pull`): one `actor_on_update` callback from the grab to `stop()`; velocity servo on the held part
  (`bip01_spine1`), limb damping, and with the animation a grip servo that lifts the collar to just under the dragger's
  `bip01_r_hand`. Per-body rows (**fixed**, script): `BODY_DEFAULT`, `STALKER`, `MUTANT`. Every bone check goes through
  `cdr_settings.bone_id` (a missing bone gives 65535); never use `get_element_by_bone_id` (crash).
- **Grab** (`cdr_scheme`): the NPC walks to a point 0.7 m from the collar toward the drop point (fallbacks `APPROACH_TRY`) and
  grabs within 1.0 m. Collar > 2.5 m away at that point = body given up; no progress in 10 s (`STALL_*`) = that NPC is kept off
  the body for 120 s (`cdr_bodies.mark_no_way`) and another helper takes it.
- **Drag motion v2** `cdr_drag_pull_0` in `cdr_drag.omf` (`tools\cdr_build_drag.py`, checks `tools\cdr_verify_omf.py`), played with
  `add_animation(ANIM, true, false)`; the NPC walks forward along its path. A model without the motion, or animation off =
  backward walk facing the body. Speed copies `cdr_drag_speeds.omf`: the copy nearest to the state's ltx speed is played.
- The vanilla meet action yields to a drag; looters are kept away by `corpse_already_selected`.
- **Two-NPC giant drag** (unversioned, final version 2026-12-13): `cdr_bodies` teams (`needs_team`, `pick_team`, `cancel_team`),
  `cdr_scheme` (`team_*`, `pose_step`, `lift_step`, `plan_turn`, `turn_step`, `follower_send`), `cdr_route` (wide way search before
  the grab, cost OK'd by Expand 2026-12-12), `cdr_pull` (draggers `DR`, row `TEAM_LEGS`, `foot_feed`). Left-hand motions
  `cdr_dragl*.omf` (`cdr_build_drag.py -- left`). Autotest: `team_gigant*`; `mutant_gigant` = switch off.
  Known issues: contact at the first step 0.45-0.75 m (wanted 0.4); in long turns the positive way the giant can roll onto
  its back, one foot in the air out of reach; no room to turn with the way back over the body = the pair drifts apart; an
  object the AI map does not show can stop the giant (dropped after 5 s).
- Released: 0.2.1-0.2.5 (`CHANGELOG.md`); 0.3.0 = prerelease (Expand 2026-12-10: giant `BREAK_DIST` 5 m via the row's
  `break_dist`, drop distance 30, heavy = boar/chimera/giant, RU lurker label "Снорки" = same as the snork row).

## More detail

`docs\history.md`: "Per-body grip rows", "A/B pull model 2 vs 3", "Pull model 3", "Drag motion v2", "Mutant drag", "Grip decision",
autotest runs. `docs\notes.md`: "State detail", drag animation build notes. Autotest suite: `tools\autotest\suites\cdr.md`;
A/B tool `tools\cdr_ab.ps1` (swaps `cdr_pull` variants from `tools\variants\`: check the header afterwards), `tools\cdr_pullstats.ps1`.

## Animation

- `.omf` in `meshes\actors\modded_stalker_animations\` is added to models that use `stalker_animation.omf`
  (engine `SkeletonAnimated.cpp`). A script animation takes the whole body (only the head layer stays engine-driven);
  it does not path-find.
- Blender rebuilds allowed within Expand's limits (torso <= 90 deg from feet, head <= 90 from torso, arm <= 15 deg
  behind the side plane); keep them reversible: versioned motion names + a short description each.
- Tools (git-ignored): `F:\Claude Code\external\` = portable Blender 5.3 + blender-xray 2.47.0, unpacked actor meshes.
  Round trip verified 2026-12-09: import with `import_bone_parts=True`; before export give every action the same slot
  name, or all frames export as one static pose.

## Dependencies and conflicts

- None known.

## Related installed mods

- xAGNA 1.05 (`mod_system_zzzzzzzzzzzzzz_xagna_m_stalker.ltx`): stalker speeds in Expand's build (crouch walk 0.5,
  crouch run 1.5, free walk 1.1); wins over DOGMA 0.6.5.3 (`mod_system_dogma_game_sane_npc_combat_speeds.ltx`).
- Base GAMMA: G.A.M.M.A. NPCs Faster Reactions (`m_stalker.ltx`): crouch walk 1.9, crouch run 3.8, free walk 1.1.

## Open items

- Several drags at once: two bodies at once proven in game (drag, carry, two camps, interruption, limit 1; runs `20261213-115351`, `20261213-121238`, `docs\history.md` "Session 35").
  Proven (runner spawns helpers; about +1 ms frame time, 0.2 ms script with 3): three at once, drag + carry, giant team beside a single drag, five bodies claimed at once (`20261214-152627`). Never 5 moving together (place, inference).
  Idle helpers fixed (loot flag, `docs\history.md` "Session 35"); a stalker really looting keeps the body (proven, scenario `looting`, run `20261216-093552`).
  Snags on `claude_test` about 30 m out at one place (inference: level geometry).
- Base GAMMA run (profile `G.A.M.M.A`, own save, `-Isolated`): last, after everything else (Expand 2026-12-10); drag-speed
  branch for base GAMMA untested.
- Single-NPC grab/drag tuning closed (Expand 2026-12-10). Every mutant type passes in the autotest. Intermittent approach takeover ("another action took over", cause
  unknown in the 4 kept cases: every value logged then is false; `gather` and `wounded_self` are logged since, and the next case, run `20261213-121238`, had `gather=true`: picking up an item); once the helper walked away from the body, 24 to 33 m, and nobody else came in 150 s (run `20261213-081411`, cause unknown).
- Bloodsucker snag ~1 in 13 grabs at one test spot (inference: limb in level geometry; debug `cdr_pull.debug_snag`).
- Small mutants carried in the hand: look accepted by Expand 2026-12-13 ("already looks good"). Final code: every walk that started passed (tushkano 3, rat 2, `tiny_posture`,
  `tiny_interrupt`); `drag`, `mutant_dog`, `tiny_off`, `tiny_karlik` pass too, the two-NPC giant drag delivers
  (2 of 2 that reached the grab). Once the second helper did not join within 6 s (run `20261213-083802`, cause unknown). `docs\history.md` "Session 32", "Session 33"; rules and code in `docs\notes.md` "Small mutants in the hand".
- Reviews (`docs\reviews\`): first to third coded and proven in game as far as `docs\history.md` says ("Session 28", "Session 29", end). Fourth to seventh review: proven in game (`docs\history.md`, 2026-12-17); eighth: offline only; offline tests: `tests\unit` (`tools\lua-test.ps1`); a body the player is dragging is not protected (readme only, Expand 2026-12-17). Seen in the third review's runs, cause unknown: a free helper answering a call late or not at all (7-13 s).
- 50 m camps not proven: `camp50_boar` snagged twice ~34 m out at one place (by a wrecked bus); an old dog body snagged once (cause unknown).
- Untested by hand: real camp (`props.base`/campfire), fully paved camp, combat interruption, the use-key dialog with a
  dragger; other models that do not use `stalker_animation.omf`; `ROAD_WORDS` vs logged ground materials.

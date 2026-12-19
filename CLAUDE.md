# Corpse Dragging

Goal: NPCs drag dead bodies out of bases and camps, with their own drag animation.

## Decisions (design approved by Expand 2026-12-09, updated 2026-12-10)

| Part | Rule | Setting |
|---|---|---|
| Mod on/off | on by default | **MCM** |
| Who drags | the idle NPC of that camp nearest to the body, also in a camp hostile to the player (Expand 2026-12-17; no vision check, chosen from `smart.npc_info`); never companions, traders / service NPCs (trader class or community, logic with `trade` or `level_spot`), story NPCs, `remark` jobs; a job's `corpse_detection_enabled = false` is not respected: guards drag too (Expand 2026-12-17) | **fixed** (script) |
| Which bodies | dead stalkers (zombified = stalkers) **and mutants** inside a base or camp; never story or task-target bodies or bodies with a quest item (Expand 2026-12-17); tushkano, rat: carried in the hand by the tail, not dragged (Expand 2026-12-13; switch `carry_tiny` **MCM**, default on; off = they stay; karlik never); poltergeist: never (object removed at death, Expand 2026-12-10) | **fixed** (script) |
| Wait | 60 s for a body that still has items or a mutant not skinned yet (saved flag `looted`; tushkano and rat too; Expand 2026-12-17), from death or from the player closing its loot window; empty and skinned bodies go after 5 s (fixed settle time) | **MCM** (60 s) |
| Loot | stays on the body (with burning on it goes with the body) | **fixed** |
| Drop spot | reachable point just outside the camp (default 30 m beyond the camp radius, **MCM** 5-50), soft ground first; a body dropped there is done until the next load; with burning on, spots outside other camps (radius + fire radius) come first, the others only when there are none (Expand 2026-12-19), and a living stalker or the player within the fire radius + 1 m holds the match (Expand 2026-12-19) | **fixed** (script); off-road **MCM** |
| Interruption | mod switched off, dragger recruited as companion, combat, danger, dragger hurt, snagged body, or the player opens the body's loot window (stalker) or skinning window (mutant, `ui_mutant_loot`): body dropped. Start only (1.2.1, Expand 2026-12-20): no drag starts while a living enemy (relation enemy: stalker, mutant but not tushkano/rat, the player) is within `combat_radius` of the NPC (`hostile_near` in `cdr_bodies`, answer cached 2 s per NPC) | switch `combat_check` (on), `combat_radius` (40 m, 10-100) **MCM**; rest **fixed** |
| Simultaneous drags (Expand 2026-12-13) | slider 1-5, default 2, all camps together, hand carries included, no per-camp cap; a two-NPC team counts as one and only one team works at a time; each drag reserves its drop point (others > 4 m away) | slider **MCM** (`max_drags`); rest **fixed** (script) |
| Two NPCs drag a pseudogiant (Expand 2026-12-12) | on: the giant waits until two free helpers are found at once (nobody reserved meanwhile), both called, grab when both arrived, either interrupted = both drop it; off, or drag animation off (Expand 2026-12-17): one NPC as in 0.3.0. Giant only. Must look natural (Expand 2026-12-12): each NPC stands at the feet with its hand on its foot from the first moment of the drag; never a grab from the head end or at a distance. Legs only (Expand 2026-12-12, session 24): a foot that cannot be reached = the giant stays, next try after 120 s; no collar hold. Design: `docs\notes.md` "Two-NPC giant drag" | switch **MCM** (default on, kept on by Expand 2026-12-13); rest **fixed** |
| Zone-limited NPCs (`out_restr` / `def_restr`: Skadovsk, Yanov, `jup_b41`, `pri_a16`) | an NPC without a drop point is kept off the body 120 s, another is called; all limited = the body stays, readme says so, limits never lifted (Expand 2026-12-17) | **fixed** |
| Offline bodies | nothing happens | **fixed** |
| Pull strength | default 1.0, slider, global for all body types | **MCM** |
| Drag animation | `cdr_drag_pull_0` on (default); off = engine backward walk facing the body | **MCM** |
| Drag speed (Expand 2026-12-10) | crouch walk slower than calm walk (Expand's build): light = crouch run (`sneak_run_no_wpn`), heavy = crouch walk (`sneak_no_wpn`), animation on or off. Otherwise (base GAMMA): animation on: light = crouch walk, heavy = calm walk `walk_noweap` with the crouched drag motion; animation off: every body crouch walk. Speeds from the dragger's `movement_speeds` section (read only, cached); no per-NPC speed control exists (verified) | class per type **MCM** (checkbox "heavy", `cdr_settings.BODY_TYPES`; no checkbox = light); speeds **fixed** (movement state) |
| Throw onto a fire (`docs\notes.md` "Corpse burning") | a body whose usual drop point lies within `throw_radius` of a burning fire goes onto it. Light types: one NPC, `cdr_heave_r_0`/`_l_0` (beside the body, scruff and rump, swung sideways); tushkano and rat: flung from the hand, `cdr_fling_0` (Expand 2026-12-19). Other types: two NPCs, `cdr_toss_r_0`/`_l_0` (helper at the feet). Never: pseudogiant, boar, flesh, chimera, kikimora. No place, motion or helper: thrown without the motion (light) or lit as usual | `throw_radius` (15, 0 = off), `toss_radius` (25), `toss_wait` (40 s), per-type "light" checkbox (dog, pseudodog, cat) **MCM**; motions, servo **fixed** (`cdr_toss.script`, `cdr_scheme` `HEAVE_MS`, `FLING`) |
| Fire keeps stalkers out (Expand 2026-12-19) | a stalker within 8 m of a fire's edge gets the fire zone as in-restriction, off again beyond 11 m or when the fire ends (`cdr_burn.guard_scan`) | **fixed** (script) |
| Warm hands at the fire (Expand 2026-12-19) | on: the NPC that lit the body stays 20-90 s, up to N idle NPCs of its camp within 20 m join, never guards, traders, story NPCs, companions, draggers; a drag, combat or the fire's end stops it; no drag slot. Off: it walks home at once, nobody joins | `warm_hands` (on), `warm_guests` (2, 0-3) **MCM**; rest **fixed** (`cdr_warm.script`) |
| Per-mutant pull settings | one fixed table by class id, if tests show a type needs it | **fixed** (script) |

"Heavy" defaults (Expand 2026-12-10): heavy = boar, chimera, pseudogiant only; every other type is light; a mutant class without a checkbox is light.
Reference weights (`ph_mass`, info only): dog 40, cat 50, stalker 80, bloodsucker 150, flesh 200, chimera 220,
boar 250, giant 1000 (Expand: not 5000).

- Per-frame ragdoll pull approved, only while a drag or carry is running, for up to 5 bodies at once (Expand 2026-12-13); also while a toss (2026-12-18) or a one-NPC throw (2026-12-19) runs.
- Clipping (Expand 2026-12-10): no overlap of NPC and body, except some margin at the grab (better than sliding the body to the NPC)
  and, as a last resort, a small occasional one between the hand and the part it holds. The probe "part-frames inside 0.3 m" counts every part.
- No custom engine: the engine's NPC capture has no script export, so the drag is forces on the ragdoll.
- Bodies found through death callbacks, not scans.
- NPC walk speed: one fixed value per movement state from the `movement_speeds` ltx section, read once per section;
  no script call scales it per NPC; a script animation does not change it (xray-monolith, verified 2026-12-10).

## State (drag: 1.0.0 stable, 2026-12-17; burning: 1.1.x)

Values and reasons: `docs\notes.md` "State detail".

- **Pull model 3** (`cdr_pull`): one `actor_on_update` callback from the grab to `stop()`; velocity servo on the held part
  (`bip01_spine1`), limb damping, and with the animation a grip servo that lifts the collar to just under the dragger's
  `bip01_r_hand`. Per-body rows (**fixed**, script): `BODY_DEFAULT`, `STALKER`, `MUTANT`. Fit (`FIT`, fields `fit`,
  `fit_r`, `max_up`): smaller hand-collar gap (stalker 0.55 -> 0.25 m); off for giant, burer, flesh, chimera class, teams. `docs\history.md` "Fit". Every bone check goes through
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
  Known issues: `docs\notes.md` "State detail", end of "Two-NPC giant drag".
- Giant `BREAK_DIST` 5 m via the row's `break_dist`, drop distance 30, heavy = boar/chimera/giant, RU lurker
  label "Снорки" = the snork row's (Expand 2026-12-10).

## More detail

`docs\history.md`: "Per-body grip rows", "A/B pull model 2 vs 3", "Pull model 3", "Drag motion v2", "Mutant drag", "Grip decision",
autotest runs, "Moved from CLAUDE.md (2026-12-18)". `docs\notes.md`: "State detail", drag animation build notes. Autotest suite: `tools\autotest\suites\cdr.md`;
A/B tool `tools\cdr_ab.ps1` (swaps `cdr_pull` variants from `tools\variants\`: check the header afterwards), `tools\cdr_pullstats.ps1`.

## Animation

Rules, Blender limits and tool paths: `docs\notes.md` "Animation (moved from CLAUDE.md 2026-12-19)".

## Dependencies and conflicts

- None known.

## Related installed mods

- xAGNA 1.05 (`mod_system_zzzzzzzzzzzzzz_xagna_m_stalker.ltx`): stalker speeds in Expand's build (crouch walk 0.5,
  crouch run 1.5, free walk 1.1); wins over DOGMA 0.6.5.3 (`mod_system_dogma_game_sane_npc_combat_speeds.ltx`).
- Base GAMMA: G.A.M.M.A. NPCs Faster Reactions (`m_stalker.ltx`): crouch walk 1.9, crouch run 3.8, free walk 1.1.

## Open items

- Expand's test notes 2026-12-19 (flames on the body, steady smoke, ash relit, pathing, flashes, no dragging, bigger ash): fixed in 1.1.2, partly proven by the autotest (`docs\history.md`, "Test notes", "Autotest of 1.1.2"); the look not accepted by Expand yet.
- Burning (1.1.x): steps 1-7 coded; twelfth + thirteenth reviews fixed offline (`docs\reviews\2026-12-19-twelfth-review.md`; 1.1.2 built). Flames: default GAMMA's, own copies `cdr_body_fire` / `cdr_body_burn` / `cdr_body_glow`, never Cinematic VFX's (Expand 2026-12-19). Fifteenth and sixteenth reviews: fixed in 1.1.3 (not built), proven by autotest (`docs\history.md`, end); a moved burning body's zone waits until the player stepped away (Expand 2026-12-19), its ash pile does not. Open: hand-warming (`docs\history.md` "Step 7") and the tilt of the ash piles not seen in game; charred-skin and put-away look not accepted; flames on the dragger after its way home not checked; arms of the two-man toss sometimes dangle (`docs\history.md` "Step 6"); no mutant toss seen; side-on limit `AXIS_COS`. Not coded: fixed burn spots. Ash: 10 piles by body type, not seen in game (`docs\history.md` "Ash piles by body type"; build: `tools\cdr_ash_texture.py dds`, `cdr_ash_parts_texture.py dds`, then `cdr_build_ash.py -- export`).
- Several drags at once: proven up to three moving, five claimed (`docs\history.md` "Session 35"); never 5 moving together. A stalker really looting keeps the body (proven). Snags on `claude_test` about 30 m out at one place (level geometry, inference).
- Base GAMMA run (profile `G.A.M.M.A`, own save, `-Isolated`): last, after everything else (Expand 2026-12-10); drag-speed
  branch for base GAMMA untested.
- Single-NPC grab/drag tuning closed (Expand 2026-12-10). Every mutant type passes in the autotest. Open: an
  intermittent approach takeover ("another action took over"), and a helper that once walked away from the body
  (runs and causes: `docs\history.md`, "Moved from CLAUDE.md (2026-12-18)").
- Small mutants carried in the hand: accepted by Expand 2026-12-13. Rules and code: `docs\notes.md` "Small mutants in the hand".
- Reviews (`docs\reviews\`): first to third coded and proven in game as far as `docs\history.md` says ("Session 28", "Session 29", end). Fourth to seventh review: proven in game (`docs\history.md`, 2026-12-17); eighth: offline only; ninth (burning, `2026-12-19-burning-review.md`): findings 1-7 fixed offline, not seen in game; offline tests: `tests\unit` (`tools\lua-test.ps1`); a body the player is dragging is not protected (readme only, Expand 2026-12-17). Seen in the third review's runs, cause unknown: a free helper answering a call late or not at all (7-13 s).
- Rare, cause unknown (`docs\history.md` "Moved from CLAUDE.md (2026-12-19)"): snags, 15 s stand at the first drag, a late giant helper.
- Untested by hand: real camp (`props.base`), paved camp, combat interruption, use-key dialog with a dragger, models without `stalker_animation.omf`, `ROAD_WORDS`.

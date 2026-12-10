# Corpse Dragging

Goal: NPCs drag dead bodies out of bases and camps, with their own drag animation.

## Decisions (design approved by Expand 2026-12-09, updated 2026-12-10)

| Part | Rule | Setting |
|---|---|---|
| Mod on/off | on by default | **MCM** |
| Who drags | the idle, non-hostile NPC of that camp nearest to the body (no vision check, chosen from `smart.npc_info`); never companions, traders / service NPCs (trader class or community, logic with `trade` or `level_spot`), story NPCs | **fixed** (script) |
| Which bodies | dead stalkers (zombified = stalkers) **and mutants** inside a base or camp; never story or task-target bodies; tushkano, rat: never (carry postponed, Expand 2026-12-10); poltergeist: never (object removed at death, Expand 2026-12-10) | **fixed** (script) |
| Wait | 60 s for a body that still has items, from death or from the player closing its loot window; empty bodies go after 5 s (fixed settle time) | **MCM** (60 s) |
| Loot | stays on the body | **fixed** |
| Drop spot | reachable point just outside the camp (default 30 m beyond the camp radius, **MCM** 5-50), 40 m limit, soft ground first | **fixed** (script); off-road **MCM** |
| Interruption | combat, danger, dragger hurt, snagged body, or the player opens the body's loot window: body dropped | **fixed** |
| Simultaneous drags | one | **fixed** (script) |
| Offline bodies | nothing happens | **fixed** |
| Pull strength | default 1.0, slider, global for all body types | **MCM** |
| Drag animation | `cdr_drag_pull_0` on (default); off = engine backward walk facing the body | **MCM** |
| Drag speed (Expand 2026-12-10) | crouch walk slower than calm walk (Expand's build): light = crouch run (`sneak_run_no_wpn`), heavy = crouch walk (`sneak_no_wpn`), animation on or off. Otherwise (base GAMMA): animation on: light = crouch walk, heavy = calm walk `walk_noweap` with the crouched drag motion; animation off: every body crouch walk. Speeds from the dragger's `movement_speeds` section (read only, cached); no per-NPC speed control exists (verified) | class per type **MCM** (checkbox "heavy", `cdr_settings.BODY_TYPES`; no checkbox = light); speeds **fixed** (movement state) |
| Per-mutant pull settings | one fixed table by class id, if tests show a type needs it | **fixed** (script) |

"Heavy" defaults (Expand 2026-12-10): heavy = boar, chimera, pseudogiant only; every other type is light; a mutant class without a checkbox is light.
Reference weights (`ph_mass`, info only): dog 40, cat 50, stalker 80, bloodsucker 150, flesh 200, chimera 220,
boar 250, giant 1000 (Expand: not 5000).

- Per-frame ragdoll pull approved, only while a drag is running, for one dragger and one body.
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

- **Pull model 3** (`cdr_pull`): one `actor_on_update` callback registered at the grab, removed in `stop()`; velocity
  servo on the held part (`bip01_spine1`): GAIN 5/s, VMAX 3 m/s, TAU 90 ms, accel cap 45 m/s2 x strength; limb damping
  relative to the held part (LIMB_TAU 600 ms). With the animation the pull point follows the dragger's `bip01_r_hand`,
  and a **grip servo** (2026-12-10) lifts the collar part (nearest element to `bip01_neck`, else spine2) to just under
  the hand (35 % of the mass, ramped in over 1.2 s); the chest hangs behind the hand along the path at the collar-chest
  length, >= 0.25 m behind the feet, >= 0.55 m from the NPC axis, <= 0.45 m high; fallback point 0.45 back / 0.28
  right when the hand is > 0.6 m off (stale bone off screen). The lift starts once the chest has moved 0.5 m (in
  practice 0.4-0.5 s after the grab). Body rows (fixed, script): `BODY_DEFAULT` fills `STALKER` (grip share 0.25) and
  `MUTANT` (default force 0.5, limb_tau 300, grip share 0.5, hang 0.7 x collar length; psy dog, snork, bloodsucker
  force 1; burer grip share 0.35; giant grip share 0.35, `min_r` 1.2 m chest clearance from the NPC axis, default 0.55).
  Bones (session 8): first found of `GRAB_BONES` bip01_spine1 / chest / spine and `GRIP_BONES` bip01_neck / bip01_spine2
  / neck / neck_r / head (burer, giant, kikimora = `lurker_1_normal`, chimera have no bip01 bones); every bone check
  goes through `cdr_settings.bone_id` (`get_bone_id` gives 65535 for a missing bone); `get_element_by_bone_id` is not
  used (the chest element = nearest element to a grab bone within `ARM_MATCH` 0.15 m, trying each grab bone; else
  within `ARM_MATCH_FAR` 0.35 m of the first one; burer matches `spine`).
  The servo sizes its force for at most 12x the element's own mass (`SHARE_MAX`: light chest parts of burer, lurker,
  snork shook without it). Until the NPC has turned to
  its path after the grab, the pull point uses the travel direction, not the facing.
- **Grab** (`cdr_scheme`, Expand 2026-12-10: overlap at the grab allowed, no long slide): the NPC walks to a point 0.7 m
  from the collar toward the drop point (fallbacks `APPROACH_TRY`: 1.2 m, then +-0.6 / +-1.0 rad off that line; else
  the body vertex) and grabs within 1.0 m of the collar on that side. At the approach point with the collar > 2.5 m
  away the body is given up ("body out of reach": bloodsucker ragdoll far from its object). No 1 m closer to the collar
  in 10 s of walking (stand time not counted until the NPC has walked once; an approach time-out counts too) = "no way to the body" (an anomaly field across the way): that NPC is
  kept off that body for 120 s and another helper takes it (`cdr_scheme` `STALL_*`, `cdr_bodies.mark_no_way`). `cdr_scheme` calls `cdr_pull.start` and `cdr_pull.steer`. Gap results: `docs\history.md` "Grip servo".
- A/B model 2 vs 3 (2026-12-10, runs 053245/053852, all PASS): jitter 7-20x lower (stalker 0.09 m/s rms, dog 0.10,
  boar 0.10), hand-to-neck gap 0.19 m stalker / 0.54 m dog and boar, no body part inside the NPC's legs. Not yet judged
  by Expand.
- **Drag motion v2** `cdr_drag_pull_0` in `cdr_drag.omf` (`tools\cdr_build_drag.py`, checks `tools\cdr_verify_omf.py`):
  `cr_walk_fwd_0` legs, chest turned 45 deg right + 46 deg lean, right arm back and down, speed 0.55 (NPC moves 0.5:
  slight foot sliding, Expand: OK). Played with `add_animation(ANIM, true, false)` in the drag phase; the NPC walks
  forward looking along its path; a model without the motion falls back to the backward walk (one `[CDR]` warning).
- `cdr_scheme`: drag state `sneak_no_wpn`; with animation off, `look_position` = body (backward walk); vanilla meet
  action yields to a drag; looters kept away by `corpse_already_selected`.
- **Speed copies** `cdr_drag_speeds.omf` (2026-12-10): the v2 pose at other rates, `cdr_drag_pull_0_s075..s125` (walk legs)
  and `cdr_drag_run_0_s150..s400` (crouch-run legs); `cdr_scheme` plays the copy nearest to the state's ltx speed (a
  script motion has its own fixed rate). Autotest: measured speed = ltx (1.5 light, 0.5 heavy); `docs\history.md`.
- Released: 0.2.1-0.2.5 (`CHANGELOG.md`); 0.3.0 = prerelease (Expand 2026-12-10: giant `BREAK_DIST` 5 m via the row's
  `break_dist`, drop distance 30, heavy = boar/chimera/giant, RU lurker label "Снорки" = same as the snork row).

## More detail

`docs\history.md`: "Per-body grip rows", "A/B pull model 2 vs 3", "Pull model 3", "Drag motion v2", "Mutant drag", "Grip decision",
autotest runs. `docs\notes.md`: drag animation build notes. Autotest suite: `tools\autotest\suites\cdr.md`;
A/B tool `tools\cdr_ab.ps1` (swaps `cdr_pull` variants, restores in `finally`: check the header afterwards),
`tools\cdr_pullstats.ps1`; variants in `tools\variants\` (v3 = copy of the current `cdr_pull` as of 0.3.0, v2 = old model + `collar_of`; v31 = old untested
ramp/clear-of-legs idea, no longer matches: the current model has its own ramp and `min_r`).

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

- Base GAMMA run (profile `G.A.M.M.A`, own save, `-Isolated`): last, after everything else (Expand 2026-12-10); drag-speed
  branch for base GAMMA untested.
- Grab/drag tuning closed (Expand 2026-12-10: enough; camera framing OK; eased start not needed). Every mutant type
  passes in the autotest (session 7, `docs\history.md`); giant overlap fixed in session 8 (210 -> 4 mid-drag
  part-frames). Intermittent approach takeover ("another action took over", inference:
  vanilla corpse evaluator).
- "lua recovery" quits: solved in session 8 (missing-bone id 65535 passed to `get_element_by_bone_id`; `docs\history.md`
  "Session 8"). The runner logs `LUA FATAL (luabind)` with the offender line if one comes back.
- Session 10: bloodsucker snag ~1 in 13 grabs, at one spot of the test camp (a limb caught in the level geometry,
  inference); burer chest fixed; giant gap 1.24 m still open (a trial made it worse, reverted). Debug lines added:
  `cdr_pull.debug_snag` (per-part report on a snag), approach diagnostics (path, movement, scheme, restrictors).
  Final regression (session 11, `docs\history.md`): 26 of 28 PASS; giant snagged once (body trailed to 3.5 m: gap issue),
  zombie FAIL = test limit (fixed in the runner: backup dragger). Giant `min_r` 0.9 tried: no smaller gap, more
  overlap, reverted to 1.2. Giant snag: giant-only `BREAK_DIST` 5 m shipped in 0.3.0 (untested in game).
  Session 11 review fixes: traders/service NPCs excluded, stall after walking, time-out = no way, dead looter flag.
- Tiny-mutant carry: postponed (Expand 2026-12-10); code removed in session 10, design in `docs\notes.md` "C. Tiny
  mutants", engine facts in `docs\history.md` "Session 9".
  Heavy-body refusal and two-NPC drag dropped (one NPC for every corpse, giant included, no MCM).
- Untested by hand: real camp (`props.base`/campfire), fully paved camp, combat interruption, the use-key dialog with a
  dragger; other models that do not use `stalker_animation.omf`; `ROAD_WORDS` vs logged ground materials.
- Public or private GitHub repository.

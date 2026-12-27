# Corpse Dragging

Goal: NPCs drag dead bodies out of bases and camps, with their own drag animation.

## Decisions (design approved by Expand 2026-12-09, updated 2026-12-10)

| Part | Rule | Setting |
|---|---|---|
| Mod on/off | on by default | **MCM** |
| Who drags | the idle NPC of that camp nearest to the body, also in a camp hostile to the player (Expand 2026-12-17; no vision check, chosen from `smart.npc_info`); never companions, traders / service NPCs (trader class or community, logic with `trade` or `level_spot`), story NPCs, `remark` jobs; a job's `corpse_detection_enabled = false` is not respected: guards drag too (Expand 2026-12-17) | **fixed** (script) |
| Which bodies | dead stalkers (zombified = stalkers) **and mutants** inside a base or camp; never story or task-target bodies or bodies with a quest item (Expand 2026-12-17); tushkano, rat: carried in the hand by the tail, not dragged (Expand 2026-12-13; switch `carry_tiny` **MCM**, default on; off = they stay; karlik never); poltergeist: never (object removed at death, Expand 2026-12-10) | **fixed** (script) |
| Wait | 60 s for a body that still has items or that nobody has opened or looted yet, also with an empty inventory (Expand 2026-12-27; `death_dropped` unset), or a mutant not skinned yet (saved flag `looted`; tushkano and rat too; Expand 2026-12-17), from death or from the player closing its loot window; opened empty and skinned bodies go after 5 s (fixed settle time) | **MCM** (60 s) |
| Loot | stays on the body (with burning on it goes with the body) | **fixed** |
| Drop spot | reachable point just outside the camp (beyond the camp radius; since 1.5.0 one slider each, defaults of Expand 2026-12-22: faction bases 50 m, camps 50, campfires 30; `cdr_bodies.camp_kind`, bases listed in `misc\cdr_bases.ltx`; **MCM** 5-50), soft ground first; a body dropped there is done until the next load; with burning on, spots outside other camps (radius + fire radius) come first, the others only when there are none (Expand 2026-12-19), and a living stalker or the player within the fire radius + 1 m holds the match (Expand 2026-12-19) | **fixed** (script); off-road **MCM** |
| Interruption | mod switched off, dragger recruited as companion, combat, danger, dragger hurt, a wounded friend it goes to help (an item it sees does not end the drag, it is picked up afterwards; Expand 2026-12-27), a caught body that can't be freed (one dragger: the NPC stops and frees it, 6 s without progress = let go; another direction next time, left alone after 3 failed drags, until a load; Expand 2026-12-27), or the player opens the body's loot window (stalker) or skinning window (mutant, `ui_mutant_loot`): body dropped. Start only (1.2.1, Expand 2026-12-20): no drag starts while a living enemy (relation enemy: stalker, mutant but not tushkano/rat, the player) is within `combat_radius` of the NPC (`hostile_near` in `cdr_bodies`, answer cached 2 s per NPC) | switch `combat_check` (on), `combat_radius` (40 m, 10-100) **MCM**; rest **fixed** |
| Simultaneous drags (Expand 2026-12-13) | slider 1-5, default 2, all camps together, hand carries included, no per-camp cap; a two-NPC team counts as one and only one team works at a time; each drag reserves its drop point (others > 4 m away) | slider **MCM** (`max_drags`); rest **fixed** (script) |
| Two NPCs drag a pseudogiant (Expand 2026-12-12) | on: the giant waits until two free helpers are found at once (nobody reserved meanwhile), both called, grab when both arrived, either interrupted = both drop it; off, or drag animation off (Expand 2026-12-17): one NPC as in 0.3.0. Giant only. Each NPC stands at the feet with its hand on its foot from the first moment (Expand 2026-12-12). Legs only (Expand 2026-12-12, session 24): a foot that cannot be reached = the giant stays, next try after 120 s; no collar hold. Design: `docs\notes.md` "Two-NPC giant drag" | switch **MCM** (default on, kept on by Expand 2026-12-13); rest **fixed** |
| Zone-limited NPCs (`out_restr` / `def_restr`: Skadovsk, Yanov, `jup_b41`, `pri_a16`) | an NPC without a drop point is kept off the body 120 s, another is called; all limited = the body stays, readme says so, limits never lifted (Expand 2026-12-17) | **fixed** |
| Offline bodies | nothing happens | **fixed** |
| Pull strength | default 1.0, slider, global for all body types | **MCM** |
| Drag animation | `cdr_drag_pull_0` on (default); off = engine backward walk facing the body | **MCM** |
| Drag speed (Expand 2026-12-10) | crouch walk slower than calm walk (Expand's build): light = crouch run (`sneak_run_no_wpn`), heavy = crouch walk (`sneak_no_wpn`), animation on or off. Otherwise (base GAMMA): animation on: light = crouch walk, heavy = calm walk `walk_noweap` with the crouched drag motion; animation off: every body crouch walk. Speeds from the dragger's `movement_speeds` section (read only, cached); no per-NPC speed control exists, a script animation does not change the speed (engine, verified) | class per type **MCM** (checkbox "heavy", `cdr_settings.BODY_TYPES`; no checkbox = light); speeds **fixed** (movement state) |
| Throw onto a fire (`docs\notes.md` "Corpse burning") | a body whose usual drop point lies within `throw_radius` of a burning fire goes onto it. Light types: one NPC, `cdr_heave_r_0`/`_l_0` (beside the body, scruff and rump, swung sideways); tushkano and rat: flung from the hand, `cdr_fling_0` (Expand 2026-12-19). Other types: two NPCs, `cdr_toss_r_0`/`_l_0` (helper at the feet). Never: pseudogiant, boar, flesh, chimera, kikimora. No place, motion or helper: thrown without the motion (light) or lit as usual | `throw_radius` (15, 0 = off), `toss_radius` (25), `toss_wait` (40 s), per-type "light" checkbox (dog, pseudodog, cat) **MCM**; motions, servo **fixed** (`cdr_toss.script`, `cdr_scheme` `HEAVE_MS`, `FLING`) |
| Body let go outside its camp and not lit yet (Expand 2026-12-27) | let go between the camp radius and the drop point: another idle NPC of the camp lights or buries it where it lies (inside another camp: left to that one; burning and burying off: it stays; to be buried but on a road or under a roof: it stays). At the drop point: its NPC was interrupted or went offline before the match and no fire is near: another idle NPC of the camp comes and lights it, 5 s later (after the player opened it: the MCM wait), also after a load; saved. Nobody comes: roof, limit of fires, somebody stands there, no way out, body moved over 8 m, five NPCs in vain | **fixed** (`cdr_unlit.script`, `cdr_scheme` `light_job`) |
| Fire keeps stalkers out (Expand 2026-12-19) | a stalker within 8 m of a fire's edge gets the fire zone as in-restriction, off again beyond 11 m or when the fire ends (`cdr_burn.guard_scan`) | **fixed** (script) |
| Flames (Expand 2026-12-22, -25) | Cinematic VFX's, without its smoke and time limit; every body: own effects around it (`FLAMES` in `cdr_burn`), beside the torso 0.32 m from the middle, per mutant 0.12-0.75 m (`SIDE`), moved once a second; own shader `cdr_flame` shows them through the body, fading over 0.45 m (`THROUGH`; the game's own hides them; DX9 keeps it); our smoke stays | **fixed** (script, `tools\cdr_flame_particle.py`) |
| Charred skin (Expand 2026-12-25) | dark after 10 s, one skin for the whole fire; the red-cracked stage is out for now (`cdr_char*_hot.dds` unused) | **fixed** |
| Burnt ground, hidden grass (Expand 2026-12-25) | 12 flat effects with an own shader (`cdr_ground_01..21.pe`, `shaders\r3\cdr_ground.*`; `r1`/`r2` draw nothing), small to large (0.35 to 1.2 x `fire_radius`), all there at 60 % of `burn_time`, gone again over the last 25 % of `ash_time`; no rays of their own; no soot on people, bodies, graves and steep surfaces, a soft edge on the ash pile; grass pushed into the ground until the ash is gone (needs the interactive grass of Screen Space Shaders). `docs\notes.md` "Burnt ground without wall marks" | follows `fire_radius`, `burn_time`, `ash_time` **MCM**; rest **fixed** (`GROUND_*`, `LAYER*`; same numbers in `tools\cdr_ground_decal.py`; ltx `cdr_grass`) |
| Warm hands at the fire (Expand 2026-12-19) | on: the NPC that lit the body stays 20-90 s, up to N idle NPCs of its camp join, the nearest first, from at most camp radius + drop distance (= the middle of the camp), less when the fire would be out before they arrive (`reach`, **fixed**; Expand 2026-12-27, before: 20 m), never guards, traders, story NPCs, companions, draggers; a drag, combat or the fire's end stops it; no drag slot. Off: it walks home at once, nobody joins | `warm_hands` (on), `warm_guests` (2, 0-3) **MCM**; rest **fixed** (`cdr_warm.script`) |
| Burying (Expand 2026-12-22) | neutral and friendly stalkers (to the working NPC's faction) buried, others burned; `cdr_bury.script`, rules per switch at `verdict`. Graves of one camp side by side, 3 m apart (Expand 2026-12-24, `cdr_row.script`); dug place sinks away 30-60 s after the body is covered (`PIT_FADE`) | `burying` (on), `dig_time` (65 s, 65-120), `grave_time` (30 min) **MCM**; rest **fixed** |
| Sounds (Expand 2026-12-24) | own files `sounds\cdr\` (`tools\cdr_build_sounds.py`), player `cdr_sound.script`: burial by the ms of the motion (`CUES` in `cdr_bury`); drag scrape by body speed, landing thud, fuel, match, catch; the fire's crackle is the zone's `idle_sound`. `docs\notes.md` "Sounds" | `sounds` (on), `sound_volume` (100 %) **MCM**, not for the crackle; timing **fixed** |
| Line at the grave (Expand 2026-12-25) | a list per voice, approved by Expand: `docs\grave-lines.md`, code `cdr_lines.script`; a recording of another length (voice mods) is not said; no line installed = silence, only the bowed head; spoken by the NPC itself (lips, NPC Subtitles) | **fixed** (script) |
| Per-mutant pull settings | one fixed table by class id, if tests show a type needs it | **fixed** (script) |

"Heavy" defaults (Expand 2026-12-10): heavy = boar, chimera, pseudogiant only; every other type is light; a mutant class without a checkbox is light.

- Per-frame ragdoll pull approved, only while a drag or carry is running, for up to 5 bodies at once (Expand 2026-12-13); also while a toss (2026-12-18) or a one-NPC throw (2026-12-19) runs.
- Clipping (Expand 2026-12-10): no overlap of NPC and body, except some margin at the grab (better than sliding the body to the NPC)
  and, as a last resort, a small occasional one between the hand and the part it holds. The probe "part-frames inside 0.3 m" counts every part.
- No custom engine: the engine's NPC capture has no script export, so the drag is forces on the ragdoll.
- Bodies found through death callbacks, not scans.

## State (drag: 1.0.0 stable; burning: 1.1+)

Values and reasons: `docs\notes.md` "State detail".

- **Pull model 3** (`cdr_pull`): one `actor_on_update` callback from the grab to `stop()`; velocity servo on `bip01_spine1`, limb damping,
  with the animation a grip servo that lifts the collar to the dragger's `bip01_r_hand`. Per-body rows (**fixed**, script): `BODY_DEFAULT`,
  `STALKER`, `MUTANT`, `FIT`. Every bone check goes through `cdr_settings.bone_id` (a missing bone gives 65535); never use
  `get_element_by_bone_id` (crash).
- **Grab** (`cdr_scheme`): from a point 0.7 m from the collar toward the drop point (fallbacks `APPROACH_TRY`), within 1.0 m. No progress
  (`STALL_*`) = that NPC is kept off the body for 120 s (`cdr_bodies.mark_no_way`), another helper takes it.
- **Drag motion v2** `cdr_drag_pull_0` in `cdr_drag.omf` (`tools\cdr_build_drag.py`, checks `tools\cdr_verify_omf.py`). A model without the
  motion, or animation off = backward walk facing the body. The speed copy (`cdr_drag_speeds.omf`) nearest to the state's ltx speed is played.
- The vanilla meet action yields to a drag; looters are kept away by `corpse_already_selected`.
- **Two-NPC giant drag**: `cdr_bodies` teams (`needs_team`, `pick_team`, `cancel_team`),
  `cdr_scheme` (`team_*`, `pose_step`, `lift_step`, `plan_turn`, `turn_step`, `follower_send`), `cdr_route` (wide way search before
  the grab, cost OK'd by Expand 2026-12-12), `cdr_pull` (draggers `DR`, row `TEAM_LEGS`, `foot_feed`). Left-hand motions
  `cdr_dragl*.omf` (`cdr_build_drag.py -- left`). Autotest: `team_gigant*`; `mutant_gigant` = switch off.
  Known issues: `docs\notes.md` "State detail", end of "Two-NPC giant drag".

## More detail

`docs\rules.md`: what must always be true, state table; `docs\game-facts.md`: checked facts about game code. Read both before changing scripts.

`docs\history.md`: pull models, grip, drag motion,
autotest runs. `docs\notes.md`: "State detail", "Small mutants in the hand", drag animation build notes. Autotest suite: `tools\autotest\suites\cdr.md`;
A/B tool `tools\cdr_ab.ps1` (swaps `cdr_pull` variants from `tools\variants\`: check the header afterwards), `tools\cdr_pullstats.ps1`.

## Animation

Rules, Blender limits and tool paths: `docs\notes.md` "Animation (moved from CLAUDE.md 2026-12-19)".

Dependencies and conflicts: none known.

## Related installed mods

- xAGNA 1.05 (`mod_system_zzzzzzzzzzzzzz_xagna_m_stalker.ltx`): stalker speeds in Expand's build (crouch walk 0.5,
  crouch run 1.5, free walk 1.1); wins over DOGMA 0.6.5.3 (`mod_system_dogma_game_sane_npc_combat_speeds.ltx`).
- Base GAMMA: G.A.M.M.A. NPCs Faster Reactions (`m_stalker.ltx`): crouch walk 1.9, crouch run 3.8, free walk 1.1.

## Open items

- **2.0.2** (in `src`, not built, not released; offline tests and trial runs of autotest suite `cdr2`, clean launch still to do: end of `docs\history.md`): fixes of a code review and the decisions of 2026-12-27, list in `CHANGELOG.md`. A full review is planned.
- **Player burns a body, first person** (planned for 2.1.0, approved 2026-12-26, no script yet): `docs\notes.md` "Player burns a body, first person". Pour motion shown to Expand as a Blender clip, waits for the verdict.
- **2.0.3 built 2026-12-27, not released**: caught bodies are freed, 3 failed drags at most (player report). Dog at a wall passes in the game (run 20261227-234314); open: a real gate, other bodies, the look. `docs\history.md`, end.
- **2.0.1 released 2026-12-26** (for a few minutes as 3.0.1, a wrong number, deleted): kikimora pulled at full force (`LURKER` row in `cdr_pull`, by section name; the chimera shares its class and stays at 0.5). Player report on 2.0.0: `docs\history.md` "Player report: kikimora snags". Weak pull is an inference; run 20261226-024724: flat ground and hidden eyes pass; run 20261226-025922: over the test rail too, but the rail's solidity and a fail at the old force are not shown.
- **2.0.0 released 2026-12-25** (the 1.5.1 changes). Grave lines, subtitles, lips: pass in game (runs 20261225-180956, -181700; 26 of 28 voices speak, `killer_1` and `killer_3` are replaced by a voice mod and stay silent). Flames: the first version still showed only behind the body (run -181700, Expand's boar picture); second version (own shader, flames around mutants): the stalker burns all over, the boar's near shoulder stayed bare (run 20261225-210011). Third version (`cdr_flame` shows flames through 0.45 m of body): both scenarios pass (run 20261225-211602), flames on the near side of every body, thin on the boar's shoulder and head. Expand asked for more fire there: `thick` rows of `FLAMES` (both sides of the head, snout), seen in run 20261225-215609: the boar burns from snout to rear, its near flank still thinner than its back. Next: Expand judges the look.
- **Burying** (1.5.0; run 20261225-145633 passes all burying and fire scenarios): fixes for dark flash, cross depth and cross swap in `src`, seen in run 20261224-161830 (`docs\history.md`). Shovel flip fixed (run 20261224-163957). Interruption, death, save/load pass (run 20261224-165651). Run 20261224-174202: shovel out and away, graves side by side (2.1 m, planned 3), cross seen in game. Open: digger shoved away by a passer-by walks back (fixed offline, not seen in game); dug place on measured ground (five rays, Expand's OK 2026-12-24) seen on level ground only; camp item left in the hand is put away (`empty_hands`, fixed offline, not seen in game). Look not accepted by Expand yet; earth on the blade (run 20261223-190129) waits for a verdict. Fixed offline, not seen in game: sky look, stuck at the cross. Mound edge fixed, seen in game. New look (8 mounds, one per stroke, dark earth, thrown earth, dug place, dig motion; accepted 2026-12-24) in `src`, seen in game by day (run 20261224-152039); open: orange tint in the sun, night. Open: distance per place kind, base GAMMA. `docs\notes.md` "Corpse burying", "Dig from the clip"; `tools\grip_fit\README.md`.
- Cross motion rebuilt 2026-12-24, in `src`, passed in game (run 20261224-053148), waits for Expand's verdict on the look. Turning bug fixed, proven in game (run 20261224-152039). `docs\history.md` end.
- Burying review (`docs\reviews\2026-12-24-burying-review.md`): all 10 fixed offline, not seen in game. Cross model: our copy of facelessez's (permission, Expand 2026-12-24).
- Burning: flames and skin (1.3.x) accepted. Smoke stays as it is. Burnt ground: in `src` since 2026-12-25 without wall marks; seen in game 2026-12-25 (live session, Quark + Atmospherics): growth, end of the ash, after a load, a moved body; ash pile and charred body stay free of soot (`docs\notes.md` "What the soot leaves out"). Expand 2026-12-25: ash pile's edge too hard, a dirt pile blackened; both changed in the shader and seen in game the same day (soft rim, clean mounds); look accepted by Expand. Atmospherics and SSS are optional. Only Quark can be tested for now (Expand): the heat mark on modded exes / base GAMMA is unseen, so is Quark without Atmospherics (SSS alone: bodies clean from about 12 cm up). DX9 fallback never run. Grass: streaks fixed, tufts sink (run 20261225-105344); **after looking away it stands again and needs about 30 s to sink** (run 20261225-110728). A lit body once vanished, probably through the ground (run 20261225-105910): the fire now stays above it, tested offline only. Not seen in game: hand-warming, ash piles and their tilt, a mutant toss. Put-away look not accepted; flames on the dragger after its way home not checked; toss arms sometimes dangle. A moved burning body's zone waits until the player stepped away (Expand 2026-12-19). Not coded: fixed burn spots.
- Several drags at once: proven up to three moving, never 5 together (`docs\history.md` "Session 35").
- Base GAMMA run (profile `G.A.M.M.A`, own save, `-Isolated`): last, after everything else (Expand 2026-12-10); drag-speed
  branch for base GAMMA untested.
- Single-NPC grab/drag tuning closed (Expand 2026-12-10).
- Reviews (`docs\reviews\`): eighth offline only; ninth: findings 1-7 fixed offline, not seen in game. A body the player is dragging is not protected (Expand 2026-12-17). Cause unknown: a free helper answering a call late or not at all (7-13 s).
- Rare, cause unknown: 15 s stand at the first drag.
- Full text of the items above: `docs\history.md`, "Moved from CLAUDE.md (2026-12-22)" and "(2026-12-24)".
- Untested by hand: real camp (`props.base`), paved camp, combat interruption, use-key dialog with a dragger, models without `stalker_animation.omf`, `ROAD_WORDS`.

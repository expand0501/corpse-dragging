# Corpse Dragging

Goal: NPCs drag dead bodies out of bases and camps, with their own drag animation; there they burn or bury them.

## Decisions (Expand)

The rules in short. Dates, numbers, file names and reasons of each row: `docs\notes.md` "Decisions in detail"; read the row there before changing that part.

| Part | Rule | Setting |
|---|---|---|
| Mod on/off | on by default | **MCM** |
| Who drags | the nearest idle NPC of that camp, also in a camp hostile to the player, guards too; never companions, traders / service NPCs, story NPCs, `remark` jobs | **fixed** |
| Which bodies | dead stalkers, zombified and mutants inside a base or camp; never story, task-target or quest-item bodies, karlik, poltergeist | **fixed** |
| Tushkano, rat | carried in the hand by the tail, not dragged; off = they stay | `carry_tiny` **MCM** (on) |
| Wait | 60 s from death or from the player closing the loot window, for a body with items, never opened, or not skinned; opened empty or skinned: 5 s | **MCM** (60 s); 5 s **fixed** |
| Loot | stays on the body, burns with it | **fixed** |
| Drop spot | reachable point just outside the camp, soft ground first, outside other camps first; then done until the next load. A living stalker or the player within the fire radius + 1 m holds the match | distance per place kind (bases 50 m, camps 50, campfires 30), off-road **MCM**; rest **fixed** |
| Interruption | mod off, dragger recruited, combat, danger, hurt, a wounded friend, or the player opens the body: dropped. An item it sees does not end the drag | **fixed** |
| No drag starts near an enemy | living enemy of the NPC (the player too; not tushkano, rat) within `combat_radius` | `combat_check` (on), `combat_radius` (40 m) **MCM** |
| Caught body | the NPC stops and frees it; 6 s without progress = let go; another direction next time; after 3 failed drags it stays until a load | **fixed** |
| Simultaneous drags | all camps together, hand carries included; a two-NPC team counts as one, one team at a time; drop points over 4 m apart | `max_drags` **MCM** (2, 1-5); rest **fixed** |
| Pseudogiant | two NPCs, by the feet only, no collar hold; both found at once, either interrupted = both drop; a foot out of reach = it stays, next try after 120 s. Switch or drag animation off: one NPC | switch **MCM** (on); rest **fixed** |
| Zone-limited NPCs (Skadovsk, Yanov, `jup_b41`, `pri_a16`) | limits are never lifted; no drop point = another NPC is called; all limited = the body stays (readme says so) | **fixed** |
| Offline bodies | nothing happens | **fixed** |
| Pull strength | one slider for all body types; per-type rows in the script only | **MCM** (1.0) |
| Drag animation | off = engine backward walk facing the body | **MCM** (on) |
| Drag speed | light and heavy bodies use different movement states, chosen from the dragger's own speeds; heavy = boar, chimera, pseudogiant, everything else light | "heavy" checkbox per type **MCM**; speeds **fixed** |
| Throw onto a fire | a body whose drop point lies near a burning fire goes onto it: light types by one NPC, tushkano and rat from the hand, others by two. Never pseudogiant, boar, flesh, chimera, kikimora. No place, motion or helper: thrown without the motion (light) or lit as usual | `throw_radius` (15, 0 = off), `toss_radius` (25), `toss_wait` (40 s), "light" checkbox (dog, pseudodog, cat) **MCM**; rest **fixed** |
| Body let go outside its camp, not lit | another idle NPC of the camp lights or buries it; five NPCs in vain = it stays (all cases: `docs\rules.md`, state table) | **fixed** |
| Fire keeps stalkers out | restriction on within 8 m of the fire's edge, off beyond 11 m | **fixed** |
| Flames (Expand 2027-01-02: combined, a little blue) | Cinematic VFX's without its smoke and time limit, a third as dense as before, with upright tongues between them and a few small blue ones low (`tools\cdr_tongue_particle.py`, those of Gasoline Trails), own effects around every body, own shader shows them through the body; our smoke stays | **fixed** |
| Charred skin | dark after 10 s, one skin for the whole fire; the red-cracked stage is out for now | **fixed** |
| Burnt ground, hidden grass | grows with the fire, fades at the end of the ash; no soot on people, bodies, graves, steep surfaces; hiding grass needs the interactive grass of Screen Space Shaders | follows `fire_radius`, `burn_time`, `ash_time` **MCM**; rest **fixed** |
| Warm hands | the NPC that lit the body stays 20-90 s, the nearest idle NPCs of its camp join; never guards, traders, story NPCs, companions, draggers; uses no drag slot. Off: it walks home at once | `warm_hands` (on), `warm_guests` (2, 0-3) **MCM**; rest **fixed** |
| Burying | stalkers neutral or friendly to the working NPC's faction are buried, others burned; graves of one camp side by side, 3 m apart | `burying` (on), `dig_time` (65 s), `grave_time` (30 min) **MCM**; rest **fixed** |
| Player burns a body | modifier + use key or the fuel's item menu: fuel right next to the body, then a match from outside the fire radius + 1 m, at most 6 m, or the cigarette thrown at the end of a smoke. Soaked for 10 min of game time, dry when moved. One use of fuel, one match. Own switch, works with the NPCs' burning off (then no fire spreads) | `player_burn` (on), `player_burn_mod` (Alt), `smoke_ignite` (on) **MCM**; rest **fixed** |
| Sounds | own files; the fire's crackle belongs to the zone and ignores both options | `sounds` (on), `sound_volume` (100 %) **MCM** |
| Line at the grave | approved list per voice (`docs\grave-lines.md`), spoken by the NPC itself; no fitting recording = silence, only the bowed head | **fixed** |

- Costly work approved: per-frame ragdoll pull only while a drag, carry, toss or one-NPC throw runs, up to 5 bodies at once; the giant's wide way search.
- Clipping: no overlap of NPC and body, except some margin at the grab (better than sliding the body to the NPC) and, as a last resort, a small
  occasional one between the hand and the part it holds.
- No custom engine: the NPC capture has no script export, so the drag is forces on the ragdoll. Bodies are found through death callbacks, not scans.
- A body the player is dragging is not protected (2026-12-17). Smoke stays as it is. Single-NPC grab and drag tuning is closed (2026-12-10).

## Files (`src\gamedata\scripts`)

- `cdr_bodies`: which body, which NPC, drop points, reservations, teams. `cdr_scheme`: the NPC's job from grab to way home. `cdr_route`: ways.
- `cdr_pull`: the forces; rows `BODY_DEFAULT`, `STALKER`, `MUTANT`, `LURKER` (kikimora, by section name), `FIT`, `TEAM_LEGS`.
- `cdr_burn`, `cdr_toss`, `cdr_unlit`, `cdr_warm`: fire, throw, bodies not lit yet, warm hands. `cdr_bury`, `cdr_row`, `cdr_lines`: graves. `cdr_carry`: tushkano and rat in the hand.
  `cdr_player`: the player pours and lights (hands, keys, soaked bodies). `cdr_fuel`: the NPC's fuel can. `cdr_sound`, `cdr_settings`, `cdr_mcm`.
- Every bone check goes through `cdr_settings.bone_id` (a missing bone gives 65535); never use `get_element_by_bone_id` (crash).
- Motions are built by `tools\cdr_build_drag.py` (`-- left` for the giant) and checked by `tools\cdr_verify_omf.py`.

## More detail

- Before changing scripts read `docs\rules.md` (what must always be true, state table) and `docs\game-facts.md`.
- `docs\notes.md`: designs, "State detail" (values and reasons, known giant issues), "Animation" (rules, Blender limits, tool paths).
- `docs\history.md` (300 KB, search it): runs and causes; full text of the open items: its last section.
- Autotest suites: `tools\autotest\suites\cdr.md` and `cdr2`. A/B tool `tools\cdr_ab.ps1` swaps `cdr_pull` variants from `tools\variants\`: check the
  script's header afterwards. `tools\cdr_pullstats.ps1`.

## Related installed mods

- xAGNA 1.05 (`mod_system_zzzzzzzzzzzzzz_xagna_m_stalker.ltx`): stalker speeds in Expand's build (crouch walk 0.5,
  crouch run 1.5, free walk 1.1); wins over DOGMA 0.6.5.3 (`mod_system_dogma_game_sane_npc_combat_speeds.ltx`).
- Base GAMMA: G.A.M.M.A. NPCs Faster Reactions (`m_stalker.ltx`): crouch walk 1.9, crouch run 3.8, free walk 1.1.

Conflicts: none known.

## Open items (2.0.3 released 2026-12-28)

**Next**
- Player burns a body, first person (2.1.0-test7; the cigarette is thrown forward to the body: `docs\notes.md`, last section; Expand saw the clip 2026-12-31: good). Game run of menu, mutants and save passed (`docs\history.md`). Missing: the author's name of Animated Campfire Ignition for the credits, a normal launch, the menu icon in UI Patches (own session), night, other outfits, mutants, plain Anomaly's own smoking, base GAMMA, DX9.
- Review of the player's burning 2026-12-31 (`docs\reviews\2026-12-31-player-burning-review.md`): 4 findings fixed, in test7. A full code review of the whole mod is planned. Clean launch of the whole suite `cdr2` (with `player_burn`) still to do.

**Expand's verdict on the look is missing:** flames of 2.0.0 (thinner on the boar's near flank), burying, cross motion, earth on the blade. Put-away motion: not accepted.

**Known faults**
- Hidden grass stands again after looking away and needs about 30 s to sink.
- Toss arms sometimes dangle. Orange tint of the grave mound in the sun.
- Cause unknown, rare: a free helper answers a call 7-13 s late or not at all; 15 s stand at the first drag.
- Grave voices `killer_1`, `killer_3` stay silent in Expand's build (replaced by a voice mod).

**Fixed offline only, not seen in game**
- Digger shoved away walks back; camp item left in the hand is put away; sky look and stuck at the cross; the 10 findings of the burying review; findings 1-7 of the ninth review.
- The fire stays above a body sinking into the ground. Another direction and the third failure after a caught body.

**Never tried in game**
- Base GAMMA (profile `G.A.M.M.A`, own save, `-Isolated`): last, after everything else (Expand 2026-12-10); its drag-speed branch too.
- Modded exes without Quark and Quark without Atmospherics: heat mark; DX9 fallback. Only Quark can be tested for now (Expand).
- Real gate and other bodies than the dog when caught; kikimora: the rail's solidity and a fail at the old force. Five drags at once (three proven).
- Hand-warming, ash piles and their tilt, a mutant toss, flames on the dragger after its way home; graves on sloping ground, at night, distance per place kind.
- By hand: real camp (`props.base`), paved camp, combat interruption, use-key dialog with a dragger, models without `stalker_animation.omf`, `ROAD_WORDS`.

**Not coded:** fixed burn spots.

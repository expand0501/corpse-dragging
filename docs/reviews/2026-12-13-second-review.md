# Second code review 2026-12-13 (working copy after 0.3.0 with the fixes of the first review; source reading only)

Status: Expand 2026-12-13: fix all. 1-5 coded 2026-12-13; in-game proof: `docs\history.md` "Session 28", "Session 29".

1. **Carry given up on arrival** (high, verified in the code, new with the C1 fix). `act_cdr:execute` counts the NPC as arrived 0.6 m
   before the approach point, which lies 0.7 m from the tail plus up to 1 m of cell offset: 1.3 m or more. `carry_pickup` refuses over
   1.4 m (`CARRY_REACH`), so the body is skipped for 120 s. Fix: a carrier walks on until it is within `GRAB_DIST` or stands still.
   Check: `tiny_tushkano`, `tiny_rat`.
2. **Kneeling can loot another corpse from afar** (medium, path verified, frequency unknown). State `search_corpse` plays an animation whose
   list calls vanilla `xr_corpse_detection.get_all_from_corpse` (`state_mgr_animation_list.script` 764). When vanilla had already chosen a
   corpse for that NPC (`selected_corpse_id`), it is emptied or skinned at once, wherever it lies. Fix: an own kneel state with the same motion
   and without that call.
3. **The player skinning a mutant does not stop the drag** (medium, verified). `cdr_bodies.on_use` listens to `npc_on_use`; mutants send
   `monster_on_actor_use_callback`, and their window is `ui_mutant_loot` (winner in profile `Claude Test`: Hunting Kit Rework), not menu mode 4.
   The rule "loot window opened = body dropped" holds for stalkers only. Scenario `tiny_interrupt` sends `npc_on_use` for a tushkano, so it
   would pass wrongly. Fix: listen to the mutant callback, count the body as open while that window shows; correct the scenario.
4. **Time limit not renewed for the next drop point** (low to medium, verified). The limit is set at the grab from the first drop point; when
   the way is blocked and a farther one is taken, the old limit stays. Fix: set it again at each change.
5. **Two camps close together can pass a body back and forth** (medium, inference). After a drop the body stays in `dead_since`, and
   `drop_vertices` does not look at other camps: a body dropped inside the next camp's radius is dragged out of that one too, possibly
   back. Fix: a delivered body is done for this session. Check: two fake camps.

Correction to the first review: the `arrive_dist` values 150-100000 in the smart terrain files are commented out; active ones are 30, 50, 100.

Checked without a finding: `note_known_bodies`, `busy` in `pick` with a forming team, the A* change in `cdr_route`, claims, the carry servo's cleanup,
`cdr_pull`, settings and MCM tree. Not covered: Russian texts, animation files, base GAMMA, how it looks in game.

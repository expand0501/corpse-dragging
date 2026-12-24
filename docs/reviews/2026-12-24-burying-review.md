# Corpse Dragging 1.5.0 (work in progress): review of the burying

Date: 2026-12-24. State: commit `9409256` plus the uncommitted work (earth on the blade, `ignore_collision`). MO2 profiles: none checked.
No game run. All findings come from reading the code; none was reproduced.

Read in full: `cdr_bury`, `cdr_burn`, `cdr_bodies`, `cdr_mcm`, both configs, the changes since 1.3.1 in the other scripts, the uncommitted
changes to tools and tests. Not reviewed: unchanged parts of `cdr_scheme`, `cdr_pull`, `cdr_toss`, `cdr_carry`, `cdr_warm`, `cdr_route`,
`cdr_fuel`; the content of the binary files; the wording of the MCM texts.

Update 2026-12-24: all 10 fixed in code, unit tests pass, not seen in game. 7 by shipping the cross model with the mod (facelessez's, with permission).

## Findings

1. **Fixed: the body can be released while the player has it open.** `cdr_bury.script:220` (`clear_under`). `may_cover` is asked only when the
   last mound is made (`grow`). The body goes at a later check, when the mound is online or after 5 s, and nobody asks again. A player who
   opens the body in between has it released under the open window; loot is lost, a crash is possible (inference). `cdr_burn` asks
   `is_open` and `search_pending` right before its release. After a load with `cover` saved it is not asked at all.
   Fix: in `tick`, keep the body while `may_cover` is false.
   Check: a unit test that sets `w.open` after the third mound has been made.
2. **Fixed: the digger is called for other jobs while it finishes the grave.** `cdr_bury.script:225`. Releasing the body makes
   `cdr_bodies.on_unregister` clear its claim, and `engaged` knows a busy NPC only by claim, team, toss or `homing`. Patting, cross, line and
   walking away take up to about 30 s. Meanwhile `nearest_helpers` and `toss_call` can choose it: it does not come, is kept off that
   body for 120 s, or a toss waits `toss_wait` for nothing. Fix: `cdr_bodies.set_homing(npc id, true)` when the burial starts;
   `end_job` already takes it off.
3. **Fixed: a fire that spread can burn stalkers who should be buried.** `cdr_burn.script:576`. `lit_by` is set only by the scan in `spread`.
   Bodies put on the waiting list by `thrown`, `on_drop` and `let_go` have none, so their fire is saved with `comm = nil`, and
   `is_spared(body, nil)` protects only bodies already chosen for burial. Fix: give those three the faction, or take it from the
   fire that lights the body.
4. **Fixed: NPCs never loot a body whose burial was given up.** `cdr_bury.script:271`. `hold_burning` sets `corpse_already_selected` to 65535.
   When the place is refused, the body moved, or the grave ends unfinished, nobody clears it (`end_job` clears only the NPC's own id), and
   vanilla `xr_corpse_detection` takes only bodies where it is nil. Lasts until the next load or until the body goes offline
   (inference). Fix: clear the flag in `end_grave` and `lose` when it holds that value.
5. **Fixed: a new body can inherit an old grave through its id.** `cdr_bury.script:139`. If the game removes a body before it is
   covered, `by_body` and `spared` keep the id (`by_body` also through a save). A later body with that id is refused by `check_body`, and no fire
   takes it, until the grave's time is over. Fix: drop both entries on `server_entity_on_unregister`.
6. **Fixed: graves of other levels count as near.** `cdr_bury.script:145` (`near_grave`) compares only x, y, z. `spawn_cross` from `tick` also
   reads the height from the map of the player's level. `cdr_burn.on_this_level` was made public but nothing outside `cdr_burn` calls it. Fix: use it in both.
7. **Fixed: disabling the furniture mod crashes a save that holds a cross.** `mod_system_cdr_fire.ltx:93`. `cdr_grave_cross` is a saved object whose
   model comes only from "Even More Hideout Furnitures"; the file is checked when the cross is spawned, not when a save loads. The baseline
   engine ends with "Can't find model file" (`ModelPool.cpp:121`, verified in source). Fix: a model of our own, or a warning in both readmes.
8. **Fixed: an NPC kept inside the camp deletes a grave it cannot reach.** `cdr_bury.script:502`. `open_job` does not ask `npc:accessible`, as
   `check_body` does. `spot` finds no place, `step` sets `job.refused`, and `leave` deletes the grave when it has no mound yet. The body is
   already marked delivered, so nobody buries it. Fix: ask `accessible` in `open_job`; one NPC's limit is no refusal of the grave.
9. **Fixed: the range for going on with a grave is too short for the new drop distances.** `cdr_bury.script:57`. `AGAIN_DIST` is 80 m, the old
   drop ring (50 + 30 m). Bases and camps now drop at 50 + 50 m, so NPCs in the middle of the camp are never asked. Fix: camp radius plus the
   drop distance of that kind of place.
10. **Fixed: an NPC that cannot finish a grave is sent back every 20 s.** `cdr_bury.script:535`. `leave` does not remember who failed. Cases: a
    model without the digging motion, or a way longer than `WALK_MS` allows (25 s, about 75 m at the 3.0 m/s run speed of the vanilla ltx). Fix:
    keep that NPC off the grave for a while, and scale `WALK_MS` with the distance.

All were added since 1.3.1. 7 to 10 come from a second pass over the same change.

## Checked, no fault found

- `ignore_collision = map,obj,npc` is read by the baseline engine (`PhysicsShellHolder.cpp:128`) and used for physics objects
  (`PhysicObject.cpp:99`). `obj` counts only when both objects have it, so loose items still collide with mounds and ash piles.
- `LOAD_MS` lies between the changes of hands, so earth and shovel hang on the same hand. The earth is removed on throw, interruption and death.
- The Russian and English text files have the same ids.
- Unit tests: 4 files, 0 failed. They do not cover the findings above.

## Order of work

1, 7 and 8 first, then 3 and 2, then 9 and 10 together (same function), then 4 to 6. All but 7 can get a unit test.

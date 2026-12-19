# Test list for the new features of 1.1.0 / Список проверок новых функций 1.1.0

Use a save near a base or camp, with burning on (the MCM defaults). Log tag: `[CDR]`; switch "Write debug log" on only while testing.

## English

**Burning**
1. Kill a stalker inside a camp and wait out the 5 s (empty body) or 60 s (with loot). The NPC drags it out, pours fuel (jerry can in hand), steps back and lights it. A fire with smoke and light starts on the body.
2. It burns about 3 minutes, then the body and its loot vanish and an ash pile stays about 10 minutes, then it vanishes. Try a stalker, a dog, a bloodsucker, a boar and a pseudogiant: each leaves a pile of its own shape, lying flat on the ground (not tilted into it).
3. Stand in the flames: you take burn damage. Stand next to it, outside the radius: no damage.
4. Open the loot window of a body before it is lit: it is not lit while the window is open, and burns after you close it. Look at a body under a roof: it is not lit.
5. Burning off in MCM: bodies are dragged out and left as in 1.0; a fire already burning keeps burning.

**Fire spreading and limits**
6. Leave a second body within 3 m of a burning fire: it catches fire after a few seconds without anyone lighting it. Lay one in the flames with spreading distance set to 1 m: it still burns.
7. Set "Most bodies burning at once" to 2, light two bodies, and drag a third: it is not lit while the two burn; it is lit later if a fire is next to it.
8. Watch FPS with 4 fires at once, shadows on and off.

**Throwing and tossing**
9. With a fire burning near the drop point (within 15 m): a dog (also pseudodog, cat) is dragged to the fire, the NPC takes it with both hands and throws it on. It burns without anybody pouring or lighting. Tick "Stalkers" under the throwing types in MCM: a stalker is then thrown by one NPC as well.
10. A tushkano or rat is flung from the hand into the fire.
11. A stalker (default), bloodsucker or snork: the dragger waits at the fire, a second NPC of the camp comes, both swing it and toss it on. No free helper within 40 s: the body is lit as usual.
12. A pseudogiant, boar, flesh, chimera and kikimora are never thrown: dragged out and lit as usual.
13. Interrupt a throw: open the body, or start combat while the NPC walks to throw. The body lies next to the fire and burns a few seconds later.
14. "Throwing distance" 1 m: a body is still thrown when the fire is at the drop point's edge. 0: nothing is thrown.

**Hand-warming**
15. After the match the NPC stays at the fire 20-90 s with a warming animation, up to 2 idle NPCs of the camp come and stand round it; then they go back to their routine. Guards, traders, companions do not come. "Warm hands" off: it walks home at once.
16. Start combat while they warm: they stop at once.

**New safety rules**
17. Put a living stalker (a sitting or sleeping one) where the body lies; kill and drag a body there. The dragger waits; when the stalker walks away, it lights; when the stalker stays, the body stays unlit after the wait. A fire next to a body with such a stalker does not spread to it.
18. A camp next to another camp: with burning on a body goes to a point outside the other camp. Burning off: it can be inside, as in 1.0. Where every point around a camp lies in other camps, one of them is used (1.1.2; log, debug on: `every drop point lies in another camp`).
19. Dragger's way: after the match it walks round the fire, not through it.

**Saves**
20. Save with a fire burning, load: the fire and the smoke are there, the timers go on. Same with an ash pile. Save while NPCs throw or warm up and load: no errors, no stuck NPCs.
21. Sleep next to a fire: the burning and ash time pass.
22. Level change with a fire on the level and back: the fire is as it was.
23. After 10 minutes of play the log has no `[CDR]` errors or Lua errors.

## По-русски

**Сжигание**
1. Убейте сталкера внутри лагеря и подождите 5 с (пустое тело) или 60 с (с лутом). NPC вытащит тело, польёт горючим (канистра в руке), отойдёт и подожжёт. На теле загорится огонь с дымом и светом.
2. Горит около 3 минут, потом тело и его лут пропадают, остаётся кучка пепла около 10 минут, потом она исчезает. Проверьте сталкера, собаку, кровососа, кабана и псевдогиганта: у каждого своя форма кучки, лежащая на земле ровно (не вкопанная).
3. Встаньте в пламя: вы получаете урон от огня. Встаньте рядом, за радиусом: урона нет.
4. Откройте окно обыска тела до поджога: пока окно открыто, тело не поджигают, после закрытия оно сгорает. Тело под крышей не поджигают.
5. Сжигание выключено в MCM: тела вытаскивают и оставляют, как в 1.0; уже горящий огонь горит дальше.

**Распространение огня и лимиты**
6. Оставьте второе тело в пределах 3 м от горящего огня: через несколько секунд оно загорится само, никто его не поджигает. Положите тело прямо в пламя при расстоянии распространения 1 м: оно всё равно горит.
7. «Сколько тел горит одновременно» = 2, подожгите два тела и вытащите третье: его не поджигают, пока горят первые два; позже оно загорится, если рядом огонь.
8. Следите за FPS при 4 огнях сразу, с тенями и без.

**Броски и забросы**
9. Если рядом с местом выброса (в пределах 15 м) горит огонь: собаку (также псевдособаку, кота) тащат к огню, NPC берёт её обеими руками и бросает в огонь. Тело горит, никто его не поливает и не поджигает. Отметьте «Сталкеры» среди видов для броска в MCM: сталкера тоже будет бросать один NPC.
10. Тушкана или крысу бросают из руки в огонь.
11. Сталкер (по умолчанию), кровосос или снорк: тащивший ждёт у огня, подходит второй NPC лагеря, вдвоём раскачивают и забрасывают. Нет свободного помощника за 40 с: тело поджигают как обычно.
12. Псевдогиганта, кабана, плоть, химеру и кикимору не бросают: вытаскивают и поджигают как обычно.
13. Прервите бросок: откройте тело или начните бой, пока NPC идёт бросать. Тело лежит рядом с огнём и через несколько секунд загорается.
14. «Дальность броска» 1 м: тело всё равно бросают, если огонь у края места выброса. 0: ничего не бросают.

**Согревание рук**
15. После спички NPC стоит у огня 20-90 с с анимацией, до 2 свободных NPC лагеря подходят и встают вокруг, потом возвращаются к делам. Охрана, торговцы и напарники не подходят. «Греть руки» выкл.: он уходит сразу.
16. Начните бой, пока они греются: они сразу прекращают.

**Новые защитные правила**
17. Поставьте живого сталкера (сидящего или спящего) там, где ляжет тело; убейте и вытащите туда тело. Тащивший ждёт; когда сталкер уходит, поджигает; если не уходит, тело после ожидания остаётся несожжённым. Огонь рядом с таким телом на него не переходит.
18. Лагерь рядом с другим лагерем: при включённом сжигании тело тащат в точку вне другого лагеря. Сжигание выкл.: могут и внутрь, как в 1.0. Если все точки вокруг лагеря в других лагерях, берётся одна из них (1.1.2; лог при включённой отладке: `every drop point lies in another camp`).
19. Путь тащившего: после спички он обходит огонь, а не идёт через него.

**Сохранения**
20. Сохранитесь при горящем огне и загрузитесь: огонь и дым на месте, таймеры идут. То же с кучкой пепла. Сохранитесь, пока NPC бросают или греются, и загрузитесь: нет ошибок, NPC не застревают.
21. Поспите рядом с огнём: время горения и пепла проходит.
22. Смена уровня с огнём на уровне и возврат: огонь как был.
23. После 10 минут игры в логе нет ошибок `[CDR]` и ошибок Lua.

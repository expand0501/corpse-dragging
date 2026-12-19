# Short test list for 1.1.2 (changes since the last test) / Короткий список проверок 1.1.2

Save near a camp, burning on (MCM defaults). Log tag `[CDR]`; "Write debug log" on only while testing. Build is not made yet: test the working copy.

## English
1. **Camp inside other camps.** Kill a stalker in a camp whose surroundings all lie in other camps (the autotest camp). It is dragged out and burned. Debug log: `every drop point lies in another camp`, no "has no drop point it may go to". In an ordinary camp the body still goes to a spot outside other camps.
2. **Flames on the body.** The fire starts on the chest and spreads to the limbs, lies on the body for the whole burn. Drag the burning body (or move it by a hit): the whole fire (flames, smoke, light, ash place) follows.
3. **Steady smoke, no flashes.** Smoke is a continuous stream, lighter than before. No white flash every second near the fire.
4. **Ash.** The body turns to ash, the pile is 50% bigger, stays its time and vanishes. The fire does not light the ash again and goes out with the body (no fire burning on after "ash").
5. **Avoiding the fire.** A stalker walking past a burning body goes round it from about 8 m, without stuttering at its edge. Dragger and warmers still reach the fire.
6. **Late spreading.** Kill an NPC beside a burning fire, or drag a body next to it: it catches fire within about 5 s. A body the player drags past a fire is not lit beside him.
7. **Two NPCs home from one fire.** Both come back without errors or a stuck NPC (toss / warming).
8. **Burning mutant and skinning (FDDA Redone).** Skin a burning mutant: it stays until up to 10 s after the loot window closes, then vanishes.
9. **Small body.** Interrupt the carrier of a tushkano or rat before the fling: the body is offered to the fire. Hand-warming NPCs do not block a body lying farther than fire radius + 0.1 m.
10. **Debug-log crash.** Debug log on; take an NPC away from its drag (combat, other action): no "Cannot access planner evaluator for property id 88".
11. **Save/load** with a fire burning and with an ash pile: fire, smoke and timers are there. After 10 minutes the log has no `[CDR]` or Lua errors.

## По-русски
1. **Лагерь внутри других лагерей.** Убейте сталкера в лагере, вся окрестность которого лежит в других лагерях (лагерь автотеста). Тело вытаскивают и сжигают. Отладочный лог: `every drop point lies in another camp`, нет «has no drop point it may go to». В обычном лагере тело по-прежнему идёт в точку вне других лагерей.
2. **Пламя на теле.** Огонь начинается на груди и расходится к конечностям, лежит на теле весь поджог. Утащите горящее тело (или сдвиньте его выстрелом): весь огонь (пламя, дым, свет, место пепла) следует за ним.
3. **Ровный дым, без вспышек.** Дым идёт ровной струёй, легче прежнего. Нет белой вспышки раз в секунду у огня.
4. **Пепел.** Тело превращается в пепел, кучка на 50% больше, лежит своё время и пропадает. Огонь не поджигает пепел снова и гаснет вместе с телом (нет огня после «ash»).
5. **Обход огня.** Сталкер, идущий мимо горящего тела, обходит его примерно с 8 м, не топчется на краю. Тащивший и греющиеся всё равно доходят до огня.
6. **Позднее распространение.** Убейте NPC рядом с горящим огнём или подтащите тело к нему: загорится примерно через 5 с. Тело, которое тащит игрок мимо огня, рядом с ним не поджигают.
7. **Двое идут домой от одного огня.** Оба возвращаются без ошибок и зависших NPC (заброс / грелка).
8. **Горящий мутант и разделка (FDDA Redone).** Разделайте горящего мутанта: он остаётся до 10 с после закрытия окна лута, потом пропадает.
9. **Мелкое тело.** Прервите несущего тушкана или крысу до броска: тело предлагают огню. Греющиеся NPC не блокируют тело дальше радиуса огня + 0,1 м.
10. **Падение с отладочным логом.** Включите отладочный лог; отвлеките NPC от переноса (бой, другое действие): нет «Cannot access planner evaluator for property id 88».
11. **Сохранение/загрузка** с горящим огнём и с кучкой пепла: огонь, дым и таймеры на месте. Через 10 минут в логе нет ошибок `[CDR]` и Lua.

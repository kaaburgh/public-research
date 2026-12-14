# 2026-12-14 — Europe/Berlin

- 00:38 E-270: [LarpCity Neo Test 11](https://github.com/larpcity/larpcity-neo/releases/tag/neo-t11) обновил подготовку PSO, стриминг и диагностику; физическая проверка релиза только на RTX 3070 Ti.
- 00:38 E-271: [Darner .12.13.02](https://git.gtahub.st/TrustNo1/Darner/releases/tag/v2026.12.13.02) заявляет меньше пауз на 6 ГБ и совместимый DLSS 5 для RTX 20/30; независимого замера нет.
- 01:44 E-272: [LarpCity RTX 3060/Proton](https://github.com/larpcity/larp/issues/6581) — обнуление текстур стоило около 3,6 мс GPU в одном диагностическом тесте, исправление не измерено.
- 01:44 E-273: [VODKA RTX 5080](https://github.com/skuza-oss/vodka/issues/1704) — задокументированы регулярные паузы 0.7.0 и их исчезновение после чистой 0.6.3 на одном ПК.
- 01:44 E-274: [LarpCity RX 9070 GRE](https://github.com/larpcity/larp/issues/6585) — повторяемый сбой в одной точке миссии, снизить нагрузку недостаточно; причина не установлена.
- 02:42 E-275: [VODKA 0.7.1](https://git.gtahub.st/skuza/vodka/releases/tag/v0.7.1) — частицы, стриминг, экспериментальный Linux-лаунчер, независимых замеров нет.
- 02:42 E-276: [vodka-rdna 1.4.1-pre.1](https://github.com/VGLALALA/vodka-rdna/releases/tag/v1.4.1-pre.1) — заявлены исправления RT и памяти, на двух RX 9070 XT ещё есть поздние сбои.
- 03:38 E-269 (уточнение): [AnyKyty RTX 3090](https://github.com/boykopovar/AnyPS5/discussions/27523) — 1,4→2,5 FPS в той же статичной сцене; короткий эксперимент, не 30 минут игры.
- 03:38 E-277: [Neo Test 12](https://github.com/larpcity/larpcity-neo/releases/tag/neo-t12) меняет управление памятью и шейдеры; подтверждённого исправления сбоев AMD пока нет.
- 04:37 E-278: [VODKA 0.7.0 на RTX 4090/Proton](https://github.com/skuza-oss/vodka/issues/1840) — 98 минут без вылета, но пауза до 767 мс после стартового прогрева.
- 04:37 E-276 (уточнение): [RX 9060 XT](https://github.com/VGLALALA/vodka-rdna/issues/84) — поздняя потеря устройства на 1.4.1-pre.1, причина не проверена.
- 05:47 E-279: [larp-amd 21:9 stable 9](https://github.com/Jarvis-69/larp-amd-21x9-custom/releases/tag/amd-4.6.1-stable.9) — RX 6900 XT, 34,8 отрисованных FPS и 25 мин без вылета; длинных пауз меньше, маршруты различались.
- 06:41 E-280: [LarpCity Stable RTX 4090](https://github.com/larpcity/larp/issues/6643) — 316 минут в мире, 39,7 базовых FPS в среднем, без вылета; роль shader heap не изолирована.
- 06:41 E-281: [RX 7900 XT](https://github.com/larpcity/larp/issues/6646) — четыре GPU page fault на двух локальных сборках, не подтверждено на чистом main.
- 06:41 E-282: [RX 6750 XT](https://github.com/VGLALALA/vodka-rdna/issues/107) — смена режима FSR на vodka-rdna pre.1 роняла FPS до ~6 до рестарта.
- 07:38 E-283: [LarpCity #6659](https://github.com/larpcity/larp/pull/6659) — на RTX 3070 в точном PR 11→0 пауз >0,5 с на первом маршруте; слито в main.
- 07:38 E-284: [vodka-rdna 1.4.1-pre.2](https://github.com/VGLALALA/vodka-rdna/releases/tag/v1.4.1-pre.2) — правки RDNA 2/3 и FSR, проверок исходных сбоев пока нет.

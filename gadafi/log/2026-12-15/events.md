# События 15 декабря 2026 (Europe/Berlin)

- 00:41 E-305: [LarpCity на RX 7900 GRE](https://github.com/larpcity/larp/issues/6832) — авторский парный тест экспериментального прохода экспозиции: −0,33 мс кадра в статике.
- 00:41 E-306: [Indirect compute](https://github.com/larpcity/larp/issues/6828) и [mesh-draw page fault](https://github.com/larpcity/larp/issues/6816) — два отдельных сбоя RX 9070 XT воспроизводятся и на AMD 1.3.1, и на AMD RC1.
- 01:42 E-307: [Darner](https://git.gtahub.st/TrustNo1/Darner/issues/1078) — на RTX 5070 Ti один SHA с разными D3D12 runtime делил несовместимый кэш; [правка](https://git.gtahub.st/TrustNo1/Darner/pulls/1079) пока без игрового повтора. Тег E-302 сверён с зеркалом.
- 02:47 E-308: [Darner .12.14.08](https://git.gtahub.st/TrustNo1/Darner/releases) — заявлены разделение кэшей D3D12, правки Proton и суперсэмплинг без Streamline FG; отдельного теста нет.
- 02:47 E-309: [VIctory Bogdy 2.3.0](https://github.com/ByBogdy/victory-bogdy/releases/tag/v2.3.0) — замер RX 9060 XT без FG, сравнение между версиями на разных маршрутах.
- 03:41 E-310: [VODKA на RTX 3060/Proton](https://github.com/skuza-oss/vodka/issues/2497) — измерен расход VRAM лаунчера на простое, три сбоя с ним и один 52-минутный сеанс без него.
- 03:41 E-311: [VODKA на RTX 3080 Ti](https://github.com/skuza-oss/vodka/issues/2503) — после зума текстуры остаются размытыми на 0.7.2/0.7.3, откат на 0.7.1 устранил симптом у одного тестера.
- 03:41 E-304 (уточнение): [вторая RTX 4050 Laptop](https://github.com/skuza-oss/vodka/issues/2501) — на 0.7.3 16,8 базовых FPS и пропадание объектов при езде; причина не установлена.
- 04:43 E-312: [Neo Test 13](https://github.com/larpcity/larpcity-neo/releases/tag/neo-t13) — устранена часть повторной работы с дескрипторами; первый [отчёт RX 6800 XT](https://github.com/larpcity/larpcity-neo/issues/461) сообщает о фризах, не контроль Test 12/13.
- 05:41 E-313: [Darner](https://git.gtahub.st/TrustNo1/Darner/pulls/1087) — в авторском A/B правка убрала тёмные следы за движущимися объектами при RT off в сумерках; отдельный случай от E-308.
- 06:46 E-314: [LarpCity RTX 4070](https://github.com/larpcity/larp/issues/6874) — экспериментальная передача данных шейдерам сократила кадр на 6,31 мс по авторскому A/B.
- 06:46 E-315: [LarpCity RX 6700 XT/Proton](https://github.com/larpcity/larp/issues/6840) — 70→20 с до мира при выключении удержания PSO в одном сравнении.
- 07:46 E-316: [VODKA 0.7.4](https://github.com/skuza-oss/vodka/releases/tag/v0.7.4) — заявлены правки подготовки команд, стриминга, дождя и совместимость экспериментального Frame Warp с DLSS FG.
- 07:46 E-317: [VODKA 0.7.5](https://github.com/skuza-oss/vodka/releases/tag/v0.7.5) — добавлена установка runtime Frame Warp из лаунчера; измерений задержки нет.
- 08:44 E-318: [VODKA 0.7.5](https://github.com/skuza-oss/vodka/issues/2643) — пользовательский отчёт об артефактах RTX 5080 при HDR, RR и Frame Warp; [отдельный вылет RTX 5050 Laptop](https://github.com/skuza-oss/vodka/issues/2624) произошёл без runtime Frame Warp.
- 09:43 E-319: [VODKA на RTX 4080 SUPER](https://github.com/skuza-oss/vodka/issues/2690) — пользователь сообщил о мерцании RT-теней после 0.7.3→0.7.5; причина не проверена.
- 10:47 E-320: [Darner .12.14.01/.02](https://git.gtahub.st/TrustNo1/Darner/issues/1088) — мозаика отражений и плитки в Focus/под водой на RTX 5070 Ti, .08 не испытана; связанный черновик не проверен в игре.
- 10:47 E-321: [VODKA 0.7.5](https://github.com/skuza-oss/vodka/issues/2659) — RTX 5050 Laptop без FG: пропадают объекты при езде; 1% low 10–11 FPS по самоотчёту, без лога и A/B.

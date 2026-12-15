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
- 11:47 E-320 (уточнение): [лог Darner #1088](https://git.gtahub.st/TrustNo1/Darner/issues/1088) не подтверждает подводную мозаику при включённых экранных эффектах.
- 11:47 E-322: [AnyKyty](https://github.com/boykopovar/AnyPS5/discussions/27523?sort=new) — 3,7 FPS при 1080p на RTX 3090 в статике; 4K почти без изменения; один опыт с readback дал примерно +6% времени кадра (315→335 мс/кадр).
- 11:47 E-323: [VODKA](https://github.com/skuza-oss/vodka/issues/2486) — пользовательские замеры фризов на 0.7.3 и 0.7.4; роль приоритета не изолирована.
- 11:47 E-324: [VODKA Proton](https://github.com/skuza-oss/vodka/issues/2661) — на локальной 0.7.3 очередь PSO опустела за 691 вместо 35 с после роста списка quad; возврат списка помог.
- 12:43 E-325: [LarpCity](https://github.com/larpcity/larp/issues/6900) — экспериментальная аппаратная compute-очередь дала +10,7% базовых FPS на RTX 5090/Proton при пяти потоках в статичной сцене.
- 12:43 E-326: [LarpCity](https://github.com/larpcity/larp/issues/6883) — RTX 5070, дефекты текстур при заполненном бюджете VRAM на локальной сборке.
- 12:43 E-327: [Whiskey](https://git.gtahub.st/github/nerofrizzy--Whiskey) — читается архивный снимок, GitHub-оригинал не открылся, причина не установлена.
- 13:39 E-328: [VODKA 0.7.5](https://github.com/skuza-oss/vodka/issues/2676) — вертикальные полосы в помещении на RTX 3060 Ti после обновления с 0.7.2, без вылета.
- 13:39 E-287 (дополнение): [Neo Test 12](https://github.com/larpcity/larpcity-neo/issues/392) — второй тестер увидел блочные тени с SDK layout и без него, обычный LarpCity у него чистый.
- 14:40 E-329: [womm](https://github.com/womm-six/womm/blob/27e71f733db62ce23457a0bf8e4d3ffae35cc0e4/README.md#example) — автор сообщил 29,1→37,5 FPS без FG на RTX 5080 под Proton, против LarpCity 1.3.1 на одном маршруте.

- 15:39 E-330: [VODKA](https://github.com/skuza-oss/vodka/issues/2891) — жалоба на задержку геймпада на 0.7.5 против 0.7.0; прямого замера и отката нет.
- 15:39 E-331: [VODKA](https://github.com/skuza-oss/vodka/issues/2896) — три потери GPU на RTX 2070 SUPER на точном SHA 0.7.5 через 42–120 мин; один сеанс с отключённой FG.

- 16:38 E-332: [Neo Test 13](https://github.com/larpcity/larpcity-neo/issues/480) — нижняя часть кадра в блоках на RTX 5090 при DLSS Ultra Quality; в той же сцене обычного LarpCity RC.1 чисто.

- 17:40 E-333: [larp-amd 4.7.4](https://github.com/iceboerg00/larp-amd/releases/tag/amd-4.7.4) — релиз убрал семь старых RT-замен; два игрока прошли проблемный эпизод с правкой до релиза.

- 18:39 E-334: [VIctory Bogdy 2.4](https://github.com/ByBogdy/victory-bogdy/releases/tag/v2.4.0) — в коротком авторском сравнении на RX 9060 XT 43,7→15,9 рывка/мин, средний FPS вырос менее чем на 5%.

- 19:43 E-335: [VODKA 0.7.5](https://github.com/skuza-oss/vodka/issues/2897) — зависание очереди RTX 4090 после ~3 ч; лог показывает 14 незавершённых отправок.
- 19:43 E-336: [Darner под Proton](https://git.gtahub.st/TrustNo1/Darner/issues/1106) — автор измерил 1,74 ГБ кэша NVIDIA после preload; строгого A/B запуска нет.

- 20:43 E-337: [VODKA #3027](https://github.com/skuza-oss/vodka/issues/3027) — на RTX 5070 зарегистрирован интервал ~6,7 с при быстрой езде, без парного контроля.
- 20:43 E-338: [VODKA #3054](https://github.com/skuza-oss/vodka/issues/3054) — на RTX 3080 медиана host FPS 24,9→20,55 в разных частях одной сессии, росло потребление VRAM.

- 21:38 E-339: [VODKA #3068](https://github.com/skuza-oss/vodka/issues/3068) — RX 6600M: 4/4 потери GPU на входе в мир в 0.7.5, 17+ минут на 0.7.0.
- 21:38 E-340: [VODKA #3073](https://github.com/skuza-oss/vodka/issues/3073) — на ноутбуке с 16 ГБ старт ограничил компиляцию одним потоком; сравнение объёма RAM смешивает разные метрики.

- 22:41 E-341: [VODKA #3087](https://github.com/skuza-oss/vodka/issues/3087) — RTX 4060 Ti 8 ГБ: 122 мин без вылета при периодическом превышении бюджета GPU.
- 22:41 E-342: [Darner #1115](https://git.gtahub.st/TrustNo1/Darner/issues/1115) — ночное мерцание без RT и первый тест частичной правки на локальной сборке.

- 23:41 E-343: [vodka-rdna pre.3/pre.4](https://github.com/VGLALALA/vodka-rdna/releases) — новые тестовые теги меняют Auto FG и обработку всплесков команд; независимых замеров нет.

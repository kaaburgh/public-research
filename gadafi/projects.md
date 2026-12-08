# Реестр
- VIctory — https://github.com/Marvisak/VIctory — Xbox/Windows, нативный x86-64 и трансляция GPU; main доступна, 63bcca43c6a00a758510398fa43096ce7e4f7df0. Исторически E-001/E-007; текущий pinned README E-009: 3D-сцена и пролог видимы ~1 FPS, Windows 11 RX 6700 XT 12 GB RAM 32 GB; RT и стабильность ограничены, управление не доказано.
- XCL — https://github.com/xcl-dev/xcl (бывший ivall/xcl, тот же repo ID 1465852099) — Xbox compatibility layer; main 08db8020d323bf478964fcc586152cce54959cfc. E-002 — внешний тест локального дерева; E-010 — текущий самоотчёт по неназванному retail title на NVIDIA integration branch #2057, RTX 5090 ~5 FPS неполный мир; E-011 — DXC merge. E-008 — перенос. Исторические данные; с 03.12 GitHub API отвечает 451 DMCA (E-018, https://github.com/github/dmca/blob/master/2026/12/2026-12-03-take-two-3.md); доступность дальнейшей разработки неизвестна.
- Leonida — https://github.com/ItsNotRexed/Leonida — ранее API 404; DMCA Take-Two и обработка сети 3 007 репозиториев подтверждены первичным документом (уточнение E-004). Преемники не проверены.
- CGBJ — закрытая Xbox-сборка; заявленное происхождение VIctory + XCL, SHA и железо неизвестны; E-006, результат заявлен PortWatch, не воспроизведён.
- KytyPS5 — https://github.com/KytyPS5/KytyPS5 — открытый PS5 emulator, main 93cce66564bdced2fc7054ca9794451dfeef4d9d, README не подтверждает GTA VI; #2404/#2406 прочитаны, не доказательство запуска. Форк ZazaJr24/KytyPs5-GTA-VI остаётся непроверенным lead.

- fxceless/victory-fork — https://github.com/fxceless/victory-fork/blob/46bf5351707b1697c04e5d871c30973ebaa3e973/README.md — активный форк VIctory, использует отдельные изменения victory-amd, E-012: заявлены управляемое прохождение первых миссий и 5–12 FPS на RTX 4070, нестабильность GPU и отсутствие RT-освещения; независимого подтверждения нет.

  - Обновление fxceless/victory-fork E-013: pinned https://github.com/fxceless/victory-fork/blob/a20809de366186a5770cb9ff00019537fbcc9eda/README.md; измеренный автором прирост у лодки и переход к GPU bottleneck при экспериментальных настройках, прежний сюжетный milestone без изменений.

- foxhound — https://github.com/readmet3xt-lab/foxhound/blob/b364baa702a7756652f9f0417cab5dddad8975c8/README.md; VIctory lineage, E-014, заявленный 26-минутный тест без RT/FG, 4070 SUPER; CPU copying bottleneck. Оригинальный GitHub был недоступен 05.12 (E-027), снова открывается 07.12, HEAD прежний 5e44415b46633791dbea30253105317d9b6e29e3; релиз v0.8.3.5 не подтвердился, причина перебоя неизвестна (E-036).
- VIctory-NVIDIA — https://github.com/trustno1-coder/VIctory-NVIDIA/blob/0cef07e9d766df48f0e95f13ce3bbbe2290fe9d3/README.md; база foxhound с 26.11, E-015, 26–30 rendered FPS RTX 5070, RT off, FG separately; заявлены releases, не проверены.
- fxceless/victory-fork — текущая база VIctory-NVIDIA с 27.11, https://github.com/fxceless/victory-fork/commit/cd9355206de35baeab822ce9bb2bbac7e8354eb6; E-016 RT on 8–15 FPS, прежняя линия историческая.

- E-017 (01.12): VIctory, VIctory-NVIDIA, fxceless — HTTP 451 DMCA; дальнейшая активность неизвестна. Предыдущие строки описывают исторические результаты. XCL, foxhound, KytyPS5 README доступны 02.12.

- AnyXboxX — Xbox, portpolaris/Any и LooperSalty/AnyXboxX: оба адреса 451 DMCA с одним первичным уведомлением от 01.12 (E-019, https://github.com/github/dmca/blob/master/2026/12/2026-12-01-take-two-3.md). Независимые тесты и дальнейшая активность не подтверждены.
- foxhound 0.8.3.5 — https://github.com/readmet3xt-lab/foxhound/blob/5e44415b46633791dbea30253105317d9b6e29e3/README.md; поправка к сравнению настроек (~20 → ~25 FPS не подтверждаются при сопоставимой нагрузке), без нового milestone; E-020.

- Project Leonida / Mandy — ProjectLeonida/mandy; с 03.12 GitHub API 451 DMCA (E-021; https://github.com/github/dmca/blob/master/2026/12/2026-12-03-take-two-4.md). Актуальный технический результат и дальнейшая активность не подтверждены.
- Kelvaroq — stellarr-studio/kelvaroq; с 03.12 GitHub API 451 DMCA (E-022; https://github.com/github/dmca/blob/master/2026/12/2026-12-03-take-two.md). Актуальный технический результат и дальнейшая активность не подтверждены.
- VIctory-RDNA / Copperframe — XaviFortes/VIctory-RDNA и XaviFortes/Copperframe; с 03.12 GitHub API 451 DMCA (E-023; https://github.com/github/dmca/blob/master/2026/12/2026-12-03-take-two-2.md). Актуальный технический результат и дальнейшая активность не подтверждены.

- Волна 03.12 (E-024): Xbox2Windows, VIctory-macOS (pragyaangaur), TuxBox, OpenScarlett, ruff-lab и flamingo: HTTP 451 DMCA. Xbox2Windows не заявляет проверенный запуск полной игры; технические статусы остальных не верифицированы.
- Darner — публичное зеркало Xbox/Windows, форк VIctory по собственному README; связь с VIctory-NVIDIA вероятна по совпадающим замерам и базе, точная цепочка зеркала не установлена. HEAD e3dc83a1d3b8fd16de2302d496d4cb11b25bc38f, релиз v2026.12.03.02. Исторический самоотчёт о 26–30 rendered FPS на RTX 5070 во вступительных помещениях совпадает с E-015; не новый результат. E-025: заявлены отдельное исправление AMD и экономия VRAM на RTX 5070 Ti, устойчивость тяжёлых сцен не подтверждена. Текущий релиз v2026.12.04.01, тег 9b288a7, HEAD 75441c1b5a84ecfe1592ec11eb3f789fc47c50ec на проверке 05.12; E-028: заявленные исправления RT и Intel Arc, независимой проверки нет.
  - Darner, E-029: внешний отчёт с логами для v2026.12.01.02, 53 минуты (катер и городские гонки) без повторения сбоя закрытия списка команд. Тест 02.12, найден 06.12; модель GPU, средний FPS и результат в свежем v2026.12.04.01 неизвестны.
  - Darner, E-030: отчёт игрока по v2026.12.04.01 от 05.12, RTX 4070 Laptop 8 ГБ, i7-14700HX, 32 ГБ, Windows 11; ~32 минуты вступления, 540p, DLSS Performance, RT выкл., FG 2×: медиана 17 FPS до FG, 1% low 12 FPS, текстурные дефекты и штатное завершение.
  - Darner, E-031/E-032: на RTX 5070 Ti короткое A/B дало прежний FPS и ~1 мс меньше подготовки CPU; отдельные длительные сессии на RX 9070 XT и RTX 5090 показали рост выделенной памяти. Нет подтверждённой причины или универсального результата.

- AnyPS5 — экспериментальный форк `superSniper4576154/AnyPS5`, ветка `perf/w3` (проверенный HEAD bd45660ebebc4269a058b0c848e84da467031a35; SHA измеренной сборки не установлен). [Обсуждение #27523](https://github.com/boykopovar/AnyPS5/discussions/27523): видна вступительная 3D-сцена PS5-версии; лучший прогон 0,50 FPS на RTX 3090, более свежая сборка 0,25–0,31 FPS, два аварийных завершения в пяти попытках; в отдельном тесте RTX 4080 зависает при подгрузке мира. E-033; не статус upstream и не играбельность.

- Darner, E-034: два пользовательских отчёта о многочасовых сеансах v2026.12.03.02 с отключённым RT, оба закончились сбоями. 4 ч 22 мин на RTX 4070 Ti и 2 ч 31 мин на RTX 5060; результат свежей версии не установлен.

- LARP — `larpcity/larp`, Xbox Series → Windows (также Proton для v1.2.1), производная VIctory по закреплённому README. [v1.2.1](https://github.com/larpcity/larp/releases/tag/v1.2.1) (`2d63cd7`) и [v1.2.2](https://github.com/larpcity/larp/releases/tag/v1.2.2) (`3a4c0c7829b8d07d7fb9cdcdf45763f685686468`), E-035: ускорение отдельного теста трансляции и правки пауз/отражений; в v1.2.2, только Windows/NVIDIA, исправление теней на повторном запуске через стабильный порядок статических сэмплеров. Тесты разработчиков/участников проекта, сравнительного FPS и длительной стабильности не установлено.

- LARP / Darner / foxhound, E-037: отдельный тест ранних сборок на RTX 4060 Ti 8 ГБ. На одном 45-секундном маршруте без FG — 27,6 / 17,2 / 16,4 FPS соответственно. Разные разрешения, один прогон Darner без FG; не переносить результат на новые версии или длительную игру.

- LARP v1.2.3 — [релиз](https://github.com/larpcity/larp/releases/tag/v1.2.3), `eb85fe362f24b4c7379e20e68ad657e33910d0b6`, только Windows/NVIDIA (E-038). Исправления асинхронных операций и дескрипторов, устранение дублированной трансляции шейдера при конкуренции; запуск в мире на RTX 3070 Ti по самоотчёту, без FPS/длительности. Для AMD/Linux актуальная основная сборка v1.2.1; [отдельный отчёт о зависании на RX 9070/Proton](https://github.com/larpcity/larp/issues/1838) не свидетельствует о регрессии v1.2.3.

- Darner E-039/E-040 — на RTX 5070 Ti 16 ГБ в v2026.12.04.01 (аппаратный RT; 1440p, DLSS Balanced, FG выкл.) 22,23–27,78 FPS в ручных городских отрезках. На другом ПК с тем же GPU и другими настройками: 8–13% разброс медианы FPS между повторами на `461023d`. Результаты не сравнивать как A/B.

- AnyPS5 E-041: отдельная экспериментальная линия `wip/compile-wall`, RTX 3070 8 ГБ, кадры мира с дефектами, ~0,02–0,05 FPS. Не повтор результата `perf/w3`.
- LARP E-042: на RTX 4060 Laptop у тестера остаются артефакты освещения в помещениях на v1.2.3 (FG выкл.); не отождествлять с квадратными тенями E-035.

- Darner E-043: v2026.12.05.01-test (`f6f49da4`), RTX 4070 Ti, аппаратный RT: 18 и 45 минут без вылета, медианы 29,4 / 29,7 FPS до FG, остаются провалы и фризы. Не стабильный релиз и не контролируемое сравнение версий.
- LARP E-044: [v1.2.3-amd](https://github.com/larpcity/larp/releases/tag/v1.2.3-amd) `46f8f10` и [v1.2.3-linux](https://github.com/larpcity/larp/releases/tag/v1.2.3-linux) `cea4f3e` доступны как тестовый релиз и тег соответственно. AMD-пакет авторы не запускали на Radeon; для Linux из страницы тега не следует подтверждённый игровой тест. Отдельно от стабильной Windows/NVIDIA (E-038).

- AnyPS5 E-045: отдельная ветка `atinseau/AnyPS5 codex/ppsa38500-alpha1`, [коммит](https://github.com/atinseau/AnyPS5/commit/cc5cd40f3204f88e13457bd9da2050c902b2a7d0), прототип на базе `wip/compile-wall`. RTX 4090, 1080p: два прогона с движением камеры и выходом персонажа из комнаты по отчёту участника; около 0,5 FPS, один запуск 110 мин без указанной остановки по памяти/потери устройства. Не воспроизведение `perf/w3` и не статус upstream.

- LARP E-046: в main вошёл [#2007](https://github.com/larpcity/larp/pull/2007) (`ecbd66eb0b5a7c6684629f2d8950623823d8e61c`), сокращающий повторную обработку D3D12-конвейеров с готовыми кэшами. Изолированного повторного A/B запуска финальной сборки и нового измерения FPS нет.

- LARP E-047: [AMD Windows v1.2.3-amd.2](https://github.com/larpcity/larp/releases/tag/v1.2.3-amd.2) (`dfb8574`) сохраняет исправление одного сбоя компилятора RDNA 4 из amd.1; авторы не тестировали пакет на Radeon. [Proton v1.2.3-linux.1](https://github.com/larpcity/larp/releases/tag/v1.2.3-linux.1) (`2de66e0`) меняет выбор Proton для FSR 4 на AMD; игровой тест на Linux не подтверждён.

- Arbor-mix — Xbox Series → Windows, [0Arbor0/Arbor-mix](https://github.com/0Arbor0/Arbor-mix). Закрыт автором 05.12; последние файлы сняты коммитом `220b6f3`, осталось уведомление со ссылкой на LARP (CNF), который теперь тестируют. Причина и связь с DMCA неизвестны (E-048).
- LARP E-049: на стабильной v1.2.3 один игрок с RTX 3070 Ti 8 ГБ сообщил о повторных завершениях с одинаковым исключением; версия подтверждена, регрессия не установлена.

- LARP / LarpCity E-050: [v1.2.4](https://github.com/larpcity/larp/releases/tag/v1.2.4) (`00af3db58c7dd218888584cac1f94c7232286f49`), стабильная Windows/NVIDIA; AMD/Proton тестовые. Требуется полный пересчёт кэша; RTX 3070 Ti дошла до города в тесте авторов, без FPS и длительности; вылет `+0x2279daa` не исправлен. E-051: предыдущая v1.2.3 на RTX 4070 SUPER с готовым кэшем показала ожидания конвейеров до 2,69 с; более свежий повтор не установлен.

- Darner E-052: отдельный тест RTX 5070 12 ГБ с аппаратным RT и пониженными текстурами: ~8,1–8,8 ГБ выделенной VRAM и ~40–42 ГБ общего Windows commit. Точный билд не установлен, строгого A/B нет.

- LARP E-053: [эксперимент удержания mesh-конвейеров](https://github.com/larpcity/larp/issues/2443), RTX 5070 Ti 16 ГБ: 0–1 записанное ожидание вместо достижения лимита журнала в двух базовых сеансах, ценой ~2–3 ГБ дополнительного commit процесса. Разные сеансы, не замер прироста FPS и не исправление в v1.2.4.

- LarpCity E-054/E-055: [#709](https://github.com/larpcity/larp/pull/709) в main после v1.2.4; на RX 7900 XTX/Proton автор тестовой правки не встретил целевого зависания в трёх сеансах 36–52 мин. Отдельно RX 9070 XT/Windows: сообщение о возможной регрессии FPS на v1.2.4-amd, пока без строгого A/B.

- LarpCity E-056: Windows/NVIDIA [v1.2.5-rc.1](https://github.com/larpcity/larp/releases/tag/v1.2.5-rc.1) сохраняет кэш v1.2.4, включает исправления FG и синхронизации; подтверждённого замера FPS/стабильности нет. AMD/Linux остаются на v1.2.4 [Test].
- AnyPS5 E-057: автор `perf/w3` на RTX 3090 повторно сообщил ~0,5 FPS в сцене камеры, без нового рубежа управления.

- Darner / Paliton E-058: [отдельный форк](https://git.gtahub.st/Paliton/Darner-fork) использует ядро CNF по README, HEAD `7ed47b7`; похожая метка v2026.12.05.01-test не идентифицирует бинарник. Не считать переходом основной линии или новым игровым рубежом.

- LarpCity E-059: [v1.2.5](https://github.com/larpcity/larp/releases/tag/v1.2.5), отдельный пакет на том же исходном SHA, что RC.1, всё ещё pre-release Windows/NVIDIA; 40 с на готовом кэше и более 5 мин игры на RTX 3070 Ti по самоотчёту, без длительного теста.

- AnyPS5 E-060: отдельная ветка `jassycliq/wip/compile-wall` на RTX 3090 24 ГБ/32 ГБ RAM; автор сообщил 3,38 → 2,75 с на кадр в мире между запусками, управление не проверено. Это не прирост на основной ветке.

- LarpCity E-061/E-062: независимый пользовательский тест RC.1 на RTX 5070 сохранил кэш и выдержал 15 мин без вылета; рывки были и без FG на обеих версиях. Отдельно RTX 4080 SUPER на v1.2.4: ~60 вызовов Present/с с FG 2×, но неравномерные интервалы; после обновления драйвера улучшение только по оценке игрока.

- LarpCity E-063/E-064: 64 мин активной игры на RTX 5060 Ti, RC.1, Series S 1080p, медиана 30 FPS при лимите 30; отдельные фризы до 2,55 с. Отдельно локальная сборка Linux на RX 9060 XT: 29–30 FPS при 1080p в городе, 21–24 в тяжёлых сценах; не релиз.

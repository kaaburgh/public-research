# Реестр
- VIctory — https://github.com/Marvisak/VIctory — Xbox/Windows, нативный x86-64 и трансляция GPU; main доступна, 63bcca43c6a00a758510398fa43096ce7e4f7df0. Исторически E-001/E-007; текущий pinned README E-009: 3D-сцена и пролог видимы ~1 FPS, Windows 11 RX 6700 XT 12 GB RAM 32 GB; RT и стабильность ограничены, управление не доказано.
- XCL — https://github.com/xcl-dev/xcl (бывший ivall/xcl, тот же repo ID 1465852099) — Xbox compatibility layer; main 08db8020d323bf478964fcc586152cce54959cfc. E-002 — внешний тест локального дерева; E-010 — текущий самоотчёт по неназванному retail title на NVIDIA integration branch #2057, RTX 5090 ~5 FPS неполный мир; E-011 — DXC merge. E-008 — перенос. Исторические данные; с 03.12 GitHub API отвечает 451 DMCA (E-018, https://github.com/github/dmca/blob/master/2026/12/2026-12-03-take-two-3.md); доступность дальнейшей разработки неизвестна.
- Leonida — https://github.com/ItsNotRexed/Leonida — ранее API 404; DMCA Take-Two и обработка сети 3 007 репозиториев подтверждены первичным документом (уточнение E-004). Преемники не проверены.
- CGBJ — закрытая Xbox-сборка; заявленное происхождение VIctory + XCL, SHA и железо неизвестны; E-006, результат заявлен PortWatch, не воспроизведён.
- KytyPS5 — https://github.com/KytyPS5/KytyPS5 — открытый PS5 emulator, main 93cce66564bdced2fc7054ca9794451dfeef4d9d, README не подтверждает GTA VI; #2404/#2406 прочитаны, не доказательство запуска. Форк ZazaJr24/KytyPs5-GTA-VI остаётся непроверенным lead.

- fxceless/victory-fork — https://github.com/fxceless/victory-fork/blob/46bf5351707b1697c04e5d871c30973ebaa3e973/README.md — активный форк VIctory, использует отдельные изменения victory-amd, E-012: заявлены управляемое прохождение первых миссий и 5–12 FPS на RTX 4070, нестабильность GPU и отсутствие RT-освещения; независимого подтверждения нет.

  - Обновление fxceless/victory-fork E-013: pinned https://github.com/fxceless/victory-fork/blob/a20809de366186a5770cb9ff00019537fbcc9eda/README.md; измеренный автором прирост у лодки и переход к GPU bottleneck при экспериментальных настройках, прежний сюжетный milestone без изменений.

- foxhound — https://github.com/readmet3xt-lab/foxhound/blob/b364baa702a7756652f9f0417cab5dddad8975c8/README.md; VIctory lineage, E-014, заявленный 26-минутный тест без RT/FG, 4070 SUPER; CPU copying bottleneck. Оригинальный GitHub недоступен при проверке 05.12 (API 404 и публичные страницы не открылись); не квалифицировано как DMCA или закрытие; последний подтверждённый HEAD 5e44415b46633791dbea30253105317d9b6e29e3, E-027.
- VIctory-NVIDIA — https://github.com/trustno1-coder/VIctory-NVIDIA/blob/0cef07e9d766df48f0e95f13ce3bbbe2290fe9d3/README.md; база foxhound с 26.11, E-015, 26–30 rendered FPS RTX 5070, RT off, FG separately; заявлены releases, не проверены.
- fxceless/victory-fork — текущая база VIctory-NVIDIA с 27.11, https://github.com/fxceless/victory-fork/commit/cd9355206de35baeab822ce9bb2bbac7e8354eb6; E-016 RT on 8–15 FPS, прежняя линия историческая.

- E-017 (01.12): VIctory, VIctory-NVIDIA, fxceless — HTTP 451 DMCA; дальнейшая активность неизвестна. Предыдущие строки описывают исторические результаты. XCL, foxhound, KytyPS5 README доступны 02.12.

- AnyXboxX — Xbox, portpolaris/Any и LooperSalty/AnyXboxX: оба адреса 451 DMCA с одним первичным уведомлением от 01.12 (E-019, https://github.com/github/dmca/blob/master/2026/12/2026-12-01-take-two-3.md). Независимые тесты и дальнейшая активность не подтверждены.
- foxhound 0.8.3.5 — https://github.com/readmet3xt-lab/foxhound/blob/5e44415b46633791dbea30253105317d9b6e29e3/README.md; поправка к сравнению настроек (~20 → ~25 FPS не подтверждаются при сопоставимой нагрузке), без нового milestone; E-020.

- Project Leonida / Mandy — ProjectLeonida/mandy; с 03.12 GitHub API 451 DMCA (E-021; https://github.com/github/dmca/blob/master/2026/12/2026-12-03-take-two-4.md). Актуальный технический результат и дальнейшая активность не подтверждены.
- Kelvaroq — stellarr-studio/kelvaroq; с 03.12 GitHub API 451 DMCA (E-022; https://github.com/github/dmca/blob/master/2026/12/2026-12-03-take-two.md). Актуальный технический результат и дальнейшая активность не подтверждены.
- VIctory-RDNA / Copperframe — XaviFortes/VIctory-RDNA и XaviFortes/Copperframe; с 03.12 GitHub API 451 DMCA (E-023; https://github.com/github/dmca/blob/master/2026/12/2026-12-03-take-two-2.md). Актуальный технический результат и дальнейшая активность не подтверждены.

- Волна 03.12 (E-024): Xbox2Windows, VIctory-macOS (pragyaangaur), TuxBox, OpenScarlett, ruff-lab и flamingo: HTTP 451 DMCA. Xbox2Windows не заявляет проверенный запуск полной игры; технические статусы остальных не верифицированы.
- Darner — публичное зеркало Xbox/Windows, форк VIctory по собственному README; связь с VIctory-NVIDIA вероятна по совпадающим замерам и базе, точная цепочка зеркала не установлена. HEAD e3dc83a1d3b8fd16de2302d496d4cb11b25bc38f, релиз v2026.12.03.02. Исторический самоотчёт о 26–30 rendered FPS на RTX 5070 во вступительных помещениях совпадает с E-015; не новый результат. E-025: заявлены отдельное исправление AMD и экономия VRAM на RTX 5070 Ti, устойчивость тяжёлых сцен не подтверждена.

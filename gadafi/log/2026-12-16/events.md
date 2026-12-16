# События 2026-12-16 (Europe/Berlin)

- 00:45 E-344: GitHub API вернул 404 для README LarpCity и Neo; причина не установлена, Forgejo не прочитался веб-инструментом.

- 01:40 E-345: [жалоба Take-Two](https://github.com/github/dmca/blob/master/2026/12/2026-12-15-take-two.md) и GitHub API подтверждают 451/DMCA для основного LarpCity, GitHub-зеркала Darner, Foxhound, Bogdy и VIctory-xmem; для Neo всё ещё только 404.

- 02:41 E-346: [VODKA 0.7.6](https://github.com/skuza-oss/vodka/releases/tag/v0.7.6) вышла; в тесте автора RTX 3070 быстрая езда даёт меньше длинных кадров при почти прежнем FPS, независимого повтора нет.

- 03:37 E-347: [#3236](https://github.com/skuza-oss/vodka/issues/3236) — на i7-9700KF фризы стриминга сохраняются в финальной 0.7.6; настройки и маршруты не изолированы.
- 03:37 E-348: [#3224](https://github.com/skuza-oss/vodka/issues/3224) — семь CPU-правок поверх 0.7.5 снизили время подготовки кадра примерно на 2–3 мс в четырёх статичных сессиях на 5700G, без замера прироста FPS.

- 04:38 E-345 (дополнение): GitHub API подтвердил 451/DMCA также для larp-amd, то же уведомление.
- 04:38 E-349: [#3223](https://github.com/skuza-oss/vodka/issues/3223) — смена приоритета на RTX 2070 SUPER/Proton не дала явного прироста FPS в статике.
- 04:38 E-350: [#3220](https://github.com/skuza-oss/vodka/issues/3220) — длинная сессия 0.7.5 подтвердила ожидания PSO на прогретом кэше; фоновая операция не была полной остановкой кадра.

- 05:45 E-351: [#3250](https://github.com/skuza-oss/vodka/issues/3250) — один тестер не смог загрузить тот же сейв на VODKA 0.7.4–0.7.6, но смог на 0.7.3.
- 05:45 E-352: [#3256](https://github.com/skuza-oss/vodka/issues/3256) — у отдельного тестера RTX 5080 шесть ранних вылетов на 0.7.4/0.7.6 с разными ошибками.

- 06:43 E-353: [Darner .12.15.01](https://git.gtahub.st/TrustNo1/Darner/releases/tag/v2026.12.15.01) вышел на Forgejo; замер автора RTX 5070 20→27,6 FPS в одной точке.
- 06:43 E-354: [VODKA #3276](https://github.com/skuza-oss/vodka/issues/3276) — два GPU page fault на RX 9070 XT, конкретная причина не установлена.

- 07:41 E-355: [#3310](https://github.com/skuza-oss/vodka/issues/3310) и [#3320](https://github.com/skuza-oss/vodka/issues/3320) — задержки стриминга 0.7.6 на двух других конфигурациях; снижение времени ожидания само по себе проблему не устранило.

- 08:43 E-356: [Darner #1118](https://git.gtahub.st/TrustNo1/Darner/issues/1118) — 26 мин без GPU-loss на диагностической .12.14.08; чистый повтор .12.15.01 не найден.
- 08:43 E-357: [VODKA #3340](https://github.com/skuza-oss/vodka/issues/3340) — смена апскейлера при снижении бюджета DXGI и отдельный успешный прогон; причина не изолирована.

- 09:42 E-358: [#3356](https://github.com/skuza-oss/vodka/issues/3356) — профиль VODKA на RTX 5070 Ti/5900X указывает на отправку команд в одной сцене.
- 09:42 E-359: [#3360](https://github.com/skuza-oss/vodka/issues/3360) — пользователь RX 7600/Proton сообщил о 30→18 FPS с ростом давления на память; контроль неполный.

- 11:46 E-360: [#3408](https://github.com/skuza-oss/vodka/issues/3408) — больше долгих кадров и запаздывающие коллизии в пользовательском сравнении на RTX 4070.
- 11:46 E-361: [#3416](https://github.com/skuza-oss/vodka/issues/3416) — отчёт RTX 3080 о превышении бюджета VRAM при входе на 0.7.6, без парного контроля.

- 12:41 E-362: [#3437](https://github.com/skuza-oss/vodka/issues/3437) и [#3444](https://github.com/skuza-oss/vodka/issues/3444) — разные задержки при езде на RTX 3060/Proton и RTX 5080/Windows; сравнимого воспроизведения нет.

- 13:44 E-363: [#3460](https://github.com/skuza-oss/vodka/issues/3460) — короткие провалы звука VODKA даже при стабильном FPS, один пользовательский замер.

- 14:38 E-364: [VODKA #3464](https://github.com/skuza-oss/vodka/issues/3464) — рост загрузки CPU с FG на RTX 4070 SUPER; момент появления регрессии не установлен.

- 15:44 E-365/E-366: [#3489](https://github.com/skuza-oss/vodka/issues/3489) — повторяемый вылет с DLSS FG на RTX 5060 Laptop; [#3510](https://github.com/skuza-oss/vodka/issues/3510) — отдельный сброс GPU без FG на RX 7900 XTX/Proton.
- 15:44 E-367: [Darner](https://git.gtahub.st/TrustNo1/Darner/issues/817#issuecomment-1130535) — четыре одинаковых прогона на RTX 5070 Ti: медиана близка, p99 заметно меняется; не замер прироста.

- 16:41 E-368: [Darner .12.16.01](https://git.gtahub.st/TrustNo1/Darner/releases/tag/v2026.12.16.01) — изменения подготовки на CPU и два переноса из VODKA; замера прироста нет.
- 16:41 E-369: [VODKA #3527](https://github.com/skuza-oss/vodka/issues/3527) — на одной RTX 3070 Laptop потеря GPU и при выключенной FG, повтор на другой машине не найден.

- 17:42 E-370: [VODKA #3538](https://github.com/skuza-oss/vodka/issues/3538) — пользовательский перенос бенчмарка larp-amd, пока не upstream.
- 17:42 E-371: [VODKA #3545](https://github.com/skuza-oss/vodka/issues/3545) — отдельные длинные Present до 1,32 с на RTX 4060 Laptop в borderless, причина не подтверждена.
- 18:42 E-372: [VODKA #3551](https://github.com/skuza-oss/vodka/issues/3551) — на RTX 3070 Ti без FG больше предупреждений о паузах на 0.7.6; маршруты и версии одного мода различались.

- Около 19:40 Europe/Berlin — E-373: AnyKyty на RTX 3090 показал по авторскому отчёту 4,0–4,5 FPS уже при ходьбе, а не только в статике. Сообщается об уменьшении ожидания GPU в потоке подготовки; сравнивать общий прирост с прежней сценой нельзя.

- Около 20:38 Europe/Berlin — E-374: VODKA на RTX 5080, поздняя детализация при езде даже с запасом около 2,9 ГиБ в сводках VRAM, по одному отчёту. Причина и версия появления не установлены.

- Около 21:45 Europe/Berlin — E-375: vodka-rdna продвинул pre.4 в стабильный релиз без новых правок рендера. E-376: штатная VODKA 0.7.6 на RTX 3050 Laptop 4 ГБ/Proton завершилась через 2:40; причину других вылетов на локальной сборке не установили.

- Около 22:41 Europe/Berlin — E-377: проверена доступность обсуждений и релизов LarpCity на Forgejo; в зеркале найден парный тест 1.3.1/1.4-rc.1 на RX 7900 GRE (лучшее время кадра во всех восьми парах).

- Около 23:45 Europe/Berlin — E-378: Darner .12.16.02 переработал встроенный бенчмарк; подтверждён выпуск, не прирост FPS. E-379: на RX 9070 XT/Linux пользователь нашёл чувствительность к продвижению привязок в коротких замерах VODKA, без поздней штатной контрольной серии.

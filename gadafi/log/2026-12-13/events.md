# События 2026-12-13 (Europe/Berlin)

- 00:40 E-245: [vodka-rdna 1.2.3](https://github.com/VGLALALA/vodka-rdna/issues/47) — два отчёта о зависшем прогреве RDNA 2; отдельно сбои GPU на RX 6800 XT и RX 9070 XT, общей причины не установлено.
- 01:47 E-238 (уточнение): [Arc B580, #6143](https://github.com/larpcity/larp/issues/6143) — тот же тестер после перезагрузки прошёл ролик и сообщил 9–10 FPS с управлением персонажем.
- 01:47 E-246: [GameGPU](https://en.gamegpu.com/news/igry/izdatel-gta-vi-dobralsya-do-glavnogo-fanatskogo-porta-igry-na-pk-cherez-cloudflare) сообщил о жалобе в Cloudflare на Forgejo LarpCity; первичный документ не подтверждён, репозиторий доступен.
- 02:43 E-247: [vodka-rdna 1.3.0](https://github.com/VGLALALA/vodka-rdna/releases/tag/v1.3.0) заявляет исправление прогрева RDNA 2, освещения и отдельных сбоев AMD; нет независимого повтора тега.
- 02:43 E-248: в LarpCity main слит [парный бенчмарк A/B/B/A](https://github.com/larpcity/larp/pull/4787), без изменения игрового кода.
- 03:47 E-249: [vodka-rdna 1.3.3](https://github.com/VGLALALA/vodka-rdna/releases/tag/v1.3.3) заявляет исправления потери GPU на RX 9070 XT/RX 7000; [5/5 загрузок и ~5 мин](https://github.com/VGLALALA/vodka-rdna/pull/64) относятся к отдельному эксперименту на 1.3.1, не к релизу.
- 04:44 E-250: [RX 9070 XT #65](https://github.com/VGLALALA/vodka-rdna/issues/65) — точный vodka-rdna 1.3.3 всё ещё теряет GPU при входе в мир; три версии 1.2.x на том же ПК работали часами. В других отчётах общий триггер не установлен.
- 05:44 E-251: [Neo Test 10](https://github.com/larpcity/larpcity-neo/releases/tag/neo-t10) — точечные правки компиляции и тестовый прогрев; [RX 9070 XT #324](https://github.com/larpcity/larpcity-neo/issues/324) подтверждает прогресс в компиляции на локальной сборке, не вход в мир или прирост FPS.
- 06:39 E-252: [LarpCity 1.3.1 Linux](https://github.com/larpcity/larp/issues/6401) — RTX 4090, два сеанса в мире без вылета, но до 737 мс паузы при тёплом кэше.
- 06:39 E-253: [VODKA 0.7.0](https://github.com/skuza-oss/vodka/issues/1236) — падение базового FPS у границы бюджета VRAM на RTX 4070 SUPER; [отдельный отчёт](https://github.com/skuza-oss/vodka/issues/1223) о частых рывках на RTX 4080 Laptop без доказанной общей причины.
- 07:44 E-251 (уточнение): [Neo Test 10 на RX 9070 XT](https://github.com/larpcity/larpcity-neo/issues/324) прошёл прежний сбой компилятора, но затем потерял GPU.
- 07:44 E-254: [VODKA 0.7.0](https://github.com/skuza-oss/vodka/issues/1317) вылетела 7/7 до меню на одной GTX 1050 Ti, откат на 0.6.3 помог в трёх запусках.
- 07:44 E-255: [LarpCity Stable AMD](https://github.com/larpcity/larp/issues/6400), RX 7800 XT — повторные потери GPU в мире с адресами вне view heap, причина не установлена.
- 08:46 E-256: [vodka-rdna 1.4.0](https://github.com/VGLALALA/vodka-rdna/releases/tag/v1.4.0) вернула быструю арифметику на RX 9000 в ответ на сбой входа в мир; независимый тест релиза пока не найден.
- 10:39 E-257: [vodka-rdna 1.4.0](https://github.com/VGLALALA/vodka-rdna/issues/84) — один RX 9070 XT вошёл в мир, но тестер сообщил о сбросе GPU примерно через 15 мин; это не повтор прежнего сбоя первого кадра.
- 10:39 E-254 (уточнение): [RX 5700 XT](https://github.com/VGLALALA/vodka-rdna/issues/85) в основном VODKA 0.7.0 повторяет смещение раннего assert на неподдерживаемой RDNA 1; общая причина с GTX не доказана.
- 11:41 E-258: [LarpCity #6234](https://github.com/larpcity/larp/pull/6234) — создание трёх RT-конвейеров на RTX 4090 быстрее в стенде; [RX 9070 XT](https://github.com/larpcity/larp/issues/6442) в форке с тем же изменением падает при компиляции.
- 12:40 E-259: [RX 6600 VODKA 0.7.0](https://github.com/skuza-oss/vodka/issues/1300) — 4,5–8,8 FPS в отдельных состояниях мира; внутренний пул заполнен, счётчик бюджета VRAM нет.

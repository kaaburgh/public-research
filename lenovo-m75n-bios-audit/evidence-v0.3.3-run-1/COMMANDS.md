# Выполненные команды (в порядке выполнения)

Обозначения: `<HOME>` — домашний каталог рабочей машины; `WT` = `<HOME>/m75n-run`; `EV` = `WT/wt-v033/lenovo-m75n-bios-audit/evidence-v0.3`; `OUT` = `WT/public-research/lenovo-m75n-bios-audit/evidence-v0.3.3-run-1`; `<ROM_132>`/`<ROM_133>` — файлы ROM (см. REPORT.md, раздел 2). Коды — те, что напечатала сама команда или оболочка.

| # | Команда (сокращённо) | Код | Примечание |
|---|---|---|---|
| 1 | `mkdir -p <HOME>/m75n-run && git clone https://github.com/kaaburgh/public-research.git` | 0 | |
| 2 | `find / -xdev \( -iname '*.rom' -o -iname '*.cap' -o -iname '*.bin' -o -iname '*m75n*' -o -iname '*1.32*' -o -iname '*1.33*' \) -size +512k` (с фильтром grep) | 0 | Поиск ROM, т.к. в задаче пути остались плейсхолдерами `<ROM_132>`/`<ROM_133>`. Найдены `<ROM_132>` и `ImageM33v33.ROM` |
| 3 | `git worktree add --detach ../wt-v033 3f0fbf2dbae9ffd15a2db34badd0f8344a75e7b2` | 0 | |
| 4 | `git worktree add --detach ../wt-v1 4095d9cf951f79bd0d4ca51f89afe82a350dbb88` | 0 | |
| 5 | `git worktree add --detach ../wt-ir 935daa09485a5fb6ba7b396c1024c027f735ad5c` | 0 | |
| 6 | `git switch -c run/evidence-v0.3.3-real-rom-1 origin/main` | 0 | |
| 7 | `mkdir -p OUT/logs OUT/receipts` | 0 | |
| 8 | Шаг 1: `cd EV && git rev-parse HEAD && git status --porcelain && python3 --version && sha256sum *.py profile.json` (+ `uname -a`, `os-release`) | 0 | Вывод в `logs/environment.txt`. `git status --porcelain` пуст |
| 9 | `sha256sum` + `wc -c` двух ROM-кандидатов | 0 | Вывод в `logs/rom_identity.txt` (пути заменены на `<ROM_132>`/`<ROM_133>`) |
| 10 | `python3 -I -c` — чтение `artifact_roles` из `EV/profile.json` | 0 | Хеши совпали с обоими ROM |
| 11 | Шаг 3: `cd EV && V1_DIR=… IR_DIR=… timeout 900 python3 -m unittest -v test_pilot test_v03_regression test_v031_review test_v031_addendum test_v032 test_v032_addendum test_v033 > logs/unittest.txt 2>&1; echo "exit=$?" >> …` | 0 (`exit=0` в логе) | Добавлен `timeout 900`, не сработал. `Ran 176 tests`, `OK` |
| 12 | Создание `COMMANDS.md` (первая версия) | 0 | Позже переписан этой версией |
| 13 | Чтение `PROTOCOL.md`, `REVIEW.md`, `TEST_RESULTS.md` из `EV` (инструмент Read) | — | |
| 14 | Шаг 4, прогон 1: `cd EV && timeout 590 python3 pilot.py --rom-a <ROM_132> --rom-b <ROM_133> --receipts <HOME>/m75n-run/receipts1 > logs/pilot_run1.stdout 2> logs/pilot_run1.stderr; echo "exit=$?" > logs/pilot_run1.exit` | 2 | Добавлен `timeout 590`; код 2 выдан самим `pilot.py` (код timeout был бы 124). Квитанция `274913f9…277b.json` |
| 15 | `cat` stdout прогона 1; `wc -c` stderr прогона 1; `ls` каталога квитанций | 0 | stderr пуст |
| 16 | Шаг 4: `cd EV && python3 handoff.py <квитанция 1> > logs/handoff_run1.txt 2>&1; echo "exit=$?" >> …` | 0 | |
| 17 | Шаг 4: `python3 -c` (payload-хеши) → `logs/payload_hashes_run1.txt` | 0 | Все шесть значений `None` |
| 18 | Инспекция квитанции 1: `python3 -I -c` (ключи диагностики) | 1 | Ошибка в моём скрипте (срез словаря `diagnostics[:20]`), квитанция не менялась; повторено корректно |
| 19 | Инспекция квитанции 1: `python3 -I -c` (диагностика по ролям, `selection`, `summary`) | 0 | Только чтение |
| 20 | Инспекция квитанции 1: `python3 -I -c` (поля диагностики без lineage, поля summary) | 0 | Только чтение |
| 21 | Шаг 5, прогон 2: `cd EV && timeout 590 python3 pilot.py --rom-a <ROM_132> --rom-b <ROM_133> --receipts <HOME>/m75n-run/receipts2 > logs/pilot_run2.stdout 2> logs/pilot_run2.stderr; echo "exit=$?" > logs/pilot_run2.exit` | 2 | Квитанция `e0f056a1…e7bec4a.json` (отличается из-за run_id/utc) |
| 22 | Шаг 5: `python3 replay_compare.py <квитанция 1> <квитанция 2> > logs/replay_compare.txt 2>&1; echo "exit=$?" >> …` | 0 | `normalized_equal: true`, `different_fields: []`, `same_run_id: false` |
| 23 | Неудачная команда сверки шести хешей: одна строка оболочки с незакрытой кавычкой (`echo "--- six hashes…"; … python3 -I -c "…`) | 2 | Ошибка разбора оболочки (bash: `unexpected EOF`); Python не запускался, файлов не создано. Повторена отдельными командами |
| 24 | `ls -R` каталога `wt-ir/…/pilot-SB-001-003` (только список имён; содержимое `PROVENANCE.md`/`REPORT.md` не открывалось) | 0 | |
| 25 | Шаг 6: `python3 -I -c` — структура ключей `profile.json`, `phaseB/official_receipt_A75.json`, `phaseA/phaseA_observations.json` | 0 | Читались только эти три JSON |
| 26 | Шаг 6: `python3 -I -c` — поиск SHA-256-полей (JSON-пути) в трёх JSON | 0 | |
| 27 | Шаг 6: `python3 -I -c` — сверка шести значений (`tee logs/six_hash_crosscheck.txt`) | 0 | Все 6 совпали между источниками |
| 28 | `git status --porcelain --ignored` и `git rev-parse HEAD` в `wt-v033`, `wt-v1`, `wt-ir` | 0 | В `wt-v033` есть неотслеживаемый `__pycache__/`, см. REPORT.md, раздел 12 |
| 29 | `grep -c -E <шаблон путей машины>` по двум квитанциям; `python3 -I` поиск длинных строк (>200) в квитанции 1 и размеров ключей | 0 (grep: 0 совпадений в квитанциях) | Путей машины и длинных полей (hex-дампов) в квитанциях нет |
| 30 | `grep -rn` по каталогу OUT на домашний каталог и шаблон путей машины | 0 | Найдено: путь в строке 2 и шаблоны в строках 29–30; путь заменён на плейсхолдер |
| 31 | `cp` двух квитанций в `OUT/receipts/`; `sha256sum OUT/receipts/*.json` | 0 | |
| 32 | `git add lenovo-m75n-bios-audit/evidence-v0.3.3-run-1 && git commit -m "Diagnostic real-ROM run 1 of evidence protocol v0.3.3 (P2-47)"` (с явными user.name/user.email автора из задачи) | 0 | Коммит `7470b47`; trailer модели не добавлен (см. REPORT.md, раздел 12, п. 11) |
| 33 | `git push -u origin run/evidence-v0.3.3-real-rom-1` | 0 | Ветка создана; существующие ветки не менялись |
| 34 | `gh pr create --repo kaaburgh/public-research --base main --head run/evidence-v0.3.3-real-rom-1 --body-file <tmp>` | 1 | Ошибка GraphQL: `Resource not accessible by personal access token (createPullRequest)`. PR не создан. Ссылка для ручного создания: https://github.com/kaaburgh/public-research/pull/new/run/evidence-v0.3.3-real-rom-1 |
| 35 | Дополнение `COMMANDS.md` строками 32–35 и коммит этого дополнения | — | Следующий коммит/push описаны в строке 36 |
| 36 | `git add`, `git commit` (дополнение журнала), `git push` в ту же ветку | 0 | См. историю ветки |

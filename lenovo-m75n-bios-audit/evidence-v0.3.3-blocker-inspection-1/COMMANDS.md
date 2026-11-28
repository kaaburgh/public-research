# Выполненные команды (в порядке выполнения)

Обозначения: `<HOME>` — домашний каталог машины; `EV` = `<HOME>/m75n-run/wt-v033/lenovo-m75n-bios-audit/evidence-v0.3`; `OUT` = каталог `evidence-v0.3.3-blocker-inspection-1`; `<ROM_132>`/`<ROM_133>` — ROM (роль a / b).

| # | Команда (сокращённо) | Код | Примечание |
|---|---|---|---|
| 1 | `git -C <HOME>/m75n-run/public-research status --porcelain` | 0 | Рабочая копия чистая до переключения |
| 2 | `git fetch origin tools/inspect-blockers-v1` | 0 | Ветка получена |
| 3 | `git show e2e7a74…:lenovo-m75n-bios-audit/evidence-v0.3.3-blocker-inspection/inspect_blockers.py > <HOME>/m75n-run/tools/inspect_blockers.py` | 0 | Инструмент извлечён из коммита |
| 4 | `sha256sum` инструмента, квитанции 1, ROM a и ROM b | 0 | Все четыре хеша совпали с указанными |
| 5 | `git -C <HOME>/m75n-run/wt-v033 rev-parse HEAD` | 0 | `3f0fbf2dbae9ffd15a2db34badd0f8344a75e7b2` |
| 6 | `git switch -c run/evidence-v0.3.3-blocker-inspection-1 origin/main` | 0 | Новая ветка от main |
| 7 | `mkdir -p OUT/meta OUT/logs` | 0 | |
| 8 | Создание `COMMANDS.md` | 0 | |
| 9 | `git fetch`-проверки: `git -C <HOME>/m75n-run/public-research` (ветка `tools/inspect-blockers-v1` получена ранее, шаг 2) | 0 | |
| 10 | Запуск `python3 <HOME>/m75n-run/tools/inspect_blockers.py --ev EV --receipt <квитанция 1> --rom-a <ROM_132> --rom-b <ROM_133> --meta OUT/meta --bytes <HOME>/m75n-run/blocker-bytes > logs/inspect.stdout 2> logs/inspect.stderr; echo "exit=$?" > logs/inspect.exit` | 0 | stderr пуст; stdout = `meta/blocker_summary.txt` (cmp: совпадает) |
| 11 | `cat` `meta/blocker_summary.txt` и `meta/local_bytes_manifest.json`; `python3 -I` — список верхних ключей `meta/blocker_metadata.json` (без вывода содержимого) | 0 | |
| 12 | `cmp logs/inspect.stdout meta/blocker_summary.txt` | 0 | Побайтно совпадает |
| 13 | `sha256sum <HOME>/m75n-run/blocker-bytes/*.bin`; `ls -l` тех же файлов | 0 | Совпадают с `local_bytes_manifest.json` |
| 14 | `find OUT -name '*.bin' \| wc -l` | 0 | 0 |
| 15 | `grep -rn -e "$HOME" -e '/root/' OUT` | 0 (нет совпадений) | Путей машины в каталоге результатов нет |
| 16 | `git -C <HOME>/m75n-run/public-research status --porcelain` | 0 | Только новый каталог OUT |
| 17 | `git add OUT && git -c user.name="M75n evidence agent" -c user.email="evidence-agent@example.invalid" commit -m "Blocker inspection for run 1 of evidence v0.3.3 (metadata only)"` | 0 | Коммит `c5b0db5` |
| 18 | `git push -u origin run/evidence-v0.3.3-blocker-inspection-1` | 0 | Ветка создана |
| 19 | `gh pr create --repo kaaburgh/public-research --base main --head run/evidence-v0.3.3-blocker-inspection-1 …` | 1 | Ошибка GraphQL: `Resource not accessible by personal access token (createPullRequest)`. PR не создан. Ссылка для ручного создания: https://github.com/kaaburgh/public-research/pull/new/run/evidence-v0.3.3-blocker-inspection-1 |
| 20 | Дополнение `COMMANDS.md` строками 17–19 и коммит/push этого дополнения | — | См. историю ветки |

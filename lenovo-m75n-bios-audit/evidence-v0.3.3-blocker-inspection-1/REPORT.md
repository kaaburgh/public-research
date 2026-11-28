# Инспекция блокеров прогона 1 (evidence v0.3.3, Lenovo M75n): только метаданные

Инструмент только для чтения запущен один раз. Опубликованы метаданные (`meta/`) и манифест локальных байтов. Сами байты прошивки не опубликованы: они лежат локально в `~/m75n-run/blocker-bytes/`. В отчёте нет интерпретации назначения данных: только вывод инструмента и мои действия.

Пути машины заменены плейсхолдерами: домашний каталог — `<HOME>`, ROM — `<ROM_132>`/`<ROM_133>`.

## 1. Идентичность входов и инструмента

| Объект | SHA-256 | Проверка |
|---|---|---|
| Инструмент `inspect_blockers.py` (коммит `e2e7a7425fc6ba521831dfc1c6320386205bb5bc`, ветка `tools/inspect-blockers-v1`) | `05daaa0bfb1a1c9eabcebf5b1d129c80a385375626d300a7dc0026739531c63b` | совпадает с указанным |
| Квитанция прогона 1 | `274913f99db6b3e69a19474fd5fd507ea78e9fb8ed5bdcecad5da28c765e277b` | совпадает с именем файла |
| ROM 1.32 (роль a) | `7d73d99b0b7b7fbe8999d2495b0df7e5adf4936bb3fb003838640fff7e17e145` | совпадает с указанным |
| ROM 1.33 (роль b) | `fe2c8dc35ee74059cddf1fc49fe313a065bc9a1279bb3e090ea28a2d9aa0c498` | совпадает с указанным |
| HEAD `wt-v033` | `3f0fbf2dbae9ffd15a2db34badd0f8344a75e7b2` | совпадает с указанным |

## 2. Код завершения инструмента

- `logs/inspect.exit`: `exit=0`
- `logs/inspect.stderr`: пусто (0 байт)
- `logs/inspect.stdout`: 1044 байта, совпадает с `meta/blocker_summary.txt` побайтно (`cmp`).

## 3. `meta/blocker_summary.txt` (дословно)

```
a pad_file_data @0xe99260: enclosing file ('FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF', '0xf0', 1456736); pad data 1456712 B, 0xFF 1456697, sigs {}, guid hits {}, FV headers 0, FFS candidates 0
a untracked_fv @0x303488: enclosing file ('05CA020B-0FC1-11DC-9011-00173153EBA8', '0x1', 131096); nested FV fs=FFS2 len=131072 files=2; checker targets={'SB-001': ('selection_unresolved', 0), 'SB-002': ('selection_unresolved', 0), 'SB-003': ('selection_unresolved', 0)}
b pad_file_data @0xe99240: enclosing file ('FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF', '0xf0', 1456768); pad data 1456744 B, 0xFF 1456729, sigs {}, guid hits {}, FV headers 0, FFS candidates 0
b untracked_fv @0x303488: enclosing file ('05CA020B-0FC1-11DC-9011-00173153EBA8', '0x1', 131096); nested FV fs=FFS2 len=131072 files=2; checker targets={'SB-001': ('selection_unresolved', 0), 'SB-002': ('selection_unresolved', 0), 'SB-003': ('selection_unresolved', 0)}
untracked_fv: enclosing file identical in 1.32 and 1.33: True
pad_file_data: enclosing file identical in 1.32 and 1.33: False
```

## 4. Манифест локальных байтов (`meta/local_bytes_manifest.json`)

Смещения `rom_offset` — из манифеста. Файлы лежат в `~/m75n-run/blocker-bytes/`, в репозиторий не копировались.

| Файл (локально) | Роль | Issue (квитанция) | Смещение в ROM | Размер, байт | SHA-256 |
|---|---|---|---|---|---|
| `a_pad_file_data_0xe99248.bin` | a (1.32) | `pad_file_data` | 15307336 (0xe99248) | 1456736 | `ec2ecf7b5e984c89c650f6b4d8c9bd58ab6c0f5f230f75264c35e42cf2444630` |
| `a_untracked_fv_0x303470.bin` | a (1.32) | `untracked_fv` | 3159152 (0x303470) | 131096 | `41f41c1b7fef08c06420b02cc9806f26ddc2d9f5fd86c58a98a7f5acd4dfd7a9` |
| `b_pad_file_data_0xe99228.bin` | b (1.33) | `pad_file_data` | 15307304 (0xe99228) | 1456768 | `c439706a66e992ac49162d0862769fa41da3abc906904841ce9342038fab2b71` |
| `b_untracked_fv_0x303470.bin` | b (1.33) | `untracked_fv` | 3159152 (0x303470) | 131096 | `41f41c1b7fef08c06420b02cc9806f26ddc2d9f5fd86c58a98a7f5acd4dfd7a9` |

Проверки:
- `sha256sum ~/m75n-run/blocker-bytes/*.bin` совпадает с манифестом по всем четырём файлам.
- Размеры файлов совпадают с полями `size` манифеста.
- Имена файлов содержат смещение начала файла (0x303470, 0xe99248, 0xe99228). Смещения issue в квитанции и в саммари — 0x303488, 0xe99260 (роль a) и 0xe99240 (роль b). Разница во всех трёх случаях 0x18 байт. Это арифметика по выводу инструмента, не интерпретация.
- Файлы `untracked_fv` в двух ролях имеют одинаковый SHA-256 (`41f41c1b…`), `pad_file_data` — разный. Саммари сообщает то же: enclosing file для `untracked_fv` одинаков в 1.32 и 1.33, для `pad_file_data` — нет.

Полный `meta/blocker_metadata.json` (46482 байта) в контекст не выводился. Его верхний уровень ключей: `receipt_sha256`, `roles`, `tool`.

## 5. Отклонения и проблемы

1. **Каталог `blocker-bytes` не проверен до запуска.** Я не смотрел, существовал ли `~/m75n-run/blocker-bytes/` до запуска инструмента. Его время создания — 19:09, как у `meta/` и логов, так что вероятно его создал сам инструмент. Это не отражено в выводе инструмента.
2. **Инструмент не изучался.** Код инструмента я не открывал, его корректность не проверял. Результаты принимаются как вывод инструмента с указанным SHA-256.
3. **Коммит и идентичность.** Коммит сделан с нейтральной идентичностью `M75n evidence agent <evidence-agent@example.invalid>`, как указано в задаче.
4. **Ветка прогона 1 не менялась.** `run/evidence-v0.3.3-real-rom-1` не трогал, `pilot.py` не запускал, `wt-v033`, `wt-v1`, `wt-ir` не менял.
5. **Ветка создана от `origin/main`** согласно шагу 2 задачи, рабочая копия до переключения была чистой.

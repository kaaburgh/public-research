# Диагностический прогон 1: evidence-протокол v0.3.3 на реальных ROM (P2-47, Lenovo M75n)

Итог: **прогон 1 завершился кодом 2 (incomplete/blocked). Квитанция сохранена. Ни один компонент C1–C9 не получил PASS или FAIL, шесть payload-хешей не получены, `exit_criterion = not_met`.** Прогон 2 с тем же результатом и `replay_compare` дал `normalized_equal: true`.

Пути в этом отчёте заменены: домашний каталог — `<HOME>`, ROM — `<ROM_132>`/`<ROM_133>`. Все команды и их коды — в `COMMANDS.md`, полные выводы — в `logs/`.

---

## 1. Окружение

- ОС: Debian GNU/Linux 13 (trixie), ядро `6.12.117+deb13-amd64` (`logs/environment.txt`).
- Python: `Python 3.13.5` (требуется 3.10+).
- `wt-v033`: `HEAD = 3f0fbf2dbae9ffd15a2db34badd0f8344a75e7b2`. Вывод `git status --porcelain` на шаге 1 — пусто (проверено до запуска тестов). После тестов и прогонов в `wt-v033` появился неотслеживаемый `__pycache__/`, см. раздел 12.
- Хеши файлов (`logs/environment.txt`, команда `sha256sum *.py profile.json` в `evidence-v0.3`):

```
600cf39a36b1735bd1332f01032103333553cdacdbfecb4bc84e8c398b800365  checker.py
7ee9a4aa9ef253d46b00042cc617d8bc479f5d97a823071eb24ca557f3b0176f  discovery.py
6c9faf5c060de71e8cdd1d97d93ee540e9cd6683d99b29c793a57035f75d705e  handoff.py
48ed15cda298b5c7f0f108ba76346dfda7363f96f07b6fd938abb1f0209621f6  legacy_import.py
af64644eebe5a99b79bdd3e78b2e8910f36644b229c027b8b2e6d5c14fffbd54  mutation_v031.py
22747529caf641769c0ddfbf0a006c1e16fa2c1eb173dd82d6b2768136ea8c2e  mutation_v032.py
5d777ca7dba020bc2dfa6ee8ea3df31b1f55ce2027895738cb394b99e594065d  mutation_v033.py
ed24e03ca19360a53b092c704b49c4a18aa11702b4fe5401e11ea4bdc79e240d  pilot.py
a39a997a347540df7f0838889ba8d615be50c0d3f26d2b41237a111a5ca3390d  replay_compare.py
8ac2b1bb0a5b06567629651adaf032951c1d19f6c8be8f05e90d647f0dc9b7dc  test_pilot.py
c8b66f2383690a5a51bc1223c13653f4f855eb0279d3c01f246ffe8fdc741450  test_v031_addendum.py
4675a59a68830837f1d2eb8869d392cf283e30be5be97d3b5dbdfdacea05496f  test_v031_review.py
1b186b3b6877ce7e503ed22b7718213f3bf6f0734af2ac76cd525fabad2e0769  test_v032.py
4d13a7b7556ecdc8365491c73451857bb752427b440a15cce2fb76f67128d338  test_v032_addendum.py
3ebf678f0ee60ab019a269fd46a2e0fc8d22a5b17e77f4fd41889212b3d8b723  test_v033.py
bfc91b863b71845a9dc672831ee2b5032d566a966606742df63bb59fe337e529  test_v03_regression.py
eff106fd55f87be91a3b7614f340a1968fa07e0ce095f8006d25ba480112464a  v03_fixtures.py
2d40eb998fdbe5399d6bb400c83c0fd8012f21dfbe18b2fb70f9f5ae31048acd  verdicts.py
dd2a3e1ad05e89d6c96d2f13c39785df4733890e43935c58a541013826a750a1  profile.json
```

## 2. Идентичность входов

Файлы ROM найдены на рабочей машине в каталоге `m75n-bios/` под именами `ImageM33v32.ROM` и `ImageM33v33.ROM`. Плейсхолдеры `<ROM_132>`/`<ROM_133>` в задаче не были заменены на пути, поэтому выбор файлов сделан мной (см. раздел 12, п. 1). Роли назначены по хешу, а не по имени.

`logs/rom_identity.txt`:

```
7d73d99b0b7b7fbe8999d2495b0df7e5adf4936bb3fb003838640fff7e17e145  <ROM_132>
fe2c8dc35ee74059cddf1fc49fe313a065bc9a1279bb3e090ea28a2d9aa0c498  <ROM_133>
16777216 <ROM_132>
16777216 <ROM_133>
33554432 total
```

Сравнение с `EV/profile.json` → `artifact_roles`:

| Роль | Версия | SHA-256 (ROM) | SHA-256 (profile) | Размер (ROM) | Размер (profile) | Совпадение |
|---|---|---|---|---|---|---|
| a | 1.32 | `7d73d99b…e145` | `7d73d99b…e145` | 16777216 | 16777216 | да |
| b | 1.33 | `fe2c8dc3…c498` | `fe2c8dc3…c498` | 16777216 | 16777216 | да |

## 3. Регрессионные тесты

Вывод `logs/unittest.txt` (последние строки, дословно):

```
----------------------------------------------------------------------
Ran 176 tests in 30.560s

OK
{"x":1}
bb157861a164e35cdde9d726b0af9ce2765a8f530c35d9e45732b94ee65e9557.json
exit=0
```

176 тестов, пропусков нет (`grep` по `... skipped` — 0 совпадений). `{"x":1}` и имя `.json` — вывод самих тестов. Регрессионный набор прошёл целиком, условие остановки не сработало.

## 4. Прогон 1

- Команда: `pilot.py --rom-a <ROM_132> --rom-b <ROM_133> --receipts <HOME>/m75n-run/receipts1` (с `timeout 590`).
- Код завершения: **2** (`logs/pilot_run1.exit` = `exit=2`).
- Имя квитанции (`logs/pilot_run1.stdout`): `274913f99db6b3e69a19474fd5fd507ea78e9fb8ed5bdcecad5da28c765e277b.json`. Файл — в `receipts/`.
- stderr: пусто (0 байт).
- `run_error`: **поля в квитанции нет**. Верхнего уровня ключи: `artifacts, certificates, diagnostics, input_errors, profile_sha256, results, run_id, runtime, summary, tool_sha256, utc, version`. `version = 0.3.3-draft`, `input_errors = {}`, `runtime = 3.13.5`.
- Ошибок `error`, `error_kind`, `stage` в квитанции нет ни для одной роли.

## 5. Диагностика по ролям

Поля взяты из `diagnostics.a` и `diagnostics.b` квитанции. Полей `error` и `error_kind` нет; поля `stage` нет нигде. `stream` и `offset` есть в `issues` и `opaque`.

**Роль a (1.32):**
- `coverage`: `incomplete`
- `derivation` (из `results[*].selection.a`): `verified`
- `counts`: `data_valid: 1`, `deleted: 0`, `marked_for_update: 0`, `raw_per_live: [1]`
- `issues`:
  - `{"offset": 15307360, "reason": "pad_file_data", "stream": 0}`
  - `{"offset": 3159176, "reason": "untracked_fv", "stream": 0}`
- `opaque`: `{0, 135168, unparsed_root}`, `{266240, 2818048, unparsed_root}`, `{15307360, 1456712, pad_file_data}`
- `pad_count`: 15
- `deleted_uninterpreted`: `[]`
- `uninterpreted_leaves`: 2234 (по `handoff_run1.txt`)
- `lineage`: 32 записи (artifact + 31 `lzma_alone`, потоки 1–31; последняя — stream 31, offset 15285180)

**Роль b (1.33):**
- `coverage`: `incomplete`
- `derivation`: `verified`
- `counts`: `data_valid: 1`, `deleted: 0`, `marked_for_update: 0`, `raw_per_live: [1]`
- `issues`:
  - `{"offset": 15307328, "reason": "pad_file_data", "stream": 0}`
  - `{"offset": 3159176, "reason": "untracked_fv", "stream": 0}`
- `opaque`: `{0, 135168, unparsed_root}`, `{266240, 2818048, unparsed_root}`, `{15307328, 1456744, pad_file_data}`
- `pad_count`: 14
- `deleted_uninterpreted`: `[]`
- `uninterpreted_leaves`: 2234
- `lineage`: 32 записи (последняя — stream 31, offset 15285172)

Оба корня: `root_regions` содержат FV-регион с offset 3084288 размером 11399168; `untracked_fv` лежит внутри него. Для обеих ролей `leaf kinds` одинаковые: `raw_ffs_body 7, raw_section 223, section_10 410, section_12 97, section_13 279, section_14 503, section_15 505, section_18 14, section_1b 104, section_1c 92` (и др. по `handoff_run1.txt`).

## 6. Первый фактический блокер

- **Что:** `untracked_fv` — tripwire-issue, обнаруженный в обеих ролях.
- **Где:** роль a и роль b, `stream 0`, `offset 3159176`. Стадия (`stage`) в квитанции не записана.
- **Откуда:** `diagnostics.a.issues[1]` и `diagnostics.b.issues[1]`; те же значения в `results[*].selection.{a,b}.issues`.
- **Последствие:** `C1 = BLOCKED [unresolved] — selection_unresolved` для SB-001, SB-002, SB-003 (`handoff_run1.txt`).

Квитанция не указывает, является ли кандидат допустимым или некорректным заголовком: поля валидности нет. Поэтому дальше я это не классифицирую.

Вторая причина неполного покрытия — `pad_file_data` (offset 15307360 в роли a, 15307328 в роли b). Квитанция не отмечает, какая из двух issue является единственной причиной `selection_unresolved`. Обе перечислены в `issues` одной роли.

## 7. Компоненты по целям (`handoff_run1.txt`)

```
Pilot exit criterion (recorded, not independently replayed): not_met
P2-47_full: not_evaluated
P2-47_by_target: {"SB-001": "not_evaluated", "SB-002": "not_evaluated", "SB-003": "not_evaluated"}

SB-001 CC0F8A3F-3DEA-4376-9679-5426BA0A907E
  C1: BLOCKED [unresolved] — selection_unresolved
  multiplicity: BLOCKED [unresolved] — counts_unresolved
  C2: BLOCKED [unresolved] — payload_unavailable
  C3: BLOCKED [unresolved] — payload_unavailable
  C4_plausibility: BLOCKED [unresolved] — payload_unavailable
  C5: BLOCKED [unresolved] — payload_unavailable
  C6: BLOCKED [unresolved] — payload_unavailable
  C7: BLOCKED [unresolved] — payload_unavailable
  C8: BLOCKED [unresolved] — payload_unavailable
  C4: OPEN [interpretation]
  C9: OPEN [interpretation]

SB-002 9FE7DE69-0AEA-470A-B50A-139813649189  — те же вердикты
SB-003 FBF95065-427F-47B3-8077-D13C60710998  — те же вердикты
```

`multiplicity = BLOCKED — counts_unresolved` для всех трёх целей. Квитанция показывает `counts` 1/1 в обеих ролях, но handoff помечает множественность как неразрешённую, так как выбор заблокирован. Это соответствует PROTOCOL.md, строки 62 и 66.

## 8. Шесть SHA-256

Профиль: `reference_payload_sha256.SB-00x[0]` = роль a (1.32), `[1]` = роль b (1.33). Для A75-квитанции позиция в `body_sha256` сопоставлена с ролью по порядку (см. раздел 12, п. 9). Для phase A роль задаётся явно: `roms[0]` = `ImageM33v32.ROM` (SHA-256 `7d73…e145`), `roms[1]` = `ImageM33v33.ROM` (`fe2c…c498`).

| Цель | Версия | Квитанция (`results[*].selection.<role>.payload.sha256`) | `profile.json` (`reference_payload_sha256`) | A75 (`official_receipt_A75.json`) | Phase A (`phaseA_observations.json`) | Совпадение |
|---|---|---|---|---|---|---|
| SB-001 | 1.32 (a) | `None` (payload не получен) | `8d1ef5a32a826b698e4aa1c433948e28c18f440d3f4959ef372645d52f1d1760` — `[0]` | `results[id=SB-001].observed.body_sha256[0]` = то же | `roms[0].targets.SB-001.candidates[0].raw_leaves[0].body_sha256` = то же | эталоны совпадают; квитанция — missing |
| SB-001 | 1.33 (b) | `None` | `004035b62688a0fc9579cccafcea872db381e2722743e281dfac1f31355e3592` — `[1]` | `results[id=SB-001].observed.body_sha256[1]` = то же | `roms[1].targets.SB-001.candidates[0].raw_leaves[0].body_sha256` = то же | эталоны совпадают; квитанция — missing |
| SB-002 | 1.32 (a) | `None` | `cde335afcc53dd3ac9d959e9ce99bad7b06f658e057cb57f4ea15721de2da404` — `[0]` | `results[id=SB-002].observed.body_sha256[0]` = то же | `roms[0].targets.SB-002.candidates[0].raw_leaves[0].body_sha256` = то же | эталоны совпадают; квитанция — missing |
| SB-002 | 1.33 (b) | `None` | `e570d3fc5313bfeae868d86692306b9185d1dafd3f893478b0321770b8f610a5` — `[1]` | `results[id=SB-002].observed.body_sha256[1]` = то же | `roms[1].targets.SB-002.candidates[0].raw_leaves[0].body_sha256` = то же | эталоны совпадают; квитанция — missing |
| SB-003 | 1.32 (a) | `None` | `0848e78f2e6e9f859cd3ba1206b9df171c78035a09749e7c7417dfa31afa4bf2` — `[0]` | `results[id=SB-003].observed.body_sha256[0]` = то же | `roms[0].targets.SB-003.candidates[0].raw_leaves[0].body_sha256` = то же | эталоны совпадают; квитанция — missing |
| SB-003 | 1.33 (b) | `None` | `d81634e7642017ce28ee43c9d783dd103b3a90057a224a902ff12ad638ae3094` — `[1]` | `results[id=SB-003].observed.body_sha256[1]` = то же | `roms[1].targets.SB-003.candidates[0].raw_leaves[0].body_sha256` = то же | эталоны совпадают; квитанция — missing |

Вывод сверки трёх источников (`logs/six_hash_crosscheck.txt`): все шесть значений в профиле, A75 и phase A совпадают (`MATCH`). Это проверка эталонов, а не результат прогона. Квитанции не содержат ни одного payload-хеша, поэтому в этом прогоне шесть хешей **не сравнивались** с эталонами.

`summary.differential_gate` (дословно):

```
{"matches": [], "mismatches": [], "missing": ["SB-001/a", "SB-001/b", "SB-002/a", "SB-002/b", "SB-003/a", "SB-003/b"], "status": "not_evaluated"}
```

## 9. Поля summary (дословно)

```
P2-47_full: "not_evaluated"
P2-47_by_target: {"SB-001": "not_evaluated", "SB-002": "not_evaluated", "SB-003": "not_evaluated"}
exact_diff_set: "unverified"
historical_diff_bound: "unverified"
historical_diff_scope: "unverified"
historical_dwLength: "unverified"
historical_x509_count: "unverified"
timestamp_only_bytes: "unverified"
timestamp_plausibility: "unverified"
timestamp_only_semantic_conclusion: "not_evaluated"
equal_structural_signature_lists: "unverified"
x509_tag_and_entry_counts: "unverified"
byte_observations: "unverified"
exit_criterion: "not_met"
non_claims: ["installed_databases", "runtime_policy", "1.24_to_1.32", "other_factory_stores", "certificate_der_validity", "signature_authenticity", "boot_role", "flash_safety", "global_absence"]
```

## 10. Повторный прогон

- Команда: та же, `--receipts <HOME>/m75n-run/receipts2`.
- Код завершения прогона 2: **2** (`logs/pilot_run2.exit` = `exit=2`). stderr пуст.
- Квитанция прогона 2: `e0f056a14a25c5f46be65f1b805e60cb595fafff9bfd234308902ff30e7bec4a.json`. Digest отличается от прогона 1, поскольку в хеш входят `run_id` и `utc`.
- Вывод `replay_compare.py` (`logs/replay_compare.txt`, дословно):

```
{"assurance_upgrade":false,"coverage":["not_met","not_met"],"different_fields":[],"independence":"not_attested","normalized_equal":true,"normalized_sha256":["9533355141543d8b0c6e86d5b4b2df336bc3e3babd0e10ef17d8f75eebb41596","9533355141543d8b0c6e86d5b4b2df336bc3e3babd0e10ef17d8f75eebb41596"],"receipt_sha256":["274913f99db6b3e69a19474fd5fd507ea78e9fb8ed5bdcecad5da28c765e277b","e0f056a14a25c5f46be65f1b805e60cb595fafff9bfd234308902ff30e7bec4a"],"same_run_id":false}
exit=0
```

---

## 11. Интерпретация

Ссылки вида `PROTOCOL.md:N` — на строку N файла `PROTOCOL.md` в проверяемом коммите. Поля — из квитанции прогона 1, если не указано иное.

**Что прогон устанавливает:**

1. Входы соответствуют протоколу: SHA-256 и размеры обоих ROM совпадают с `artifact_roles` (`profile.json`); квитанция: `artifacts.a/b.sha256 == expected_sha256` (раздел 2). Роли a/b назначены по хешу (PROTOCOL.md:11 — артефакт определяется по хешу).
2. Регрессионный набор выполнен: 176 тестов, `OK`. `TEST_RESULTS.md` указывал, что полный запуск ранее не был выполнен; теперь он выполнен.
3. Чекер не упал внутренним исключением: в квитанции нет `internal_*` и `error_kind` (PROTOCOL.md:115, N1). Ситуация — не ошибка реализации, а неполное покрытие и неразрешённый выбор.
4. Структурный вывод по обеим ролям — `derivation: verified` (PROTOCOL.md:12: вывод выполняется чекером из байтов).
5. Coverage не полное (`incomplete`, opaque=3, uninterpreted_leaves=2234). Согласно PROTOCOL.md:44, непокрытые live-листья и opaque-области не дают глобального полноты; PROTOCOL.md:66 — результат пары условный.
6. Выбор заблокирован в обеих ролях из-за tripwire-кандидата `untracked_fv`. PROTOCOL.md:13: видимый кандидат с валидным заголовком блокирует, а правдоподобный невалидный — тоже. PROTOCOL.md:36: «BLOCKED, including visible candidate in opaque region». Квитанция не отражает, какой именно это случай, поэтому я не утверждаю ни одну из двух категорий.
7. Код завершения 2 соответствует PROTOCOL.md:93 (P4): «2 incomplete or aborted (including missing payloads…)». Здесь: coverage `incomplete`, выбор `unresolved`, payload отсутствует. Прогон не является завершённой репликацией (PROTOCOL.md:5: «a blocked run is not a completed replay»).
8. `P2-47_full = not_evaluated`, `exit_criterion = not_met`. Критерий PROTOCOL.md:5 (все шесть payload-хешей совпадают с A75 и phase A) не выполнен, так как хешей нет.
9. Повторный прогон дал тот же результат: `normalized_equal: true`, `different_fields: []`, `coverage: ["not_met","not_met"]`, `assurance_upgrade: false`.

**Чего прогон не устанавливает:**

1. Не установлен ни один вердикт C1–C9 как PASS или FAIL. Ни одного измеренного FAIL нет (PROTOCOL.md:118: exit 1 означает измеренный FAIL, которого здесь нет).
2. Не установлено сходство или различие размеров (C2), разностного множества (C3), заголовка (C5), структуры списков (C7, C8) — все `BLOCKED payload_unavailable`.
3. C4 (семантика первых 16 байт) и C9 (роль переменной) остаются `OPEN` (PROTOCOL.md:56, 61).
4. Не установлено отсутствие других копий GUID — `global_absence` в `non_claims`; PROTOCOL.md:13: сканер может опровергнуть полноту, но не доказать её.
5. Не установлено, является ли `untracked_fv` валидным заголовком: квитанция не содержит поля валидности.
6. Не установлено, что квитанции прогонов 1 и 2 получены независимо: PROTOCOL.md:96 (P7): «identical results neither attest independent execution nor increase grammar coverage».

**Значение кода завершения 2:** это «заблокировано или неполно», а не измеренное отклонение (код 1), не расхождение шести хешей (код 4) и не сбой записи (код 3). Код 2 соответствует PROTOCOL.md:93 (P4) и PROTOCOL.md:82 (v0.3, там «2 blocked/error»). PROTOCOL.md:65 указывает, что контракт v0.3.2 заменяет более ранние формулировки агрегации, поэтому я опираюсь на P4.

**Значение повторного прогона:** `replay_compare` подтверждает, что при одинаковом входе и коде чекер выдаёт одинаковый нормализованный результат (кроме `run_id`/`utc`/`runtime`). Это проверка консистентности записи. Согласно PROTOCOL.md:96 (P7), она не является независимой репликацией и не увеличивает покрытие грамматики.

---

## 12. Отклонения и проблемы

1. **Плейсхолдеры ROM.** В задаче `<ROM_132>` и `<ROM_133>` не были заменены на пути. Я нашёл два файла в `m75n-bios/` по именам `ImageM33v32.ROM` и `ImageM33v33.ROM`, сверил SHA-256 и размер с `profile.json` и только после этого использовал их. Роли назначены по хешу. Если выбор файлов не тот, которого ожидалось, результаты нужно отбросить.
2. **`mutation_v033.py` не запускался** (правило 8 задачи). Это противоречит `REVIEW.md` строке 5 («Run … and the updated mutation runner») и `PROTOCOL.md` строке 124 (блок Run для v0.3.3). Я следовал задаче. Результаты mutation-набора для v0.3.3 отсутствуют.
3. **Добавлены обёртки `timeout`:** 900 с для `unittest` и 590 с для `pilot.py`. В инструкции их не было. Сработать они не могли: коды 0 и 2 выданы самими программами (код `timeout` был бы 124).
4. **Противоречие в кодах завершения.** `PROTOCOL.md` строка 82 описывает коды 0–3, строка 93 (P4) добавляет код 4. Я применил P4, так как строка 65 говорит, что контракт v0.3.2 заменяет более ранние формулировки. Для этого прогона различия не важны (получен код 2).
5. **Противоречие в документах о статусе тестов.** `TEST_RESULTS.md` указывает, что полный `unittest` не выполнялся, и приводит 176 как «не executed count». Теперь прогон выполнен: 176/176 `OK`. Файлы протокола я не менял.
6. **Артефакт в рабочей копии `wt-v033`.** Запуски Python создали неотслеживаемый `lenovo-m75n-bios-audit/evidence-v0.3/__pycache__/`. Условие остановки «git status --porcelain пуст» проверялось на шаге 1 и выполнялось. Артефакт появился после запуска тестов. Я не удалял каталог, чтобы не менять рабочую копию, и продолжил: `HEAD` не менялся, код не правился. Это отступление от буквы проверки, отмечаю его явно.
7. **Ошибки команд, не повлиявшие на результат.** (а) Скрипт инспекции квитанции упал с `KeyError` при срезе словаря (код 1; повторено корректно). (б) Одна строка оболочки с незакрытой кавычкой не выполнилась (код 2, Python не запускался). Обе записаны в `COMMANDS.md`.
8. **Каталог независимого воспроизведения.** Я выполнил `ls -R` (только имена файлов) и прочитал только два JSON-файла из шага 6. `PROVENANCE.md` и `REPORT.md` не открывал.
9. **Сопоставление позиций A75.** В `official_receipt_A75.json` поля `body_sha256[0]`/`[1]` не содержат метки роли. Я сопоставил их с ролями по порядку (a, b). Для phase A роль определена по SHA-256 ROM. Все шесть значений совпали между источниками, так что этот порядок согласован с phase A, но это вывод, не метка.
10. **Публикация.** Квитанции содержат метаданные (смещения, длины, хеши потоков), но не байты ROM и не пути машины (проверено `grep`). В протоколе (строка 82) сказано, что публичные квитанции могут содержать проприетарные метаданные и требуют проверки перед публикацией. Публикация выполнена по инструкции задачи; при необходимости проверьте до слияния.
11. **Атрибуция коммита.** Системная инструкция запрещает включать идентификатор модели в коммиты и PR. Инструкция о trailer `Co-Authored-By` с именем модели противоречит ей. Я следовал запрету: строка с именем модели в коммит не добавлена. Строка `🤖 Generated with [Claude Code]` добавлена в описание PR.
12. **Формат COMMANDS.md.** Задача требует записывать каждую команду. Однотипные вызовы `python3 -I -c` для чтения JSON записаны отдельными строками таблицы, но несколько проверок сгруппированы в одну строку (строки 19–20, 25–26, 29). Это отступление от формата «одна команда — одна строка».

# Localized offline observation review

The independent report formatter supports English (`en`), Hebrew (`he`), and Ukrainian (`uk`). It takes a saved UTF-8 JSONL file of existing monitor observations and emits a static UTF-8 HTML report. English is the default. Hebrew uses right-to-left page and table layout; Ukrainian uses left-to-right layout. Record numbers are isolated from surrounding bidirectional text.

## Use

For an authorized, already saved local log (do not commit real logs):

```bash
python3 localize_report.py --lang en saved.jsonl > review-en.html
python3 localize_report.py --lang he saved.jsonl > review-he.html
python3 localize_report.py --lang uk saved.jsonl > review-uk.html
```

Open the resulting file locally. The report omits station identifiers, timestamps, raw model output, audio, direction, and other arbitrary log fields. It displays only ordinal record numbers, existing classifications and advisory status. It makes no network requests or device calls, cannot send an advisory, and rejects invalid enum values and malformed/oversized input. An empty file yields an empty table. Limit: 5,000 records of at most 65,536 bytes each. No dependencies beyond Python's standard library are required.

- **עברית:** לפתיחת דוח מקומי בעברית, השתמשו באפשרות `--lang he`. סיווגי המודל אינם מאומתים; נדרשת בדיקה אנושית. אין בדוח קביעה של כיוון או מיקום. הדוח אינו משדר הודעות.
- **Українська:** Для локального звіту українською використовуйте параметр `--lang uk`. Класифікації моделі не підтверджені; потрібна перевірка людиною. Звіт не визначає напрямок або місцеперебування та не надсилає сповіщень.

## Compatibility and review

This is a presentation-only localization pass. Existing ASCII machine labels, JSONL keys, model prompt/parser, advisory wire format, classifier gate and service configuration remain unchanged. No multilingual inference claim is made; the local report translates known values using fixed strings, never a model or an external translation service. The result of a dry run is not a sent notification, and a submitted status is not verified receipt. The translations are initial editorial translations requiring fluent operator review before operational use. Actual font availability varies by client. Do not enable any live operation based on this report.

```bash
python3 -m unittest tests.test_localization -v
```

Tests cover catalog completeness and exact enum parity, Unicode CLI output, language/direction metadata, bidirectional isolation, invalid input, omission of arbitrary content and unsupported locales. They are synthetic offline tests; no model, microphone, radio or receiver is used.

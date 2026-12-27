"""Offline, read-only presentation of saved JSONL observation logs.

No monitor import, devices, network, model, or radio access. Machine values
remain unchanged. The output is a self-contained UTF-8 HTML file.
"""
import argparse
from html import escape
import json
from pathlib import Path
import sys

CATALOG = {
    "en": {
        "title": "Observation review", "note": "Model classifications are unconfirmed. Human review is required. No direction is established by mono audio.",
        "record": "Record", "label": "Classification", "status": "Advisory status",
        "drone": "Drone-like sound", "aircraft": "Aircraft-like sound",
        "vehicle": "Vehicle-like sound", "machinery": "Machinery-like sound",
        "ambient": "Ambient sound", "unknown": "Unknown",
        "unavailable": "Classification unavailable", "stale": "Stale result",
        "none": "No advisory", "dry-run": "Dry run (not sent)",
        "submitted": "Submitted (receipt not confirmed)", "failed": "Submission failed",
    },
    "he": {
        "title": "סקירת תצפיות", "note": "סיווגי המודל אינם מאומתים. נדרשת בדיקה אנושית. הקלטת שמע חד־ערוצית אינה קובעת כיוון.",
        "record": "רשומה", "label": "סיווג", "status": "מצב ההודעה",
        "drone": "צליל דמוי רחפן", "aircraft": "צליל דמוי כלי טיס",
        "vehicle": "צליל דמוי כלי רכב", "machinery": "צליל דמוי מכונות",
        "ambient": "צליל סביבתי", "unknown": "לא ידוע",
        "unavailable": "הסיווג אינו זמין", "stale": "תוצאה לא עדכנית",
        "none": "אין הודעה", "dry-run": "הרצת ניסיון (לא נשלחה הודעה)",
        "submitted": "נמסרה לשידור (הקבלה לא אומתה)", "failed": "מסירת ההודעה לשידור נכשלה",
    },
    "uk": {
        "title": "Огляд спостережень", "note": "Класифікації моделі не підтверджені. Потрібна перевірка людиною. Одноканальний звук не визначає напрямок.",
        "record": "Запис", "label": "Класифікація", "status": "Стан сповіщення",
        "drone": "Звук, схожий на звук дрона", "aircraft": "Звук, схожий на звук літального апарата",
        "vehicle": "Звук, схожий на звук транспортного засобу", "machinery": "Звук, схожий на звук механізмів",
        "ambient": "Навколишні звуки", "unknown": "Невідомо",
        "unavailable": "Класифікація недоступна", "stale": "Застарілий результат",
        "none": "Немає сповіщення", "dry-run": "Пробний запуск (не надіслано)",
        "submitted": "Передано на надсилання (отримання не підтверджено)", "failed": "Не вдалося передати на надсилання",
    },
}
LABELS = frozenset((
    "drone", "aircraft", "vehicle", "machinery", "ambient", "unknown",
    "unavailable", "stale",
))
STATUSES = frozenset(("none", "dry-run", "submitted", "failed"))
MAX_LINE_BYTES = 65536
MAX_RECORDS = 5000


def read_rows(stream):
    """Accept only existing enum values; never render arbitrary log text."""
    rows = []
    while True:
        line = stream.readline(MAX_LINE_BYTES + 1)
        if not line:
            break
        if len(line) > MAX_LINE_BYTES:
            raise ValueError("record exceeds byte limit")
        if len(rows) >= MAX_RECORDS:
            raise ValueError("record count exceeds limit")
        try:
            row = json.loads(line.decode("utf-8"))
        except (ValueError, RecursionError):
            raise ValueError("invalid UTF-8 JSON record") from None
        if not isinstance(row, dict):
            raise ValueError("record must be an object")
        label, status = row.get("label"), row.get("status", "none")
        if (not isinstance(label, str) or label not in LABELS or
                not isinstance(status, str) or status not in STATUSES):
            raise ValueError("invalid classification or advisory status")
        if status != "none" and label != "drone":
            raise ValueError("advisory status inconsistent with classification")
        rows.append((label, status))
    return rows


def render(rows, language="en"):
    if language not in CATALOG:
        raise ValueError("unsupported language")
    c = CATALOG[language]
    direction = "rtl" if language == "he" else "ltr"
    heading = "".join("<th scope=\"col\">" + escape(c[key]) + "</th>"
                      for key in ("record", "label", "status"))
    body = "".join(
        f'<tr><td><bdi dir="ltr">{i}</bdi></td>'
        f'<td>{escape(c[label])}</td><td>{escape(c[status])}</td></tr>'
        for i, (label, status) in enumerate(rows, start=1))
    return (
        f'<!doctype html><html lang="{language}" dir="{direction}"><head>'
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">'
        f'<title>{escape(c["title"])}</title>'
        '<style>body{font:1.1rem system-ui,sans-serif;line-height:1.7;max-width:70rem;margin:2rem auto;padding:0 1rem}table{border-collapse:collapse;width:100%}th,td{border:1px solid #777;padding:.5rem;text-align:start}th{background:#e4e4e4;color:#111}</style>'
        f'</head><body><h1>{escape(c["title"])}</h1><p>{escape(c["note"])}</p>'
        f'<table><thead><tr>{heading}</tr></thead><tbody>{body}</tbody></table></body></html>\n'
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--lang", choices=CATALOG, default="en")
    parser.add_argument("source", type=Path, help="saved UTF-8 JSONL file")
    args = parser.parse_args(argv)
    try:
        with args.source.open("rb") as stream:
            report = render(read_rows(stream), args.lang)
    except (OSError, ValueError):
        parser.exit(2, "Unable to read valid saved observation records.\n")
    sys.stdout.buffer.write(report.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

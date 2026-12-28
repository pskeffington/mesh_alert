"""Offline views of local advisory decisions. No arbitrary log text is displayed."""
from datetime import datetime
from html import escape
import re

from localize_report import CATALOG, LABELS, STATUSES


TEXT = {
    "en": {
        "title": "Advisory review", "unconfirmed": "Unconfirmed",
        "note": "Acknowledging an advisory only records that you saw it. It does not confirm the classification or radio receipt.",
        "pending": "Pending review", "acknowledged": "Acknowledged",
        "dismissed": "Dismissed", "unavailable": "Review unavailable", "expired": "Expired",
        "gap": "Missing data. The observation record has a gap.",
        "uncertain": "No reliable classification is available.",
        "history": "Review history", "actions": "Local commands",
        "invalid": "Invalid review data.", "conflict": "Conflicting records. Check the source.",
        "missing": "Record not found.", "transition": "This action is unavailable in the current state.",
        "storage": "Could not access the local review store.",
        "usage": "Invalid arguments. Check the command and its options.",
        "imported": "New records", "empty": "No records to review.",
    },
    "he": {
        "title": "סקירת הודעות", "unconfirmed": "ללא אימות",
        "note": "סימון הודעה כנקראה מתעד את הקריאה בלבד. הוא אינו מאמת את הסיווג או את קבלת ההודעה ברדיו.",
        "pending": "ממתינה לבדיקה", "acknowledged": "נקראה",
        "dismissed": "נסגרה", "unavailable": "הבדיקה אינה זמינה", "expired": "פג תוקף ההודעה",
        "gap": "חסרים נתונים ברצף התצפיות.",
        "uncertain": "אין סיווג מהימן.",
        "history": "היסטוריית הבדיקה", "actions": "פקודות מקומיות",
        "invalid": "נתוני הבדיקה אינם תקינים.", "conflict": "יש סתירה בין רשומות. יש לבדוק את המקור.",
        "missing": "הרשומה לא נמצאה.", "transition": "הפעולה אינה זמינה במצב הנוכחי.",
        "storage": "לא ניתן לגשת למאגר הבדיקות המקומי.",
        "usage": "הפרמטרים אינם תקינים. יש לבדוק את הפקודה ואת האפשרויות.",
        "imported": "רשומות חדשות", "empty": "אין רשומות לבדיקה.",
    },
    "uk": {
        "title": "Перегляд сповіщень", "unconfirmed": "Не підтверджено",
        "note": "Позначка про прочитання лише фіксує перегляд. Вона не підтверджує класифікацію чи отримання повідомлення по радіо.",
        "pending": "Очікує на перегляд", "acknowledged": "Прочитано",
        "dismissed": "Відхилено", "unavailable": "Перегляд недоступний", "expired": "Строк дії минув",
        "gap": "Бракує даних у послідовності спостережень.",
        "uncertain": "Надійної класифікації немає.",
        "history": "Історія перегляду", "actions": "Локальні команди",
        "invalid": "Некоректні дані перегляду.", "conflict": "Записи суперечать один одному. Перевірте джерело.",
        "missing": "Запис не знайдено.", "transition": "Ця дія недоступна в поточному стані.",
        "storage": "Не вдалося отримати доступ до локального сховища переглядів.",
        "usage": "Некоректні аргументи. Перевірте команду та її параметри.",
        "imported": "Нові записи", "empty": "Немає записів для перегляду.",
    },
}

_STATES = ("pending", "acknowledged", "dismissed", "unavailable", "expired")
_TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


def _validate(row):
    if (not isinstance(row, dict) or not isinstance(row.get("id"), str)
            or not re.fullmatch("[0-9a-f]{24}", row["id"])
            or not isinstance(row.get("label"), str) or row["label"] not in LABELS
            or not isinstance(row.get("status"), str) or row["status"] not in STATUSES
            or not isinstance(row.get("state"), str) or row["state"] not in _STATES
            or row["status"] != "none" and row["label"] != "drone"
            or type(row.get("gap")) is not bool
            or not isinstance(row.get("history"), list)):
        raise ValueError("invalid")
    for item in row["history"]:
        if (not isinstance(item, (tuple, list)) or len(item) != 2
                or item[0] not in ("acknowledged", "dismissed")
                or not isinstance(item[1], str) or not _TIME.fullmatch(item[1])):
            raise ValueError("invalid")
        try:
            datetime.fromisoformat(item[1])
        except ValueError:
            raise ValueError("invalid") from None


_STYLE = """
* {box-sizing:border-box}
body {margin:0;background:#f2f5f6;color:#152c38;font:1rem/1.6 system-ui,sans-serif}
main {max-width:49rem;margin:auto;padding:clamp(1rem,4vw,2rem)}
h1,h2,h3,p,dl,ol,dd {margin:0}
h1 {font-size:clamp(1.65rem,4vw,2.25rem);line-height:1.2;margin-block-end:.55rem}
header {margin-block-end:1.75rem}
article {background:white;border:1px solid #bbcbd2;border-inline-start:5px solid #48707e;
 border-radius:.6rem;margin-block:1rem;padding:clamp(.9rem,3vw,1.45rem);break-inside:avoid}
.pending {border-inline-start-color:#a55800}
h2 {font-size:1.25rem;display:flex;align-items:center;flex-wrap:wrap;gap:.5rem 1rem}
h2 span {font-size:.9rem;border-radius:.3rem;background:#fff0cd;color:#693a00;padding:.1rem .5rem}
dl {display:grid;grid-template-columns:1fr 2fr;gap:.4rem 1rem;margin-block-start:1rem}
dt,h3 {font-weight:650;color:#365260}
h3 {font-size:1rem;border-top:1px solid #d6e0e5;margin-block:.9rem .4rem;padding-block-start:.65rem}
ol {padding-inline-start:1.5rem}
article p {margin-block-start:.6rem;color:#7c4000;font-weight:600}
code,bdi {overflow-wrap:anywhere}
code {display:block;text-align:left;white-space:pre-wrap;padding:.45rem .65rem;
 background:#edf3f5;color:#163c4e;border-radius:.25rem;margin-block-start:.4rem}
@media(max-width:32rem){dl{display:block}dt{margin-block-start:.55rem}}
@media print{body{background:white;color:black}main{max-width:none;padding:0}}
"""


def render(rows, lang, html=False, more=None):
    """Render a snapshot. The caller owns all storage and state transitions."""
    if not isinstance(lang, str) or lang not in TEXT:
        raise ValueError("invalid")
    t, c = TEXT[lang], CATALOG[lang]
    locale = "" if lang == "en" else f"--lang {lang} "
    direction = "rtl" if lang == "he" else "ltr"

    def isolate(value):
        if html:
            return f'<bdi dir="ltr">{escape(value)}</bdi>'
        return f"\u2066{value}\u2069" if direction == "rtl" else value

    if html:
        lines = [
            f'<!doctype html><html lang="{lang}" dir="{direction}"><head>',
            '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
            'style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">',
            f'<title>{t["title"]}</title><style>{_STYLE}</style></head><body><main>',
            f'<header><h1>{t["title"]}</h1><p>{t["note"]}</p></header>',
        ]
    else:
        lines = [t["title"], t["note"]]
    if not rows:
        lines.append(f'<p>{t["empty"]}</p>' if html else t["empty"])
    for row in rows:
        _validate(row)
        state, label, record = row["state"], row["label"], row["id"]
        fields = [(c["record"], isolate(record)), (c["label"], c[label]),
                  (c["status"], c[row["status"]])]
        if html:
            lines.append(f'<article class="{state}"><h2>{t[state]} <span>{t["unconfirmed"]}</span></h2><dl>')
            lines.extend(f"<dt>{key}</dt><dd>{value}</dd>" for key, value in fields)
            lines.append("</dl>")
        else:
            lines.extend(["", f'{t[state]} · {t["unconfirmed"]}'])
            lines.extend(f"{key}  {value}" for key, value in fields)
        uncertain = state in ("expired", "unavailable") or label in ("unknown", "unavailable", "stale")
        for key, show in (("gap", row["gap"]), ("uncertain", uncertain)):
            if show:
                lines.append(f"<p>{t[key]}</p>" if html else t[key])
        if row["history"]:
            lines.append(f'<h3>{t["history"]}</h3><ol>' if html else t["history"])
            for decision, stamp in row["history"]:
                event = f"{t[decision]} · {isolate(stamp)}"
                lines.append(f"<li>{event}</li>" if html else f"  {event}")
            if html:
                lines.append("</ol>")
        if state in ("pending", "acknowledged"):
            lines.append(f'<h3>{t["actions"]}</h3>' if html else t["actions"])
            actions = ("acknowledge", "dismiss") if state == "pending" else ("dismiss",)
            for action in actions:
                command = isolate(f"python review.py {locale}{action} {record}")
                lines.append(f'<code dir="ltr">{command}</code>' if html else command)
        if html:
            lines.append("</article>")
    if more:
        title = {"en": "Next page", "he": "העמוד הבא", "uk": "Наступна сторінка"}[lang]
        if html:
            lines.append(f'<footer>{title}<code dir="ltr">{isolate(more)}</code></footer>')
        else:
            lines.extend([title, isolate(more)])
    if html:
        lines.append("</main></body></html>")
    return "\n".join(lines) + "\n"

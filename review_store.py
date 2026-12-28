"""Offline saved observation projection and transactional human decisions."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat

from localize_report import LABELS, STATUSES, MAX_LINE_BYTES, MAX_RECORDS


class ReviewError(Exception):
    """Only fixed catalog keys pass this boundary."""


def require(condition):
    if not condition:
        raise ReviewError('invalid')


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def reject(_):
    raise ReviewError('invalid')


def timestamp(value, legacy=False):
    suffix = r'(Z|\+00:00)' if legacy else 'Z'
    require(isinstance(value, str) and re.fullmatch(
        r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?' + suffix,
        value))
    return datetime.fromisoformat(value.replace('Z', '+00:00')).isoformat(timespec='microseconds')


def typed_fields(row):
    require(set(row) == {'version', 'station', 'clip', 'processed_at', 'age_ms', 'skipped',
                         'classification', 'advisory', 'direction_observation'})
    require(row['version'] == 'mesh-alert.observation/1')
    c, a, note = row['classification'], row['advisory'], row['direction_observation']
    require(isinstance(c, dict) and set(c) == {'status', 'provider', 'label'})
    require(isinstance(a, dict) and set(a) == {'status'})
    require(isinstance(note, dict))
    if note['status'] == 'unknown':
        require(set(note) == {'status', 'reason'} and note['reason'] in (
            'mono_capture', 'no_observation', 'ambiguous', 'stale', 'unavailable'))
    else:
        require(set(note) == {'status', 'source', 'frame', 'sector', 'observed_at'})
        require(note['status'] == 'operator_reported' and note['source'] == 'human'
                and note['frame'] == 'station_relative'
                and note['sector'] in ('front', 'right', 'rear', 'left'))
        timestamp(note['observed_at'])
    if c['status'] == 'classified':
        label = c['label']
        require(label is not None and label not in ('stale', 'unavailable'))
    else:
        require(c['status'] in ('stale', 'unavailable') and c['label'] is None)
        require(note['status'] == 'unknown')
        label = c['status']
    return timestamp(row['processed_at']), label, a['status'], c['provider']


def project(row):
    """Keep only a pseudonymous identity and fixed display fields."""
    require(isinstance(row, dict))
    station, clip = row['station'], row['clip']
    require(isinstance(station, str) and re.fullmatch('[A-Za-z0-9_-]{1,16}', station))
    require(type(clip) is int and clip >= 1)
    if 'version' in row:
        when, label, status, provider = typed_fields(row)
    else:
        require(not {'classification', 'advisory', 'processed_at'}.intersection(row))
        when = timestamp(row['utc'], legacy=True)
        label = row.get('label', 'unavailable')
        status = row.get('status', 'none')
        provider = row.get('provider', 'input_audio')
    age, skipped = row['age_ms'], row['skipped']
    require(type(age) is int and age >= 0 and type(skipped) is int and 0 <= skipped < clip)
    require(provider in ('input_audio', 'audio_url', 'fft'))
    require(isinstance(label, str) and label in LABELS)
    require(isinstance(status, str) and status in STATUSES)
    require(status == 'none' or (label == 'drone' and clip > 1 and skipped == 0 and age <= 6000))
    require(provider != 'fft' or status in ('none', 'dry-run'))
    if label == 'unavailable':
        initial = 'unavailable'
    elif label == 'stale' or age > 6000:
        initial = 'expired'
    else:
        initial = 'pending'
    key = json.dumps([station, clip, when], separators=(',', ':')).encode('ascii')
    return (hashlib.sha256(key).hexdigest()[:24], label, status, initial, int(skipped > 0))


def read_saved(path):
    # Never consume a pipe, device, or a continuously growing tail.
    handle = os.open(path, os.O_PATH | os.O_NOFOLLOW)
    try:
        info = os.fstat(handle)
        require(stat.S_ISREG(info.st_mode))
        source = open(f'/proc/self/fd/{handle}', 'rb')
    finally:
        os.close(handle)
    with source:
        remaining = info.st_size
        rows = []
        while remaining:
            line = source.readline(min(remaining, MAX_LINE_BYTES + 1))
            require(line and len(line) <= MAX_LINE_BYTES and len(rows) < MAX_RECORDS)
            remaining -= len(line)
            try:
                item = json.loads(line.decode('utf-8'), object_pairs_hook=unique,
                                  parse_constant=reject)
                rows.append(project(item))
            except (TypeError, KeyError, ValueError, RecursionError):
                raise ReviewError('invalid') from None
        require(os.fstat(source.fileno()).st_mtime_ns == info.st_mtime_ns)
        return rows


def connect():
    root = Path.home() / '.local/state/mesh-alert-review'
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = root.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ReviewError('storage')
    path = root / 'review.sqlite3'
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_nlink != 1):
            raise ReviewError('storage')
    finally:
        os.close(fd)
    db = sqlite3.connect(path, timeout=3)
    try:
        db.execute('PRAGMA trusted_schema=OFF')
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript("""
            CREATE TABLE IF NOT EXISTS observations(
                id TEXT PRIMARY KEY, label TEXT NOT NULL, status TEXT NOT NULL,
                initial TEXT NOT NULL, gap INTEGER NOT NULL CHECK(gap IN (0,1)));
            CREATE TABLE IF NOT EXISTS decisions(
                seq INTEGER PRIMARY KEY, id TEXT NOT NULL REFERENCES observations(id),
                action TEXT NOT NULL CHECK(action IN ('acknowledged','dismissed')),
                decided TEXT NOT NULL, UNIQUE(id,action));
        """)
        return db
    except BaseException:
        db.close()
        raise


def ingest(db, records):
    inserted = 0
    with db:
        db.execute('BEGIN IMMEDIATE')
        for record in records:
            old = db.execute('SELECT * FROM observations WHERE id=?', (record[0],)).fetchone()
            if old is None:
                db.execute('INSERT INTO observations VALUES (?,?,?,?,?)', record)
                inserted += 1
            elif old != record:
                raise ReviewError('conflict')
    return inserted


def decide(db, key, action):
    with db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT initial FROM observations WHERE id=?', (key,)).fetchone()
        if row is None:
            raise ReviewError('missing')
        last = db.execute('SELECT action FROM decisions WHERE id=? ORDER BY seq DESC LIMIT 1',
                          (key,)).fetchone()
        state = last[0] if last else row[0]
        if state == action and action in ('acknowledged', 'dismissed'):
            return
        if (state, action) not in (('pending', 'acknowledged'), ('pending', 'dismissed'),
                                   ('acknowledged', 'dismissed')):
            raise ReviewError('transition')
        now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        db.execute('INSERT INTO decisions(id,action,decided) VALUES (?,?,?)', (key, action, now))


def records(db, key=None, state=None, page=1):
    # Page the records first so a page boundary never splits a decision history.
    query = """
        WITH selected AS (
            SELECT rowid AS ordinal, id, label, status, initial, gap FROM observations o
            WHERE (? IS NULL OR id=?) AND
                  (? IS NULL OR COALESCE((SELECT action FROM decisions
                       WHERE id=o.id ORDER BY seq DESC LIMIT 1),initial)=?)
            ORDER BY rowid DESC LIMIT 51 OFFSET ?
        )
        SELECT o.id,label,status,initial,gap,action,decided
        FROM selected o LEFT JOIN decisions d ON o.id=d.id
        ORDER BY o.ordinal DESC, d.seq
    """
    rows = {}
    for rid, label, status, initial, gap, action, when in db.execute(
            query, (key, key, state, state, (page-1)*50)):
        row = rows.setdefault(rid, dict(id=rid, label=label, status=status, state=initial,
                                        gap=bool(gap), history=[]))
        if action is not None:
            row['history'].append((action, when))
            row['state'] = action
    if key is not None and not rows:
        raise ReviewError('missing')
    return list(rows.values())

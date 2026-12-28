"""Replay authorized, labelled local WAV sessions through advisory logic offline."""
import argparse
import hashlib
import http.client
import io
import json
from collections import Counter
from pathlib import Path
import unicodedata
import wave

import lan
from monitor import Gate, LABELS, SIZE, classify, unique_object

CATEGORIES = dict(drone='drone', aircraft='aircraft', traffic='vehicle',
                  machinery='machinery', wind='ambient', animals='ambient',
                  speech='ambient', background='ambient', ordinary='ambient')
SPLITS = ('train', 'validation', 'test')


def audio(root, row):
    path = (root / row['path']).resolve()
    if not path.is_relative_to(root) or not path.is_file() or path.suffix != '.wav':
        raise ValueError('expected local WAV under manifest directory')
    with path.open('rb') as stream:
        raw = stream.read(128 * 1024**2 + 1)
    if len(raw) > 128 * 1024**2 or hashlib.sha256(raw).hexdigest() != row['sha256']:
        raise ValueError('oversized WAV or digest mismatch')
    with wave.open(io.BytesIO(raw), 'rb') as wav:
        if wav.getparams()[:4] != (1, 2, 16000, len(row['labels']) * SIZE // 2):
            raise ValueError('expected one category per three seconds of mono PCM16 at 16 kHz')
        for _ in row['labels']:
            clip = wav.readframes(SIZE // 2)
            if len(clip) != SIZE:
                raise ValueError('truncated audio')
            yield clip


def validate(root, rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError('empty corpus')
    sessions, sources, recordings = set(), {}, set()
    clip_splits = {}
    coverage = {split: Counter() for split in SPLITS}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('expected a session object')
        for field in ('session', 'source', 'license', 'permission', 'path', 'sha256', 'split'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f'missing {field}')
        for field in ('session', 'source'):
            value = row[field]
            if (value != value.strip() or not value.isprintable()
                    or not unicodedata.is_normalized('NFC', value)):
                raise ValueError(f'ambiguous {field} identifier')
        split = row['split']
        if split not in SPLITS or row['session'] in sessions:
            raise ValueError('invalid split or repeated session')
        sessions.add(row['session'])
        if sources.setdefault(row['source'], split) != split:
            raise ValueError('source crosses splits')
        labels = row.get('labels')
        if not isinstance(labels, list) or not labels or any(
                not isinstance(x, str) or x not in CATEGORIES for x in labels):
            raise ValueError('invalid categories')
        coverage[split].update(labels)
        digest = hashlib.sha256()
        for clip in audio(root, row):
            digest.update(clip)
            # Keep only temporary fingerprints. Session hashes miss overlapping crops.
            key = hashlib.sha256(clip).digest()
            if clip_splits.setdefault(key, split) != split:
                raise ValueError('PCM clip crosses splits')
        if digest.digest() in recordings:
            raise ValueError('duplicate PCM session')
        recordings.add(digest.digest())
    return coverage


def ratio(n, d):
    return n / d if d else None


def evaluate(root, rows, predict, binary=False):
    classes = ('drone', 'other') if binary else LABELS[:-1]
    matrix = {key: dict.fromkeys((*classes, 'unknown', 'unavailable'), 0) for key in classes}
    errors = Counter()
    delays = []
    events = false_alerts = 0
    for row in rows:
        gate = Gate()
        onset = None
        for i, (category, pcm) in enumerate(zip(row['labels'], audio(root, row), strict=True), 1):
            truth = CATEGORIES[category]
            try:
                label = predict(pcm)
                if label not in LABELS:
                    raise ValueError('invalid prediction')
            except (OSError, ValueError, LookupError, TypeError, RecursionError, http.client.HTTPException) as exc:
                errors[type(exc).__name__] += 1
                label = 'unavailable'
            if binary:
                truth = 'drone' if truth == 'drone' else 'other'
                prediction = 'other' if label in LABELS[1:-1] else label
            else:
                prediction = label
            matrix[truth][prediction] += 1
            if truth != 'drone':
                onset = None
            elif onset is None:
                events += 1
                onset = (i - 1) * 3
            if gate.update(i, label, 3 * i):
                if truth != 'drone':
                    false_alerts += 1
                elif onset >= 0:
                    delays.append(i * 3 - onset)
                    onset = -1

    totals = Counter()
    report = {}
    for counts in matrix.values():
        totals.update(counts)
    for key, counts in matrix.items():
        tp, support = counts[key], sum(counts.values())
        report[key] = dict(support=support, precision=ratio(tp, totals[key]),
                           recall=ratio(tp, support), f1=ratio(2 * tp, totals[key] + support))
    negatives = totals.total() - report['drone']['support']
    return dict(confusion=matrix, classes=report, clips=totals.total(),
                uncertain=totals['unknown'], unavailable=totals['unavailable'], errors=errors,
                drone_false_positive_rate=ratio(totals['drone'] - matrix['drone']['drone'], negatives),
                false_alerts=false_alerts, false_alerts_per_negative_hour=ratio(1200 * false_alerts, negatives),
                events=events, event_recall=ratio(len(delays), events), first_alert_seconds=delays)


def fft(pcm):
    return classify(pcm, 'rotor.score', 0, 'fft')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--model', action='append', default=[])
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--fft', action='store_true')
    parser.add_argument('--test-sha256', help='unlock independent test with frozen manifest digest')
    lan.add_ai_options(parser)
    args = parser.parse_args()
    try:
        endpoint = lan.endpoint(args)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    raw = args.manifest.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    root = args.manifest.resolve().parent
    rows = json.loads(raw, object_pairs_hook=unique_object)
    coverage = validate(root, rows)
    split = 'validation'
    if args.test_sha256 is not None:
        if args.test_sha256 != digest:
            parser.error('manifest changed')
        if any(set(counts) != set(CATEGORIES) for counts in coverage.values()):
            parser.error('independent evaluation requires full category coverage in all splits')
        split = 'test'
    selected = [row for row in rows if row['split'] == split]
    if not selected or not 1 <= args.port <= 65535:
        parser.error('missing selected split or invalid port')
    results = {}
    for model in args.model:
        results['model/' + model] = evaluate(root, selected, lambda pcm: classify(pcm, model, args.port, endpoint=endpoint))
    if args.fft:
        results['fft'] = evaluate(root, selected, fft, binary=True)
    print(json.dumps(dict(manifest_sha256=digest, coverage=coverage, split=split,
                          model_transport=('lan-tls' if endpoint else 'loopback') if args.model else None,
                          results=results),
                     sort_keys=True, indent=2))
    return int(any(r['unavailable'] for r in results.values()))


if __name__ == '__main__':
    raise SystemExit(main())

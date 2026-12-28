from contextlib import closing
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from review_store import ReviewError, connect, decide, ingest, project, read_saved, records


def legacy(clip=1, **changes):
    return dict(dict(station='DEMO', clip=clip, skipped=0, age_ms=10,
                     utc='2026-01-01T12:00:00+00:00', label='drone',
                     provider='input_audio'), **changes)


def typed():
    return dict(version='mesh-alert.observation/1', station='DEMO', clip=1, skipped=0,
                age_ms=10, processed_at='2026-01-01T12:00:00Z',
                classification=dict(status='classified', label='drone', provider='input_audio'),
                advisory=dict(status='none'),
                direction_observation=dict(status='unknown', reason='mono_capture'))


class Ledger(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.enterContext(patch('pathlib.Path.home', return_value=self.home))
        self.db = self.enterContext(closing(connect()))
        self.first = project(legacy())
        self.key = self.first[0]

    def test_identity_and_restart(self):
        self.assertEqual(self.first, project(typed()))
        self.assertEqual(ingest(self.db, [self.first, self.first]), 1)
        decide(self.db, self.key, 'acknowledged')
        self.db.close()
        with closing(connect()) as db:
            self.assertEqual(ingest(db, [project(typed())]), 0)
            self.assertEqual(records(db)[0]['state'], 'acknowledged')
            decide(db, self.key, 'acknowledged')
            decide(db, self.key, 'dismissed')
            decide(db, self.key, 'dismissed')
            row, = records(db)
            self.assertEqual(row['state'], 'dismissed')
            self.assertEqual([a for a, _ in row['history']], ['acknowledged', 'dismissed'])
            with self.assertRaisesRegex(ReviewError, 'transition'):
                decide(db, self.key, 'acknowledged')

    def test_direct_dismiss_and_no_confirmation(self):
        ingest(self.db, [self.first])
        with self.assertRaisesRegex(ReviewError, 'transition'):
            decide(self.db, self.key, 'confirmed')
        decide(self.db, self.key, 'dismissed')
        self.assertEqual(len(records(self.db)[0]['history']), 1)
        with self.assertRaisesRegex(ReviewError, 'missing'):
            decide(self.db, 'other', 'dismissed')

    def test_conflict_rolls_back_batch(self):
        ingest(self.db, [self.first])
        with self.assertRaisesRegex(ReviewError, 'conflict'):
            ingest(self.db, [project(legacy(2)), project(legacy(label='ambient'))])
        self.assertEqual(len(records(self.db)), 1)

    def test_states_and_boundaries(self):
        cases = [(dict(label='stale'), 'expired'), (dict(age_ms=6001), 'expired'),
                 (dict(age_ms=6000), 'pending'), (dict(label='unknown'), 'pending'),
                 (dict(label='unavailable'), 'unavailable')]
        for index, (changes, expected) in enumerate(cases, 1):
            row = project(legacy(index, **changes))
            ingest(self.db, [row])
            self.assertEqual(records(self.db, row[0])[0]['state'], expected)
            if expected != 'pending':
                for action in ('acknowledged', 'dismissed'):
                    with self.assertRaisesRegex(ReviewError, 'transition'):
                        decide(self.db, row[0], action)
        no_label = legacy()
        del no_label['label']
        self.assertEqual(project(no_label)[3], 'unavailable')

    def test_contract(self):
        for state in ('unavailable', 'stale'):
            item = typed()
            item['classification'].update(status=state, label=None)
            self.assertEqual(project(item)[1], state)
            item['advisory']['status'] = 'submitted'
            with self.assertRaises(ReviewError):
                project(item)
        for row in (legacy(label='unknown', status='submitted'),
                    legacy(status='failed', provider='fft'), legacy(clip=True),
                    legacy(label='other'), legacy(age_ms=-1), legacy(skipped=False),
                    legacy(utc='2026-01-01'), dict(typed(), version='other')):
            with self.assertRaises(ReviewError):
                project(row)

    def test_malformed_saved_data(self):
        path = self.home / 'input'
        for data in (b'\xff', b'[]', b'{', b' '*65537, b'{"clip":1,"clip":2}',
                     b'{"x":NaN}', b'['*3000, b'null'):
            path.write_bytes(json.dumps(legacy()).encode() + b'\n' + data)
            with self.assertRaises(ReviewError):
                read_saved(path)

    def test_inconsistent_observations(self):
        note = dict(status='operator_reported', source='human', frame='station_relative',
                    sector='left', observed_at='2026-01-01T12:00:00Z')
        for state in ('unavailable', 'stale'):
            row = typed()
            row['classification'].update(status=state, label=None)
            row['direction_observation'] = note
            with self.assertRaises(ReviewError):
                project(row)
        for row in (legacy(skipped=1), legacy(status='submitted'),
                    legacy(3, skipped=1, status='dry-run'), legacy(4, age_ms=6001, status='failed')):
            with self.assertRaises(ReviewError):
                project(row)

    def test_saved_files_only(self):
        link = self.home / 'link'
        link.symlink_to(self.home)
        with self.assertRaises(ReviewError):
            read_saved(link)

    def test_privacy_projection(self):
        marker = 'DO_NOT_RETAIN'
        row = legacy(model=marker, alert=marker, credential=marker, audio=marker, station=marker)
        ingest(self.db, [project(row)])
        self.assertNotIn(marker, str(records(self.db)))
        path, = self.home.rglob('*.sqlite3')
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertNotIn(marker.encode(), path.read_bytes())
        path.chmod(0o644)
        with self.assertRaises(ReviewError):
            connect()

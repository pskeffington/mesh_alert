import unittest
from concurrent.futures import ThreadPoolExecutor

from admin_mock import Administration, Rejected, HEALTH_LIMIT, AUDIT_LIMIT, HEALTH_TTL, AUDIT_TTL


class AdministrativeTests(unittest.TestCase):
    def setUp(self):
        self.api, self.tokens = Administration.fixture()

    def call(self, op, role='owner', tenant='alpha', **data):
        return self.api.call(self.tokens[tenant, role], dict(v=1, tenant=tenant, op=op, **data))

    def enroll(self, revision=0, **kw):
        return self.call('enroll', service='svc-1', consent=True, revision=revision, **kw)

    def report(self, revision, value='up', role='operator'):
        return self.call('report', role, service='svc-1', availability=value, revision=revision)

    def test_invalid_credentials(self):
        for value in ('', None, 3, 'x'*43, 'ü'*43):
            with self.assertRaisesRegex(Rejected, 'unauthenticated'):
                self.api.call(value, dict(v=1, tenant='alpha', op='list'))

    def test_isolation_before_lookup(self):
        self.enroll(tenant='beta')
        for op in ('list', 'audit', 'erase', 'enroll', 'delete', 'withdraw', 'report'):
            for target in ('beta', 'absent'):
                with self.assertRaisesRegex(Rejected, 'forbidden'):
                    self.api.call(self.tokens['alpha', 'owner'], dict(v=1, tenant=target, op=op))
        self.assertEqual(self.call('list')['services'], [])
        self.assertEqual(self.call('list', tenant='beta')['revision'], 1)
        self.assertEqual(len(self.call('audit', tenant='beta')['events']), 1)

    def test_permissions(self):
        for role in ('operator', 'reader'):
            for op, data in [('audit', {}), ('enroll', dict(revision=0, consent=True, service='svc-1')),
                             ('erase', dict(revision=0)), ('delete', dict(revision=0, service='svc-1')),
                             ('withdraw', dict(revision=0, service='svc-1'))]:
                with self.assertRaisesRegex(Rejected, 'forbidden'):
                    self.call(op, role, **data)
        self.enroll()
        with self.assertRaisesRegex(Rejected, 'forbidden'):
            self.report(1, role='reader')
        self.assertEqual(self.call('list', 'reader')['services'][0]['availability'], 'unknown')

    def test_malformed(self):
        for value in (None, True, 'UP', 1, {}, ['up'], 'up\n'):
            with self.assertRaisesRegex(Rejected, 'invalid'):
                self.report(0, value)
        for data in [dict(extra='x'), dict(revision=True), dict(revision=-1),
                     dict(service='custom'), dict(revision=2**63), dict(v=True),
                     dict(op='other'), dict(consent='true'), dict(consent=False)]:
            body = dict(v=1, tenant='alpha', op='enroll', consent=True,
                        revision=0, service='svc-1')
            body.update(data)
            with self.assertRaises(Rejected):
                self.api.call(self.tokens['alpha', 'owner'], body)
        self.assertEqual(self.call('audit'), dict(revision=0, events=[]))

    def test_explicit_enrollment_and_withdrawal(self):
        with self.assertRaisesRegex(Rejected, 'not_enrolled'):
            self.report(0)
        self.enroll()
        with self.assertRaisesRegex(Rejected, 'already_enrolled'):
            self.enroll(1)
        self.report(1)
        self.call('withdraw', service='svc-1', revision=2)
        with self.assertRaisesRegex(Rejected, 'not_enrolled'):
            self.report(3)
        self.enroll(3)
        self.assertEqual(self.call('list')['services'][0]['samples'], 0)
        self.assertEqual([e['op'] for e in self.call('audit')['events']],
                         ['enroll', 'report', 'withdraw', 'enroll'])

    def test_duplicate_retry_and_conflicts(self):
        self.assertEqual(self.enroll(), self.enroll())
        self.assertEqual(self.report(1), self.report(1))
        with self.assertRaisesRegex(Rejected, 'conflict'):
            self.report(1, 'down')
        with self.assertRaisesRegex(Rejected, 'conflict'):
            self.report(1, role='owner')
        self.assertEqual(len(self.call('audit')['events']), 2)
        self.assertEqual(self.call('list')['services'][0]['samples'], 1)

    def test_concurrent_retries(self):
        self.enroll()
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(self.report, [1]*12))
        self.assertEqual(results, [{'revision': 2}]*12)
        self.assertEqual(len(self.call('audit')['events']), 2)

    def test_age_limits(self):
        self.enroll()
        self.report(1)
        self.api.advance(HEALTH_TTL - 1)
        self.assertEqual(self.call('list')['services'][0]['samples'], 1)
        self.api.advance(1)
        self.assertEqual(self.call('list')['services'][0]['samples'], 0)
        with self.assertRaisesRegex(Rejected, 'conflict'):
            self.report(1)
        self.assertEqual(len(self.call('audit')['events']), 2)
        self.api.advance(AUDIT_TTL - HEALTH_TTL)
        self.assertEqual(self.call('audit')['events'], [])
        with self.assertRaises(ValueError):
            self.api.advance(-1)

    def test_caps_and_detached_views(self):
        self.enroll()
        for revision in range(1, 51):
            self.report(revision, 'down')
        self.assertEqual(len(self.call('audit')['events']), AUDIT_LIMIT)
        self.assertEqual(self.call('audit')['events'][0]['revision'], 52 - AUDIT_LIMIT)
        self.call('list')['services'][0]['availability'] = 'up'
        self.assertEqual(self.call('list')['services'][0],
                         dict(availability='down', service='svc-1', samples=HEALTH_LIMIT))

    def test_service_delete_and_replay(self):
        self.enroll()
        self.report(1)
        self.call('enroll', revision=2, consent=True, service='svc-2')
        for _ in range(2):
            self.call('delete', revision=3, service='svc-1')
        self.assertNotIn('svc-1', str(self.call('audit')))
        self.assertEqual(self.call('list')['services'][0]['service'], 'svc-2')
        with self.assertRaisesRegex(Rejected, 'conflict'):
            self.enroll()

    def test_delete_after_withdrawal(self):
        self.enroll()
        self.report(1)
        self.call('withdraw', revision=2, service='svc-1')
        for _ in range(2):
            self.assertEqual(self.call('delete', revision=3, service='svc-1'), {'revision': 4})
        self.assertEqual(self.call('list')['services'], [])
        self.assertEqual(self.call('audit')['events'], [
            dict(hour=0, revision=4, account='owner', op='delete', service=None)])

    def test_tenant_erasure(self):
        self.enroll()
        self.enroll(tenant='beta')
        self.assertEqual(self.call('erase', revision=1), {'erased': True})
        for role in ('owner', 'operator', 'reader'):
            with self.assertRaisesRegex(Rejected, 'unauthenticated'):
                self.call('list', role)
        self.assertEqual(self.call('list', tenant='beta')['revision'], 1)


if __name__ == '__main__':
    unittest.main()

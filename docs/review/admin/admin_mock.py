"""In-process administration contract exercise. Synthetic accounts only."""
from collections import deque
from dataclasses import dataclass, field
import hashlib
import secrets
from threading import Lock


HEALTH_TTL = 24
AUDIT_TTL = 72
HEALTH_LIMIT = 12
AUDIT_LIMIT = 32
SERVICES = frozenset(f'svc-{n}' for n in range(1, 9))
WRITE = frozenset({'enroll', 'withdraw', 'delete', 'report', 'erase'})
ACCESS = {
    'owner': WRITE | {'list', 'audit'},
    'operator': {'report', 'list'},
    'reader': {'list'},
}
FIELDS = {
    'enroll': {'service', 'consent'}, 'withdraw': {'service'}, 'delete': {'service'},
    'report': {'service', 'availability'}, 'list': set(), 'audit': set(), 'erase': set(),
}


class Rejected(Exception):
    """Only fixed error codes leave the mock."""


@dataclass
class Tenant:
    revision: int = 0
    services: dict = field(default_factory=dict)
    audit: deque = field(default_factory=lambda: deque(maxlen=AUDIT_LIMIT))
    last: bytes = b""
    retry_until: int = 0


def _digest(token):
    return hashlib.sha256(token.encode('ascii')).digest()


def _check_request(body):
    if type(body) is not dict or not all(type(k) is str for k in body):
        raise Rejected('invalid')
    op = body.get('op')
    if type(op) is not str or op not in FIELDS:
        raise Rejected('invalid')
    keys = {'v', 'tenant', 'op'} | FIELDS[op]
    if op in WRITE:
        keys.add('revision')
        if type(body.get('revision')) is not int or not 0 <= body['revision'] < 2**63:
            raise Rejected('invalid')
    if set(body) != keys or type(body['v']) is not int or body['v'] != 1:
        raise Rejected('invalid')
    if 'service' in body and (type(body['service']) is not str or body['service'] not in SERVICES):
        raise Rejected('invalid')
    if op == 'enroll' and body['consent'] is not True:
        raise Rejected('consent_required')
    if op == 'report' and (type(body['availability']) is not str
                           or body['availability'] not in ('up', 'down', 'unknown')):
        raise Rejected('invalid')
    return op


class Administration:
    """Fixture clock counts simulated hours. No listener, disk or background worker."""

    def __init__(self):
        self._lock = Lock()
        self._hour = 0
        self._accounts = {}
        self._tenants = {}

    @classmethod
    def fixture(cls):
        api = cls()
        tokens = {}
        for tenant in ('alpha', 'beta'):
            api._tenants[tenant] = Tenant()
            for role in ACCESS:
                token = secrets.token_urlsafe(32)
                tokens[tenant, role] = token
                api._accounts[_digest(token)] = (tenant, role)
        return api, tokens

    def advance(self, hours):
        """Harness only. Expiry is driven by this clock, never by request input."""
        if type(hours) is not int or hours < 0:
            raise ValueError('invalid clock step')
        with self._lock:
            self._hour += hours
            for state in self._tenants.values():
                for history in state.services.values():
                    while history and history[0][0] <= self._hour - HEALTH_TTL:
                        history.popleft()
                while state.audit and state.audit[0][0] <= self._hour - AUDIT_TTL:
                    state.audit.popleft()
                if self._hour >= state.retry_until:
                    state.last = b""

    def call(self, token, request):
        if type(token) is not str or len(token) != 43 or not token.isascii():
            raise Rejected('unauthenticated')
        if type(request) is not dict or len(request) > 6:
            raise Rejected('invalid')
        body = request.copy()
        if any(type(k) is not str or type(v) not in (str, bool, int) for k, v in body.items()):
            raise Rejected('invalid')
        with self._lock:
            account = self._accounts.get(_digest(token))
            if account is None:
                raise Rejected('unauthenticated')
            tenant, role = account
            if type(body.get('tenant')) is not str or body['tenant'] != tenant:
                raise Rejected('forbidden')
            op = _check_request(body)
            if op not in ACCESS[role]:
                raise Rejected('forbidden')
            state = self._tenants[tenant]
            if op == 'list':
                return dict(revision=state.revision, services=[
                    dict(service=name, availability=history[-1][1] if history else 'unknown',
                         samples=len(history)) for name, history in sorted(state.services.items())])
            if op == 'audit':
                return dict(revision=state.revision, events=[
                    dict(hour=h, revision=r, account=a, op=o, service=s)
                    for h, r, a, o, s in state.audit])
            return self._write(tenant, role, state, op, body)

    def _write(self, tenant, role, state, op, body):
        # Only the latest successful operation can be replayed. Even a retry
        # beyond this window cannot recreate an entry with a stale revision.
        signature = _digest(repr((role, sorted(body.items()))))
        if signature == state.last:
            return dict(revision=state.revision)
        if body['revision'] != state.revision:
            raise Rejected('conflict')
        if op == 'erase':
            del self._tenants[tenant]
            self._accounts = {k: v for k, v in self._accounts.items() if v[0] != tenant}
            return dict(erased=True)

        name = body['service']
        if op == 'enroll':
            if name in state.services:
                raise Rejected('already_enrolled')
            state.services[name] = deque(maxlen=HEALTH_LIMIT)
        elif name not in state.services and not (
            op == 'delete' and any(e[4] == name for e in state.audit)
        ):
            raise Rejected('not_enrolled')
        elif op == 'report':
            state.services[name].append((self._hour, body['availability']))
        elif op in ('delete', 'withdraw'):
            state.services.pop(name, None)
            if op == 'delete':
                state.audit = deque((e for e in state.audit if e[4] != name), maxlen=AUDIT_LIMIT)
                name = None
        state.revision += 1
        state.audit.append((self._hour, state.revision, role, op, name))
        state.last = signature
        state.retry_until = self._hour + HEALTH_TTL
        return dict(revision=state.revision)


if __name__ == '__main__':
    api, tokens = Administration.fixture()
    owner, operator = tokens['alpha', 'owner'], tokens['alpha', 'operator']
    base = dict(v=1, tenant='alpha')
    api.call(owner, dict(base, op='enroll', revision=0, service='svc-1', consent=True))
    api.call(operator, dict(base, op='report', revision=1, service='svc-1', availability='up'))
    print(api.call(owner, dict(base, op='list')))
    api.advance(HEALTH_TTL)
    print(api.call(owner, dict(base, op='list')))
    print(api.call(owner, dict(base, op='erase', revision=2)))

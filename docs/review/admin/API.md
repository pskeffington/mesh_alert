# M02 mock administration API v1

Run `python -IB docs/review/admin/admin_mock.py` from the repository root. The demo prints synthetic availability before and after expiry, then an erasure receipt. Exiting drops all state. No transport, storage, timer or background task exists.

The trusted harness calls `api, tokens = Administration.fixture()`. Each tenant (alpha or beta) has one account per role. The harness holds all random credentials. Pass only the intended account's token to `api.call(token, request)`. The mock checks the token digest and tenant binding on each call. The harness and Python object internals are trusted. This models authorization within a process and provides no isolation against arbitrary code in that process.

Requests are plain dictionaries with exactly `v` (integer 1), `tenant`, `op` and the fields below. Every write also requires the current tenant `revision` (integer from zero through 2^63 − 1, initially zero). Service identifiers range from `svc-1` through `svc-8`. Values are case-sensitive. No free-form attributes are accepted.

| op | Accounts | Additional fields | Effect or result |
|---|---|---|---|
| list | All | None | revision and services sorted by service, each with service, availability and samples count |
| audit | Owner | None | revision and events oldest first with hour, revision, account (role), op and service |
| enroll | Owner | service, consent | Requires boolean true. Starts empty with unknown availability |
| report | Owner or operator | service, availability | Append up, down or unknown to an enrolled service |
| withdraw | Owner | service | Remove enrollment and history. Audit remains subject to expiry |
| delete | Owner | service | Remove enrollment, history and matching audit entries, including residual entries after withdrawal. Record deletion with null service |
| erase | Owner | None | Remove tenant, accounts, history, retry state and audit. Return `{"erased": true}`. Further calls fail authentication |

Example with a fresh fixture

```python
api.call(tokens['alpha', 'owner'], dict(v=1, tenant='alpha', op='enroll',
                                       revision=0, service='svc-1', consent=True))
```

Calls serialize under one lock. Successful writes except erase return the incremented revision and append one audit entry. For less than 24 simulated hours the most recent successful write by the same account with identical fields can replay its result without mutation. Other stale revisions fail. Read list again before deciding on a new write. Failed calls and reads do not enter the audit.

The trusted harness advances whole hours with `api.advance(hours)`. Each service retains the newest 12 samples younger than 24 hours. Empty history yields unknown. Each tenant retains the newest 32 audit entries younger than 72 hours. The last retry digest expires with the retry window or on replacement. Time does not advance by itself.

`Rejected` carries one code. Handle unauthenticated by stopping, forbidden by checking account scope, invalid by correcting the request, consent_required by obtaining affirmative consent, and already_enrolled, not_enrolled or conflict by reading current state. No automatic retry or action follows. Production identity, credential lifecycle, persistent audit, backups, secure erasure and restart semantics remain outside this fixture.

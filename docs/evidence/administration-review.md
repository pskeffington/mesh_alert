# M03 administration review receipt

Codex coordinated this review on `review/administration-boundaries`. A separate release reviewer prepared the rights inventory and a separate verifier reviewed the mock. The receipt is a documentation-only follow-up to the tested source.

- Clean baseline and verified remote main at inspection were `b63c2b74adadd3ac6753eb61140e255e94e4c549`. A separate full checkout preserved the existing workspace. No remote tags were visible. Historical copies and contracts outside Git remain unverified.
- M00 and M01 review commit was `747094400f30cf21825e6cd86d77b40a0b5c0469`.
- Clean M02 candidate tested for M03 was `f1a66a4aaebd7396e92f23ff79cf4bdc3c941957`.
- Local environment was Linux 7.3.9-zen1-1-zen x86_64, /usr/bin/python 3.14.10 and NumPy 2.5.5. The local NumPy differs from the reviewed pin. The optional client was absent.

## Verification

[GitHub run 52250034499](https://github.com/pskeffington/mesh_alert/actions/runs/52250034499) had the exact baseline head and concluded success. Ubuntu 24.04 job logs showed 42 passed, zero skipped and zero failed on each of Python 3.14 (161578924928, 4.771 s) and 3.11 (161578925451, 4.356 s). Both audit runs reported no known vulnerabilities at execution. These results apply only to the baseline.

| Local command or check | Passed | Skipped | Failed/errors | Exit and observation |
|---|---:|---:|---:|---|
| Baseline `python -m unittest discover -v` | 39 | 3 | 0 | 0, 42 in 8.932 s |
| Candidate `python -m unittest discover -v` | 39 | 3 | 0 | 0, 42 in 7.781 s |
| Candidate `python -IB -m unittest discover -s docs/review/admin -v` | 12 | 0 | 0 | 0, 0.006 s |
| Candidate archive without review directory, `PIP_NO_INDEX=1 python -B -m unittest tests.test_install -v` | 2 | 0 | 0 | 0, 4.418 s, repeated subset |
| `python -IB docs/review/admin/admin_mock.py` | 1 | 0 | 0 | 0, up with one sample, unknown after expiry, erased |

Both local core runs skipped test_official_tcp_signature, test_api_without_connecting and test_official_client_encoded_advisory with “optional client absent”. Core tests include synthetic loopback servers and doubles. The offline installation uses a temporary home and simulated service manager. No hardware validation, live installation, hosted recovery rerun or production service changes occurred locally.

The verifier found that withdrawal previously blocked removal of residual audit entries. The fix allows deletion without renewed consent. An initial regression test passed consent twice and errored during setup. After correcting that fixture the verifier independently reran all 12 tests successfully. Coverage includes role and tenant separation, malformed input, concurrent retries, stale revisions, limits, expiry, withdrawal and deletion. No durability or production security claim follows.

These checks exited zero at the candidate.

```sh
for f in listen.sh watch.sh scripts/*.sh; do bash -n "$f" || exit 1; done
git diff --check b63c2b7 HEAD
git diff --exit-code b63c2b7 HEAD -- . ':(exclude)docs/review'
tmp=$(mktemp -d)
git archive HEAD -- . ':(exclude)docs/review' | tar -x -C "$tmp"
(cd "$tmp" && PIP_NO_INDEX=1 python -B -m unittest tests.test_install -v)
```

A Python standard-library consistency check exited zero for the SPDX JSON. It matched the baseline tree's 52 file names and both digests per blob, recalculated the package verification code, checked unique IDs and relationship endpoints across 41 packages and matched all 16 normalized requirements pins. Formal SPDX schema validation and artifact-level reconciliation remain open.

## Diff and disposition

Reproduce the tested patch with `git diff --binary b63c2b7 f1a66a4`. SHA-256 was `6b2dd345719dc87472142d392c7ed4014d9f982b0235be35246cf5cee281d4ed`. Seven files added below docs/review were README.md, licenses.md, THIRD_PARTY_NOTICES.md, mesh-alert.spdx.json, admin/API.md, admin/admin_mock.py and admin/test_admin.py. The complete branch diff includes this receipt via `git diff b63c2b7...review/administration-boundaries`.

M00 inventory, M01 [boundary proposal](../review/README.md), M02 [mock contract](../review/admin/API.md) and M03 local checks are delivered for review. Distribution remains blocked by [open decisions L03–L06](../review/licenses.md), including GPL analysis, actual package contents, asset permissions and brand clearance. The administration exercise has synthetic credentials, simulated time and volatile state. Production use requires separate design and approval. No release, merge, deployment or filing is authorized by these results.

On 2026-12-28 the owner confirmed sole first-party rights and no external contributors. See L02 for the updated record. This follow-up changes only the review record and leaves the tested code unchanged.

# M4 holdout review

Codex exercised the evaluator from a Git archive of clean main `6b6eea3c091cf87347d7dca895ad3d5c16866a77` with CPython 3.14.10. This review adds only this receipt. It does not change the classifier or evaluator.

**Decision — holdout independence remains unverified.** A successful coverage check alone cannot establish independence. There was no real corpus, ground truth, inference or access to a private test set. All 27 slots were generated constants. Category names exercised the manifest format only. No classification metrics can be inferred.

## Results

`python -B -m unittest tests.test_evaluation tests.test_prepare -v` exited 0 with six passes, zero skips and zero failures in 0.157 seconds. These tests use synthetic data, scripted predictions, mocked classifier calls and local FFmpeg conversion.

The additional probe below exited 0. Initial fixture manifest SHA-256 was `7d8f11a9e3f9e7c58ed8af0799a03afa4e77ccec8e1a9a44cda4bd6e34147d63`.

| Exercise | Observed |
|---|---|
| Validation and digest-selected test with all nine categories per split | Both exited 0 with empty classifier results |
| Append one space after freezing the manifest | Test rejected, exit 2 |
| Blank license or permission, incorrect file hash, reused session, identical source across splits | Rejected individually |
| Same PCM session under a different name | Rejected |
| Source identity changed only by a trailing space | Accepted as a different source |
| One identical three-second clip in otherwise distinct train and test sessions | Accepted, consistent with the documented whole-session check |

## Release gate

Before freezing a real manifest the data steward should map all aliases and derived clips to stable ledger IDs and reject ambiguous IDs or surrounding whitespace. Group related sessions before assigning splits. An independent reviewer should check overlapping time ranges and shared source material, including alternate encodings and crops. Repeated silence alone is insufficient evidence of leakage. Resolve candidates against provenance, quarantine unresolved groups, then regenerate coverage and freeze a new digest. Keep independent annotations and private evidence under separate custody.

Record only aggregate exclusion counts, split durations, missing coverage and the review decision. No release score is justified until permissions, representative environmental coverage, independent labels and comparable model runs are available.

## Reproduction

From the exact source root run this local check. It uses a temporary directory and omits all classifier flags. Exit zero means the probe completed. Review its acceptance decisions separately.

```bash
python -B - <<'PY'
import hashlib, json, subprocess, sys, tempfile, wave
from pathlib import Path
from evaluation import CATEGORIES, SPLITS, SIZE, validate
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    def row(split, slots):
        path = root / (split + '.wav')
        with wave.open(str(path), 'wb') as out:
            out.setparams((1, 2, 16000, 0, 'NONE', ''))
            for slot in slots:
                out.writeframes(bytes([slot, 0]) * (SIZE // 2))
        return dict(session=split, source=split, path=path.name, split=split,
                    permission='generated', license='fixture only',
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    labels=list(CATEGORIES))
    rows = [row(split, range(i, i+9)) for split, i in zip(SPLITS, (1,11,21))]
    manifest = root / 'manifest.json'
    manifest.write_text(json.dumps(rows, sort_keys=True))
    digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
    print('manifest', digest)
    def run(*flags):
        return subprocess.run([sys.executable, '-B', 'evaluation.py', str(manifest), *flags],
                              capture_output=True)
    for flags in [(), ('--test-sha256',digest)]:
        result=run(*flags)
        report=json.loads(result.stdout)
        assert result.returncode==0 and not report['results']
        assert all(len(c)==9 for c in report['coverage'].values())
        print(report['split'], 'coverage only', result.returncode)
    manifest.write_bytes(manifest.read_bytes()+b' ')
    result=run('--test-sha256',digest)
    assert result.returncode==2 and b'manifest changed' in result.stderr
    print('changed manifest rejected')
    def probe(name, candidate):
        try:
            validate(root, [*rows[:2],candidate])
        except ValueError:
            print(name,'rejected')
        else:
            print(name,'accepted')
    for field,value in [('license',''),('permission',''),('sha256','0'*64),
                        ('session','train'),('source','train'),('source','train ')]:
        probe(repr((field,value)),rows[2] | {field:value})
    probe('whole repeat',row('test',range(1,10)))
    probe('one repeated clip',row('test',[1,*range(22,30)]))
PY
```

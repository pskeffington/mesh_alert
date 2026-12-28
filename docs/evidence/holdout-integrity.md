# M4 holdout validation receipt

Codex tested `41292ca8dda72e188b174ab81452096e735ecaab` on review/holdout-integrity based on `57af6521e9583cd0b75e41800b56bfad005d6390`. Changes cover evaluation.py, tests/test_evaluation.py and docs/evaluation.md. This follow-up only records evidence.

The original synthetic probe at [e9484b1](https://github.com/pskeffington/mesh_alert/blob/e9484b1/docs/evidence/holdout-review.md) accepted a source ID with trailing whitespace and one repeated clip inside a different split. Both were rejected on replay with original generated manifest digest `7d8f11a9e3f9e7c58ed8af0799a03afa4e77ccec8e1a9a44cda4bd6e34147d63`. The reviewer also identified last-value-wins JSON parsing. Duplicate source, permission and split fields now fail before evaluation.

On Linux x86_64 with CPython 3.14.10, the first new cases reproduced 16 subtest failures and three errors. Duplicate-key cases separately reproduced three failures. After the fix, the following commands exited 0.

- `python -B -m unittest tests.test_evaluation tests.test_prepare -q` passed 10 synthetic tests.
- `python -B -m unittest discover -v` passed 46 tests with zero skips or errors in 6.601 seconds in the pinned review environment with loopback only.
- `git ls-files -z '*.sh' | xargs -0 -n1 bash -n`, `git diff --check` and `git diff --cached --check` passed.

An independent verifier reran all nine evaluation tests at the tested commit and passed the scoped change. No model or real radio was involved. The evaluator retains one in-memory digest entry per distinct aligned window during validation. It cannot establish independence of shifted, edited or differently encoded recordings. Matching silence can cause conservative rejection.

ADR-P01 P04 applies. All fixtures were generated. Test mocks and synthetic categories establish no ground truth or permission for research on real data. PRV-01 remains open and PRV-02 through PRV-05 were not run. No monitoring or sharing settings changed. M4 remains blocked on authorized independent sessions, label review and qualified model comparison.

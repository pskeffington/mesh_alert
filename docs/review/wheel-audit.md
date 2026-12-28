# M5 wheel verification and offline client tests

Codex prepared this review from `5b6f1c67c0c0a6f892f76b822c78c98ce8b680b9`. The [review requirements](requirements-cp314-linux-x86_64.txt) cover both optional profiles and CI packaging tools for standard CPython 3.14 on glibc Linux x86_64. File SHA-256 is `05e7ac3884eb967767998b48259405ba131758896be9b3922d267d6a79f5cb9f`. This optional review file leaves the standalone install, CI and production dependencies unchanged. It includes the GPL client and confers no distribution permission.

## Archive inspection

The review compared 18 wheels plus the alternate CPython 3.11 NumPy build against PyPI release JSON by exact filename and SHA-256. All 19 matched and none was marked yanked at inspection. Each ZIP had unique member names. All non-directory members matched the outer distribution RECORD inventory. The verifier checked sizes and SHA-256 digests for files other than RECORD itself. An initial check incorrectly counted directory entries and a diagnostic encountered nested vendored RECORD files. The corrected check used only the top-level dist-info RECORD and file members. These checks establish integrity relative to index metadata. They do not establish publisher identity or legal clearance.

The NumPy and pyserial filenames match [run 52375663368](https://github.com/pskeffington/mesh_alert/actions/runs/52375663368) jobs 162002874054 and 162002874425. CI logs did not independently attest their bytes.

- NumPy 2.3.5 CPython 3.11 wheel SHA-256 was `8cba086a43d54ca804ce711b2a940b16e452807acebe7852ff327f1ecd49b0d4`. The CPython 3.14 digest is in the review requirements. Each contained 22 ELF shared objects, including OpenBLAS with LAPACK, libgfortran and libquadmath. Four packaged license files matched across both builds. The dist-info license identifies OpenBLAS BSD-3-Clause, LAPACK BSD-3-Clause-Open-MPI, GCC runtime GPL-3.0-or-later WITH GCC-exception-3.1 and libquadmath LGPL-2.1-or-later. Retain the actual notices and review bundled source, runtime exception and relinking obligations per artifact.
- pyserial 3.5 carried the BSD metadata label and no standalone license, copying or notice file by name. The [upstream v3.5 license](https://github.com/pyserial/pyserial/blob/v3.5/LICENSE.txt) identifies Chris Liechti and three conditions. Its raw SHA-256 was `f91cb9813de6a5b142b8f7f2dede630b5134160aedaeaf55f4d6a7e2593ca3f3`. Include the complete applicable text in any approved bundle.
- The 3.14 profile also contained native shared objects in charset-normalizer (2), dbus-fast (9), protobuf (1) and PyYAML (1). Review linkage, vendored tooling, certificate data and full notices before redistribution. See [L03 and L04](licenses.md). No binary, wheelhouse or distribution package is included.

## Local verification

Clean Git archives, Linux x86_64, Python 3.14.10. A disposable user and network namespace exposed only loopback. Installation from staged wheels, audit and test commands exited zero. The initial environment used the repository version pins plus pip 26.2.2 and setuptools 84.1.0. A second new environment used the hash manifest. The 18 audit records matched byte for byte and pip reported no broken requirements.

| Source | Environment | Passed | Skipped | Failed | Seconds |
|---|---|---:|---:|---:|---:|
| `6b6eea3c091cf87347d7dca895ad3d5c16866a77` | Version pins | 42 | 0 | 0 | 5.149 |
| `3b568aa4184b164e45bc8bda5cb8565e11d73a0e` | Version pins | 70 | 0 | 0 | 10.230 |
| `6b6eea3c091cf87347d7dca895ad3d5c16866a77` | Hash pins | 42 | 0 | 0 | 5.980 |

The previously skipped official TCP signature, API and encoded advisory tests all passed. Tests use doubles and memory-only transport. No physical client, radio, camera or field model was exercised. Paired receipt and reconnect remain open.

## Reproduction

On a disposable host stage the wheelhouse with the following command. Set LOCK to the absolute path of the review requirements and WHEELS to an empty absolute directory. Use the specified interpreter and keep the wheelhouse outside the checkout.

```sh
python3 -m pip download --only-binary=:all: --require-hashes -r "$LOCK" -d "$WHEELS"
```

In a disposable loopback-only namespace, set SOURCE to the absolute path of a clean source archive from the table. Use a fresh directory for the environment. Run the checks from there.

```sh
python3 -m venv locked
p=$PWD/locked/bin/python
"$p" -m pip install --no-index --find-links="$WHEELS" --only-binary=:all: --require-hashes -r "$LOCK"
cd "$SOURCE"
"$p" scripts/audit.py --baseline --radio
"$p" -B -m unittest discover -v
```

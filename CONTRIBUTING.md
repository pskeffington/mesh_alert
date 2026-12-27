# Contributing to Mesh Alert

The project welcomes well-scoped, reproducible contributions to documentation, accessibility, reliability, privacy, secure engineering and the quality of research evidence.

## Before contributing

- Read the [README](README.md), [roadmap](ROADMAP.md), [security policy](SECURITY.md) and [repository engineering instructions](AGENTS.md).
- Keep work focused. Explain the problem, affected files, assumptions and what the change establishes.
- Base work on a known clean revision and avoid unrelated changes. Preserve the MIT license and identify the origin and license of any third-party material.
- Do not include credentials, live station settings, recordings, personal data, model weights or unpublished research. Use generated fixtures. Report suspected security issues privately following SECURITY.md.

## Verification

Run the documented tests in an isolated development environment with the relevant reviewed test dependencies installed.

```sh
git rev-parse HEAD
python3 -m unittest discover -v
for script in *.sh scripts/*.sh; do bash -n "$script"; done
git diff --check
```

Keep all automated tests dry-run, with synthetic inputs and no live devices or transmissions. Report the exact revision, environment, command outcomes, failures and skips. Do not represent synthetic checks as field evidence. Where a test cannot run, state why.

For language changes, maintain consistent meanings across languages, preserve machine contracts and test Unicode directionality and layout. Fluent human review is required before relying on translated wording.

## Review and community conduct

Submit focused changes for review by the maintainer; acceptance and release are distinct decisions. Treat reviewers and other contributors respectfully. Provide evidence, disclose uncertainty, critique work rather than people, and do not share private information or security findings publicly. The project does not accept work that connects unconfirmed observations to automated actions, targeting or tracking.

The maintainer is responsible for approving changes and releases. No response-time or support commitment is implied.

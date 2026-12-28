# Private diagnostics review

Owner Codex. Baseline d66449bc8e05a21032dbc725974ae86335efb5ea on main.
The tested local commit 53c57f502af7aa5feb5127051629183258424d1b and GitHub candidate d4257e7d49134d62870bbb7af06e6842f97ba00f share tree 11b6499ed8ec19bf86f54eec32396b0d0f9003c2. The review branch adds isolated commands, documentation and synthetic tests. The classifier, serial and TCP interfaces, service definitions and dry-run defaults were unchanged.

## Offline checks

* PASS. `python -m unittest discover -v` exited 0. 53 total, 48 passed, zero failures. All eleven new tests passed. Fixtures use generated PCM format information, synthetic SDP and synthetic station replies.
* BLOCKED locally. Five existing tests skipped. Two require loopback sockets (WAV and TLS). Three require the optional Meshtastic package (TCP signature, serial API and in-memory message encoding).
* PASS. `git diff --cached --check` and `bash -n` for each existing shell script exited 0. A local check of additions found no inventory endpoints or literal network addresses.
* Independent review identified inactive and receive-only media handling. The patch rejects both and tests session inheritance and media overrides. It also suppresses CLI argument echoes and distinguishes kernel from daemon status.

## Camera availability

`python camera_check.py --validate` exited 0. `python camera_check.py` exited 1. The execution environment denies network socket creation. Device health and advertised formats cannot be inferred from that restriction.

| Alias | Configuration | Availability | Compatibility |
|---|---|---|---|
| Driveway | PASS | Unavailable | Unknown |
| Deck | PASS | Unavailable | Unknown |
| Front stairs | PASS | Unavailable | Unknown |
| Workshop door | PASS | Unavailable | Unknown |

## Independent infrastructure checks

* `python clock_check.py --validate` exited 0.
* `python clock_check.py` exited 1. Station availability unavailable from this environment, clock unknown. Station NTP support remains unconfirmed.
* `python clock_check.py --host-clock` exited 0. The host kernel reported synchronization. Chrony was unavailable. This says nothing about camera sampling clocks.

No live classification, recording, deployment, service restart or radio connection was performed. No location or timing measurements were retained.

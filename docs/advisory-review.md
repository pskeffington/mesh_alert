# Advisory review

Run `review.py` with Python 3.11+ on Linux with SQLite and procfs. It reads a saved file on explicit import. No server, browser extension, model, device or package download is required. It never opens the monitor, camera registry, station or radio.

## Try the synthetic fixture

Use a temporary home so the demonstration stays out of your own queue. The subshell keeps your usual home setting intact.

```bash
(
  export HOME="$(mktemp -d)"
  umask 077
  python review.py import tests/fixtures/review.jsonl
  python review.py list
  python review.py --lang he list --html > "$HOME/he.html"
  python review.py --lang uk list --html > "$HOME/uk.html"
  python review.py --lang en list --html > "$HOME/en.html"
  printf '%s\n' "$HOME"
)
```

Open a generated file locally. It contains no scripts, forms, remote assets or active buttons. The command lines shown beside a record are suggestions for the terminal. Run them in the same account and with the same HOME used at import. To work with the demonstration after the subshell exits, use `HOME="$DEMO_DIRECTORY" python review.py list` with the printed directory. For real review use a private operator account and your normal HOME.

## Review saved observations

Use a trusted local checkout. Set `SAVED_FILE` to an authorized saved JSONL file outside the checkout. Copy a full record ID from the list into `ID`. Use English (en), Hebrew (he) or Ukrainian (uk) before the command.

```bash
umask 077
python review.py import "$SAVED_FILE"
python review.py --lang en list --state pending
python review.py --lang he show "$ID"
python review.py --lang uk acknowledge "$ID"
python review.py show "$ID"
python review.py dismiss "$ID"
python review.py list --state dismissed --html > "$HOME/review.html"
```

**Acknowledgement means a person read the advisory. Every classification remains unconfirmed.** Dismissal closes review without deciding whether the sound occurred. A prior submission status does not establish delivery. No action sends or replays a message.

Use `list --state` with one machine state below. Results are newest import first, in pages of 50. Follow the next-page command when present. After a decision, regenerate HTML to see the new snapshot. The terminal supports keyboard-only operation. HTML declares document language, isolates IDs, commands and audit times left-to-right, and lays out Hebrew right-to-left. State, missing clips and uncertainty have explicit text labels.

| State | Meaning and allowed actions |
|---|---|
| pending | Fresh saved classification, including an uncertain `unknown` label. Acknowledge or dismiss. |
| acknowledged | Read by the operator. May be dismissed. |
| dismissed | Closed. No further transitions. |
| unavailable | Missing legacy label or explicit unavailability. No decisions allowed. |
| expired | Stale result or recorded processing age above 6,000 ms. No decisions allowed. |

Expiry uses the monitor's recorded freshness cutoff at import. Time spent in storage never changes a record. A classification failure remains unavailable. Exactly 6,000 ms is within the cutoff. A gap means the monitor skipped at least one clip. The human queue includes observations without a radio advisory. Original transport status stays separate. Repeating the current decision is a no-op. An acknowledgement after dismissal fails.

## Identity, privacy and recovery

The importer accepts complete legacy monitor rows with station, clip, UTC, skipped count and processing age, plus the [proposed v1 records](classification-alert-contract.md). Legacy UTC must end in Z or +00:00. The older read-only formatter also accepts abbreviated records that lack a durable identity. Those cannot enter this ledger. Use the original saved observations. Files must be regular, non-symlink UTF-8 JSONL, at most 5,000 records per import and 65,536 bytes per record. Do not use a live journal or pipe.

The first 24 hex digits of SHA-256 over the normalized station, clip and UTC identity give the same pseudonymous key across both input formats. Station names and observation times are discarded after hashing. The digest is linkable and may be guessable. Keep the database and reports private. A matching ID with the same projected fields is ignored. Conflicting projections, duplicate JSON keys, malformed records and inconsistent advisories reject the entire batch. The importer checks single-record consistency. It cannot authenticate observations, reconstruct prior gate decisions or validate operator provenance.

The single-user SQLite ledger lives at `~/.local/state/mesh-alert-review/review.sqlite3` in a mode 0700 directory. The file uses mode 0600. It retains the ID, fixed label and transport enums, initial review state, a gap flag, decision sequence, decision and UTC decision time. No raw log text, source path, credentials, media, location notes or free-form comments are copied. Transactions serialize decisions and commit the audit entry atomically. The latest decision determines the current state. A restart simply reopens the same ledger. History belongs to the local account and is not tamper-evident or attributed to separate authenticated reviewers.

Exit 0 indicates success. Exit 1 indicates a conflict, unknown ID, disallowed transition or store error. Exit 2 indicates usage or input errors. Diagnostics omit filenames and source text. For storage errors, inspect ownership, permissions and free space. Preserve the original store and restore a trusted backup if needed. Never replace it with an untrusted database. Stop an invocation with Ctrl-C. No background worker remains. Retention and backup are operator controlled.

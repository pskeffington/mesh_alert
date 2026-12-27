# Validation

Run from the checkout with the test dependencies installed.

```bash
git rev-parse HEAD
git status --short
python3 -m unittest -v
bash -n watch.sh
systemd-analyze --user verify deploy/systemd/mesh-alert.service
```

The reliability tests use temporary state and a mocked notification socket.
They check restart suppression, dry/live isolation, fail-closed persistence,
health transitions and unit consistency. They cannot validate a running user
manager, an actual microphone or the classifier's accuracy.

## Recovery and 24-hour soak protocol

This is a procedure. Record measured results separately in
`docs/evidence/` against the exact clean commit. Use a dedicated authorized
test host, test microphone and local model, with radio flags absent. Verify
the effective environment locally without exporting secrets. Record model
revision, host, driver, service limits, journal retention and UTC boundaries.

1. Start the service. Check `systemctl --user status mesh-alert.service`,
   `python3 reliability.py` and `journalctl --user -u mesh-alert.service -f`.
   Confirm fresh dry-run decisions. Verify login, reboot and logout continuity
   on a host already configured for lingering.
2. Disconnect and restore the microphone. Record the EOF or watchdog event,
   restart count and time to the next good clip. Stop and restore the
   isolated model server. Verify unavailable or stale labels never trigger
   alerts and that fresh inference resumes. On the isolated host, simulate
   a stall with `systemctl --user kill --kill-whom=all --signal=STOP mesh-alert.service`.
   Confirm watchdog recovery, then test that a restart during a sustained
   dry-run event preserves suppression.
3. After fault injection, run an uninterrupted 24 hours. From a persistent
   shell collect private metadata samples every minute. Use a fresh file
   outside Git and preserve the start and end timestamps.

```bash
umask 077
samples=$(mktemp)
echo "$samples"
end=$((SECONDS + 86400))
while ((SECONDS < end)); do
    date -u +%FT%TZ
    systemctl --user show mesh-alert.service -p ActiveState -p NRestarts \
        -p MemoryCurrent -p MemoryPeak -p EffectiveMemoryMax -p TasksCurrent
    python3 reliability.py || echo 'inspect journal'
    sleep 60
done > "$samples"
date -u +%FT%TZ >> "$samples"
```

4. Reconcile samples with all clip summaries for that interval. Count gaps,
   skipped, unavailable, stale and unknown labels separately. Report uptime,
   memory trend after warmup, peak, task counts, restarts and recovery times.
   Investigate any growth, interruptions or missing evidence. Host journal
   loss, unavailable counters or a shorter run leave the respective checks
   open. Check storage for unexpected audio retention. Publish only redacted
   summaries with command outcomes and artifact digests.

## Disposable systemd integration test

On a GitHub-hosted Ubuntu runner the Python 3.14 job verifies the unit and starts a uniquely named copy under the runner's user manager. The fixture substitutes checkout, state and runtime paths and replaces user settings with dry-run flags. A PATH shim feeds paced FFmpeg generated audio. A loopback HTTP fixture checks nonempty WAV input and returns a fixed label. The job interrupts that server, terminates the test producer and stops the service processes to trigger the actual 30-second watchdog. It checks recovery through health, systemd restart counters and persisted state. No physical microphone, model, serial port or real notification is involved. The test neither enables a service at boot nor uses the operator's configuration.

## Meshtastic message encoding

With the pinned radio profile installed, `python -m unittest tests.test_radio -v` exercises the official client's text, data and packet encoding methods. A memory-only transport captures the serialized ToRadio envelope. The test decodes it and checks the configured channel, destination, application port, acknowledgement flag, exact advisory bytes and suppression across restart. No serial client is constructed. Private channel selection, USB recovery and actual delivery still require [authorized paired testing](hardware.md).

## Private LAN checks

Run `python -m unittest tests.test_network tests.test_lan -v`. The TLS fixture redirects the test socket to its own loopback listener and generates an ephemeral certificate. It checks that the client sends no audio with an incorrect IP identity and that a matching identity permits one synthetic request. A mocked TCP gateway verifies that connection checks never start capture or invoke sendText. Check the real gateway separately with `python monitor.py --tcp <RADIO_IPV4> --check-radio` before any live use. No hardware receipt is established by these tests.

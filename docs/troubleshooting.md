# Troubleshooting

On the capture host run `systemctl --user status mesh-alert.service`, `python3 reliability.py` and `journalctl --user -u mesh-alert.service -n 40`. Redact private addresses and identifiers before sharing output.

* Repeated starts can indicate a missing venv, invalid flags, denied device access, unavailable radio client or malformed state. Stop before repairs and preserve suppression state.
* For stalled capture check FFmpeg device support, the selected user audio session and microphone access after logout. A device can return silence without disconnecting.
* For unavailable labels check the inference port, model alias, input schema and stop reason. In LAN mode repeat [certificate verification](installation.md#private-lan-inference), check both clocks, the certificate expiry, exact IP SAN, CA file permissions, proxy allowlist and firewall. A working loopback runtime on the GPU host does not verify the LAN listener. Never bypass TLS verification or log request bodies.
* For stale or skipped clips compare capture-host end-to-end latency with server latency and CPU offload. Check link loss and proxy errors. Inspect GPU counters on the inference host.
* For failed submissions stop the monitor, close competing clients and repeat [the radio check](configuration.md#meshtastic). Verify the USB path or isolated LAN route, station power, TCP 4403 access and client version. Confirm the private channel separately. Submitted means local API acceptance. Verify receipt separately. Never replay a failed advisory.
* If health is missing, check the user runtime directory and watchdog status. See [architecture](architecture.md) and [rollback](installation.md).

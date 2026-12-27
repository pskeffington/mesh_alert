# Troubleshooting

Run `systemctl --user status mesh-alert.service`, `python3 reliability.py` and `journalctl --user -u mesh-alert.service -n 40`.

* Repeated starts can indicate a missing venv, invalid flags, denied device access, unavailable serial client or malformed state. Stop before repairs and preserve suppression state.
* For stalled capture check FFmpeg device support, the selected user audio session and microphone access after logout. A device can return silence without disconnecting.
* For unavailable labels check the loopback port, model alias, input schema and stop reason. Do not log request bodies. For stale or skipped clips measure server latency and CPU offload.
* For failed submissions check the USB path, competing serial clients, client version and private channel configuration. Submitted means local API acceptance. Verify receipt separately. Never replay a failed advisory.
* If health is missing, check the user runtime directory and watchdog status. See [architecture](architecture.md) and [rollback](installation.md).

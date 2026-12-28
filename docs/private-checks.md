# Private intake and infrastructure health

Run these one-shot diagnostics from the review checkout on the authorized Arch host, using Python 3.11 or newer. No daemon or installation is needed. Keep the microphone monitor and radio out of this workflow. These tools do not change the service, routing, firewall, time or camera settings.

## Operator inventory

Use an owner-only directory `~/.config/mesh-alert` (mode 0700) and a regular, owner-only `private.json` (0600) there. Do not link the file. Protect backups and any original download too. Use a trusted local editor outside the checkout. Do not put values into shell arguments, chat, source control or issue reports. Use only approved, isolated, private LAN devices. The following placeholders are deliberately unusable.

```json
{
  "sources": [
    {"alias": "Driveway", "url": "<PRIVATE_DRIVEWAY_REFERENCE>"},
    {"alias": "Deck", "url": "<PRIVATE_DECK_REFERENCE>"},
    {"alias": "Front stairs", "url": "<PRIVATE_STAIRS_REFERENCE>"},
    {"alias": "Workshop door", "url": "<PRIVATE_WORKSHOP_REFERENCE>"}
  ],
  "gnss_health": {"host": "<PRIVATE_STATION_HOST>"},
  "meshtastic": {"enabled": false}
}
```

Use one reference per alias. The camera checker accepts local RTSP or RTSPS with a literal RFC 1918 host, no URL userinfo or fragments. Prefer RTSPS with a trusted certificate matching the host IP. The checker uses system trust, follows no redirects and never downgrades TLS. Plain RTSP exposes the requested path on the network. Use it only for nonsecret paths on an isolated link. Plaintext query parameters are rejected. Disable request logging on upstream equipment where supported. The checker cannot control remote device logs.

## Camera description

```bash
python3 camera_check.py --validate
python3 camera_check.py --source 'Front stairs'
python3 camera_check.py
```

Validation reads configuration only. A check requests the RTSP description once per selected alias, with an eight-second deadline per source. It never requests media setup or playback. It discards metadata after parsing. There is no audio buffer, transcription, classifier input, event timestamp, automatic action or notification. Press Ctrl-C to stop. No background job remains.

| Result | Meaning |
|---|---|
| configured | Syntax and scope accepted offline |
| compatible-advertised | SDP offers a recognized audio payload |
| no-audio | Media description has no audio section |
| unsupported | Audio is inactive, receive-only or outside the profile |
| invalid-config | Missing or rejected inventory or entry |
| tls-unavailable | TLS failed, check trust and certificate identity |
| unavailable | No usable description, including timeouts, access denial and malformed responses |

The profile recognizes static PCMU and PCMA and selected dynamic payloads for PCMU, PCMA, MPEG4-GENERIC, Opus and L16. Recognition does not prove audio exists, is decodable or is synchronized. An authenticated challenge, a redirect or a different transport may require a dedicated camera-side configuration. Do not bypass authentication or certificate checks.

## Independent clock status

```bash
python3 clock_check.py --validate
python3 clock_check.py
python3 clock_check.py --host-clock
```

The station mode makes one standard NTP client query to the configured station on UDP port 123. Use only if that service is authorized. A matching response reports service availability and a coarse synchronization flag. A missing reply leaves clock health unknown. No assumption is made that a GEOD.NET receiver exposes NTP. A response is unauthenticated and cannot establish GNSS lock, endpoint identity or time accuracy. No coordinates are requested. No offset, raw reply or timestamp is logged.

Host mode does not open the inventory. It checks the local [chrony tracking status](https://chrony-project.org/doc/4.6/chronyc.html) through the Unix control socket. If unavailable it reads the [kernel synchronization flag](https://man7.org/linux/man-pages/man3/ntp_gettime.3.html). The source field distinguishes the two. Neither mode disciplines the clock or sets a time source. A synchronized host does not establish synchronized microphone sampling. These checks cannot substantiate a bearing or location.

Exit 0 indicates successful validation, recognized camera descriptions or a synchronized clock report. Exit 1 means incomplete evidence, 2 indicates invalid arguments and 130 indicates interruption. Keep clock reports separate from audio checks. Never join them into event logs.

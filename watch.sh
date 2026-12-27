#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
case "${CAPTURE_BACKEND:-alsa}" in
    alsa|pulse) ;;
    *) echo "CAPTURE_BACKEND must be alsa or pulse" >&2; exit 2 ;;
esac
ffmpeg -nostdin -filter_threads 1 -loglevel error -f "${CAPTURE_BACKEND:-alsa}" -i "${MIC:-default}" -ac 1 -ar 16000 -f s16le - | python3 monitor.py "$@"

#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
ffmpeg -nostdin -loglevel error -f alsa -i "${MIC:-default}" -ac 1 -ar 16000 -f s16le - | python3 monitor.py "$@"

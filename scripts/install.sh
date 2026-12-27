#!/usr/bin/env bash
# In-place, offline user installation. Activation is a separate operator action.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
[[ $PWD == "$HOME/mesh_alert" ]] || { echo 'Check out into ~/mesh_alert first.' >&2; exit 1; }
python3 -I -c 'import sys; sys.exit(sys.version_info < (3, 11))' || { echo 'Python 3.11+ required' >&2; exit 1; }
devices=$(ffmpeg -hide_banner -devices 2>&1)
grep -Eq '^[[:space:]]*D. alsa ' <<< "$devices" || { echo 'FFmpeg requires ALSA input.' >&2; exit 1; }
unit=$HOME/.config/systemd/user/mesh-alert.service
source_unit=deploy/systemd/mesh-alert.service
if [[ -L $unit ]] || { [[ -e $unit ]] && ! cmp -s "$unit" "$source_unit"; }; then
    echo "Preserve and move existing unit before installing: $unit" >&2
    exit 1
fi
if [[ ! -e .venv ]]; then
    python3 -I -m venv .venv
fi
.venv/bin/python -I -c 'import sys; sys.exit(sys.prefix == sys.base_prefix or sys.version_info < (3, 11))'
.venv/bin/python monitor.py --check-config
if [[ ! -e $unit ]]; then
    install -Dm600 "$source_unit" "$unit"
fi
echo 'Installed. Review ~/.config/mesh-alert.env before starting the service.'

#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
unit=$HOME/.config/systemd/user/mesh-alert.service
[[ -e $unit || -L $unit ]] || exit 0
if [[ -L $unit ]] || ! cmp -s deploy/systemd/mesh-alert.service "$unit"; then
    echo "Refusing to remove a modified unit: $unit" >&2
    exit 1
fi
systemctl --user disable --now mesh-alert.service
rm -- "$unit"
systemctl --user daemon-reload
echo 'Removed service. Checkout, virtual environment, settings and state retained.'

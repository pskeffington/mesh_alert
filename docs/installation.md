# Linux user installation

Use a regular login on Arch or Garuda with the default systemd user paths. The fixed checkout location matches the unit. Select a trusted Git revision before running scripts.

```bash
sudo pacman -S --needed git python ffmpeg alsa-utils
git clone https://github.com/pskeffington/mesh_alert.git ~/mesh_alert
cd ~/mesh_alert
git rev-parse HEAD
bash scripts/install.sh
.venv/bin/python scripts/audit.py
```

The installer checks Python 3.11+, FFmpeg ALSA support and default arguments, creates an isolated venv using bundled ensurepip, and copies the service. It requires no package index, performs no inference and leaves activation to the operator. Use a fresh checkout or inspect any existing .venv first. If your distribution omits ensurepip, install its Python venv support first. The standard-library core needs no third-party Python dependencies.

Start a trusted local audio server using local weights per [model compatibility](model-compatibility.md). Review [configuration](configuration.md), especially any existing ~/.config/mesh-alert.env. Check access with `arecord -L`. The defaults leave radio output disabled.

```bash
systemctl --user daemon-reload
systemctl --user enable --now mesh-alert.service
systemctl --user status mesh-alert.service
journalctl --user -u mesh-alert.service -f
```

The user manager normally runs at login. For unattended boot, arrange lingering with the host administrator and validate device permissions and audio routing after logout. The inference server has its own lifecycle.

## Optional environments

For the legacy baseline and full test suite, run `.venv/bin/python -m pip install -r requirements-baseline.txt`. For authorized serial installations only, run `.venv/bin/python -m pip install -r requirements-radio.txt`. These commands access the configured package index. Alternatively add `--no-index --find-links /path/to/reviewed-wheels`. Run `.venv/bin/python scripts/audit.py --baseline --radio` with flags for installed profiles. Review all licenses, including bundled native libraries. The [official radio package](https://pypi.org/project/meshtastic/2.7.11/) is GPL-3.0-only.

The radio profile pins Linux dependencies observed in CI. Server, OS, drivers and wheel hashes remain separate. To reproduce an accepted optional environment on the same ABI, keep a private wheelhouse outside Git. Use a fresh directory and a vetted installation, substitute the correct profile flags, and save the source SHA and Python version alongside the artifacts.

```bash
dest=$(mktemp -d)
echo "$dest"
git rev-parse HEAD > "$dest/source"
.venv/bin/python -VV > "$dest/python-version"
.venv/bin/python -m pip freeze --all > "$dest/pins.txt"
.venv/bin/python -m pip download --only-binary=:all: -r "$dest/pins.txt" -d "$dest"
(cd "$dest" && sha256sum *.whl pins.txt > SHA256SUMS)
```

Verify the manifest against your trusted copy and run `(cd "$dest" && sha256sum -c SHA256SUMS)` before restoring with `.venv/bin/python -m pip install --no-index --find-links "$dest" -r "$dest/pins.txt"`. Missing wheels block this procedure. Test restoration and audit before use.

## Upgrade, rollback and removal

Use human-approved immutable Git SHAs for deployed versions and annotate approved releases with semantic versions of the form vMAJOR.MINOR.PATCH. Record the last working SHA, environment manifest, server revision and compatible state format. Stop the unit before changing files. Run `bash scripts/remove.sh` from the installed revision to disable and remove its matching unit. Preserve local customizations separately. The script leaves the checkout, virtual environment, settings and persistent state intact.

With a clean tree, run `git fetch origin`, then `git switch --detach <approved-sha>`. Move the old .venv aside and install the selected version following its own instructions. For rollback repeat with the previous SHA and corresponding dependencies. Check state compatibility and suppression before restarting in dry-run mode. Verify service health and review logs before considering live output. No state migration or automatic release is implied.

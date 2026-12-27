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

For separate hosts complete [private LAN setup](#private-lan-inference) before starting the monitor. Start a trusted local audio server using local weights per [model compatibility](model-compatibility.md). Review [configuration](configuration.md), especially any existing ~/.config/mesh-alert.env. Check access with `arecord -L`. The defaults leave radio output disabled.

```bash
systemctl --user daemon-reload
systemctl --user enable --now mesh-alert.service
systemctl --user status mesh-alert.service
journalctl --user -u mesh-alert.service -f
```

The user manager normally runs at login. For unattended boot, arrange lingering with the host administrator and validate device permissions and audio routing after logout. The inference server has its own lifecycle.

## Private LAN inference

Reserve private IPv4 addresses for the capture host and inference host. Keep addresses, certificates and deployment settings outside Git. Replace placeholders before use. This example assumes an operator-managed NGINX instance on the GPU host and an audio server listening only on 127.0.0.1 port 8000 there. No proxy is required when a trusted runtime provides equivalent verified HTTPS on the private interface.

1. Obtain a certificate for the inference host from the operator CA. Include `<AI_IPV4>` as an **IP** SAN. Keep the server private key on the inference host with restricted permissions. Install only the trusted public CA certificate on the capture host as `/etc/mesh-alert/ca.pem`. Verify its fingerprint through an independent trusted channel.
2. Permit inbound TCP 8000 on the private inference interface only from `<CAPTURE_IPV4>`. Deny public access and forwarding. Keep station TCP 4403 separate from inference. Allow it only from the capture host if using a LAN radio.
3. Adapt this example inside the NGINX `http` context. Bind the proxy to the specific LAN interface so the loopback port remains reserved for the runtime. Review inherited settings for body logging, mirroring or caching. See the NGINX [TLS](https://nginx.org/en/docs/http/ngx_http_ssl_module.html), [access](https://nginx.org/en/docs/http/ngx_http_access_module.html) and [proxy](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) directives.

```nginx
server {
    listen <AI_IPV4>:8000 ssl;
    ssl_certificate /etc/mesh-alert/server-chain.pem;
    ssl_certificate_key /etc/mesh-alert/server-key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    access_log off;
    client_max_body_size 256k;

    location = /v1/chat/completions {
        allow <CAPTURE_IPV4>;
        deny all;
        limit_except POST { deny all; }
        proxy_http_version 1.1;
        proxy_request_buffering off;
        proxy_buffering off;
        proxy_cache off;
        proxy_pass http://127.0.0.1:8000;
    }
    location / { return 404; }
}
```

4. Have the host administrator validate the effective configuration with `nginx -t` before an authorized reload. From the capture host check the certificate chain and IP match without sending audio.

```bash
openssl s_client -connect '<AI_IPV4>:8000' -verify_ip '<AI_IPV4>' \
  -CAfile /etc/mesh-alert/ca.pem -verify_return_error -brief </dev/null
```

5. Follow [configuration](configuration.md) and [runtime qualification](model-compatibility.md). Verify a dry run before connecting any radio. On CA rotation install the approved replacement trust bundle, restart the monitor to load it and repeat verification.

## SSH administration

Use an existing restricted SSH login with a verified host key. Connect as the capture service user and run health checks there. Keep the user manager running independently of the SSH session.

```bash
ssh '<OPERATOR>@<CAPTURE_IPV4>' 'cd ~/mesh_alert && .venv/bin/python reliability.py'
ssh '<OPERATOR>@<CAPTURE_IPV4>' 'systemctl --user status mesh-alert.service --no-pager'
```

Use the inference host's own SSH login for model service administration and GPU checks. No web administration port is needed.

## Optional environments

For the legacy baseline and full test suite, run `.venv/bin/python -m pip install -r requirements-baseline.txt`. For authorized USB serial or LAN radio installations, run `.venv/bin/python -m pip install -r requirements-radio.txt`. These commands access the configured package index. Alternatively add `--no-index --find-links /path/to/reviewed-wheels`. Run `.venv/bin/python scripts/audit.py --baseline --radio` with flags for installed profiles. Review all licenses, including bundled native libraries. The [official radio package](https://pypi.org/project/meshtastic/2.7.11/) is GPL-3.0-only.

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

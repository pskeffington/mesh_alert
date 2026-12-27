# Security and privacy

Report suspected vulnerabilities privately to the repository owner via GitHub private vulnerability reporting if enabled. Otherwise request a private contact without disclosing exploit details. Include the tested SHA and a synthetic reproduction. Omit recordings, identifiers, radio keys, credentials and private configuration.

Use an unprivileged dedicated account, trusted device access and a trusted loopback-only server. Keep inference offline. Disable request capture and debug audio logging on that server. Review local journal access and retention. Protect the checkout, virtual environment, configuration and state from other users. The service executes local code and the configuration can enable radio output. Never source untrusted environment files.

Treat sound and model responses as untrusted. Classifications are advisory and require human verification. Never connect alerts to automated responses. Confirm the intended peer or channel, local rules, and authorization before enabling transmissions. Test with dry-run defaults and generated inputs.

Run the offline dependency and license inventory described in [installation](docs/installation.md) on each environment change. Inspect unknown or incompatible licenses before deployment. CI checks published vulnerability records using package names and versions from its own disposable environment. No operator audio, configuration or model input belongs in CI. Keep inference dependencies and model license reviews separate. A clean audit cannot establish hardware reliability, model accuracy or the absence of undisclosed vulnerabilities.

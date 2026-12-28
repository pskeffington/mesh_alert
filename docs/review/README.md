# Administration boundary proposal

The reviewed source is `b63c2b74adadd3ac6753eb61140e255e94e4c549`. This proposal leaves the existing MIT grant and all prior copies intact. The synthetic example remains under the repository license. No commercial terms, account requirement or product integration take effect.

## M00 inventory and branding

The [licensing register and distribution matrix](licenses.md) and [third-party notices](THIRD_PARTY_NOTICES.md) accompany the [SPDX 2.3 source inventory](mesh-alert.spdx.json). The SPDX metadata dedication applies only to the inventory. The core package covers the 52 baseline Git blobs. File hashes are for Git bytes. The verification code hashes the concatenated sorted hexadecimal SHA-1 digests. File-level NOASSERTION leaves provenance open. Package declarations describe upstream signals. Optional relationships cover profile members including transitive pins. External examples are references only. The inventory excludes this later review, unbuilt artifacts, resolved host libraries and CI tool subdependencies. Regenerate for each actual deliverable.

Proposed brand policy for owner and counsel review

- Preserve accurate attribution, copyright and license notices. Permit truthful compatibility descriptions without suggesting endorsement. Ask downstream publishers to distinguish modified builds clearly. This draft adds no conditions to MIT.
- Reserve official badges and claims of endorsement for written approval by the authorized rights holder. Record the artwork, scope, channels, term and contact for correction. No registration or exclusive ownership is asserted.
- Before launch, check conflicting names, artwork rights, domains and relevant classes in each intended territory. Have counsel review local rules, including [US guidance on registration symbols](https://www.uspto.gov/trademarks/basics/what-trademark). No filing is proposed here.

## M01 migration map

| Current path or responsibility | Proposed owner and package | Migration |
|---|---|---|
| Root modules, scripts, configuration and service definitions | Community core maintainers, existing MIT source | Keep paths, commands, formats and optional dependency profiles. No imports, sign-in or license checks from administration. |
| Existing local state | Core operator | Keep in place. No export, conversion, enrollment or backfill. |
| [Synthetic administration example](admin/API.md) | Administration maintainers, prospective independent package | Exercise the in-process contract against invented accounts only. Any future commercial implementation needs a separate rights review, build, identity store and release decision. |
| Release materials | Release engineering and counsel | Keep separate manifests, notices, version histories, tests and rollback artifacts per package. |

Both components depend independently on their own runtimes. The example uses only the Python standard library. Neither imports, invokes, provisions or reads state from the other. No shared database, installer, startup dependency or bridge is proposed. The administration contract version is independent of core releases. Preserve exact v1 shapes for fixes. Give incompatible changes and new fields a new version with parallel fixtures, explicit selection, a documented support window and rollback tests before retirement.

1. Gate the proposal on standalone installation and the isolated tests below. Keep existing installations untouched.
2. Before any extraction, close relevant licensing decisions and approve ownership, threat model, retention, durable deletion and recovery tests. Preserve original history and notices for any copied material.
3. Evaluate a separately versioned candidate offline. Require explicit human authorization for any subsequent distribution or operational adoption. Roll back the exercise by discarding its process and returning to the baseline checkout. No core data migration or service action is needed.

From the repository root run these independent checks.

```sh
python -IB docs/review/admin/admin_mock.py
python -IB -m unittest discover -s docs/review/admin -v
python -m unittest discover -v
```

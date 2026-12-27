"""Check selected direct pins and inventory installed dependency licenses offline."""
import argparse
import importlib.metadata as metadata
import json
from pathlib import Path
import re
import subprocess
import sys


def license_name(info):
    for field in ('License-Expression', 'License'):
        value = (info.get(field) or '').strip()
        if value and value.upper() != 'UNKNOWN':
            return value.splitlines()[0][:200]
    for item in info.get_all('Classifier', []):
        if item.startswith('License :: ') and not item.endswith('Approved'):
            return item.split(' :: ')[-1]
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--radio', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    errors = []
    for profile, enabled in vars(args).items():
        if not enabled:
            continue
        for pin in (root / f'requirements-{profile}.txt').read_text().splitlines():
            if not re.fullmatch(r'[A-Za-z0-9_.-]+==[0-9]+(?:\.[0-9]+)+', pin):
                parser.error(f'invalid pin in {profile}')
            name, expected = pin.split('==')
            try:
                actual = metadata.version(name)
            except metadata.PackageNotFoundError:
                actual = None
            if actual != expected:
                errors.append(f'expected {pin}, found {actual}')
    for package in sorted(metadata.distributions(), key=lambda p: p.name.lower()):
        license_id = license_name(package.metadata)
        if not license_id:
            # Older bundled setuptools can ship only a dist-info LICENSE.
            license_text = (package.read_text('licenses/LICENSE')
                            or package.read_text('LICENSE') or '')
            if ('Permission is hereby granted, free of charge' in license_text
                    and 'THE SOFTWARE IS PROVIDED "AS IS"' in license_text):
                license_id = 'MIT-like (review bundled LICENSE)'
        print(json.dumps(dict(name=package.name, version=package.version, license=license_id)))
        if not license_id:
            errors.append(f'missing license for {package.name}')
    for error in errors:
        print(error, file=sys.stderr)
    check = subprocess.run([sys.executable, '-m', 'pip', 'check'], stdout=sys.stderr)
    return int(bool(errors or check.returncode))


if __name__ == '__main__':
    sys.exit(main())

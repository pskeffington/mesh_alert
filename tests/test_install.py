import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from scripts.audit import license_name
from email.message import Message


ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def test_license_metadata(self):
        info = Message()
        self.assertIsNone(license_name(info))
        info['Classifier'] = 'License :: OSI Approved :: MIT License'
        self.assertEqual(license_name(info), 'MIT License')
        info['License-Expression'] = 'MIT'
        self.assertEqual(license_name(info), 'MIT')

    def test_clean_offline_install_and_guarded_remove(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            repo = home / 'mesh_alert'
            repo.mkdir()
            for file in ROOT.glob('*.py'):
                shutil.copy(file, repo)
            for folder in ('scripts', 'deploy'):
                shutil.copytree(ROOT / folder, repo / folder)
            shutil.copy(ROOT / 'watch.sh', repo)
            for pin in ROOT.glob("requirements-*.txt"):
                shutil.copy(pin, repo)
            unit = home / '.config/systemd/user/mesh-alert.service'
            config = home / '.config/mesh-alert.env'
            config.parent.mkdir()
            config.write_text('MIC=example\n')
            # Never contact a real user bus or radio.
            stub = home / 'systemctl'
            stub.write_text('#!/bin/sh\necho "$@" >> "$HOME/calls"\n')
            stub.chmod(0o700)
            env = dict(HOME=directory, PATH=directory + os.pathsep + os.environ['PATH'],
                       PIP_NO_INDEX='1', PYTHONNOUSERSITE='1')

            def command(*args, status=0):
                run = subprocess.run(args, cwd=repo, env=env, capture_output=True,
                                     text=True, timeout=90)
                self.assertEqual(run.returncode, status, run.stderr + run.stdout)
                return run.stdout

            command('bash', 'scripts/install.sh')
            command('bash', 'scripts/install.sh')
            self.assertFalse((home / 'calls').exists())
            self.assertEqual(unit.read_bytes(), (repo / 'deploy/systemd/mesh-alert.service').read_bytes())
            command('.venv/bin/python', 'scripts/audit.py')
            command('.venv/bin/python', 'scripts/audit.py', '--radio', status=1)
            original = unit.read_bytes()
            unit.write_text('# locally edited')
            command('bash', 'scripts/install.sh', status=1)
            command('bash', 'scripts/remove.sh', status=1)
            self.assertEqual(unit.read_text(), '# locally edited')
            unit.write_bytes(original)
            command('bash', 'scripts/remove.sh')
            self.assertFalse(unit.exists())
            self.assertEqual(config.read_text(), 'MIC=example\n')
            self.assertEqual((home / 'calls').read_text().splitlines(), [
                '--user disable --now mesh-alert.service', '--user daemon-reload'])

"""Prepare a private candidate manifest from an operator-supplied ESC-50 copy."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from evaluation import validate

TAGS = {'dog': 'animals', 'wind': 'wind', 'rain': 'background',
        'washing_machine': 'machinery', 'airplane': 'aircraft',
        'car_horn': 'traffic', 'clock_tick': 'ordinary'}


def prepare(root, output, permission):
    if not permission.strip() or output.resolve().is_relative_to(Path(__file__).resolve().parent):
        raise ValueError('use external storage and specify permission evidence')
    output.mkdir(mode=0o700)
    shutil.copyfile(root / 'LICENSE', output / 'LICENSE')
    rows = []
    with (root / 'meta/esc50.csv').open(newline='') as metadata:
        for record in csv.DictReader(metadata):
            tag = record['category']
            if tag not in TAGS:
                continue
            name = record['filename']
            source = (root / 'audio' / name).resolve()
            fold = int(record['fold'])
            if (not 1 <= fold <= 5 or source.parent != (root / 'audio').resolve()
                    or Path(name).name != name or not name.endswith('.wav')
                    or not record['src_file'].isdigit()):
                raise ValueError('invalid metadata')
            target = output / name
            subprocess.run(['ffmpeg', '-nostdin', '-n', '-loglevel', 'error',
                            '-protocol_whitelist', 'file', '-f', 'wav', '-i', str(source),
                            '-ss', '1', '-t', '3', '-map_metadata', '-1', '-ac', '1',
                            '-ar', '16000', '-c:a', 'pcm_s16le', str(target)], check=True)
            rows.append(dict(session='esc50-' + name, path=name, permission=permission,
                             split=('train', 'train', 'train', 'validation', 'test')[fold-1],
                             source='freesound-' + record['src_file'], category=tag,
                             license='ESC-50 CC BY-NC, see LICENSE for attribution',
                             original_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                             sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                             labels=[TAGS[tag]]))
    validate(output.resolve(), rows)
    (output / 'candidates.json').write_text(json.dumps(rows, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--permission', required=True)
    args = parser.parse_args()
    os.umask(0o077)
    prepare(args.root, args.output, args.permission)

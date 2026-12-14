#!/usr/bin/env python3
"""Puts the launcher's files where installed launchers look for updates:  python3 publish-update.py
Raise "version" in app/package.json first, then commit and push ~/caravan-games-download."""
import hashlib
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, 'app')
OUT = os.path.join(os.path.expanduser('~'), 'caravan-games-download', 'update')

with open(os.path.join(APP, 'package.json')) as f:
    version = json.load(f)['version']
shutil.rmtree(OUT, ignore_errors=True)
files = {}
for root, _, names in os.walk(APP):
    for name in sorted(names):
        if name.startswith('.'):
            continue
        source = os.path.join(root, name)
        short = os.path.relpath(source, APP).replace(os.sep, '/')
        target = os.path.join(OUT, 'files', short)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(source, target)
        with open(source, 'rb') as f:
            files[short] = hashlib.sha256(f.read()).hexdigest()
with open(os.path.join(OUT, 'update.json'), 'w') as f:
    json.dump({'version': version, 'files': files}, f, indent=1)
print(f'Version {version}: {len(files)} files in {OUT}')

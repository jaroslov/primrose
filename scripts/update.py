#!/usr/bin/env python3
"""Refresh the local Primrose site from the working checkout."""
import argparse
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen
from xml.etree.ElementTree import ParseError

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = Path.home() / 'Library/Application Support/Primrose'
SERVICE = f'gui/{os.getuid()}/local.primrose'
HOOKS = ('post-merge', 'post-checkout', 'post-rewrite', 'post-commit')
HOOK = """#!/bin/sh
# Installed by Primrose scripts/update.py.
if test -x ./scripts/update.py; then
    ./scripts/update.py
fi
"""

sys.path.insert(0, str(ROOT))
from publish import publish


def install_hooks():
    hooks = Path(subprocess.check_output(
        ['git', '-C', ROOT, 'rev-parse', '--path-format=absolute', '--git-path', 'hooks'],
        text=True,
    ).strip())
    common_dir = Path(subprocess.check_output(
        ['git', '-C', ROOT, 'rev-parse', '--path-format=absolute', '--git-common-dir'],
        text=True,
    ).strip())
    if hooks.resolve() != (common_dir / 'hooks').resolve():
        raise ValueError(f'Custom Git hooks directory at {hooks}. Add ./scripts/update.py to its refresh hooks.')
    hooks.mkdir(parents=True, exist_ok=True)
    for name in HOOKS:
        path = hooks / name
        if path.exists() and path.read_text() != HOOK:
            raise ValueError(f'Existing Git hook at {path}. Add ./scripts/update.py to that hook.')
    for name in HOOKS:
        path = hooks / name
        if not path.exists():
            path.write_text(HOOK)
            path.chmod(0o755)


def refresh():
    server = RUNTIME / 'server.py'
    if not server.is_file():
        raise ValueError(f'Primrose LaunchAgent installation missing at {RUNTIME}')
    with (RUNTIME / '.update.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        web = RUNTIME / 'web'
        stage = Path(tempfile.mkdtemp(prefix='.web-', dir=RUNTIME))
        pending = stage.with_suffix('.link')
        old = web.resolve()
        try:
            publish(ROOT / 'assets', stage, check=False)
            pending.symlink_to(stage.name, target_is_directory=True)
            if web.is_dir() and not web.is_symlink():
                # Migrate the original installation to an atomic directory pointer.
                old = RUNTIME / '.original-web'
                web.rename(old)
                try:
                    pending.replace(web)
                except OSError:
                    old.rename(web)
                    raise
            else:
                pending.replace(web)
            if old.parent == RUNTIME and (old.name.startswith('.web-') or old.name == '.original-web'):
                shutil.rmtree(old)
        finally:
            pending.unlink(missing_ok=True)
            if web.resolve() != stage:
                shutil.rmtree(stage)
        source = ROOT / 'server.py'
        source_code = source.read_bytes()
        if source_code != server.read_bytes():
            with tempfile.NamedTemporaryFile(dir=RUNTIME, delete=False) as replacement:
                replacement.write(source_code)
            Path(replacement.name).replace(server)
            subprocess.run(['launchctl', 'kickstart', '-k', SERVICE], check=True)
        deadline = time.monotonic() + 10
        while True:
            try:
                with urlopen('http://127.0.0.1:8123/map.html', timeout=2):
                    break
            except OSError:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(0.2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install-hooks', action='store_true',
                        help='also refresh automatically after Git merges, checkouts, rebases and commits')
    args = parser.parse_args()
    try:
        if args.install_hooks:
            install_hooks()
        refresh()
    except (OSError, ValueError, KeyError, ParseError, subprocess.SubprocessError) as error:
        parser.exit(1, f'Primrose update failed: {error}\n')
    print('Updated http://ha-mbp.local/primrose/map.html from the working checkout.')


if __name__ == '__main__':
    main()

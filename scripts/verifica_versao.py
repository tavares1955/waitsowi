#!/usr/bin/env python3
"""Audit Waitsowi sources before tagging; never commit, tag or publish."""
from __future__ import annotations
import argparse
import importlib.metadata
import os
from pathlib import Path
import re
import runpy
import tomllib
import shutil
import subprocess
import sys
import unittest
import warnings
import nova_versao as nv

ROOT = nv.ROOT

class Audit:
    def __init__(self) -> None:
        self.failures = 0
        self.warnings = 0
    def test(self, label, fn):
        try:
            fn()
        except Exception as exc:
            self.failures += 1
            print(f'[FAIL] {label}: {exc}', flush=True)
        else:
            print(f'[PASS] {label}', flush=True)
    def warn(self, message):
        self.warnings += 1
        print(f'[WARN] {message}', flush=True)
    def command(self, label, *args):
        self.test(label, lambda: subprocess.run(args, cwd=ROOT, check=True))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def documents(v):
    for name in ('ARCHITECTURE.md', 'DATA_FORMAT.md', 'PLUGIN_API.md'):
        values = re.findall(r'^\*\*Software version:\*\*[ \t]*([^\s]+)[ \t]*$', nv.read(Path(name)), re.M)
        require(values == [v], f'{name}: expected {v}, found {values}')
    readme = nv.read(Path('README.md'))
    versions = re.findall(r'Waitsowi-(\d+\.\d+\.\d+)-|Package \((\d+\.\d+\.\d+)\)|planned binary release is \*\*(\d+\.\d+\.\d+)\*\*', readme)
    require(all((a or b or c) == v for a,b,c in versions), 'README: stale package example')
    checklist = nv.read(Path('docs/RELEASE_CHECKLIST.md'))
    require(not re.search(r'\b\d+\.\d+\.\d+\b', checklist), 'Checklist contains fixed version')
    require('${VERSION}' in checklist and '${TAG}' in checklist, 'Checklist missing dynamic variables')

def changelog(v, strict):
    text = nv.read(Path('CHANGELOG.md'))
    headings = list(re.finditer(r'^## \[([^\]]+)\].*$', text, re.M))
    releases = [m for m in headings if re.fullmatch(nv.VERSION,m[1])]
    require(bool(releases) and releases[0][1] == v, 'Latest release heading does not match')
    require(len({m[1] for m in releases}) == len(releases), 'Duplicate release headings')
    pos = headings.index(releases[0]); end = headings[pos+1].start() if pos+1 < len(headings) else len(text)
    notes = text[releases[0].end():end].strip()
    require(bool(notes), 'Empty release notes')
    if strict:
        require(not re.search(r'\b(?:TODO|TBD)\b|remain pending', notes, re.I), 'Unfinished release notes; document actual validation results')

def syntax():
    for base in ('src','scripts','tests'):
        for p in (ROOT/base).rglob('*.py'):
            if any(x in p.relative_to(ROOT).parts for x in ('.venv','__pycache__')): continue
            compile(p.read_bytes(), str(p), 'exec')

def required_files():
    for name in ('LICENSE','THIRD_PARTY_LICENSES.txt','waitsowi-release-key.asc','scripts/build-linux.sh','scripts/build-windows.ps1','.github/workflows/ci.yml','.github/workflows/build.yml','.github/workflows/release.yml'):
        p = ROOT/name
        require(p.is_file() and p.stat().st_size > 0, f'Missing or empty: {name}')

def metadata(v):
    """Validate runtime version according to the root project's uv lock source."""
    project = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))
    name = project['project']['name']
    lock = tomllib.loads((ROOT / 'uv.lock').read_text(encoding='utf-8'))
    normalize = lambda value: re.sub(r'[-_.]+', '-', value).lower()
    entries = [p for p in lock['package']
               if normalize(p['name']) == normalize(name)]
    require(len(entries) == 1, f'Expected one lock entry for {name}')
    source = entries[0].get('source', {})
    require(entries[0].get('version') == v, 'Locked project version mismatch')
    virtual = source.get('virtual') == '.'
    require(virtual or source.get('editable') == '.' or source.get('directory') == '.',
            f'Unrecognized root project source in uv.lock: {source}')

    # Execute the actual source version module, not a possibly stale installation.
    source_version = runpy.run_path(str(ROOT / nv.VP)).get('__version__')
    require(source_version == v, f'Application source version mismatch: {source_version!r}')
    print(f'       Application source version: {source_version}', flush=True)

    try:
        installed = importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        if not virtual:
            raise ValueError(f'Package metadata missing for packaged project {name}') from None
        print('       Virtual project: installed package metadata not required.', flush=True)
        return

    require(installed == v, f'Installed package version mismatch: {installed} != {v}')
    if virtual:
        print(f'       Virtual project: optional installed metadata matches {installed}.', flush=True)
    else:
        from waitsowi.version import __version__
        require(__version__ == v, 'Imported application version mismatch')
        print(f'       Packaged project: installed version {installed}.', flush=True)

def git_release(v):
    require(not nv.run('git','status','--porcelain'), 'Worktree must be clean')
    require(nv.run('git','branch','--show-current') == 'main', 'Run release audit on main')
    remote = nv.run('git','ls-remote','--heads','origin','refs/heads/main').split()
    require(bool(remote) and remote[0] == nv.run('git','rev-parse','HEAD'), 'HEAD differs from remote main')
    require(not nv.run('git','tag','--list',f'v{v}'), 'Local tag already exists')
    require(not nv.run('git','ls-remote','--tags','origin',f'refs/tags/v{v}'), 'Remote tag already exists')

def unit_tests(a):
    if not (ROOT/'tests').is_dir():
        a.warn('No tests directory; scientific regression coverage not verified')
        return
    def execute():
        suite = unittest.defaultTestLoader.discover(str(ROOT/'tests'))
        if not suite.countTestCases():
            a.warn('No unittest tests discovered; check whether pytest is required')
            return
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        require(result.wasSuccessful(), 'Unit tests failed')
    a.test('Existing unittest suite', execute)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', action='store_true', help='Require clean main, matching remote, unused tag and finalized notes')
    parser.add_argument('--source-only', action='store_true', help='Skip runtime tests; not valid for release')
    args = parser.parse_args()
    if args.release and args.source_only: parser.error('--release requires runtime checks')
    os.chdir(ROOT)
    a = Audit()
    try: v = nv.check()
    except Exception as exc:
        print(f'[FAIL] Version metadata: {exc}', file=sys.stderr); return 1
    a.test('Documentation versions', lambda: documents(v))
    a.test('Changelog', lambda: changelog(v,args.release))
    a.test('Required distribution files', required_files)
    a.test('Python syntax', syntax)
    a.command('Dependency lock', 'uv','lock','--check')
    a.command('Git unstaged diff', 'git','diff','--check')
    a.command('Git staged diff', 'git','diff','--cached','--check')
    a.command('Git object integrity', 'git','fsck','--full')
    if not args.source_only:
        a.test('Application version and packaging mode', lambda: metadata(v))
        a.command('Installed dependencies', 'uv','pip','check','--python',sys.executable)
        a.command('Application self-test',sys.executable,'src/waitsowi/main.py','--release-self-test')
        unit_tests(a)
    else: a.warn('Runtime checks skipped')
    if args.release:
        a.test('Release Git state and tag availability',lambda: git_release(v))
    else:
        if nv.run('git','status','--porcelain'): a.warn('Worktree contains pending changes')
    a.warn('Manual gates: review licenses, CI and build results for exact commit, scientific/GUI tests, signing configuration, signed artifact checks. Workflow presence is not workflow execution or semantic validation.')
    print(f'\nVersion {v}: {a.failures} failed, {a.warnings} warnings. ' + ('FAILED' if a.failures else 'AUTOMATED CHECKS PASSED; manual gates remain.'))
    return int(bool(a.failures))

if __name__ == '__main__':
    sys.exit(main())

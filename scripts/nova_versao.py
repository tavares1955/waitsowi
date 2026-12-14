#!/usr/bin/env python3
"""Prepare a Waitsowi release; never commit, tag or publish."""
from __future__ import annotations
import argparse
import ast
from datetime import date
import difflib
from pathlib import Path
import re
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
VERSION = r'(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)'
VP = Path('src/waitsowi/version.py')
PP = Path('pyproject.toml')
CP = Path('CITATION.cff')

def run(*args: str) -> str:
    return subprocess.check_output(args, cwd=ROOT, text=True).strip()

def read(path: Path) -> str:
    return (ROOT / path).read_text(encoding='utf-8')

def replace_one(text: str, pattern: str, replacement: str) -> str:
    result, count = re.subn(pattern, lambda m: m.group(1) + replacement + m.group(2), text, flags=re.M)
    if count != 1:
        raise ValueError(f'Expected exactly one match: {pattern}; found {count}')
    return result

def project_version() -> str:
    tree = ast.parse(read(VP))
    values = [ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id == '__version__']
    if len(values) != 1 or not isinstance(values[0], str):
        raise ValueError('Expected annotated __version__ in version.py')
    return values[0]

def check() -> str:
    v = project_version()
    pv = tomllib.loads(read(PP))['project']['version']
    cv = re.findall(r'^version:\s*["\']?([0-9.]+)["\']?\s*$', read(CP), re.M)
    if not re.fullmatch(VERSION, v) or pv != v or cv != [v]:
        raise ValueError(f'Inconsistent versions: application={v}, project={pv}, citation={cv}')
    lock = tomllib.loads(read(Path('uv.lock')))
    name = tomllib.loads(read(PP))['project']['name']
    packages = [p['version'] for p in lock['package'] if p['name'] == name]
    if packages != [v]:
        raise ValueError(f'uv.lock version mismatch: {packages}')
    print(f'Version consistent: {v}')
    return v

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version', nargs='?')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--date', type=date.fromisoformat, help='Actual/planned release date (YYYY-MM-DD); omit to remove stale citation date')
    args = parser.parse_args()
    old = check()
    if args.check:
        if args.version or args.dry_run or args.date: parser.error('--check is standalone')
        return
    new = args.version
    if not new or not re.fullmatch(VERSION, new): parser.error('Supply a stable X.Y.Z version')
    if tuple(map(int,new.split('.'))) <= tuple(map(int,old.split('.'))): parser.error('New version must be greater than current version')
    # Check both local and remote tags; network failure is intentionally fatal.
    if run('git','tag','--list',f'v{new}') or run('git','ls-remote','--tags','origin',f'refs/tags/v{new}'):
        raise ValueError(f'Tag v{new} already exists')
    if run('git','status','--porcelain'):
        raise ValueError('Commit or otherwise preserve existing changes first; a clean worktree is required')
    escaped = re.escape(old)
    edits: dict[Path,str] = {}
    edits[VP] = replace_one(read(VP), rf'^(__version__\s*:\s*str\s*=\s*["\']){escaped}(["\'])$', new)
    # Limit TOML replacement to [project] table, not dependencies or tool settings.
    text = read(PP)
    match = re.search(r'^\[project\]\s*\n.*?(?=^\[|\Z)', text, re.M | re.S)
    if not match: raise ValueError('Missing [project] table')
    block = replace_one(match.group(), rf'^(version\s*=\s*["\']){escaped}(["\'])[ \t]*$', new)
    edits[PP] = text[:match.start()] + block + text[match.end():]
    citation = replace_one(read(CP), rf'^(version:\s*["\']?){escaped}(["\']?)[ \t]*$', new)
    citation = re.sub(r'^date-released:.*\n?', '', citation, flags=re.M)
    if args.date:
        citation = re.sub(r'^(version:.*)$', lambda m: m[0] + '\ndate-released: ' + args.date.isoformat(), citation, count=1, flags=re.M)
    edits[CP] = citation
    for name in ('ARCHITECTURE.md','DATA_FORMAT.md','PLUGIN_API.md'):
        path = Path(name)
        text = read(path)
        text = replace_one(text, rf'^(\*\*Software version:\*\*\s*){escaped}([ \t]*)$', new)
        text = re.sub(r"^(\*\*Software version:\*\*.*?)[ \t]+$", r"\1", text, flags=re.M)
        if name == 'ARCHITECTURE.md': text = text.replace(f'software version ({old})',f'software version ({new})')
        edits[path] = text
    path = Path('README.md')
    text = read(path)
    # Update only current package examples, not historical prose.
    text = text.replace(f'Waitsowi-{old}-',f'Waitsowi-{new}-').replace(f'Package ({old})',f'Package ({new})')
    text = text.replace(f'The first planned binary release is **{old}**.', f'The planned binary release is **{new}**.').replace(f'The planned binary release is **{old}**.',f'The planned binary release is **{new}**.')
    edits[path] = text
    path = Path('docs/RELEASE_CHECKLIST.md')
    edits[path] = re.sub(r'Use this checklist for [0-9.]+ and every subsequent binary release', 'Use this checklist for every binary release', read(path))
    path = Path('THIRD_PARTY_LICENSES.txt')
    text = read(path)
    # Only update explicit Waitsowi version labels, never dependency version numbers.
    edits[path] = re.sub(rf'(Waitsowi(?: version)?\s+){escaped}\b',lambda m:m[1]+new,text,flags=re.I)
    path = Path('CHANGELOG.md')
    text = read(path)
    if re.search(rf'^## \[{re.escape(new)}\]',text,re.M): raise ValueError('Changelog already contains new version')
    m = re.search(r'^## \[',text,re.M)
    if not m: raise ValueError('Cannot locate changelog release headings')
    notes = '### Changed\n\n- TODO: document changes and validation results before tagging.\n\n'
    if old == '0.2.0' and new == '0.2.1':
        notes = '### Added\n\n- Automated Linux AppImage and Windows Inno Setup builds.\n- OpenPGP release signing workflow and SHA-256 checksums.\n- Separate source checks, experimental builds and official release workflows.\n- Version preparation script and release documentation.\n\n### Validation\n\n- Windows GUI validation and final signing checks remain pending; update before publication.\n\n'
    edits[path] = text[:m.start()] + f'## [{new}]' + (f' - {args.date}' if args.date else '') + '\n\n' + notes + text[m.start():]
    edits = {p:t for p,t in edits.items() if t != read(p)}
    for p,t in edits.items():
        print(''.join(difflib.unified_diff(read(p).splitlines(True),t.splitlines(True),fromfile=str(p),tofile=str(p))),end='')
    if args.dry_run:
        print('Dry run: no files written; uv.lock would be regenerated.')
        return
    backups = {p:(ROOT/p).read_bytes() for p in [*edits,Path('uv.lock')]}
    try:
        for p,t in edits.items(): (ROOT/p).write_text(t,encoding='utf-8')
        subprocess.run(['uv','lock'],cwd=ROOT,check=True)
        check()
        subprocess.run(['uv','lock','--check'],cwd=ROOT,check=True)
    except BaseException:
        for p,data in backups.items(): (ROOT/p).write_bytes(data)
        raise
    print('Prepared release. Review git diff, release notes and licenses. No commit or tag created.')

if __name__ == '__main__':
    try: main()
    except (ValueError,OSError,subprocess.CalledProcessError) as exc:
        print(f'ERROR: {exc}',file=sys.stderr)
        sys.exit(1)

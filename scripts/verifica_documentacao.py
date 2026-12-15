#!/usr/bin/env python3
"""Check bilingual Markdown coverage without importing scientific plugins."""
import ast
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1] / 'src/waitsowi'
sys.path.insert(0, str(ROOT))
from help_system import PAGES, read_topic
from i18n import EN


def main() -> int:
    errors = []
    topics = set(PAGES)
    print(f'{"Module/topic":35} PT  EN')
    for p in sorted((ROOT / 'plugins').glob('[!_]*.py')):
        try:
            cls = next(n for n in ast.parse(p.read_text(encoding='utf-8')).body if isinstance(n, ast.ClassDef) and n.name == 'Plugin')
            fields = {n.target.id:n.value for n in cls.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)}
            fields.update({n.targets[0].id:n.value for n in cls.body if isinstance(n, ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0], ast.Name)})
            topic = ast.literal_eval(fields['HELP_ID']) if 'HELP_ID' in fields else 'modulos/'+p.stem
            kind = ast.literal_eval(fields['kind'])
            if kind not in EN: errors.append(f'Missing English label: {kind}')
            if topic in topics: errors.append(f'Duplicate help ID: {topic}')
            topics.add(topic)
        except (ValueError, SyntaxError, StopIteration, KeyError) as exc:
            errors.append(f'{p.name}: {exc}')
    for topic in sorted(topics):
        status = []
        for lang in ('pt','en'):
            try:
                body = read_topic(topic, lang)
                if not body.startswith('# ') or len(body.strip().splitlines()) < 3: raise ValueError('Empty or missing title')
                if topic.startswith('modulos/'):
                    sections = ('Descrição','Entradas e saídas','Configuração','Exemplo') if lang=='pt' else ('Description','Inputs and outputs','Configuration','Example')
                    for section in sections:
                        if f'## {section}\n' not in body: raise ValueError(f'Missing section {section}')
                base = ROOT/'help_docs'/lang/(topic+'.md')
                for link in re.findall(r'\]\(([^)]+)\)',body):
                    dest = link.split('#',1)[0]
                    if dest and not re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:',dest) and not (base.parent/dest).is_file(): raise ValueError(f'Broken link {link}')
                status.append('OK')
            except (OSError, ValueError) as exc:
                status.append('--'); errors.append(f'{lang}/{topic}: {exc}')
        print(f'{topic:35} {status[0]:3} {status[1]}')
    for lang in ('pt','en'):
        existing = {p.relative_to(ROOT/'help_docs'/lang).with_suffix('').as_posix() for p in (ROOT/'help_docs'/lang).rglob('*.md')}
        for extra in sorted(existing-topics): errors.append(f'Orphan page: {lang}/{extra}')
    for error in errors: print('ERROR:', error, file=sys.stderr)
    print(f'{len(topics)} topics; {len(errors)} errors')
    return int(bool(errors))

if __name__ == '__main__': raise SystemExit(main())

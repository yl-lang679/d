"""Собирает автономный index.html из Markdown без сетевых запросов."""
from html import escape
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
template = Path(__file__).with_name('template.html').read_text(encoding='utf-8')
pages = {}
for folder, prefix in [('tickets','p'), ('theory','q')]:
    for src in sorted((root / folder).glob('[0-9][0-9].md')):
        md = src.read_text(encoding='utf-8')
        lines = md.strip().splitlines()
        title = lines[0].split(' · ', 1)[1]
        blocks, code = [], None
        for line in lines[1:]:
            if line.startswith(chr(96) * 3):
                if code is None:
                    code = []
                else:
                    blocks.append(['code', '\n'.join(code)])
                    code = None
                continue
            if code is not None:
                code.append(line)
            elif line:
                for marker, kind in [('## ', 'h2'), ('### ', 'h3'), ('> ', 'check'), ('', 'p')]:
                    if line.startswith(marker):
                        blocks.append([kind, line[len(marker):]])
                        break
        if code is not None:
            raise ValueError('Незакрытый блок ' + str(src))
        pages[prefix + src.stem] = dict(name=title,blocks=blocks)
if len(pages) != 60:
    raise ValueError('Проверь комплект из 30 билетов и 30 ответов')
payload = json.dumps(pages, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
(root / 'index.html').write_text(template.replace('@@DATA@@', payload), encoding='utf-8', newline='\n')
print('Готово. Страниц в справочнике', len(pages))

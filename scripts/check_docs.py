"""Check relative Markdown document links without network access."""
from pathlib import Path
import re
from urllib.parse import unquote

root = Path(__file__).resolve().parents[1]
errors = []
checked = 0
for doc in root.rglob('*.md'):
    if '.git' in doc.parts:
        continue
    for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', doc.read_text(encoding='utf-8')):
        target = target.strip('<>')
        if target.startswith(('http:', 'https:', 'mailto:', '#')):
            continue
        path = unquote(target.split('#', 1)[0])
        checked += 1
        resolved = (doc.parent / path).resolve()
        if not resolved.is_relative_to(root) or not resolved.exists():
            errors.append(f'{doc.relative_to(root)}: missing/outside-root link {target}')
if errors:
    raise SystemExit('\n'.join(errors))
print(f'OK: {checked} local Markdown links resolve.')

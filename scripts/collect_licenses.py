"""Preserve dependency license/notice files, including bundled native libraries."""
import importlib.metadata
import shutil
import sys
from pathlib import Path

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
count = 0
for dist in importlib.metadata.distributions():
    name = dist.metadata['Name'].replace('/', '_').replace('\\', '_')
    for entry in dist.files or []:
        if not entry.name.lower().startswith(('license', 'licence', 'notice', 'copying')):
            continue
        source = Path(dist.locate_file(entry))
        if not source.is_file() or '..' in entry.parts:
            continue
        target = out / name / Path(str(entry))
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        count += 1
for name in ('LICENSE.txt', 'LICENSE'):
    source = Path(sys.base_prefix) / name
    if source.is_file():
        shutil.copyfile(source, out / 'PYTHON-LICENSE.txt')
        count += 1
        break
if count == 0:
    raise RuntimeError('No license files found')
print(f'Preserved {count} license/notice files')

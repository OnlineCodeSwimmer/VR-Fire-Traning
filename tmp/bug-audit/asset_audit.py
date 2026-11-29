from pathlib import Path
from collections import defaultdict
import json
import re

root = Path.cwd()
guid_to_path = {}
for base in [root / 'Assets', root / 'Library/PackageCache']:
    for path in base.rglob('*.meta'):
        match = re.search(r'^guid: ([0-9a-f]{32})$', path.read_text(encoding='utf-8-sig', errors='replace'), re.M)
        if match:
            guid_to_path[match.group(1)] = str(path.relative_to(root))[:-5]

missing = defaultdict(list)
checked = 0
for path in (root / 'Assets').rglob('*'):
    if path.suffix not in {'.unity', '.prefab'}:
        continue
    checked += 1
    for lineno, line in enumerate(path.read_text(encoding='utf-8-sig', errors='replace').splitlines(), 1):
        for guid in re.findall(r'guid: ([0-9a-f]{32})', line):
            if guid.startswith('0000000000000000') or guid in guid_to_path:
                continue
            missing[guid].append(f'{path.relative_to(root)}:{lineno}')

result = {'checked_scene_and_prefab_files': checked, 'missing_guids': dict(missing)}
(root / 'tmp/bug-audit/asset-audit-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))

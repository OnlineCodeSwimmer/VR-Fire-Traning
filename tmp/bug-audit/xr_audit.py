from pathlib import Path
import re
import json

root = Path.cwd()
guids = {}
for base in [root / 'Assets', root / 'Library/PackageCache']:
    for meta in base.rglob('*.meta'):
        match = re.search(r'^guid: ([0-9a-f]{32})$', meta.read_text(encoding='utf-8-sig', errors='replace'), re.M)
        if match:
            guids[match.group(1)] = str(meta.relative_to(root))[:-5]

missing_scripts = []
empty_scripts = []
for asset in (root / 'Assets/XR').rglob('*.asset'):
    content = asset.read_text(encoding='utf-8-sig', errors='replace')
    for match in re.finditer(r'^--- !u!\d+ &(-?\d+)\s*\n(.*?)(?=^--- !u!|\Z)', content, re.M | re.S):
        block = match.group(2)
        empty = re.search(r'^  m_Script: \{fileID: 0\}', block, re.M)
        if empty:
            empty_fields = {}
            for field in ['m_Name', 'm_enabled', 'm_EditorClassIdentifier']:
                value = re.search(r'^  ' + field + r': (.*)$', block, re.M)
                if value:
                    empty_fields[field] = value.group(1)
            empty_scripts.append({'asset': str(asset.relative_to(root)), 'line': content.count('\n', 0, match.start()) + 1, 'fileID': match.group(1), **empty_fields})
        script = re.search(r'^  m_Script: \{fileID: \d+, guid: ([0-9a-f]{32}), type: \d+\}', block, re.M)
        if not script or script.group(1) in guids:
            continue
        fields = {}
        for field in ['m_Name', 'm_enabled', 'm_Enabled', 'featureIdInternal', 'nameUi']:
            value = re.search(r'^  ' + field + r': (.*)$', block, re.M)
            if value:
                fields[field] = value.group(1)
        missing_scripts.append({'asset': str(asset.relative_to(root)), 'line': content.count('\n', 0, match.start()) + 1, 'fileID': match.group(1), 'script_guid': script.group(1), **fields})

build = (root / 'ProjectSettings/EditorBuildSettings.asset').read_text(encoding='utf-8-sig')
config = []
for name, guid in re.findall(r'^    ([\w.]+): \{fileID: -?\d+, guid: ([0-9a-f]{32}), type: \d+\}', build, re.M):
    config.append({'key': name, 'asset': guids.get(guid), 'guid': guid})

openxr_path = root / 'Assets/XR/Settings/Open XR Package Settings.asset'
openxr = openxr_path.read_text(encoding='utf-8-sig')
blocks = dict((m.group(1), m.group(2)) for m in re.finditer(r'^--- !u!\d+ &(-?\d+)\s*\n(.*?)(?=^--- !u!|\Z)', openxr, re.M | re.S))
active_ids = set()
pending = ['11400000']
while pending:
    file_id = pending.pop()
    if file_id in active_ids:
        continue
    active_ids.add(file_id)
    pending.extend(ref for ref in re.findall(r'\{fileID: (-?\d+)\}', blocks.get(file_id, '')) if ref in blocks)
for item in missing_scripts + empty_scripts:
    if Path(item['asset']) == Path('Assets/XR/Settings/Open XR Package Settings.asset'):
        item['referenced_by_current_platform_settings'] = item['fileID'] in active_ids

result = {'missing_xr_scripts': missing_scripts, 'empty_xr_script_references': empty_scripts, 'build_config_assets': config}
(root / 'tmp/bug-audit/xr-audit-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))

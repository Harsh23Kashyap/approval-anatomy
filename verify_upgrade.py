"""Verify worksheet provenance and immutable original evidence."""
import json
from pathlib import Path
from build_upgrade import OUT,ROOT,digest,originals

seals=originals()
manifest=json.loads((OUT/'release-manifest.json').read_text())
assert {str(p.relative_to(OUT)) for p in OUT.rglob('*') if p.is_file()}==set(manifest)|{'release-manifest.json'}
for name,sha in manifest.items():
    assert digest(OUT/name)==sha,name
assert digest(OUT/'cases.json')==digest(ROOT/'website/data.json')
data=json.loads((OUT/'cases.json').read_text())
fixtures={c['id']:c for c in json.loads((ROOT/'results/fixtures.json').read_text())}
rows={(r['case_id'],r['policy']):r for r in json.loads((ROOT/'results/outputs.json').read_text())}
assert len(data['cases'])==120 and len({c['id'] for c in data['cases']})==120
for case in data['cases']:
    original=fixtures[case['id']]
    assert all(case[k]==v for k,v in original.items())
    for policy,row in case['rows'].items():
        assert row==rows[(case['id'],policy)]
for n in ['outputs.json','summary.json','validation.json','fixtures.json','oracle.json']:
    assert digest(OUT/'original/downloads'/n)==digest(ROOT/'results'/n)
assert digest(OUT/'original/app.js')==digest(ROOT/'website/app.js')
print(json.dumps({'pass':True,'original_files_unchanged':len(seals['files']),'runtime_files':len(manifest)+1,'exact_recorded_examples':120,'exact_native_rows':600}))

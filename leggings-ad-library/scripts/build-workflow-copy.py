"""Refresh workflow variations from reviewed Foreplay source copy, never raw sessions."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / 'celeste-ad-library'
sys.path.insert(0, str(SOURCE / 'scripts'))
from copy_variations import workflow_copy, write_if_changed

def build():
    read = lambda p: json.loads(p.read_text(encoding='utf-8'))
    data = workflow_copy(read(ROOT / 'data/workflow.json'), read(SOURCE / 'data/library.json')['ads'],
                         read(SOURCE / 'copy-variations-policy.json'), ROOT)
    write_if_changed(ROOT / 'data/workflow-copy-variations.json', data)
    return data

if __name__ == '__main__':
    data = build()
    print(json.dumps({'renders': len(data['items']), 'variations': sum(len(i['variations']) for i in data['items'].values())}))

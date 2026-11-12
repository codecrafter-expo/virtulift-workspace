from pathlib import Path
import json

base = Path(__file__).resolve().parent
manifest = base / 'images/individual/grey-brown-red-prompts.json'
entries = json.loads(manifest.read_text(encoding='utf-8'))
for entry in entries:
    if entry['slug'] == 'grey':
        entry['status'] = 'source_reused_unchanged'
    elif entry['slug'] == 'light-grey':
        entry['status'] = 'blocked_at_input'
        entry['error'] = 'Image generator safety system rejected input as sexual.'
        entry['request_id'] = 'bfa8ea45-630e-48e1-a7c9-460f7970bc8b'
    else:
        entry['status'] = 'not_attempted_same_reference_blocked'
manifest.write_text(json.dumps(entries, indent=2) + '\n', encoding='utf-8')
print('Recorded source reuse and generator block. No generated files claimed.')

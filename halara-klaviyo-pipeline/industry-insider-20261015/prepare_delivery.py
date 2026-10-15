"""Build a review index and remove expiring signed thumbnail URLs from backups."""
import json
from inventory import ROOT

def main():
    state=json.loads((ROOT/'klaviyo-receipts.json').read_text(encoding='utf-8'))
    es=json.loads((ROOT/'creative-manifest.json').read_text(encoding='utf-8'))
    lines=['# Celeste email rebuild','', '49 saved templates and 9 FINAL draft flows containing 32 messages. Nothing activated or sent.','', '[Open visual review](REVIEW.html) · [Research and QA notes](RESEARCH.md)','', '## FINAL draft flows','', '| Flow | Klaviyo |','|---|---|']
    for f in state['flows'].values():lines.append(f"| {f['name']} | [Open draft](https://www.klaviyo.com/flow/{f['id']}/edit) |")
    lines+=['','## Saved templates','', 'Find these under Content → Templates → Email: saved, searching `II 2026-10`. These are editable HTML templates. Three subject options per email are preserved in creative-manifest.json.','', '| Key | Purpose | Subject | Template ID |','|---|---|---|---|']
    for e in es:lines.append(f"| [{e['key']}]({e['html_file']}) | {e['group']} | {e['subject']} | {state['templates'][e['key']]['id']} |")
    lines+=['','## Superseded drafts','', 'The nine initial drafts lack FINAL in their names. Automatic approval review blocked their archival pending explicit user authorization. Leave them inactive; use the FINAL links above. Original pre-existing live flows are separate and unchanged.','', '| Superseded draft | ID |','|---|---|']
    for f in state.get('superseded_flows',{}).values():lines.append(f"| {f['name']} | {f['id']} |")
    lines+=['','## Before activation','', 'Preview real cart/browse/restock events, confirm WELCOME15 eligibility at checkout, and approve a coordinated replacement of existing flows to avoid duplicate sends. Original live emails still contain the stale FRE100 offer and policy wording identified in RESEARCH.md.','']
    (ROOT/'DELIVERY.md').write_text('\n'.join(lines),encoding='utf-8')
    def clean(v):
        if isinstance(v,dict):return {k:clean(x) for k,x in v.items() if k!='screenshot_url'}
        if isinstance(v,list):return [clean(x) for x in v]
        return v
    for p in (ROOT/'backup').glob('*.json'):
        d=json.loads(p.read_text(encoding='utf-8'));p.write_text(json.dumps(clean(d),ensure_ascii=False,indent=2),encoding='utf-8')
    print('Delivery index built; signed thumbnail metadata removed from backups.')

if __name__=='__main__':main()

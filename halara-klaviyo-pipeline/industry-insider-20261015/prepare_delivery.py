"""Build a review index and remove expiring signed thumbnail URLs from backups."""
import json
from inventory import ROOT

def main():
    state=json.loads((ROOT/'klaviyo-receipts.json').read_text(encoding='utf-8'))
    es=json.loads((ROOT/'creative-manifest.json').read_text(encoding='utf-8'))
    lines=['# Celeste email rebuild','', 'Current review: Welcome Email 4, focused on fit, product details and choosing two pairs with Buy 1, Get 1 Free. [Open full mobile preview](welcome04-review/REVIEW.html). Saved standalone Klaviyo template: TREbDB. Welcome 03 is accepted by the user and saved as the third email, template UG8vLe; [its preview remains available](welcome03-review/REVIEW.html). [Welcome 02 remains available](welcome02-review/REVIEW.html), template X5psa2. Welcome 01 mobile design was positively reviewed by the user; [its preview remains available](welcome01-review/REVIEW.html), template WQ5rri. Nothing activated or sent.', '', 'The earlier bulk package contains 49 saved templates and 9 FINAL draft flows / 32 messages. These remain unapproved earlier designs; the word FINAL in their names does not mean user-approved.','', '[Open visual review](REVIEW.html) · [Research and QA notes](RESEARCH.md)','', '## FINAL draft flows','', '| Flow | Klaviyo |','|---|---|']
    for f in state['flows'].values():lines.append(f"| {f['name']} | [Open draft](https://www.klaviyo.com/flow/{f['id']}/edit) |")
    lines+=['','## Saved templates','', 'Find these under Content → Templates → Email: saved, searching `II 2026-10`. These are editable HTML templates. Three subject options per email are preserved in creative-manifest.json.','', '| Key | Purpose | Subject | Template ID |','|---|---|---|---|']
    for e in es:lines.append(f"| [{e['key']}]({e['html_file']}) | {e['group']} | {e['subject']} | {state['templates'][e['key']]['id']} |")
    lines+=['','## Superseded drafts','', 'The nine initial drafts were archived after explicit user authorization. All nine archived flags were verified, and all nine FINAL draft copies remain unarchived and inactive. Original pre-existing live flows are separate.','', '| Superseded draft | ID |','|---|---|']
    for f in state.get('superseded_flows',{}).values():lines.append(f"| {f['name']} | {f['id']} |")
    lines+=['','## Before activation','', 'Review one email at a time. The current Welcome 01 uses the BOGO landing page and no coupon. Earlier drafts still need individual review and offer alignment. Before any activation, preview real event data, verify offer redemption, and approve coordinated replacement to avoid duplicate sends. Original live emails still contain the stale FRE100 offer and policy wording identified in RESEARCH.md.','']
    (ROOT/'DELIVERY.md').write_text('\n'.join(lines),encoding='utf-8')
    def clean(v):
        if isinstance(v,dict):return {k:clean(x) for k,x in v.items() if k!='screenshot_url'}
        if isinstance(v,list):return [clean(x) for x in v]
        return v
    for p in (ROOT/'backup').glob('*.json'):
        d=json.loads(p.read_text(encoding='utf-8'));p.write_text(json.dumps(clean(d),ensure_ascii=False,indent=2),encoding='utf-8')
    print('Delivery index built; signed thumbnail metadata removed from backups.')

if __name__=='__main__':main()

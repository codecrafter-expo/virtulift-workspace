"""Build an isolated V10 pack-only asset patch. Never touches canonical or remote files."""
import argparse, hashlib, json, re
from pathlib import Path

HERE=Path(__file__).resolve().parent
V10=HERE.parent.parent

def replace_once(body,old,new,label):
    assert body.count(old)==1, f'{label}: expected one source hook, found {body.count(old)}'
    return body.replace(old,new,1)

def validate(config):
    assert config['catalog']['schemaVersion']==1
    assert isinstance(config['catalog']['enabled'],bool)
    assert isinstance(config['catalog']['rows'],list)
    seen=set()
    for preset in config['ui']['presets']:
        assert preset['id'] not in seen
        seen.add(preset['id'])
        assert preset['tier'] in (1,2,3)
        for field in ('supplierColours','storeColours','imageColours','hexes'):
            assert len(preset[field])==preset['tier']*2, (preset['id'],field)
        assert all(re.fullmatch(r'#[0-9a-fA-F]{6}',h) for h in preset['hexes'])
        matched=[r for r in config['catalog']['rows'] if r['presetId']==preset['id'] and r['tier']==preset['tier']]
        assert matched, f"No catalog rows for {preset['id']}"
        for row in matched:
            assert sorted(row['storeColours'])==sorted(preset['storeColours'])
            assert isinstance(row['supplier']['size'],str) and row['supplier']['size']
            assert isinstance(row['supplier']['length'],str) and row['supplier']['length']
        if not preset.get('lengthSelectable',False):
            assert len({r['supplier']['length'] for r in matched})==1, 'Hidden length requires one explicit supplier value'

def build(config_path,source,output):
    source=source.resolve();output=output.resolve()
    assert output!=source and not source.is_relative_to(output), 'Output must be isolated from source'
    assert output.is_relative_to(HERE), 'Build output must stay inside staged-ui'
    config=json.loads(config_path.read_text(encoding='utf-8-sig'));validate(config)
    emitted={}
    def save(name,body):
        p=output/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(body,encoding='utf-8',newline='\n')
        emitted[name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
    assets={
      'assets/clx-v10-presets.js':(HERE/'clx-v10-pack-picker.js').read_text(encoding='utf-8'),
      'assets/clx-v10-pack-picker.css':(HERE/'clx-v10-pack-picker.css').read_text(encoding='utf-8'),
      'assets/clx-v10-pack-cart.js':(HERE/'clx-v10-pack-cart.js').read_text(encoding='utf-8'),
      'assets/clx-v10-pack-data.js':'window.CelesteV10PackConfig = '+json.dumps(config,ensure_ascii=False).replace('<','\\u003c')+';\n'
    }
    resolver=(HERE.parent/'staged/resolve-supplier-pack.mjs').read_text(encoding='utf-8')
    resolver=resolver.replace('export function resolveSupplierPack','function resolveSupplierPack').replace('export const DISABLED_PACK_CATALOG','const DISABLED_PACK_CATALOG')
    assets['assets/clx-v10-pack-resolver.js']='(function(){\n'+resolver+'\nwindow.CelesteV10PackResolver={resolveSupplierPack};\n})();\n'
    body=(source/'assets/clx-v10-offers.js').read_text(encoding='utf-8')
    body=replace_once(body,'mount({root,applyColours,getColours})','mount({root,section,applyColours,getColours})','presets section argument')
    assets['assets/clx-v10-offers.js']=body
    body=(source/'snippets/clx-v10-source-part-2.liquid').read_text(encoding='utf-8')
    start=body.index('    var cartPending = false;')
    end=body.index('    // the variants are parsed by now',start)
    body=body[:start]+(HERE/'clx-v10-pack-cart-entry.js').read_text(encoding='utf-8')+'\n\n'+body[end:]
    body=replace_once(body,'    function choose(role, colour) {','    function choose(role, colour) {\n      if (root.dataset.v10FixedPacks === "1") return;','prevent individual changes')
    body=replace_once(body,"      new MutationObserver(function () {\n        var on = grid.querySelector", "      new MutationObserver(function () {\n        if (root.dataset.v10FixedPacks === '1') return;\n        var on = grid.querySelector",'isolate main hero from pack')
    body=replace_once(body,'colours.forEach(function(colour,i){choose(v10Roles[i],colour);});','colours.forEach(function(colour,i){paint(v10Roles[i],colour);});','pack photo update')
    assets['snippets/clx-v10-source-part-2.liquid']=body
    body=(source/'sections/clx-square-pdp-v10.liquid').read_text(encoding='utf-8')
    old="{{ 'clx-v10-cart.js' | asset_url | script_tag }}"
    new="{{ 'clx-v10-pack-data.js' | asset_url | script_tag }}\n{{ 'clx-v10-pack-resolver.js' | asset_url | script_tag }}\n{{ 'clx-v10-pack-cart.js' | asset_url | script_tag }}\n{{ 'clx-v10-pack-picker.css' | asset_url | stylesheet_tag }}"
    body=replace_once(body,old,new,'cart script')
    assets['sections/clx-square-pdp-v10.liquid']=body
    for name,body in assets.items():save(name,body)
    manifest={'stagedOnly':True,'source':str(source),'configuration':str(config_path.resolve()),'files':emitted,'unchanged':['V7','V8','main product gallery','shared cart','pricing function','canonical V10 source'],'catalogEnabled':config['catalog']['enabled']}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(output),'files':len(emitted),'catalogEnabled':config['catalog']['enabled']}))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--source',type=Path,default=HERE.parent/'live-cart-reference/theme-source')
    parser.add_argument('--output',type=Path,default=HERE/'build')
    args=parser.parse_args();build(args.config,args.source,args.output)

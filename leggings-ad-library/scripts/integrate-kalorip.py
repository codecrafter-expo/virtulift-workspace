"""Add KaloRIP to either the local shell or a preserved production snapshot."""
from pathlib import Path
import argparse,json
ROOT=Path(__file__).resolve().parents[1]
def integrate(root):
    p=root/'index.html';s=p.read_text(encoding='utf-8-sig')
    if 'data-view="kalorip"' not in s:s=s.replace('    </nav>','      <a href="#/kalorip" data-view="kalorip">KaloRIP</a>\n    </nav>')
    if 'href="kalorip.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="kalorip.css?v=20261028">\n</head>')
    if 'src="kalorip.js' not in s:s=s.replace('<script src="app.js','<script src="kalorip.js?v=20261028"></script>\n<script src="app.js')
    p.write_text(s,encoding='utf-8',newline='\n')
    p=root/'app.js';s=p.read_text(encoding='utf-8-sig')
    if 'window.KaloRIP.paint()' not in s:
        marker="  window.__liveActive = state.view === 'livedata';"
        assert s.count(marker)==1,'Render insertion point changed'
        s=s.replace(marker,marker+"\n  if (state.view === 'kalorip') {\n    $('#search').hidden = true;\n    window.KaloRIP.paint();\n    return;\n  }")
        s=s.replace("state.view = ['dashboard',", "state.view = ['kalorip', 'dashboard',")
        s=s.replace("  if (state.view === 'foreplay-static-winners') return;", "  if (state.view === 'kalorip') return;\n  if (state.view === 'foreplay-static-winners') return;")
    p.write_text(s,encoding='utf-8',newline='\n')
    p=root/'vercel.json';v=json.loads(p.read_text(encoding='utf-8-sig'));headers=v.setdefault('headers',[])
    for source,key,value in [('/kalorip/:path*','X-Robots-Tag','noindex, nofollow, noarchive'),('/data/kalorip.json','Cache-Control','no-cache, must-revalidate'),('/kalorip.js','Cache-Control','no-cache, must-revalidate'),('/kalorip.css','Cache-Control','no-cache, must-revalidate')]:
        if not any(h['source']==source for h in headers):headers.append({'source':source,'headers':[{'key':key,'value':value}]})
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8',newline='\n')
    p=root/'.vercelignore';s=p.read_text(encoding='utf-8-sig')
    for ignored in ['/.kalorip-build/','/kalorip/video/07_7574625623411264798_quality_v1.mp4']:
        if ignored not in s:s=s.rstrip()+'\n'+ignored+'\n'
    p.write_text(s,encoding='utf-8',newline='\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);a=p.parse_args();integrate(a.root.resolve())

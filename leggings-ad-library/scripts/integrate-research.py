"""Apply the additive Research tab to a local or staged ad-library shell."""
from pathlib import Path
import argparse,json,re
ROOT=Path(__file__).resolve().parents[1]
def integrate(root):
    p=root/'index.html';s=p.read_text(encoding='utf-8-sig')
    if 'href="research.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="research.css?v=20261020">\n</head>')
    if 'data-view="research"' not in s:s=s.replace('    </nav>','      <a href="#/research" data-view="research">Research</a>\n    </nav>')
    # Make the route helper available before app.js starts its async boot.
    s=re.sub(r'<script src="research\.js[^"\n]*"></script>\s*','',s)
    s=s.replace('<script src="app.js','<script src="research.js?v=20261020"></script>\n<script src="app.js')
    s=s.replace('src="app.js"','src="app.js?v=research-20261020"');p.write_text(s,encoding='utf-8',newline='\n')
    p=root/'app.js';s=p.read_text(encoding='utf-8-sig')
    if 'window.ResearchWorkspace.paint()' not in s:
        marker="  window.__liveActive = state.view === 'livedata';"
        if s.count(marker)!=1:raise RuntimeError('App render insertion point changed.')
        s=s.replace(marker,marker+"\n  $('#search').hidden = ['research', 'foreplay-static-winners', 'workflow'].includes(state.view);\n  if (state.view === 'research') {\n    window.ResearchWorkspace.paint();\n    return;\n  }")
        s=s.replace("  if (state.view === 'foreplay-static-winners') return;","  if (state.view === 'research') return;\n  if (state.view === 'foreplay-static-winners') return;")
        s=s.replace("'livedata', 'foreplay-static-winners'].includes(v)","'livedata', 'foreplay-static-winners', 'research'].includes(v)")
    p.write_text(s,encoding='utf-8',newline='\n')
    p=root/'vercel.json';v=json.loads(p.read_text(encoding='utf-8-sig'));headers=v.setdefault('headers',[])
    for source,values in [('/research/:path*',[{'key':'X-Robots-Tag','value':'noindex, nofollow, noarchive'}]),('/research/manifest.json',[{'key':'Cache-Control','value':'no-cache, must-revalidate'}]),('/data/research-import.json',[{'key':'Cache-Control','value':'no-store'}]),('/research.js',[{'key':'Cache-Control','value':'no-cache, must-revalidate'}]),('/research.css',[{'key':'Cache-Control','value':'no-cache, must-revalidate'}])]:
        if not any(h['source']==source for h in headers):headers.append({'source':source,'headers':values})
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8',newline='\n')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=ROOT);args=parser.parse_args();integrate(args.root.resolve());print('Research tab integrated.')

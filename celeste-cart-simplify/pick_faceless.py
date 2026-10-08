import io,json,os,sys,urllib.request
import cv2, numpy as np
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA='Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
def gql(q,v=None):
    r=urllib.request.Request('https://%s/admin/api/2024-10/graphql.json'%env['SHOPIFY_SHOP'],
      data=json.dumps({'query':q,'variables':v or {}}).encode(),
      headers={'X-Shopify-Access-Token':env['SHOPIFY_ADMIN_TOKEN'],'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
FR=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
PR=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_profileface.xml')
EY=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_eye.xml')
TARGETS=[('ultrasculpt-twist-tank','Black'),
 ('celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743','Black'),
 ('celeste-in-my-feels-tank-tops','Black'),
 ('celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134','Black'),
 ('flex-wide-leg-jean',None),('atelier-flare-pant',None)]
Q='''query($h:String!){productByHandle(handle:$h){title media(first:80){nodes{...on MediaImage{alt image{url}}}}}}'''
os.makedirs('faceimg',exist_ok=True)
report={}
for h,colour in TARGETS:
    p=gql(Q,{'h':h})['data']['productByHandle']
    nodes=p['media']['nodes']
    idxs=range(len(nodes))
    if colour:
        need=' '+colour.lower()+' '
        idxs=[i for i,m in enumerate(nodes)
              if need in ' '+(m.get('alt') or '').lower().replace('-',' ').replace(',',' ')+' ']
    rows=[]
    for i in idxs:
        url=nodes[i]['image']['url'].split('?')[0]+'?width=500'
        fn='faceimg/%s_%d.jpg'%(h[:16],i)
        if not os.path.exists(fn):
            rq=urllib.request.Request(url,headers={'User-Agent':UA})
            io.open(fn,'wb').write(urllib.request.urlopen(rq).read())
        img=cv2.imread(fn)
        if img is None: continue
        g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
        g=cv2.equalizeHist(g)
        f=list(FR.detectMultiScale(g,1.08,6,minSize=(26,26)))
        f+=list(PR.detectMultiScale(g,1.08,6,minSize=(26,26)))
        f+=list(PR.detectMultiScale(cv2.flip(g,1),1.08,6,minSize=(26,26)))
        e=list(EY.detectMultiScale(g,1.1,8,minSize=(16,16)))
        rows.append((i,len(f),len(e)))
    clean=[r for r in rows if r[1]==0 and r[2]==0]
    report[h]={'title':p['title'],'all':rows,'faceless':[r[0] for r in clean]}
    print('%-30s scanned %2d  FACELESS -> %s'%(p['title'][:30],len(rows),[r[0] for r in clean] or 'NONE'))
io.open('faceless.json','w',encoding='utf-8').write(json.dumps(report,indent=1))

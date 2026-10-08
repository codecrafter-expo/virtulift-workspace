import io,json,os,sys,urllib.request
from PIL import Image, ImageDraw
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
rep=json.load(io.open('faceless.json',encoding='utf-8'))
PICK=[('ultrasculpt-twist-tank',[12,16]),
 ('celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743',[8]),
 ('celeste-in-my-feels-tank-tops',[7,11]),
 ('celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134',[46,48]),
 ('flex-wide-leg-jean',[0,1,2,3,5,6]),
 ('atelier-flare-pant',[0,1,2,3,4,5])]
Q='''query($h:String!){productByHandle(handle:$h){title media(first:80){nodes{...on MediaImage{alt image{url}}}}}}'''
CW,CH=170,226; COLS=6
sheet=Image.new('RGB',(CW*COLS+10,(CH+24)*len(PICK)+10),(255,255,255)); d=ImageDraw.Draw(sheet)
os.makedirs('faceimg',exist_ok=True)
for row,(h,idxs) in enumerate(PICK):
    p=gql(Q,{'h':h})['data']['productByHandle']; nodes=p['media']['nodes']
    y=10+row*(CH+24)
    d.text((6,y-13),'%s  -> candidates %s'%(p['title'][:46],idxs),fill=(0,0,0))
    for c,i in enumerate(idxs[:COLS]):
        if i>=len(nodes): continue
        fn='faceimg/%s_%d.jpg'%(h[:16],i)
        if not os.path.exists(fn):
            u=nodes[i]['image']['url'].split('?')[0]+'?width=500'
            io.open(fn,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA})).read())
        im=Image.open(fn).convert('RGB'); im.thumbnail((CW,CH))
        sheet.paste(im,(10+c*CW,y+12)); d.text((12+c*CW,y+14),'idx%d'%i,fill=(220,0,0))
sheet.save('faceless_sheet.jpg',quality=84); print('OK',sheet.size)

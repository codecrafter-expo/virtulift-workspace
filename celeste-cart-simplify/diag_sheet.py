import io,json,urllib.request,sys,os
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
try:
    from PIL import Image, ImageDraw
except ImportError:
    print('NO_PIL'); sys.exit(1)
UA='Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
SHOP,TOKEN=env['SHOPIFY_SHOP'],env['SHOPIFY_ADMIN_TOKEN']
def gql(q,v=None):
    r=urllib.request.Request('https://%s/admin/api/2024-10/graphql.json'%SHOP,
      data=json.dumps({'query':q,'variables':v or {}}).encode(),
      headers={'X-Shopify-Access-Token':TOKEN,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
PICK=[('ultrasculpt-twist-tank','Twist Crop Tank',[12,13,14,15]),
      ('celeste-in-my-feels-tank-tops','Padded Crop Tank',[7,8,9,10]),
      ('celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743','Ruched CoolTouch Tank',[5,6,7,8]),
      ('celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134','CoolTouch Crew Top',[45,46,47,48]),
      ('celeste-twisted-double-straps-backless-tank-top','Double-Strap Crop Tank',[10,11,12,13]),
      ('celeste-crisscross-backless-cropped-yoga-tank-top','Crisscross Bra Crop',[0,1,2,3])]
Q='''query($h:String!){productByHandle(handle:$h){media(first:80){nodes{...on MediaImage{image{url}}}}}}'''
CW,CH=200,266
sheet=Image.new('RGB',(CW*4+10, (CH+22)*len(PICK)+10),(255,255,255))
d=ImageDraw.Draw(sheet)
os.makedirs('heroimg',exist_ok=True)
for row,(h,label,idxs) in enumerate(PICK):
    nodes=gql(Q,{'h':h})['data']['productByHandle']['media']['nodes']
    y=10+row*(CH+22)
    d.text((6,y-12),'%s   black idx %s'%(label,idxs),fill=(0,0,0))
    for col,i in enumerate(idxs):
        if i>=len(nodes): continue
        url=nodes[i]['image']['url'].split('?')[0]+'?width=400'
        fn='heroimg/%s_%d.jpg'%(h[:18],i)
        if not os.path.exists(fn):
            rq=urllib.request.Request(url,headers={'User-Agent':UA})
            io.open(fn,'wb').write(urllib.request.urlopen(rq).read())
        im=Image.open(fn).convert('RGB'); im.thumbnail((CW,CH))
        sheet.paste(im,(10+col*CW, y+10))
        d.text((12+col*CW, y+12),'idx%d'%i,fill=(220,0,0))
sheet.save('hero_sheet.jpg',quality=82)
print('OK hero_sheet.jpg', sheet.size)

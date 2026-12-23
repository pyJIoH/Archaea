import json,numpy as np; from PIL import Image,ImageDraw,ImageFilter
W,H=4096,2048; g=json.load(open('land50.geojson')); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); P=lambda r:[((x+180)/360*W,(90-y)/180*H) for x,y in r]
for f in g['features']:
    G=f['geometry']; polys=G['coordinates'] if G['type']=='MultiPolygon' else [G['coordinates']]
    for p in polys:
        d.polygon(P(p[0]),fill=255); [d.polygon(P(h),fill=0) for h in p[1:]]
m=np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)),float)/255; coast=np.asarray(im.filter(ImageFilter.GaussianBlur(14)),float)/255
rng=np.random.default_rng(1); n=0
for k,a in ((8,.5),(16,.3),(48,.2)): n=n+a*np.asarray(Image.fromarray((rng.random((k,2*k))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC),float)/255
lat=np.abs(np.linspace(90,-90,H))[:,None]; q=lat+(n-.5)*26; c=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
S=[(0,c('#2f9e44')),(12,c('#51b84a')),(20,c('#e0b85c')),(30,c('#d9b562')),(38,c('#7cbf4b')),(52,c('#3c9a4c')),(64,c('#7fae7a')),(72,c('#f2f6fa')),(120,c('#ffffff'))]
land=np.stack([np.interp(q,[s[0] for s in S],[s[1][i] for s in S]) for i in range(3)],-1)
sea=c('#1257b0')*(1-coast[...,None])+c('#2fb3e0')*coast[...,None]; sea=sea*(1-np.clip((lat-76)/6,0,1)[...,None])+255*np.clip((lat-76)/6,0,1)[...,None]
Image.fromarray(np.clip(land*m[...,None]+sea*(1-m[...,None]),0,255).astype(np.uint8)).save('earth.png')

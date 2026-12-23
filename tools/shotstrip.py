# лист кадров черновика: shotstrip.py <папка> <выход.jpg> <кадров на сцену> сцены…
import sys,glob; from PIL import Image,ImageDraw
d,out,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); rows=[]
for s in sys.argv[4:]:
    f=sorted(glob.glob(f'{d}/{s}/0*.jpg')); 
    if not f: continue
    q=[f[round(i*(len(f)-1)/(n-1))] for i in range(n)]; I=[Image.open(x).convert('RGB').resize((225,400)) for x in q]
    for i,x in zip(I,q): ImageDraw.Draw(i).text((5,5),f'{s} {int(x[-9:-4])/30:.2f}',fill='white')
    rows.append(I)
W=Image.new('RGB',(n*229,len(rows)*404)); [W.paste(i,(k*229,r*404)) for r,I in enumerate(rows) for k,i in enumerate(I)]; W.save(out,quality=88); print(W.size)

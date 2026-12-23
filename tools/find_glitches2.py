# сбой шейдера Blender: материал становится чисто чёрным. Считаем почти чёрные точки (макс. канал < 9) в каждом кадре
import glob,os,sys,numpy as np; from PIL import Image; from multiprocessing import Pool
def one(f): a=np.asarray(Image.open(f).convert('RGB').resize((540,960),Image.BOX)).max(2); return f.split('/')[-2],int(f[-9:-4]),int((a<9).sum())
if __name__=='__main__':
    S=sys.argv[1:] or [s for s in sorted(os.listdir('build2/frames')) if s[0]=='s']; F=[f for s in S for f in sorted(glob.glob(f'build2/frames/{s}/0*.jpg'))]
    with Pool(8) as p: R=p.map(one,F,chunksize=16)
    for s in S:
        q=[(n,c) for z,n,c in R if z==s]; b=[(n,c) for n,c in q if c>12]; r=[]
        for n,c in b:
            if r and n==r[-1][1]+1: r[-1][1]=n; r[-1][2]=max(r[-1][2],c)
            else: r.append([n,n,c])
        print(s,len(q),'чисто' if not r else r[:12])

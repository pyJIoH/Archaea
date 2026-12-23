# поиск сбоев шейдеров: полный рендер против черновика (каждый 3-й кадр), ищем крупные пятна сильного расхождения
import glob,os,sys,numpy as np; from PIL import Image; from scipy.ndimage import uniform_filter; from multiprocessing import Pool
PR=sys.argv[1]
def one(f):
    s,n=f.split('/')[-2:]; g=f'{PR}/{s}/{n}'
    if not os.path.exists(g): return None
    b=Image.open(g).convert('RGB'); a=Image.open(f).convert('RGB').resize(b.size,Image.BOX); d=np.abs(np.asarray(a,float)-np.asarray(b,float)).mean(2); d=uniform_filter(d,7); return s,int(n[:5]),d.max(),d.mean()
if __name__=='__main__':
    F=[f for f in sorted(glob.glob('build/frames/s*/0*.jpg')) if int(os.path.basename(f)[:5])%3==0 and '/s02a/' not in f and '/s02b/' not in f]
    with Pool(8) as p: R=[r for r in p.map(one,F,chunksize=8) if r]
    for s in sorted({r[0] for r in R}):
        q=[r for r in R if r[0]==s]; m=np.array([r[2] for r in q]); k=np.argsort(-m)[:3]
        print(s,len(q),'медиана пятна %.0f, макс %.0f, среднее отличие %.1f; худшие кадры'%(np.median(m),m.max(),np.mean([r[3] for r in q])),[(q[i][1],round(q[i][2])) for i in k],'скачок с',next((q[i][1] for i in range(1,len(q)) if m[i]-m[i-1]>25),None))

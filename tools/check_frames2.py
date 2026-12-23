# проверка: все ли кадры сцен на месте (границы сцен берутся из RANGE в edit/src2/Film.tsx)
import re,os,glob,sys
s=open('edit/src2/Film.tsx').read(); s=s[s.index('const RANGE'):]; s=s[s.index('= {'):s.index('};')]; R=re.findall(r"(s\d\d\w?): \[([\d.]+), ([\d.]+)\]",s); bad=0; tot=0
for n,a,b in R:
    need=set(range(round(float(a)*30),round(float(b)*30))); have={int(os.path.basename(f)[:5]) for f in glob.glob(f'build2/frames/{n}/0*.jpg') if os.path.getsize(f)>5000}; tot+=len(have)
    if need-have: bad=1; print('нет кадров',n,min(need-have),'…',max(need-have),len(need-have),'шт.')
print('сцен',len(R),'кадров',tot,'всё на месте' if not bad else 'НЕ ВСЁ'); sys.exit(bad)

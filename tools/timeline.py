# режет дубль по сценам, вставляет паузы, пишет audio/voice.wav и timeline.json (слова с точным временем)
import json,re,subprocess,sys,numpy as np,soundfile as sf,imageio_ffmpeg
T=sys.argv[1] if len(sys.argv)>1 else 'b'; ff=imageio_ffmpeg.get_ffmpeg_exe(); SR=48000
S=json.load(open('script.json'))['scenes']; al=json.load(open(f'audio/vo_{T}.json'))
a=np.frombuffer(subprocess.run([ff,'-v','error','-i',f'audio/vo_{T}.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32)
txt=''.join(al['characters']); st,en=al['character_start_times_seconds'],al['character_end_times_seconds']
LEAD=.20; PAD=dict(hook=.35,earth=.40,oxygen=.55,meet=.45,hypo=.35,boom=.45,tree=.45,final=1.9)
pos=0; b=[]
for s in S:
    i=txt.index(s['text'],pos); e=i+len(s['text'])-1; pos=e; b.append((i,e))
def quiet(t):  # самая тихая точка рядом со стыком
    c=[(np.abs(a[int((t+d)*SR)-480:int((t+d)*SR)+480]).mean(),t+d) for d in np.arange(-.12,.13,.01)]; return min(c)[1]
cuts=[0.]+[quiet((en[b[k][1]]+st[b[k+1][0]])/2) for k in range(len(b)-1)]+[len(a)/SR]
out=[np.zeros(int(LEAD*SR),np.float32)]; t=LEAD; scenes=[]; words=[]
for k,s in enumerate(S):
    seg=a[int(cuts[k]*SR):int(cuts[k+1]*SR)].copy(); n=int(.006*SR); seg[:n]*=np.linspace(0,1,n); seg[-n:]*=np.linspace(1,0,n)
    off=t-cuts[k]; i,e=b[k]; raw=re.sub(r'\[[^\]]*\]',lambda m:' '*len(m[0]),txt[i:e+1])
    for m in re.finditer(r'\S+',raw):
        if m[0]=='—': words[-1]['w']+=' —'; continue
        words.append(dict(w=m[0],a=round(st[i+m.start()]+off,3),b=round(en[i+m.end()-1]+off,3),s=s['id']))
    out+= [seg,np.zeros(int(PAD[s['id']]*SR),np.float32)]; t0=t; t+=len(seg)/SR; scenes.append(dict(id=s['id'],a=round(t0,3),b=round(t,3))); t+=PAD[s['id']]
v=np.concatenate(out); sf.write('audio/voice.wav',v,SR); json.dump(dict(fps=30,dur=round(len(v)/SR,3),frames=int(len(v)/SR*30),scenes=scenes,words=words),open('timeline.json','w'),ensure_ascii=False,indent=0)
print(len(v)/SR); 
for s in scenes: print('\n#',s['id'],s['a'],s['b']); print(' '.join(f"{w['w']}@{w['a']:.2f}" for w in words if w['s']==s['id']))
# сверка с whisper
W=json.load(open(f'audio/vo_{T}.words.json')); norm=lambda x:re.sub(r'\W','',x.lower()); 
P=[(m[0],st[m.start()]) for m in re.finditer(r'\S+',re.sub(r'\[[^\]]*\]',lambda m:' '*len(m[0]),txt)) if m[0]!='—']; j=0; d=[]
for w,x in P:
    for q in range(j,min(j+6,len(W))):
        if norm(W[q][0])==norm(w): d.append(x-W[q][1]); j=q+1; break
print('\nотличие от whisper: медиана %.3f, p95 |%.3f|, n=%d'%(np.median(d),np.percentile(np.abs(d),95),len(d)))

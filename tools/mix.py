# голос + музыка (с приглушением под голос) + эффекты → audio/mix.wav, громкость ≈ -14 LUFS
import json,subprocess,numpy as np,soundfile as sf,imageio_ffmpeg,sys; from scipy.signal import butter,sosfilt
ff=imageio_ffmpeg.get_ffmpeg_exe(); SR=48000; tl=json.load(open('timeline.json')); N=int(tl['dur']*SR)+SR//10
def load(p): return np.frombuffer(subprocess.run([ff,'-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
rms=lambda x:np.sqrt((x**2).mean()+1e-12); v=load('audio/voice.wav')[:N]; v=np.vstack([v,np.zeros((N-len(v),2))]); hp=butter(2,75,'hp',fs=SR,output='sos'); v=sosfilt(hp,v,axis=0); act=np.abs(v).max(1)>.02; v*=.125/rms(v[act])
# лёгкая компрессия голоса
env=np.sqrt(np.convolve((v**2).mean(1),np.ones(1440)/1440,'same')); g=np.where(env>.14,(np.maximum(env,.14)/.14)**-.35,1.); v*=g[:,None]
m=load('audio/music.mp3')[:N]; m=np.vstack([m,np.zeros((N-len(m),2))]); m*=.125/rms(m)
e=np.convolve((np.abs(v).max(1)>.02).astype(float),np.ones(int(.35*SR))/(.35*SR),'same'); duck=1-.55*np.clip(e*1.6,0,1); tt=np.arange(N)/SR
lvl=np.interp(tt,[0,6.4,6.6,10,22.8,23,41,44,57,76.5,77,88,91,104,109.5,111,113.3],[.62,.62,.7,.6,.6,.62,.68,.55,.58,.62,.85,.85,.6,.6,.62,.9,.9]); m*=(duck*lvl)[:,None]; fo=np.clip((tl['dur']-tt)/1.2,0,1); m*=fo[:,None]; m*=np.clip(tt/.15,0,1)[:,None]
SFX=[('pop',.08,.5),('pop',4.66,.55),('whoosh',6.3,.4),('rewind',6.8,.42),('volcano',10.1,.30),('volcano',14.6,.18),('whoosh',19.1,.4),('pop',19.35,.4),('pop',21.0,.45),('pop',21.8,.45),('whoosh',22.6,.3),('sparkle',25.7,.45),('pop',27.1,.4),('zap',28.0,.5),('bigbubble',30.35,.6),('whoosh',31.3,.3),('fizz',32.1,.45),('whoosh',34.9,.3),('goe',37.45,.85),('ice',39.9,.5),('uhoh',42.3,.5),('whoosh',44.1,.25),('thunder',48.78,.6),('slurp',50.5,.45),('slurp',51.3,.4),('merge',53.8,.6),('pop',57.1,.35),('pop',57.3,.35),('whoosh',58.8,.35),('shield',60.75,.5),('whoosh',62.5,.35),('sizzle',62.7,.30),('pop',64.55,.22),('bell',65.02,.30),('pop',65.52,.26),('pop',65.80,.24),('pop',66.09,.22),('whoosh',66.3,.35),('cutlery',66.75,.45),('gulp',68.5,.8),('drop',69.15,.32),('whoosh',70.0,.4),('transform',72.6,.55),('power',74.7,.38),('whoosh',76.5,.45),('pop',78.45,.4),('pop',80.5,.4),('pop',80.75,.35),('pop',81.0,.3),('burst',85.4,.75),('whoosh',86.0,.3),('whoosh',86.62,.3),('whoosh',87.18,.3),('whoosh',87.8,.3),('dino',89.0,.38),('trumpet',89.65,.36),('pop',90.33,.5),('whoosh',90.85,.3),('pop',91.8,.35),('pop',92.15,.35),('pop',92.5,.35),('sonar',93.8,.5),('sparkle',97.2,.4),('whoosh',98.85,.3),('crack',100.35,.6),('attach',103.75,.5),('whoosh',104.95,.35),('pop',107.0,.5),('inhale',108.55,.55),('whoosh',109.75,.25),('love',111.1,.5)]
MG=.80; b=np.zeros((N,2)); C={}
for n,t,g in SFX:
    if n not in C: x=load(f'audio/sfx/{n}.mp3'); on=np.argmax(np.abs(x).max(1)>.02*np.abs(x).max()); C[n]=x[on:]/np.abs(x).max()
    x=C[n]; i=int(t*SR); k=min(len(x),N-i); b[i:i+k]+=x[:k]*g*.55
for a0,a1,gn in ((19.3,34.9,.10),(41.2,76.5,.09),(82,87.9,.10),(93.7,98.9,.14)):
    u=load('audio/sfx/under.mp3'); u/=np.abs(u).max(); k=int((a1-a0)*SR); X=np.tile(u,(k//len(u)+1,1))[:k]*np.minimum(1,np.minimum(np.arange(k),np.arange(k)[::-1])/(.4*SR))[:,None]; i=int(a0*SR); b[i:i+k]+=X*gn
mix=v+m*MG+b; mix=np.tanh(mix*1.05)/1.05; sf.write('audio/mix_raw.wav',mix,SR)
r=subprocess.run([ff,'-hide_banner','-i','audio/mix_raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(r[r.rindex('{'):r.rindex('}')+1]); print({k:j[k] for k in ('input_i','input_tp','input_lra')})
subprocess.run([ff,'-v','error','-y','-i','audio/mix_raw.wav','-af',f"loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000','audio/mix.wav'],check=True)
db=lambda x:20*np.log10(rms(x)); print('голос %.1f дБ, музыка под голосом %.1f, музыка в паузах %.1f, эффекты %.1f'%(db(v[act]),db(m[act]*MG),db(m[~act]*MG),db(b)))

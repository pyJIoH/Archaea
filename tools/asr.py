# транскрипция + пословные тайминги → audio/<имя>.words.json
import sys,json,subprocess,numpy as np,imageio_ffmpeg
from faster_whisper import WhisperModel
ff=imageio_ffmpeg.get_ffmpeg_exe(); m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=12)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run([ff,'-v','error','-i',f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    seg,_=m.transcribe(a,language='ru',beam_size=3,word_timestamps=True); W=[(w.word.strip(),round(w.start,2),round(w.end,2)) for s in seg for w in s.words]
    json.dump(W,open(f.rsplit('.',1)[0]+'.words.json','w'),ensure_ascii=False); print('==',f,len(W)); print(' '.join(w[0] for w in W))

# strip.py <video> <out.jpg> <t0> <t1> <n> [cols] — раскадровка
import sys,subprocess,imageio_ffmpeg,io; from PIL import Image,ImageDraw
v,o,a,b,n=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]); c=int(sys.argv[6]) if len(sys.argv)>6 else 8; ff=imageio_ffmpeg.get_ffmpeg_exe(); W=250; H=444
from concurrent.futures import ThreadPoolExecutor
def g(i):
    t=a+(b-a)*i/max(1,n-1); p=subprocess.run([ff,'-v','error','-ss',f'{t:.3f}','-i',v,'-frames:v','1','-vf',f'scale={W}:{H}','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout; im=Image.open(io.BytesIO(p)).convert('RGB'); ImageDraw.Draw(im).text((6,4),f'{t:.2f}',fill='white',stroke_width=2,stroke_fill='black'); return im
I=list(ThreadPoolExecutor(8).map(g,range(n))); r=(n+c-1)//c; S=Image.new('RGB',(c*(W+4),r*(H+4)),'black'); [S.paste(im,((i%c)*(W+4),(i//c)*(H+4))) for i,im in enumerate(I)]; S.save(o,quality=86)

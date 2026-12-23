import sys; from PIL import Image
import os; R=os.environ.get('ARCHAEA_TMP','/tmp/archaea')+'/'; I=[Image.open(R+f'sheet_{s}.jpg') for s in sys.argv[2:]]; H=min(i.height for i in I); I=[i.resize((round(i.width*H/i.height),H)) for i in I]
W=Image.new('RGB',(sum(i.width for i in I)+14*(len(I)-1),H),'black'); x=0
for i in I: W.paste(i,(x,0)); x+=i.width+14
W.thumbnail((2000,2000)); W.save(R+sys.argv[1]+'.jpg',quality=90)

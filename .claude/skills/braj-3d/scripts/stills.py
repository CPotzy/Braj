# Preview pictures of films, on one sheet, to see how a real place looks from the air. For looking at only.
#   python3 stills.py out.jpg VIDEO_ID VIDEO_ID ...      run it in a folder of its own: the pictures are kept there
import sys,subprocess,os
from PIL import Image,ImageDraw
out,ids=sys.argv[1],sys.argv[2:];L=[]
for v in ids:
    for n in('hq720','maxres1','maxres2','maxres3','hq1','hq2','hq3'):
        f=f'{v}_{n}.jpg'
        if not os.path.exists(f):
            r=subprocess.run(['curl','-s','-m','15','-f','-o',f,f'https://i.ytimg.com/vi/{v}/{n}.jpg'])
            if r.returncode:continue
        if n.startswith('hq') and n!='hq720' and any(a[0]==v and a[1].startswith('maxres') for a in L):continue
        try:L.append((v,n,Image.open(f).convert('RGB')))
        except Exception:pass
w=400;c=4;W=Image.new('RGB',(c*w,-(-len(L)//c)*229),'white')
for i,(v,n,I) in enumerate(L):
    I=I.resize((w,int(w*I.height/I.width))).crop((0,max(0,(int(w*I.height/I.width)-225)//2),w,max(0,(int(w*I.height/I.width)-225)//2)+225));ImageDraw.Draw(I).text((4,4),f'{v} {n}',fill='yellow');W.paste(I,(i%c*w,i//c*229))
W.save(out,quality=86);print('wrote',out,'from',len(ids),'films')

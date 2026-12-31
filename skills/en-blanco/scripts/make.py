#!/usr/bin/env python3
"""En blanco: an ink film for one particular animal.

  python make.py check                                 is everything installed?
  python make.py look    PROJECT photo.jpg video.mp4…  photos and video on one numbered sheet
  python make.py color   PROJECT 3 .40,.55,.10,.10     true colour of a spot in photo 3 (x,y,w,h as fractions)
  python make.py voice   PROJECT video.mp4 [a-b …]     take its voice from a video (or give the seconds yourself)
  python make.py pet     PROJECT                       the drawn animal beside its photos
  python make.py preview PROJECT [scene:second …]      storyboard of the whole film (preview.jpg), or the moments you name (moments.jpg)
  python make.py film    PROJECT [--budget 540]        draw, play and encode; run again to continue where it stopped
                         [--fast] about half the drawings   [--workers 4] leave the rest of the computer free

PROJECT is a folder with film.json (and scenes.py, if the story needs a scene of its own)."""
import sys,os,json,glob,subprocess,time,re
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'engine')); FPS=24
VID=('.mp4','.mov','.m4v','.avi','.mkv','.webm','.3gp')
def need():
    miss=[]
    for m,p in(('numpy','numpy'),('scipy','scipy'),('cv2','opencv-python-headless')):
        try: __import__(m)
        except ImportError: miss.append(p)
    import shutil
    if not shutil.which('ffmpeg'):
        try: __import__('imageio_ffmpeg')
        except ImportError: miss.append('imageio-ffmpeg')
    if miss: raise SystemExit('Missing: '+' '.join(miss)+f'\nRun: "{sys.executable}" -m pip install '+' '.join(miss))
def B(*a): p=os.path.join(PROJ,'build',*a); os.makedirs(os.path.dirname(p),exist_ok=True); return p
def ff(*a,**k):
    from media import FFMPEG
    return subprocess.run([FFMPEG,'-y','-hide_banner','-loglevel','error',*map(str,a)],check=True,**k)
def read(p):                                     # any path, any alphabet, and phone formats through ffmpeg
    import numpy as np,cv2
    im=cv2.imdecode(np.fromfile(p,np.uint8),1)
    if im is None: q=B('look','tmp.png'); ff('-i',p,'-frames:v',1,q); im=cv2.imdecode(np.fromfile(q,np.uint8),1)
    return im
def write(p,im,q=90): import cv2; cv2.imencode('.jpg' if p.endswith('jpg') else '.png',im,[1,q])[1].tofile(p); return p
def tile(im,w,h,bg=235):
    import numpy as np,cv2
    k=min(w/im.shape[1],h/im.shape[0]); r=cv2.resize(im,(max(1,int(im.shape[1]*k)),max(1,int(im.shape[0]*k))),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); o=np.full((h,w,3),bg,np.uint8); y,x=(h-r.shape[0])//2,(w-r.shape[1])//2; o[y:y+r.shape[0],x:x+r.shape[1]]=r; return o
def label(im,t): import cv2; cv2.rectangle(im,(0,0),(20+13*len(t),30),(20,20,20),-1); cv2.putText(im,t,(8,22),0,.65,(255,255,255),1,cv2.LINE_AA); return im
def grid(L,c):
    import numpy as np
    L=list(L)+[np.full_like(L[0],235)]*(-len(L)%c); return np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)])
def photos(): return sorted(glob.glob(glob.escape(B('look'))+'/[0-9]*.jpg'))
# ---------------------------------------------------------------- looking
def look(files):
    import cv2
    for f in photos(): os.remove(f)
    n=0
    for f in files:
        if not os.path.exists(f): raise SystemExit(f'Not found: {f}')
        if f.lower().endswith(VID):
            from media import FFMPEG
            i=subprocess.run([FFMPEG,'-hide_banner','-i',f],capture_output=True,text=True,errors='replace').stderr; m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',i); d=int(m[1])*3600+int(m[2])*60+float(m[3]); ims=[]
            for k in range(6): q=B('look','tmp.png'); ff('-ss',f'{d*(k+.5)/6:.2f}','-i',f,'-frames:v',1,q); ims.append(read(q))
        else: ims=[read(f)]
        for im in ims:
            n+=1; k=min(1,1600/max(im.shape[:2])); write(B('look',f'{n:02d}.jpg'),cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),92)
    P=photos(); print(write(B('look','sheet.jpg'),grid([label(tile(read(p),560,560),str(i+1)) for i,p in enumerate(P)],min(4,len(P)))),f'\n{n} pictures; each one is also in {B("look")} to open on its own')
def color(n,*boxes):
  import numpy as np
  im=read(photos()[int(n)-1]); h,w=im.shape[:2]
  for box in boxes:
    x,y,a,b=[float(v) for v in box.split(',')]; c=im[int(y*h):max(int(y*h)+2,int((y+b)*h)),int(x*w):max(int(x*w)+2,int((x+a)*w))].reshape(-1,3)[:,::-1].astype(float); l=c@[.299,.587,.114]
    H=lambda q:'#%02x%02x%02x'%tuple(int(v) for v in q)
    print(box,'| middle',H(np.median(c,0)),'| in the light',H(np.median(c[l>=np.percentile(l,70)],0)),'| in the shade',H(np.median(c[l<=np.percentile(l,30)],0)))
def voice(f,cuts):
    import numpy as np,scipy.io.wavfile as wf
    from scipy.signal import butter,sosfilt
    w=os.path.join(PROJ,'voice.wav'); ff('-i',f,'-vn','-ac',1,'-ar',48000,w); r,x=wf.read(w); x=x/32768.
    if cuts: C=[[float(v) for v in c.split('-')] for c in cuts][:4]
    else:
        y=sosfilt(butter(2,[350,6000],'band',fs=r,output='sos'),x); h=r//100; e=np.sqrt(np.array([(y[i:i+h]**2).mean() for i in range(0,len(y)-h,h)])+1e-12); fl=np.median(e); C=[]; u=e.copy()
        while len(C)<4 and len(u):
            k=int(u.argmax()); pk=u[k]
            if pk<fl*5: break
            a=b=k
            while a>0 and e[a]>pk*.12 and k-a<40: a-=1
            while b<len(e)-1 and e[b]>pk*.12 and b-k<60: b+=1
            C.append([round(max(0,a-1)/100,2),round((b+4)/100,2)]); u[max(0,a-15):b+15]=0
    J=film_json(); J['voice']=dict(file='voice.wav',cuts=C); json.dump(J,open(os.path.join(PROJ,'film.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
    print('voice cuts (seconds):',C if C else 'none stands out; two soft notes will be used instead'); print('The loudest sounds are not always the animal. If the person knows when it barks, meows or sings, give those seconds.')
def film_json():
    p=os.path.join(PROJ,'film.json')
    if not os.path.exists(p): raise SystemExit(f'There is no film.json in {PROJ}')
    try: return json.load(open(p,encoding='utf8'))
    except json.JSONDecodeError as e: raise SystemExit(f'film.json is not valid JSON: {e}')
# ---------------------------------------------------------------- drawing
def _pose(k):
    from scenes import cv2,Page,stand,sit,gallop,sleep,Cam,D
    import cfg
    if cfg.STORY.get('now')=='young': old=0.
    else: old=.9
    p,az,close=((stand(),.12,0),(sit(),.12,0),(dict(sit(),mouth=.6),.95,1),(gallop(.55),.12,0),(sleep(),.12,0),(stand(old),.12,0))[k]
    pg=Page(1); c=Cam((1.6,.75,6.2),(.12,.52,0),18.5) if not close else Cam((4.6,.95,4.0),(.20,.62,0),16.5); D.draw(pg,c,p,age=old if k==5 else 0.,harness=1); return cv2.resize(pg.render()[...,::-1],(800,450),interpolation=cv2.INTER_AREA)
def pet():
    import numpy as np; film_json(); D_=pool(_pose,range(6)); d=grid(D_,2); P=photos()[:9]
    if P: c=1 if len(P)<4 else 2 if len(P)<7 else 3; r=-(-len(P)//c); h=d.shape[0]//r; q=grid([tile(label(read(p),''),int(1000/c),h) for p in P],c); d=np.hstack([tile(q,q.shape[1],d.shape[0]),d])
    print(write(B('pet.jpg'),d))
_in=[]
def _beats():
    import beats
    if not _in: beats.install(); _in.append(1)
    return beats
def _peek(a):
    import cv2; b=_beats(); n,t=a.split(':'); i=[x[0][:2] for x in b.SHOTS].index(n); return label(cv2.resize(b.draw(i,float(t))[...,::-1],(640,360),interpolation=cv2.INTER_AREA),a)
def pool(f,J,m=None):
    from multiprocessing import Pool
    J=list(J)
    with Pool(min(len(J),m or workers())) as p: return p.map(f,J,1)
def workers():
    if os.environ.get('EB_WORKERS'): return max(1,int(os.environ['EB_WORKERS']))
    n=max(1,(os.cpu_count() or 2)-1)
    try:
        if hasattr(os,'sched_getaffinity'): n=max(1,len(os.sched_getaffinity(0)))
        if os.path.exists('/proc/meminfo'): n=min(n,max(1,int(int(re.search(r'MemAvailable:\s+(\d+)',open('/proc/meminfo').read())[1])/600000)))
    except Exception: pass
    return min(n,20)
WHERE={'01':.93,'15':.88,'11':.6,'12':.4}
def preview(J):
    film_json(); b=_beats(); names=[x[0][:2] for x in b.SHOTS]
    out='preview.jpg' if not J else 'moments.jpg'
    if not J: J=[f'{x[0][:2]}:{x[1]*WHERE.get(x[0][:2],.45):.1f}' for x in b.SHOTS]; print('film:',round(sum(x[1] for x in b.SHOTS)),'s |',' '.join(f'{x[0]} {x[1]:g}s' for x in b.SHOTS))
    bad=[a for a in J if a.split(':')[0] not in names]
    if bad: raise SystemExit(f'No such scene: {bad}. Scenes: {names}')
    print(write(B(out),grid(pool(_peek,J),4)))
def _frame(j):
    i,n,k,t=j; p=B('frames',n,f'{k:04d}.jpg')
    if not os.path.exists(p): write(p+'.part.jpg',_beats().draw(i,t)[...,::-1],95); os.replace(p+'.part.jpg',p)
def stamp():
    """what the pictures depend on: change it and they are drawn again"""
    import hashlib; J=film_json(); [J.pop(k,None) for k in('voice',)]; h=hashlib.sha1(json.dumps(J,sort_keys=True).encode()); o=os.path.join(PROJ,'scenes.py')
    for f in([o] if os.path.exists(o) else [])+sorted(glob.glob(glob.escape(HERE)+'/engine/*.py')):
        if os.path.basename(f) not in('score.py','media.py'): h.update(open(f,'rb').read())
    return h.hexdigest()
def film(budget,fast=False):
    from multiprocessing import Pool; import shutil
    t0=time.time(); s=B('stamp'); now=stamp()+('fast' if fast else '')
    if os.path.isdir(B('frames')) and (not os.path.exists(s) or open(s).read()!=now): shutil.rmtree(B('frames'))
    open(s,'w').write(now); b=_beats(); J=[]; L=[]
    for i,(n,d,st,f) in enumerate(b.SHOTS):
        if fast: st+=1                           # fewer drawings, held longer, the way cartoons on a deadline do it
        os.makedirs(B('frames',n),exist_ok=True)
        for k in range(round(d*FPS/st)): J.append((i,n,k,k*st/FPS)); L.append(f"file '{os.path.abspath(B('frames',n,f'{k:04d}.jpg'))}'\nduration {st/FPS:.8f}".replace('\\','/'))
    todo=[j for j in J if not os.path.exists(B('frames',j[1],f'{j[2]:04d}.jpg'))]; print(f'{len(J)} drawings, {len(todo)} to go',flush=True)
    if todo:
        with Pool(workers()) as p:
            for k,_ in enumerate(p.imap_unordered(_frame,todo,2),1):
                e=time.time()-t0
                if k%200==0: print(f'{len(J)-len(todo)+k}/{len(J)}  about {e/k*(len(todo)-k)/60:.0f} min left',flush=True)
                if budget and e>budget and k<len(todo): p.terminate(); print(f'NOT FINISHED: {len(J)-len(todo)+k}/{len(J)} drawings, about {e/k*(len(todo)-k)/60:.0f} min left. Run the same command again to continue.'); return
    miss=[j for j in J if not os.path.exists(B('frames',j[1],f'{j[2]:04d}.jpg'))]; assert not miss,f'{len(miss)} drawings missing'
    au=B('master.wav'); a_=B('stamp-sound'); sj=now+json.dumps(film_json().get('voice'))
    if not os.path.exists(au) or not os.path.exists(a_) or open(a_).read()!=sj: subprocess.run([sys.executable,os.path.join(HERE,'engine','score.py')],check=True); open(a_,'w').write(sj)
    open(B('list.txt'),'w',encoding='utf8').write('\n'.join(L)+'\n'); from places import plain; name=re.sub(r'[^a-z0-9]+','-',plain(film_json().get('name','film'))).strip('-') or 'film'
    c=['-f','concat','-safe',0,'-i',B('list.txt'),'-i',au,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-c:a','aac','-shortest','-movflags','+faststart']
    hd,ph=os.path.join(PROJ,name+'.mp4'),os.path.join(PROJ,name+'-phone.mp4'); ff(*c,'-vf',f'fps={FPS},format=yuv420p','-crf',17,'-tune','animation','-b:a','320k',hd); ff(*c,'-vf',f'fps={FPS},scale=1280:-2:flags=lanczos,format=yuv420p','-b:v','1200k','-maxrate','2800k','-bufsize','5600k','-b:a','160k',ph)
    for f in(hd,ph): print('DONE',f,f'{os.path.getsize(f)/1e6:.0f} MB')
if __name__=='__main__':
    a=sys.argv[1:]
    if not a or a[0] in('-h','--help'): print(__doc__); sys.exit()
    need()
    if a[0]=='check': print('Ready.',workers(),'drawings at a time'); sys.exit()
    if len(a)<2: raise SystemExit(__doc__)
    if '--workers' in a: i=a.index('--workers'); os.environ['EB_WORKERS']=a[i+1]; del a[i:i+2]
    fast='--fast' in a; a=[x for x in a if x!='--fast']
    PROJ=os.path.abspath(a[1]); os.makedirs(PROJ,exist_ok=True); os.environ['EB_PROJECT']=PROJ; r=a[2:]
    if a[0]=='look': look(r)
    elif a[0]=='color': color(*r)
    elif a[0]=='voice': voice(r[0],r[1:])
    elif a[0]=='pet': pet()
    elif a[0]=='preview': preview(r)
    elif a[0]=='film': film_json(); film(float(r[r.index('--budget')+1]) if '--budget' in r else 0,fast)
    else: raise SystemExit(__doc__)
else: PROJ=os.environ.get('EB_PROJECT','.')

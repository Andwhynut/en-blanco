import numpy as np, scipy.io.wavfile as wf, json, math
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
import os,cfg,beats,scenes
"""The whole soundtrack is played here, note by note, and placed around the listener's head (headphones!).
It reads the running order, so a scene that is not in the film is simply not played."""
SR=48000; beats.install()
import threading; from multiprocessing.pool import ThreadPool
_tl=threading.local(); _main=np.random.default_rng(12)
class _Rng:                                      # every note has its own dice, so notes can be played in parallel and still come out the same
    def __getattr__(s,k): return getattr(getattr(_tl,'g',None) or _main,k)
rng=_Rng(); JOBS=[]
class Later:
    def __init__(s,f,a,k): s.f,s.a,s.k,s.seed=f,a,k,len(JOBS)*7919+int(_main.integers(1<<30))
    def __call__(s):
        _tl.g=np.random.default_rng(s.seed)
        try: return s.f(*s.a,**s.k)
        finally: _tl.g=None
def later(f): return lambda *a,**k:Later(f,a,k)
class _Off(dict):
    def __missing__(s,k): return -9999.          # a scene that is not there happens before time begins
names=[x[0] for x in beats.SHOTS]; durs=[x[1] for x in beats.SHOTS]; off=_Off({n[:2]:sum(durs[:i]) for i,n in enumerate(names)}); TOT=sum(durs)
N=int((TOT+1)*SR); dry=np.zeros((N,2)); wet=np.zeros((N,2)); fx=np.zeros((N,2))
def T(n): return np.arange(int(n*SR))/SR
def add(b,t,s,g=1.,pan=0.):
    i=int(t*SR)
    if isinstance(s,Later):
        if t>-20: JOBS.append((b,t,s,g,pan))
        return
    if i<0:
        if -i>=len(s): return
        s=s[-i:]; i=0
    if i>=N or len(s)==0: return
    s=s[:N-i]; l,r=math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4)
    if s.ndim==1: s=place(s,pan)[:N-i]
    b[i:i+len(s)]+=s*g
def place(s,pan):
    """two ears instead of a pan-pot: the far one hears later, quieter and duller"""
    if abs(pan)<.03: return np.stack([s,s],1)*.85
    d=int(abs(pan)*.00066*SR); far=np.concatenate([np.zeros(d),s])[:len(s)] if len(s)>d else s*0
    sh=butter(1,9000-6800*min(1,abs(pan)),'low',fs=SR,output='sos'); far=sosfilt(sh,far)*(1-.38*min(1,abs(pan))); near=s*(1+.10*abs(pan)); return (np.stack([far,near],1) if pan>0 else np.stack([near,far],1))*.85
def travel(b,t,s,g,x0,x1,z0=.3,z1=.3):
    """a sound that crosses the room: x -1..1 across, z how far away"""
    if t<-60: return
    k=np.linspace(0,1,len(s)); x=x0+(x1-x0)*k; z=z0+(z1-z0)*k; dl=.00066*SR*np.clip(x,-1,1); n=np.arange(len(s)); L=np.interp(n-np.maximum(dl,0),n,s,left=0); R_=np.interp(n-np.maximum(-dl,0),n,s,left=0); dull=butter(1,2600,'low',fs=SR,output='sos'); Ld,Rd=sosfilt(dull,L),sosfilt(dull,R_); a=np.clip(x,0,1); c=np.clip(-x,0,1); at=1/(1+1.6*z)
    y=np.stack([(L*(1-a)+Ld*a*.62)*at,(R_*(1-c)+Rd*c*.62)*at],1); add(b,t,y,g); add(wet,t,y*(.25+.6*z)[:,None],g*.6)
def filt(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
def noise(d): return rng.standard_normal(int(d*SR))
F=lambda m:440*2**((m-69)/12)
def env(n,a,r): e=np.ones(n); a=min(int(a*SR),n//2); r=min(int(r*SR),n-a); e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2; e[n-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2; return e
# --- instruments ------------------------------------------------------------
def piano(m,d=3.,v=.6):                    # felt piano: inharmonic partials, two strings, soft hammer, a little wood
    f=F(m); d=max(d,.4); L=d+.35; t=T(L); y=np.zeros(len(t)); B=.00035*(f/262)**1.2; bright=2.1-1.1*v+max(0,(m-60)/40)
    for n in range(1,15):
        fn=f*n*math.sqrt(1+B*n*n); 
        if fn>9000: break
        a=n**-bright*(1+.35*math.cos(n*1.7)); dc=(1.05+.30*n)*(f/262)**.45/3.0
        for k,c in((1,.6),(1+.0006+.0002*rng.random(),.4)): y+=a*c*np.sin(2*np.pi*fn*k*t+rng.random()*6.28)*(.75*np.exp(-t*dc*1.7)+.25*np.exp(-t*dc*.35))
    y*=1-np.exp(-t*(260+500*v)); h=filt(noise(.05),90,900)*np.exp(-T(.05)*90); y[:len(h)]+=h*.10; r=int(.3*SR); y[-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2
    return y*v*.5
def guitar(m,d=2.,v=.6):                   # nylon: Karplus-Strong with pick position and body
    f=F(m); n=int(SR*(d+.2)); P=SR/f-.5; p=int(P); fr=P-p; b=filt(rng.standard_normal(p),None,2600+2500*v,1); q=int(p*.17); b=b-np.roll(b,q); y=np.zeros(n+p+2); y[:p]=b; damp=.9965-.0011*max(0,(m-52)/12)
    i=p+1
    while i<n:                              # block-wise feedback loop
        j=min(i+p-1,n); a=y[i-p:j-p]; c=y[i-p-1:j-p-1]; y[i:j]=damp*(a*(1-fr*.5-.25)+c*(fr*.5+.25)); i=j
    y=y[:n]; y=y+.5*filt(y,85,210)+.25*filt(y,300,520); y/=abs(y).max()+1e-9; y[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR)); return y*v*.42
def strings(m,d,v=.5,a=.6,r=.9,cut=1500,vib=1.):   # small section: six bows, slow vibrato
    t=T(d+r); y=np.zeros((len(t),2))
    for k in range(6):
        f=F(m)*2**(rng.normal()*5/1200); vb=.0032*vib*np.sin(2*np.pi*(4.7+rng.random())*t+rng.random()*6)*np.clip(t/1.2,0,1); w=np.cumsum(rng.standard_normal(len(t)//2400+2))*.0006; w-=np.linspace(w[0],w[-1],len(w)); ph=np.cumsum(f*(1+vb+np.interp(t,np.arange(len(w))*.05,w)))/SR+rng.random(); s=2*(ph%1)-1; dt=f/SR; p_=ph%1; pb=np.where(p_<dt,2*p_/dt-(p_/dt)**2-1,np.where(p_>1-dt,((p_-1)/dt)**2+2*(p_-1)/dt+1,0)); s-=pb
        pn=rng.uniform(-.7,.7); y[:,0]+=s*math.cos((pn+1)*math.pi/4); y[:,1]+=s*math.sin((pn+1)*math.pi/4)
    y=filt(y,max(60,F(m)*.7),None,1); y=filt(y,None,cut,2)+.25*filt(y,None,cut*2.2,1); br=filt(noise(d+r+.01)[:len(t)],1500,5000)*.03; y+=br[:,None]
    return y*env(len(t),a,r)[:,None]*v*.11
def drum(v=1.,f0=62,dec=5.,nz=.3):
    t=T(1.6); y=np.sin(2*np.pi*(f0*t+f0*1.1*(1-np.exp(-t*26))/26))*np.exp(-t*dec); y+=.35*np.sin(2*np.pi*f0*1.59*t)*np.exp(-t*dec*2); h=filt(noise(1.6),120,1800)*np.exp(-t*38)*nz; return (y+h)*v*(1-np.exp(-t*1500))
def tap(v=1.,lo=900,hi=5000,dec=90): t=T(.18); return filt(noise(.18),lo,hi)*np.exp(-t*dec)*v
def brush(d,lo,hi,shape='in',v=1.): 
    n=noise(d); y=filt(n,lo,hi); k=np.linspace(0,1,len(y)); e={'in':k**2.2*np.clip((1-k)*40,0,1),'out':np.clip(k*60,0,1)*(1-k)**2.5,'both':np.sin(k*np.pi)**1.5}[shape]; return y*e*v
def heart(v=1.): y=np.zeros(int(.9*SR)); a=drum(1,46,9,.05); y[:]+=a[:len(y)]; k=int(.27*SR); y[k:]+=a[:len(y)-k]*.62; return filt(y,None,150)*v
def soft(v=1.):                            # her weight on a blanket: no attack, only something giving way
    t=T(1.1); e=np.sin(np.clip(t/.085,0,1)*np.pi/2)**2*np.exp(-np.clip(t-.06,0,9)*5.2); y=filt(noise(1.1),45,230,1)*1.5+.55*np.sin(2*np.pi*(52*t+9*(1-np.exp(-t*7))/7)); r=filt(noise(1.1),500,1900,1)*.10*np.sin(np.clip(t/.20,0,1)*np.pi/2)**2*np.exp(-t*4.2); return filt(y*e,None,420)*v+r*v
def celesta(m,d=2.6,v=.5):
    f=F(m); t=T(d); y=np.sin(2*np.pi*f*t)*np.exp(-t*2.1)+.34*np.sin(2*np.pi*f*3.99*t)*np.exp(-t*6.5)+.10*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*20); return y*(1-np.exp(-t*900))*np.clip((d-t)*8,0,1)*v*.40
_piano,_guitar,_strings,_drum=piano,guitar,strings,drum
def piano(m,d=3.,v=.6):                # felt piano on an old tape, with its own ghost arriving first
    y=_piano(m,d*1.3,v*.92); n=len(y); t=np.arange(n)/SR; w=np.arange(n)+SR*.00055*np.sin(2*np.pi*.62*t+rng.random()*6)+SR*.00012*np.sin(2*np.pi*5.3*t); return filt(np.interp(w,np.arange(n),y),None,5200)*1.05
def guitar(m,d=2.,v=.6):               # wooden kalimba
    f=F(m); t=T(d+.5); y=np.sin(2*np.pi*f*t)*np.exp(-t*3.0)+.20*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*5)+.13*np.sin(2*np.pi*f*5.42*t)*np.exp(-t*24); k=filt(noise(.03),400,2600)*np.exp(-T(.03)*170); y[:len(k)]+=k*.30; return y*(1-np.exp(-t*700))*v*.42*np.clip((d+.5-t)*10,0,1)
def strings(m,d,v=.5,a=.6,r=.9,cut=1500,vib=1.):   # a warm choir of voices without words, all around the head
    t=T(d+r); n=len(t); o=np.zeros((n,2)); f=F(m)
    for k in range(8):
        pn=np.sin(k*2.4+.10*t*(1+k%3)+rng.random()*6)*.92; vb=.0036*np.sin(2*np.pi*(4.3+.9*rng.random())*t+rng.random()*6)*np.clip(t/1.1,0,1); ph=np.cumsum(f*2**(rng.normal()*6/1200)*(1+vb))/SR+rng.random(); y=np.zeros(n)
        w_=np.exp(2j*np.pi*(ph%1)); z_=np.ones_like(w_)      # each harmonic is one more turn of the same wheel
        for h_ in range(1,14):
            q=f*h_; z_=z_*w_
            if q>4200: break
            fm=sum(g_*math.exp(-((q-c_)/b_)**2) for c_,b_,g_ in((430,210,1.),(900,240,.55),(2650,420,.16)))+.05; y+=z_.imag*(fm/h_**.55)
        o[:,0]+=y*np.cos((pn+1)*np.pi/4); o[:,1]+=y*np.sin((pn+1)*np.pi/4)
    o=filt(o,None,max(600,cut*1.2),1); return o*env(n,max(a*1.25,.05),r*1.3 if r*1.3<n/SR-a else r)[:,None]*v*.085
def drum(v=1.,f0=62,dec=5.,nz=.3): return filt(_drum(v,f0*.86,dec*.85,nz*.12),None,520)*1.12
piano,guitar,strings,celesta=(later(f) for f in(piano,guitar,strings,celesta))
# --- its own voice, if there is a recording of it; otherwise two notes that ask for attention ------
def clip(x,a,b,lo=None,hi=None,fi=.008,fo=.08): s=x[int(a*SR):int(b*SR)].copy(); s=filt(s,lo,hi) if lo or hi else s; return s*env(len(s),fi,fo)
def voice():
    v=cfg.C.get('voice') or {}; p=os.path.join(cfg.PROJECT,v.get('file','')) if v.get('file') else ''; out=[]
    if p and os.path.exists(p):
        r_,x=wf.read(p); x=x.astype(float)/(32768 if x.dtype==np.int16 else 1); x=x if x.ndim==1 else x.mean(1); x=np.interp(np.arange(int(len(x)*SR/r_))*r_/SR,np.arange(len(x)),x) if r_!=SR else x
        for a,b in v.get('cuts',[])[:4]: y=clip(x,a,b,180,9500); out.append(y/(abs(y).max()+1e-9))
    if not out:
        for k in range(4):
            y=np.zeros(int(.62*SR))
            for i,m in enumerate(((74,81),(76,81),(78,83),(81,86))[k]): z=_guitar(m,.5,.9); j=int(i*.075*SR); z=z[:len(y)-j]; y[j:j+len(z)]+=z
            out.append(y/abs(y).max()*.75)
    while len(out)<4: out.append(out[len(out)%max(1,len(v.get('cuts',[1])) if p else 1)])
    return out
barks=voice()
def nail_(k): t=T(.12); f=(2300,2750,2050,2550)[k%4]; y=filt(noise(.12),1400,7500)*np.exp(-t*110)+.35*np.sin(2*np.pi*f*t)*np.exp(-t*170); z=np.zeros(int(.2*SR)); z[:len(y)]+=y; j=int(.021*SR); z[j:j+len(y)]+=y*.55; return z[:int(.2*SR)]*.30
def creak(d=2.6):
    """an old hinge: a slow stick and slip"""
    n=int(d*SR); t=np.arange(n)/SR; f=38+34*np.sin(np.pi*t/d)**2+6*np.interp(t,np.linspace(0,d,14),rng.random(14)); ph=np.cumsum(f)/SR; im=np.diff(np.floor(ph),prepend=0)*(.5+.5*rng.random(n)); y=sum(filt(im,a*.93,a*1.07,1)*g for a,g in((410,1.),(870,.8),(1490,.5),(2380,.25))); y+=filt(noise(d),200,1400)[:n]*.004; return y/abs(y).max()*.16*env(n,.25,.7)
# --- the theme --------------------------------------------------------------
TH=[(69,0,1),(74,1,.5),(76,1.5,.5),(78,2,2),(76,4,1),(74,5,1),(71,6,2),(69,8,1),(74,9,.5),(76,9.5,.5),(78,10,1),(81,11,1),(79,12,1),(78,13,1),(76,14,2),
    (69,16,1),(74,17,.5),(76,17.5,.5),(78,18,2),(76,20,1),(74,21,1),(71,22,2),(67,24,1),(71,25,1),(74,26,1),(78,27,1),(76,28,1.5),(74,29.5,.5),(74,30,4)]
CH=[(38,57,62,66),(43,59,62,67),(35,59,62,66),(33,57,61,64),(38,57,62,66),(43,59,62,67),(40,59,64,67),(33,57,61,64),(38,57,62,66)]
hum=lambda s=.011:rng.normal()*s
def theme(t0,beat,a=0,b=34,inst=piano,v=.55,skip=(),oct=0,ring=1.6,bus=wet,g=1.,pan=0):
    for m,s,d in TH:
        if a<=s<b and s not in skip: add(bus,t0+(s-a)*beat+hum(),inst(m+oct,d*beat*ring+.6,min(1,v*(1+.12*rng.normal()+(.12 if s%4==2 else 0)))),g,pan+.15*rng.normal())
# ============================================================ 01 the drop
o=off['01']; add(fx,0,filt(noise(10.4),200,3500)*env(int(10.4*SR),1.5,1.0),.0016)
t=T(.5); plip=np.sin(2*np.pi*(420*t+900*t*t*2))*np.exp(-t*22)*(1-np.exp(-t*900)); add(wet,o+1.42,plip,.42); add(dry,o+1.42,drum(.5,70,8,.2),.5)
add(fx,o+1.5,brush(2.8,60,420,'both'),.32); add(wet,o+1.6,strings(38,2.4,.6,1.4,1.4,500),.9)
add(wet,o+4.75,piano(81,3,.30)); add(wet,o+5.15,piano(86,3,.24))
for k in range(17): u=k/17; add(fx,o+6.42+k*.066,brush(.075,500+900*(k%2),6500,'both'),.30*(math.sin(u*math.pi)+.25),.7*(-1)**k)
for k in range(26): add(wet,o+6.55+rng.random()*1.0,tap(.35*rng.random(),700,3000,120),1,rng.uniform(-1,1))
for m in(38,50,57,62,66): add(wet,o+7.45,piano(m,4.5,.55))
add(wet,o+7.45,strings(50,2.3,.4,.5,1.4)); add(wet,o+7.45,strings(57,2.3,.35,.5,1.4))
# ============================================================ 02 the hand
o=off['02']; bt=.72; theme(o+.15,bt,0,8,piano,.46)
for i,c in enumerate(CH[:2]): add(wet,o+.15+i*4*bt,guitar(c[0]+12,3,.45),.8); [add(wet,o+.15+i*4*bt+(j+1)*bt*.5,guitar(n,2.4,.32),.8,-.25) for j,n in enumerate((c[1],c[2],c[3],c[2],c[1],c[2],c[3])) if i*8+j<15]
for k in range(5): add(fx,o+3.35+k*.38,brush(.34,900,5200,'both'),.045)
add(fx,o+5.35,brush(.35,200,2500,'in'),.25)
# ============================================================ n1 the first night
o=off['n1']; bt=.80; theme(o+.5,bt,0,10,piano,.34,ring=2.4); theme(o+.5,bt,0,10,lambda m,d,v:piano(m,d,v),.16,oct=12,ring=2.4,pan=.35)
for i,c in enumerate(CH[:3]):
    t=o+.5+i*4*bt; add(wet,t,strings(c[0]+12,4*bt if i<2 else 2.2,.34,1.0,1.4,700),1.); [add(wet,t+j*bt+.02,guitar(n,2.6,.26),.7,-.3) for j,n in enumerate((c[1],c[2],c[3],c[2])) if t+j*bt<o+8.6]
for k in range(5): add(fx,o+.10+k*.24,tap(1,250,1600,60),.055,-.3+.05*k); add(fx,o+.21+k*.24,tap(1,250,1600,60),.045,-.3+.05*k)
for k in range(2): t=o+1.3+k*4.05; add(fx,t,brush(1.7,180,900,'both'),.040); add(fx,t+1.95,brush(1.8,120,650,'both'),.034)
add(fx,o+4.2,brush(.5,900,3800,'out'),.030); add(fx,o+6.0,brush(.5,700,3200,'both'),.022)
# ============================================================ 03-07 the run: everything is locked to her stride (3.4 per second)
o=off['03']; st=1/3.4; bt=2*st; end=off['06']
nst=int((end-o)/st)
for n in range(nst):
    t0=o+(n+.78)*st; u=min(1,n/8); q4=off['04']+1.25<t0<off['05']
    if q4: continue
    add(dry,t0,drum(.55+.3*u,64 if n%4 else 52,8,.3),.42*(.55+.45*u)); add(fx,t0,tap(1,300,2600,60),.16); add(fx,t0-st*.30,tap(.8,500,4200,80),.10,-.3); add(fx,t0-st*.17,tap(.8,500,4200,80),.12,.3)
    if n>=8 and n%2: add(dry,t0,filt(tap(1,1200,7500,34),None,8000),.10)
nb=int((end-o)/bt)
for b_ in range(nb):
    c=CH[(b_//4)%8]
    if off['04']+1.25<o+b_*bt<off['05']-.05: continue
    for j,n in enumerate((c[1],c[3],c[2],c[3])): add(wet,o+(b_+j/4)*bt+hum(.004),guitar(n+(12 if j==3 else 0),.7,.5+.2*(j==0)),.62,-.35+.2*j)
    if b_%2==0: add(dry,o+b_*bt,guitar(c[0]+12 if c[0]<40 else c[0],1.3,.8),.62); add(dry,o+b_*bt,strings(c[0],1.1,.9,.05,.25,700),.55)
g4=off['04']+1.25; 
theme(o+4*bt,bt,0,5,piano,.72,ring=1.2); theme(o+4*bt,bt,0,5,piano,.4,oct=12,ring=1.2,pan=.2)
for i,c in enumerate(CH[1:3]): [add(wet,o+(4+4*i)*bt,strings(n+12,4*bt-.4,.42+.1*i,.35,.4,2200),.8) for n in c[1:]]
t=off['04']; add(fx,t-.05,brush(1.25,300,7000,'in'),.40); add(dry,t+1.25,drum(1,48,4,.5),.9); add(dry,t+1.25,barks[0],.75); add(wet,t+1.25,barks[0],.35)
for i,x in enumerate((0,1.15,2.3)):
    t=off['05']+x; add(dry,t+.10,drum(1,56-4*i,5,.8),.85); add(fx,t,brush(.13,500,6000,'in'),.5,(-.6,0,.6)[i]); [add(wet,t+.10,strings(n,.95,.75,.03,.3,2600),.8) for n in ((50,57,62,66),(47,55,62,67),(49,57,64,69))[i]]
    for j,m in enumerate(((74,78,81,86),(74,79,83,86),(76,81,85,88))[i]): add(wet,t+.10+j*st/2,piano(m,1.4,.6))
r=filt(noise(1.2),1500,8000)*env(int(1.2*SR),.05,.4); add(fx,off['05']+.1,r,.05,-.6)
# 06 the leap: the drums let go of the ground
o=off['06']; add(dry,o+.5,drum(1,50,3.5,.5),.8); add(fx,o+.45,brush(1.6,250,3000,'out'),.34); add(fx,o+2.0,brush(3.4,200,1500,'both'),.12)
for i,(c,d) in enumerate((((50,57,62,66,69),1.6),((43,55,62,67,71),1.65),((45,57,64,69,73),1.55))): [add(wet,o+.55+[0,1.62,3.27][i],strings(n,d,.62,.35,.7,2400+500*i),.85) for n in c]
theme(o+.55,.41,8,16,piano,.62,oct=0,ring=2.4); theme(o+.55,.41,8,16,piano,.40,oct=12,ring=2.4,pan=.3)
for k in range(24): add(wet,o+.6+k*.195,guitar((62,66,69,74,78,74,69,66)[k%8]+(5 if 8<=k<16 else -1 if k>=16 and k%8 in(0,4) else 0),1.2,.38),.5,math.sin(k*.6)*.6)
# 07 home
o=off['07']; add(fx,o,brush(1.36,200,5000,'in'),.42); add(dry,o+1.36,drum(1,44,2.6,.8),1.1); [add(wet,o+1.36,strings(n,1.2,.8,.03,1.7,3000),.9) for n in(38,50,57,62,66,69,74)]; [add(wet,o+1.36+hum(.01),piano(m,4,.8)) for m in(38,50,62,66,69,74,78)]
for m,x,v in((69,2.0,.34),(74,2.35,.34),(76,2.62,.34),(78,2.95,.42),(74,3.7,.30)): add(wet,o+x,piano(m,3.4,v))
[add(wet,o+1.9,strings(n,2.3,v,.6,.7,1300),1.) for n,v in((43,.7),(50,.5),(59,.45),(66,.42))]; [add(dry,o+2.0+.88*k,heart(1),.34) for k in range(3)]; add(fx,o+2.6,brush(1.1,700,2800,'out'),.030)
# ============================================================ 08-09 the bad years, the wave
o=off['08']; L=14.6; rn=filt(noise(L),1800,9000)*.6+filt(noise(L),400,1500)*.35; k=T(L)[:len(rn)]; e=np.interp(k,[0,.8,2.4,9,10.45,10.55,13.2,L],[0,.05,1,1.3,1.6,.12,.10,0]); add(fx,o,rn*e,.055); add(fx,o,filt(noise(L),1800,9000)*e,.03,.8)
for k in range(150): t=o+1+rng.random()*9.3; add(fx,t,tap(rng.random()**3,1500,6000,160),.10,rng.uniform(-1,1))
t=T(2.2); gl=np.sin(2*np.pi*np.cumsum(294*2**(-t*.9))/SR)*np.exp(-t*1.3); add(wet,o,gl,.10); [add(wet,o+.3,strings(n,6.5,.55,2.,1.8,480),1.) for n in(35,42,47)]; [add(wet,o+6.6,strings(n,4.0,.75,2.4,.15,700),1.) for n in(35,41,47,53)]
add(wet,o+2.2,piano(66,4,.26)); add(wet,o+3.1,piano(62,4,.22))
s=off['09']; [add(fx,s+x,nail_(i),.9,-.4+.15*i) for i,x in enumerate((.1,.55,1.0,1.45))]; add(wet,s+2.35,piano(69,3,.34)); add(wet,s+2.95,piano(74,3,.30))
wv=filt(noise(5.6),40,600); k=np.linspace(0,1,len(wv)); add(fx,s+1.4,wv*k**2.4*env(len(wv),.5,.05),.85); w2=filt(noise(5.6),900,5000)*k**4; add(fx,s+1.4,w2,.28)
for i,b in enumerate((4.1,4.75,5.35,5.85)): add(dry,s+b,barks[i],(.62,.68,.74,.85)[i]); add(wet,s+b,barks[i],.35); add(dry,s+b,drum(1,60,7,.3),.45+.1*i)
add(dry,s+6.52,drum(1,36,1.8,.9),1.5); cr=noise(3.2); k=T(3.2); add(fx,s+6.5,filt(cr,50,2600)*np.exp(-k*2.6),.75); add(fx,s+6.6,filt(noise(3.0),30,260)*env(3*SR,.1,1.6),.55)
for k in range(3): add(dry,s+7.15+k*.98,heart(1),.62)
add(wet,s+7.5,piano(66,3.5,.30)); add(wet,s+8.3,piano(69,3.5,.30)); add(wet,s+9.0,piano(74,4,.34)); add(wet,s+7.6,strings(50,2.4,.4,1.2,1.4,900),1.); add(wet,s+7.6,strings(57,2.4,.34,1.2,1.4,900),1.)
# ============================================================ 10 the years: the same gallop, running out
o=off['10']; ts=np.arange(0,10.8,1/480); ea=np.clip((ts-1.2)/6.8,0,1); ea=ea*ea*(3-2*ea); ph=np.cumsum(3.2*(1-ea)+.95)/480; tm=lambda p:o+float(np.interp(p,ph,ts))
for n in range(int(ph[-1])):
    t=tm(n+.78); u=(t-o)/10.8; sp=np.interp(t-o,ts,3.2*(1-ea)+.95)/4.15; add(dry,t,drum(.8,62,8,.2),.40*sp**1.2+.02); 
    if t-o<4.4: add(fx,t,tap(1,300,2600,60),.13*sp); add(fx,t-.09,tap(.8,500,4200,80),.09*sp,-.3)
    else: add(fx,t+hum(.03),tap(1,900,4500,120),.055,-.2); add(fx,t+.17+abs(hum(.05)),tap(1,900,4500,120),.045,.2)
gone=0
for j in range(int(ph[-1]*2)):             # guitar: an eighth per half stride, and holes that grow
    t=tm(j/2); u=(t-o)/10.8; c=CH[(j//16)%8]; keep=rng.random()>u**1.1*1.02
    if keep: add(wet,t,guitar((c[1],c[3],c[2],c[3])[j%4]+(12 if j%4==3 else 0),.9+u,.52-.2*u),.6,-.3+.2*(j%4))
    if j%8==0 and u<.75: add(dry,t,strings(c[0],1.2+u,.7*(1-u),.08,.5,600),.6)
for m,s_,d in TH[:22]:                      # the melody loses its notes with her curls
    t=tm(2+s_*1.05); u=(t-o)/10.8
    if t<o+10.6 and s_ not in(5,9.5,13,17,18,20,21): add(wet,t+hum(.01+.05*u),piano(m,2.2+1.5*u,.60-.32*u))
for x,v in((11.06,1.),(12.92,.72)): add(dry,o+x,soft(1),.34*v); add(wet,o+x+.03,_piano(38 if x<12 else 43,5,.20),.8*v)
add(fx,o+11.95,brush(.6,300,1600,'both'),.045); add(fx,o+13.5,brush(.6,300,1600,'both'),.05); [add(fx,o+x,filt(nail_(i),500,2600),.26) for i,x in enumerate((12.35,12.62,13.85,14.1))]
add(wet,o+14.85,piano(78,5,.30))
# ============================================================ 11 held
o=off['11']; tide=filt(noise(4.4),40,420); add(fx,o,tide*env(len(tide),2.2,1.4),.42)
[add(wet,o+1.5,strings(n,3.0,v,1.0,1.0,900),1.) for n,v in((43,.8),(50,.6),(59,.5),(62,.45))]; [add(wet,o+4.3,strings(n,3.6,v,.9,1.6,1100),1.) for n,v in((38,.85),(50,.55),(57,.5),(66,.5))]
for k in range(8): add(dry,o+1.6+k*(.92+.03*k),heart(1),.40)
for m,x,v in((62,2.9,.3),(66,3.6,.32),(69,4.4,.36),(74,5.3,.36),(71,6.3,.33),(69,7.2,.30)): add(wet,o+x,piano(m,4,v))
for k in range(3): add(fx,o+5.8+k*1.05,brush(.85,900,4200,'both'),.035)
# ============================================================ n2 now my legs are yours
o=off['n2']; bt=.62; D_=10.6; ts=np.arange(0,D_,1/96); es=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1)); sp=(1-.62*es((ts-5)/.5)*(1-es((ts-7)/.5)))*(.35+.65*es(ts/1.2)); rt=np.cumsum(sp)/96
z=o+.06; theme(z,bt,0,16,piano,.66,ring=1.5); theme(z,bt,4,16,piano,.36,oct=12,ring=1.6,pan=.25); 
for m,s_,d in TH:
    if 4<=s_<16: add(wet,z+s_*bt,strings(m,d*bt+.05,.50,.12,.35,3000),.75)
for i,c in enumerate(CH[:4]):
    t=z+i*4*bt; g_=(.45,.75,1.,.8)[i]
    for j in range(16):
        if t+j*bt/4<o+9.4: add(wet,t+j*bt/4+hum(.004),guitar((c[1],c[3],c[2],c[3])[j%4]+(12 if j%4==3 else 0),.7,.42+.18*(j%4==0)),.55*g_,-.35+.2*(j%4))
    [add(wet,t,strings(n,4*bt-.1,.55*g_,.25,.5,1700+500*i),.8) for n in c[1:]]; add(dry,t,strings(c[0],4*bt-.1,.8*g_,.08,.3,700),.6); add(dry,t+2*bt,guitar(c[0]+12,1.2,.7),.5)
for n in range(40):
    r_=(n+.35)/2.94
    if r_>rt[-1]: break
    x=float(np.interp(r_,rt,ts)); q=float(np.interp(x,ts,sp)); 
    if x>10.1: break
    add(dry,o+x,drum(.9,58 if n%2 else 50,6.5,.35),.40*(.6+.5*(x>2.2))*(1 if x<8.8 else .5)); add(fx,o+x,tap(1,250,2200,55),.12)
    if x>2.2 and q>.8: add(fx,o+x+.17,tap(1,1200,7500,40),.05,.3)
add(dry,o+2.42,drum(1,46,3,.6),.8); add(fx,o+1.4,brush(1.05,300,6000,'in'),.24); add(fx,o+4.9,brush(2.8,250,2600,'both'),.13); add(dry,z+8*bt,drum(1,44,2.6,.5),.9)
for k in range(3): add(fx,o+5.6+k*.8,brush(.5,700,3000,'both'),.040,.2)
dk=filt(noise(2.6),35,260); add(fx,o+8.3,dk*env(len(dk),1.7,.8),.55); add(wet,o+9.7,strings(38,1.6,.55,.6,1.8,420),1.)
# ============================================================ 12 the door
o=off['12']; dr=creak(2.6); add(dry,o+.15,dr,1.7); add(wet,o+.15,dr,.8); [add(wet,o+.9,strings(n,6.8,v,2.4,3.,1500,.4),1.) for n,v in((62,.26),(69,.22),(81,.12))]
def steps(t0,t1,per,g): 
    t=t0; i=0
    while t<t1 and t0>0: add(fx,t,nail_(i),g,.15); add(wet,t,nail_(i),g*.5); t+=per*(1+.18*rng.normal()); i+=1
steps(o+1.1,o+2.5,.42,.55); add(fx,o+2.75,brush(.25,200,1600,'out'),.08); steps(o+3.4,o+5.5,.46,.50)
add(wet,o+2.0,piano(57,4,.24)); add(wet,o+4.2,piano(62,5,.24))
# 13 she looks back
o=off['13']; [add(wet,o+.9,strings(n,3.9,v,1.3,1.4,1000),1.) for n,v in((43,.5),(55,.36),(59,.36))]
for m,x,v in((69,1.5,.34),(74,2.3,.34),(76,2.75,.32),(78,3.2,.42)): add(wet,o+x,piano(m,5,v))
add(fx,o+2.9,brush(1.1,500,2400,'in'),.022); add(fx,o+4.0,brush(1.3,400,1800,'out'),.028)
# 14 through
o=off['14']; steps(o+.1,o+2.2,.45,.38); [add(wet,o+x,piano(m,6,v)) for m,x,v in((76,.5,.32),(74,1.4,.28),(71,2.4,.24))]
[add(wet,o+3.9,strings(n,2.9,v,2.6,1.6,2600,.5),1.) for n,v in((45,.7),(57,.6),(64,.55),(69,.5),(73,.45),(76,.4),(81,.3))]; add(fx,o+4.0,brush(2.9,1500,9000,'both'),.05)
# ============================================================ n3 every white thing is her
o=off['n3']; bt=.78; theme(o+1.2,bt,0,8,guitar,.62,ring=2.6); theme(o+1.2+8*bt,bt,8,12,piano,.40,ring=2.2)
for i,x in enumerate((.35,1.65,2.95)): add(fx,o+x,brush(.5,300,3200,'out'),.10,(-.6,0,.6)[i]); add(dry,o+x+.05,drum(1,52,6,.3),.26)
L=8.; rn=filt(noise(L),1800,8000)*env(int(L*SR),.8,3.5); add(fx,o+.4,rn,.020,-.6)
for i,c in enumerate(CH[:3]): [add(wet,o+1.2+i*4*bt,strings(n,4*bt-.1,.30+.06*i,.9,1.2,1300),1.) for n in c[1:]]; [add(wet,o+1.2+i*4*bt,strings(c[0]+12,4*bt,.30,.9,1.2,600),1.) for i,c in enumerate(CH[:3])]
nail=[nail_(k) for k in range(4)]
for k in range(20):                          # nobody draws her, but she can be heard
    x=2.75+k*.105; 
    if x<4.8: add(wet,o+x,nail[k%4],.55,-.8+1.4*(x-2.75)/2)
add(wet,o+6.98,barks[1],.17,.55); add(wet,o+7.3,nail[1],.5,.6)
for k in range(7): add(wet,o+8.0+k*.29,nail[k%4],.42,.6)
for k in range(13): add(fx,o+.4+k*.62,brush(.14,250,2000,'out'),.045,-.8+.12*k)
# ============================================================ 15 the page is her
o=off['15']; bt=.70; z0=o+.9
for k in range(9): add(fx,o+.3+k*.52,brush(.16,250,2200,'out'),.075,-.5+.06*k)
theme(z0,bt,0,16,piano,.42,ring=2.2); theme(z0,bt,8,16,piano,.18,oct=12,ring=2.2,pan=.3); theme(z0+16*bt,bt,16,34,piano,.58,ring=2.0); theme(z0+16*bt,bt,16,34,piano,.28,oct=12,ring=2.0,pan=.3)
for m,s_,d in TH:
    if s_>=16: add(wet,z0+s_*bt,strings(m,d*bt+.06,.34 if s_<24 else .46,.14,.45 if s_<30 else 2.4,2600),.8)
for i,c in enumerate(CH):
    t=z0+i*4*bt; v=(.14,.20,.27,.36,.48,.56,.64,.70,.58)[i]; d=4*bt-.12 if i<8 else 3.4
    if 1<=i<8: [add(wet,t+(j+1)*bt*.5+hum(),guitar(n,1.8,.26+.02*i),.6,-.35) for j,n in enumerate((c[1],c[2],c[3],c[2]+12,c[3],c[2],c[1]))]
    add(wet,t,piano(c[0],4.5,.32+.03*i)); add(wet,t,piano(c[0]+12,4,.24+.015*i)); [add(wet,t,strings(n,d,v*w,.7,1.1 if i<8 else 2.6,1200+130*i),1.) for n,w in((c[0],1.),(c[1],.8),(c[2],.75),(c[3],.7),(c[2]+12,.5 if i>4 else 0)) if w]
add(fx,o+8.8,brush(4.6,160,1300,'both'),.13); add(fx,o+10.6,brush(1.5,1800,8000,'in'),.035)           # the sky soaks in
add(dry,z0+16*bt,drum(1,46,2.6,.12),.50); add(dry,z0+24*bt,drum(1,44,2.4,.12),.55); add(dry,z0+30*bt,drum(1,40,2.0,.10),.60)
for k,c in enumerate(scenes.cast()):                          # every rider has a note, and it sounds where they are
    x=c[1]/960-1; add(wet,o+c[6]+.55,celesta((86,81,78,90,93,88,83,85,74,78)[k],3,.34 if c[5]==0 else .28),.8,.95*x); 
    if c[5]: add(fx,o+c[6]+.2,brush(3.6,200,1200,'both'),.05,.9*x)
for x,ns,p_ in((17.6,(81,86),-.75),(19.6,(83,88),.8),(20.25,(78,81,86),-.05)): [add(wet,o+x+i*.16,celesta(n,2.4,.40),.8,p_) for i,n in enumerate(ns)]
for x,b_,g_,p_ in((18.5,2,.055,-.8),(20.6,3,.045,.85),(25.3,1,.12,.05)): add(wet,o+x,barks[b_],g_,p_)
for x in(8.6,11.5,14.4,17.3,20.2,23.1,26.0): add(fx,o+x,brush(1.25,350,1900,'both'),.024); add(fx,o+x+1.3,brush(1.2,250,1300,'both'),.018)
add(wet,o+25.9,piano(78,4,.24)); add(wet,o+26.5,piano(81,4,.20)); add(wet,o+27.1,piano(86,5,.17)); add(wet,o+28.42,np.sin(2*np.pi*(420*T(.5)+1800*T(.5)**2))*np.exp(-T(.5)*22)*(1-np.exp(-T(.5)*900)),.30)
# ============================================================ around the head
sw=lambda d,lo,hi:filt(noise(d),lo,hi,1)*np.sin(np.linspace(0,np.pi,int(d*SR)))**1.4
def ghost(t,m,d,v,p=0.): y=_piano(m,d,.5)[::-1]; y=y*np.linspace(0,1,len(y))**1.5; add(wet,t-len(y)/SR,y,v,p)     # a note that arrives from the future
airs=filt(noise(TOT),120,900,1); lf=np.interp(np.arange(len(airs))/SR,np.linspace(0,TOT,80),rng.random(80)); q=np.stack([airs*(.4+.6*lf),np.roll(airs,int(.017*SR))*(1-.6*lf)],1)*.0060; add(fx,0,q)
for t,m,p in((off['01']+7.45,74,-.5),(off['02']+.15,69,.5),(off['n1']+.5,69,-.6),(off['06']+.55,78,.6),(off['07']+1.36,86,0),(off['11']+1.5,71,-.4),(off['n2']+2.42,81,.5),(off['13']+3.2,78,.4),(off['n3']+1.2,69,-.6),(off['15']+.9+16*.7,81,.4),(off['15']+.9+30*.7,86,0)): t>0 and ghost(t,m,1.7,.75,p)
a=off['01']; travel(fx,a+6.4,sw(1.3,400,5000),.22,-1,1); travel(fx,a+6.8,sw(1.2,300,3000),.20,1,-1)
a=off['03']; [travel(fx,a+k*1.32,sw(1.25,250,2600),.10,1,-1,.15,.5) for k in range(6)]                  # the city goes past her ears
a=off['05']; [travel(fx,a+x,sw(.9,300,4000),.22,(-1)**i,-(-1)**i) for i,x in enumerate((0,1.15,2.3))]
a=off['06']; travel(fx,a+.4,sw(3.6,180,2200),.26,-1,1,.1,.7)
a=off['09']; travel(fx,a+1.6,sw(5.2,50,900),.70,-1,.2,.9,0.); travel(fx,a+6.5,sw(2.6,80,1600),.55,-1,1,0,.6); travel(fx,a+6.7,sw(2.8,80,1600),.45,1,-1,0,.6)
a=off['10']; [travel(fx,a+k*1.5,sw(1.4,250,2000),.070*(1-k/7),1,-1,.2,.6) for k in range(6)]
a=off['11']; [add(fx,a+3.2+k*1.9,sw(1.6,250,1500),.050,-.35) for k in range(3)]                           # breath, close to the left ear
a=off['n2']; [travel(fx,a+1.2+k*1.05,sw(1.0,280,3000),.11,1,-1,.1,.5) for k in range(8)]; travel(fx,a+8.4,sw(2.4,40,420),.8,1,-1,.6,0)
a=off['n3']; [travel(wet,a+2.75+k*.52,sw(.5,900,5000),.05,-1+k*.42,-.6+k*.42) for k in range(4)]
a=off['15']; travel(fx,a+8.8,sw(5.0,150,1500),.24,-1,1,.7,.2); travel(fx,a+12.0,sw(9.,200,1100),.09,1,-1,.6,.5); [add(dry,a+12.1+k*1.05,heart(1),.20) for k in range(14)]
# ============================================================ the scenes that are only its own
def bed(o,d,mood,j):
    """the same tune, further along each time, so the whole film is one song"""
    ph=(0,16,8,24)[j%4]; n=8
    if mood=='alegre':
        bt=.50; n=int(min(16,(d-.5)//bt)); theme(o+.1,bt,ph%32,ph+n,piano,.58,ring=1.5); theme(o+.1,bt,ph,ph+n,piano,.28,oct=12,ring=1.5,pan=.3)
        for b_ in range(n):
            c=CH[((ph+b_)//4)%8]; u=.75+.25*min(1,b_/6)
            for q in range(4): add(wet,o+.1+(b_+q/4)*bt+hum(.004),guitar((c[1],c[3],c[2],c[3])[q]+(12 if q==3 else 0),.7,.42+.14*(q==0)),.55*u,-.35+.2*q)
            add(dry,o+.1+b_*bt,drum(.8,60 if b_%2 else 50,7,.3),.30*u); add(fx,o+.1+(b_+.5)*bt,tap(1,1200,7500,45),.05,.3)
            if b_%4==0: [add(wet,o+.1+b_*bt,strings(m,4*bt-.1,.34,.2,.5,1900),.8) for m in c[1:]]; add(dry,o+.1+b_*bt,strings(c[0],4*bt-.1,.6,.08,.3,700),.55)
        c=CH[((ph+n)//4)%8]; [add(wet,o+.1+n*bt+hum(.01),piano(m,3.,.42)) for m in c]
    elif mood=='triste':
        c=CH[4+j%3]; [add(wet,o+.2,strings(m,d-.8,v,1.6,1.4,800),1.) for m,v in((c[0],.6),(c[1],.45),(c[2],.40))]; theme(o+.8,.98,ph,ph+int((d-1.6)/.98),piano,.34,ring=2.6)
    else:
        bt=.78; n=int((d-.9)//bt); theme(o+.4,bt,ph,ph+n,guitar if j%2 else piano,.50,ring=2.4); theme(o+.4,bt,ph,ph+n,piano,.18,oct=12,ring=2.4,pan=.35)
        for i in range(0,n,4): c=CH[((ph+i)//4)%8]; L_=min(4,n-i)*bt; [add(wet,o+.4+i*bt,strings(m,L_,.32,.8,1.1,1200),1.) for m in c[1:]]; add(wet,o+.4+i*bt,piano(c[0]+12,4,.30)); [add(wet,o+.4+(i+k*.5+.5)*bt,guitar(m,2.2,.28),.65,-.3) for k,m in enumerate((c[1],c[2],c[3],c[2],c[1],c[2],c[3])) if k*.5+.5<L_/bt]
pop=lambda f=420:(lambda t:np.sin(2*np.pi*(f*t+900*t*t*2))*np.exp(-t*22)*(1-np.exp(-t*900)))(T(.5))
def splash(): t=T(2.2); return filt(noise(2.2),250,5200)*(np.exp(-t*3.2)+.4*np.exp(-t*1.2)*np.sin(t*37)**2)*(1-np.exp(-t*260))*.5
for j,(n,mood) in enumerate(beats.MOOD.items()):
    if n not in off: continue
    o=off[n]; nm=next(x[0] for x in beats.SHOTS if x[0][:2]==n); d=next(x[1] for x in beats.SHOTS if x[0][:2]==n); bed(o,d,mood,j)
    if 'llegada' in nm:
        for x in(.5,.62,.75,1.2,1.33): add(fx,o+x,tap(1,150,1500,50),.14,.1*math.sin(x*40))
        add(wet,o+1.7,pop(),.30); add(fx,o+4.5,brush(.6,300,4000,'both'),.14)
        if beats.plain(cfg.STORY['beats'][int(n[1:])-1].get('from','')) in('calle','campo','lluvia','abandono'): add(fx,o,filt(noise(d),1500,9000)*env(int(d*SR),.8,1.2),.035)
    elif 'juego' in nm: travel(fx,o+.5,brush(1.9,500,5000,'both'),.22,-.8,.8); add(dry,o+3.0,drum(1,58,6,.3),.5); add(wet,o+3.0,pop(520),.22); add(wet,o+5.35,barks[0],.28,.1)
    elif 'viaje' in nm: [travel(fx,o+k*1.1,brush(1.1,250,3500,'both'),.13,1,-1,.1,.5) for k in range(5)]; m_=filt(noise(d),45,190)*env(int(d*SR),.5,.9); add(fx,o,m_,.22)
    elif 'espera' in nm:
        for k in range(8): add(fx,o+.4+k*.55,tap(1,1800,5200,150),.05,.4)
        add(dry,o+4.6,creak(1.2),.8,.5); add(wet,o+5.15,barks[1],.40); [add(wet,o+5.2+i*.09,piano(m,3,.5)) for i,m in enumerate((62,66,69,74,78,81))]
    elif 'travesura' in nm: add(wet,o+3.70,celesta(98,1.4,.5),.5,.2); add(fx,o+3.95,brush(.35,300,5000,'out'),.25); add(dry,o+4.2,soft(1),.30); [add(fx,o+4.7+k*.22,tap(1,200,1500,60),.10,.6) for k in range(3)]
    elif 'agua' in nm: add(fx,o+1.28,splash(),.55); add(dry,o+1.28,drum(1,48,5,.3),.5); add(fx,o+1.4,filt(noise(d-1.4),300,2600)*(.5+.5*np.sin(T(d-1.4)[:len(noise(d-1.4))]*4))*env(int((d-1.4)*SR),.6,.8),.045)
    elif 'amigo' in nm: add(wet,o+1.62,pop(),.20); add(wet,o+3.2,barks[2],.24,-.3); add(wet,o+6.1,piano(74,3,.3))
    elif 'baile' in nm: [add(fx,o+k*.31,tap(1,900,6500,70),.12 if k%2 else .05,.4*(-1)**k) for k in range(int(d/.31)-1)]
# the second shake, and the name being painted
o=off['01']
for k in range(9): add(fx,o+8.52+k*.066,brush(.075,500+900*(k%2),6500,'both'),.24*(math.sin(k/9*math.pi)+.25),.7*(-1)**k)
for k in range(10): add(fx,o+8.95+k*.0667,brush(.10,300,2600,'both'),.10,-.25+.05*k)
for m_,x in((69,8.97),(74,9.13),(78,9.30),(81,9.62)): add(wet,o+x,piano(m_,3,.34))
# --- everybody plays ----------------------------------------------------------
def _play(j): b,t,x,g,pan=j; return b,t,x(),g,pan
with ThreadPool(max(2,min(12,os.cpu_count() or 4))) as pool:
    for b,t,x,g,pan in pool.imap(_play,JOBS): add(b,t,x,g,pan)
# --- room, tape, master -----------------------------------------------------
n=int(3.6*SR); t=np.arange(n)/SR
if 1:                               # a real hall: first the walls, then the air; the highs die sooner
    def tail():
        y=sum(filt(rng.standard_normal(n),lo,hi)*np.exp(-t*k)*g_ for lo,hi,k,g_ in((110,400,1.5,1.),(400,1600,1.75,.95),(1600,4500,2.7,.75),(4500,10000,4.6,.5))); y*=(1-np.exp(-np.clip(t-.022,0,9)*38)); 
        for _ in range(14): d_=int((.011+.075*rng.random())*SR); y[d_:d_+3]+=np.array([.4,1,.4])*rng.choice([-1,1])*9*(1-d_/SR*8)
        return y
    ir=np.stack([tail(),tail()],1)
ir/=np.sqrt((ir**2).sum(0))
rev=np.stack([fftconvolve(wet[:,i]+.18*fx[:,i]+.10*dry[:,i],ir[:,i])[:N] for i in range(2)],1)
mix=filt(dry*.55+wet*.66+fx*1.05+rev*.58,28,None)[:int(TOT*SR)]
m_=mix.mean(1,keepdims=True); sd=mix-m_; mix=m_+(sd-filt(sd,None,130))*1.18*.74      # wide above, solid below, and it still adds up on a phone
f=int(1.6*SR); mix[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]**2
# --- master: ride the level by hand, then to -16 LUFS ------------------------
import subprocess,re
from media import FFMPEG
OUT=os.path.join(cfg.PROJECT,'build'); os.makedirs(OUT,exist_ok=True)
P=[(0,1.5)]+[(off[k]+x,g) for k,x,g in(('02',0,1.5),('n1',0,1),('03',0,0),('07',1.3,0),('07',1.4,-2),('08',0,0),('10',0,0),('10',10,1.5),('11',0,2),('n2',0,1.5),('12',0,2),('14',4,2),('n3',0,2),('15',0,2),('15',3,2.5),('15',12,1.5),('15',24,1.5)) if k in off]+[(off[k]+.2,.3 if m=='alegre' else 2.) for k,m in beats.MOOD.items() if k in off]+[(TOT,3.)]
P.sort(); g=np.interp(np.arange(len(mix))/SR,[p[0] for p in P],[p[1] for p in P]); mix*=10**(g/20)[:,None]; mix/=np.abs(mix).max()/.95; raw=os.path.join(OUT,'raw.wav'); fin=os.path.join(OUT,'master.wav'); wf.write(raw,SR,(mix*32767).astype(np.int16))
def lufs(f): x=subprocess.run([FFMPEG,'-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,errors='replace').stderr; return float(re.findall(r'I:\s+(-[\d.]+)',x)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',x)[-1])
l,_=lufs(raw); subprocess.run([FFMPEG,'-y','-loglevel','error','-i',raw,'-af',f'volume={-16-l:.2f}dB,alimiter=limit=0.84:attack=4:release=120:level=false','-ar','48000',fin],check=True); l,pk=lufs(fin); c=np.corrcoef(mix[::7,0],mix[::7,1])[0,1]
print(f'sound: {len(mix)/SR:.1f} s, {l} LUFS, peak {pk} dB, stereo correlation {c:.2f}')

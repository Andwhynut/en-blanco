"""The animal is the paper: a hole in the ink, drawn with as few lines as it needs.

One pose vocabulary (stand, sit, sleep, walk, gallop...) drives four body plans:
quad (anything on four legs), bird, fish and snake. SPEC says what this one looks like."""
import numpy as np, cv2, math
import cfg, ink
from ink import *
def rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
class Cam:
    def __init__(s,pos,look,fov=38,roll=0,shift=(0,0)):
        s.p=np.array(pos,float); f=np.array(look,float)-s.p; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r)+1e-9; u=np.cross(r,f)
        c,q=np.cos(roll),np.sin(roll); s.r,s.u,s.f=r*c+u*q,u*c-r*q,f; s.k=H/2/np.tan(np.radians(fov/2)); s.sh=shift
    def __call__(s,P):
        d=np.asarray(P,float)-s.p; z=np.maximum(d@s.f,.05); return np.stack([W/2+s.sh[0]+(d@s.r)/z*s.k,H/2+s.sh[1]-(d@s.u)/z*s.k],-1),z
def fib(n):
    i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; return np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1)
def ik(a,b,l1,l2,bend):
    """2-bone leg in the x/y plane, bend=+1 knee forward, -1 elbow back."""
    d=b-a; L=np.linalg.norm(d); m=(l1+l2)*.995
    if L>m: b=a+d/L*m; d=b-a; L=m
    c=np.clip((l1*l1+L*L-l2*l2)/(2*l1*L+1e-9),-1,1); h=l1*math.sqrt(max(0,1-c*c)); u=d/L; n=np.array([-u[1],u[0],0]); n=n*np.sign(n[0]*bend+1e-9); k=a+u*l1*c+n*h; return (k if k[1]>.05 else a+u*l1*c-n*h),b
# ---------------------------------------------------------------- who it is
BASE=dict(plan='quad',coat='curly',skull='puff',ears='floppy',ear_size=1.,muzzle=1.,snout=1.,legs=1.,body=1.,length=1.,neck=1.,head=1.,tail='stub',tail_size=1.,
    eyes='front',eye_size=1.,eye_color=None,nose='dog',nose_color='#f08a86',beak=None,beak_color=None,upright=.9,whiskers=False,horns=False,mane=False,shell=False,crest=False,collar='harness',collar_color=None,topknot=0.,thin=0.,fur=None,bandana=None,marks=[])
_d=dict(skull='skull',coat='smooth',tail='long',collar='collar',nose_color='#1c181c')
PRESET={
 'caniche':dict(), 'perro':dict(_d,ears='fold',snout=1.15,body=1.06,neck=.92,head=1.04), 'labrador':dict(_d,ears='drop',ear_size=1.1,body=1.14,snout=1.35,muzzle=.95,neck=.88,head=1.10), 'pastor':dict(_d,ears='pointy',coat='fluffy',tail='bushy',muzzle=1.15), 'husky':dict(_d,ears='pointy',ear_size=.85,coat='fluffy',tail='curl'),
 'galgo':dict(_d,ears='fold',ear_size=.8,legs=1.35,body=.78,muzzle=1.4,neck=1.25,head=.88), 'salchicha':dict(_d,ears='drop',legs=.45,length=1.3,body=.82,muzzle=1.25), 'carlino':dict(_d,ears='fold',ear_size=.8,legs=.7,muzzle=.35,body=1.05,tail='curl',tail_size=.7,head=1.1), 'chihuahua':dict(_d,ears='pointy',ear_size=1.25,legs=.95,body=.75,length=.88,muzzle=.6,head=1.05), 'lanudo':dict(_d,ears='drop',coat='fluffy',tail='bushy'),
 'gato':dict(_d,ears='pointy',ear_size=.82,muzzle=.28,snout=.82,legs=.85,body=.86,neck=.8,head=1.02,nose='cat',nose_color='#e58f8c',whiskers=True,eye_color='#b9b13a',eye_size=1.02), 'gato persa':dict(_d,ears='pointy',ear_size=.6,muzzle=.2,snout=.8,legs=.65,body=1.02,neck=.6,head=1.15,nose='cat',nose_color='#e58f8c',whiskers=True,coat='fluffy',tail='bushy',eye_color='#d98a2b',eye_size=1.08),
 'conejo':dict(_d,ears='long',tail='pom',muzzle=.4,legs=.60,body=1.05,length=.8,neck=.4,head=.95,nose='cat',nose_color='#e59a98',whiskers=True,eyes='side',collar='none'), 'hamster':dict(_d,ears='round',ear_size=.8,tail='none',muzzle=.25,legs=.34,body=1.12,length=.72,neck=.2,head=1.0,nose='cat',nose_color='#e59a98',whiskers=True,eyes='side',eye_size=1.1,collar='none'),
 'cobaya':dict(_d,ears='round',ear_size=.8,tail='none',muzzle=.45,legs=.30,body=1.12,length=1.,neck=.2,head=1.,nose='cat',nose_color='#c98a84',eyes='side',collar='none',coat='fluffy'), 'huron':dict(_d,ears='round',ear_size=.7,muzzle=.55,legs=.42,body=.72,length=1.35,neck=1.1,head=.82,nose='cat',nose_color='#d98f8a',whiskers=True,tail_size=.8,collar='none'), 'nutria':dict(_d,ears='round',ear_size=.55,muzzle=.45,snout=1.25,legs=.45,body=.92,length=1.35,neck=1.05,head=.95,whiskers=True,tail_size=1.05,collar='none'), 'raton':dict(_d,ears='round',ear_size=1.4,muzzle=.8,snout=.6,legs=.34,body=.9,length=.8,neck=.2,head=.85,nose='cat',nose_color='#e59a98',whiskers=True,eyes='side',tail_size=.7,collar='none'), 'erizo':dict(_d,ears='round',ear_size=.6,tail='none',muzzle=.95,snout=.6,legs=.32,body=1.2,length=.8,neck=.1,head=.78,coat='spines',eyes='side',collar='none'),
 'caballo':dict(_d,ears='pointy',ear_size=.62,muzzle=2.1,snout=1.25,legs=1.55,body=1.08,length=1.22,neck=1.9,head=.82,tail='horse',mane=True,nose='horse',eyes='side',collar='none'), 'burro':dict(_d,ears='long',ear_size=.8,muzzle=1.9,snout=1.3,legs=1.25,body=1.05,length=1.1,neck=1.45,head=.9,tail='long',mane=True,nose='horse',eyes='side',collar='none'), 'cabra':dict(_d,ears='drop',ear_size=.8,muzzle=1.35,legs=1.05,neck=1.35,head=.85,tail='stub',horns=True,nose='horse',eyes='side',collar='none'), 'oveja':dict(coat='curly',skull='skull',ears='drop',ear_size=.8,muzzle=1.2,legs=.85,body=1.25,head=.85,tail='stub',nose='horse',eyes='side',collar='none'), 'cerdo':dict(_d,ears='fold',muzzle=.9,snout=1.35,legs=.6,body=1.3,neck=.4,head=1.1,tail='stub',nose='pig',nose_color='#f0a09a',eyes='side',eye_size=.8,collar='none'), 'vaca':dict(_d,ears='drop',muzzle=1.6,snout=1.45,legs=1.1,body=1.3,length=1.25,neck=.8,head=.95,horns=True,nose='horse',eyes='side',collar='none'),
 'tortuga':dict(_d,ears='none',tail='stub',muzzle=.35,snout=.8,legs=.42,body=1.05,length=.95,neck=1.1,head=.62,shell=True,nose='none',coat='scales',eyes='side',collar='none'), 'lagarto':dict(_d,ears='none',tail='long',tail_size=1.6,muzzle=.9,snout=1.1,legs=.38,body=.68,length=1.2,neck=.5,head=.72,nose='none',coat='scales',eyes='side',collar='none'), 'rana':dict(_d,ears='none',tail='none',muzzle=.4,snout=1.5,legs=.5,body=.95,length=.62,neck=.1,head=1.05,nose='none',coat='bare',eyes='side',eye_size=1.6,collar='none'),
 'loro':dict(plan='bird',coat='feathers',skull='skull',ears='none',beak='hooked',beak_color='#4a4448',eyes='side',tail='long',upright=.95,collar='none',nose='none',head=.98), 'periquito':dict(plan='bird',coat='feathers',skull='skull',ears='none',beak='hooked',beak_color='#d9a441',eyes='side',tail='long',upright=1.05,body=.86,head=.92,collar='none',nose='none'), 'cacatua':dict(plan='bird',coat='feathers',skull='skull',ears='none',beak='hooked',beak_color='#3c383c',eyes='side',tail='short',upright=1.0,crest=True,collar='none',nose='none'), 'canario':dict(plan='bird',coat='feathers',skull='skull',ears='none',beak='small',beak_color='#e5a08a',eyes='side',tail='short',upright=.7,body=.85,head=.85,collar='none',nose='none'), 'buho':dict(plan='bird',coat='feathers',skull='skull',ears='pointy',ear_size=.45,beak='small',beak_color='#3c383c',eyes='front',eye_size=1.9,eye_color='#e8a52a',tail='short',upright=1.15,body=1.15,head=1.3,collar='none',nose='none'), 'gallina':dict(plan='bird',coat='feathers',skull='skull',ears='none',beak='small',beak_color='#e0a23c',eyes='side',tail='fan',upright=.35,body=1.2,neck=1.5,head=.72,legs=1.3,crest='comb',collar='none',nose='none'), 'pato':dict(plan='bird',coat='feathers',skull='skull',ears='none',beak='flat',beak_color='#e8962e',eyes='side',tail='short',upright=.25,body=1.15,neck=1.9,head=.85,legs=.7,collar='none',nose='none'),
 'pez':dict(plan='fish',coat='scales',ears='none',eyes='side',eye_size=1.3,tail='fan',collar='none',nose='none',skull='skull',muzzle=.2), 'serpiente':dict(plan='snake',coat='scales',ears='none',eyes='side',tail='none',collar='none',nose='none',skull='skull',muzzle=.6,head=.62,snout=1.1)}
ALIAS=dict(poodle='caniche',dog='perro',cat='gato',rabbit='conejo',horse='caballo',parrot='loro',otter='nutria',turtle='tortuga',fish='pez',snake='serpiente',lizard='lagarto',iguana='lagarto',ferret='huron',duck='pato',hen='gallina',gallo='gallina',owl='buho',bird='canario',pajaro='canario',ninfa='cacatua',agapornis='periquito',frog='rana',mouse='raton',rata='raton',hedgehog='erizo',pig='cerdo',goat='cabra',sheep='oveja',cow='vaca',donkey='burro',pug='carlino',bulldog='carlino',dachshund='salchicha',greyhound='galgo')
def _norm(x): return str(x).lower().translate(str.maketrans('áéíóúü','aeiouu')).strip()
def make_spec(a):
    a=dict(a or {}); k=_norm(a.pop('species','caniche')); k=ALIAS.get(k,k)
    if k not in PRESET: raise SystemExit(f"film.json: unknown species '{k}'. Use the closest of: {', '.join(PRESET)}; then override what differs.")
    bad=[x for x in a if x not in BASE and x!='look_notes']
    if bad: raise SystemExit(f"film.json: unknown animal fields {bad}. Valid: {', '.join(BASE)}")
    return dict(BASE,**PRESET[k],species=k)|a
SPEC=make_spec(cfg.C.get('animal'))
# ---- poses. Everything is relative to the hips/withers; feet are targets ----
def stand(age=0.):
    return dict(x=0,y=0,z=0,yaw=0,pitch=0,roll=0,arch=.0+.09*age,hip=.52-.09*age,sho=.545-.03*age,neck=.95-.72*age,head=-.05-.35*age,turn=0.,tilt=0.,ear=0.,
        fl=(-.02,0),fr=(.05,0),hl=(-.05,0),hr=(.03,0),len=.66,sq=1.,mouth=.0,blink=0.,sway=0.,fly=0.,flap=0.)
def lerp(a,b,t):
    o={}
    for k in a:
        o[k]=tuple(np.array(a[k])*(1-t)+np.array(b[k])*t) if isinstance(a[k],tuple) else a[k]*(1-t)+b[k]*t
    return o
def gallop(ph,power=1.):
    """Four drawings: gathered, push, flight, landing. A bird flies them, a fish swims them."""
    ph0=ph; ph%=1; b=stand(); P=power
    K=[dict(b,y=.05*P,arch=.17*P,len=.54,pitch=-.02,neck=.72,head=.05,ear=.5,fl=(-.25,.13),fr=(-.17,.10),hl=(.36,.10),hr=(.29,.05),mouth=.4),
       dict(b,y=.04*P,arch=.05*P,len=.66,pitch=.10*P,neck=.85,head=.0,ear=.0,fl=(.27,.30),fr=(.20,.23),hl=(-.02,.0),hr=(.06,.0),mouth=.6),
       dict(b,y=.19*P,arch=-.07*P,len=.82,pitch=.05,neck=.74,head=-.02,ear=-.7,fl=(.50,.27),fr=(.42,.20),hl=(-.50,.22),hr=(-.42,.14),mouth=1.),
       dict(b,y=.03*P,arch=.04*P,len=.70,pitch=-.11*P,neck=.62,head=.08,ear=.9,fl=(.10,.0),fr=(.22,.03),hl=(-.30,.32),hr=(-.20,.26),mouth=.7)]
    i=int(ph*4); t=ph*4-i; t=t*t*(3-2*t); p=lerp(K[i],K[(i+1)%4],t); p['fly']=1.; p['flap']=math.sin(ph0*2*math.pi+.6); return p
def walk(ph,age=0.,wob_=0.):
    b=stand(age); s=.17-.07*age; lift=.10-.06*age
    def foot(p):
        p%=1; return (s*(1-4*p*1) if p<.5 else s*(-1+4*(p-.5)), 0 if p<.5 else lift*math.sin((p-.5)*2*math.pi))
    b.update(fl=foot(ph),fr=foot(ph+.5),hl=foot(ph+.25),hr=foot(ph+.75),y=.012*math.sin(ph*4*math.pi),roll=.05*math.sin(ph*2*math.pi)*(1+2*wob_),sway=.05*wob_*math.sin(ph*2*math.pi)); return b
LEGS=('fl','fr','hl','hr')
class Animal:
    def __init__(s,spec=None):
        s.pts={}; s.sp=spec or SPEC; s.k=1.; s.hs=s.sp['head']; s.nose_px=s.beak_px=None; s.keep={}
        if s.sp['skull']!='puff' and s.sp['plan']!='snake':      # big or small, it fills the page like a friend does
            q=s.rig(stand()); C_=np.vstack([v[0] for n,v in q.items() if n not in('tail','earl','earr','hnl','hnr','crest','mane')]); R_=np.concatenate([v[1] for n,v in q.items() if n not in('tail','earl','earr','hnl','hnr','crest','mane')]); top=(C_[:,1]+R_).max(); wide=(C_[:,0]+R_).max()-(C_[:,0]-R_).min()
            s.k=float(np.clip(min(.96/top,1.36/wide) if s.sp['plan']!='fish' else 1.06/wide,.45,1.6)); s.hs=s.sp['head']*s.k
    # ------------------------------------------------------------ skeletons
    def _head(s,parts,flats,p,nk,nd,nl,th):
        S=s.sp; hs=S['head']; hd=nk+nd*nl; HR=ry(p['turn'])@rz(p['head'])@rx(p['tilt']); hc=hd+HR@np.array([.06,.02,0])*(hs if S['skull']!='puff' else 1); s.HR=HR
        h=lambda x,y,z:hc+HR@np.array([x,y,z])*hs; mz,sn,mo=S['muzzle'],S['snout'],p['mouth']; e=p['ear']; es=S['ear_size']
        if S['skull']=='puff':
            parts['head']=[(h(0,.05,0),.235),(h(-.06,.15,0),.175),(h(.045,.175,0),.160),(h(.02,.16,.09),.12),(h(.02,.16,-.09),.12),(h(.075,-.055,.105),.135),(h(.075,-.055,-.105),.135),(h(.10,-.085,0),.135)]
            parts['muz']=[(h(.185,-.050,0),.105),(h(.235,-.052,.030),.070),(h(.235,-.052,-.030),.070),(h(.17,-.115-.045*mo,0),.070)]
            s.at=dict(nose=(.305,-.022),mouth=.262,eye=(.222,.052,.088),en=(.84,.12,.52),er=.036)
        else:
            fl=.10*mz; parts['head']=[(h(0,.07,0),.170),(h(.045,.085,.03),.140),(h(.045,.085,-.03),.140),(h(.055,-.02,.060),.112),(h(.055,-.02,-.060),.112),(h(-.05,.02,0),.150)]
            if S['plan'] in('fish',): parts['head']=[(h(0,.0,0),.150),(h(.06,-.005,0),.115)]
            tip=.165+.150*mz
            if S['beak'] is None:
                parts['muz']=[(h(.115,-.015,0),.105*(.75+.25*sn)),(h(.115+(tip-.115)*.55,-.030-.02*mz,.022*sn),.074*sn),(h(.115+(tip-.115)*.55,-.030-.02*mz,-.022*sn),.074*sn),(h(tip,-.036-.030*mz,.012*sn),.060*sn),(h(tip,-.036-.030*mz,-.012*sn),.060*sn),(h(.10+.10*mz,-.085-.045*mo,0),.062*sn)]
                s.at=dict(nose=(tip+.055*sn,-.012-.030*mz),mouth=tip,eye=(.132,.095,.094),en=(.74,.15,.66),er=.036)
                if S['plan']=='fish': parts['muz']=[(h(.13,-.01,0),.080),(h(.175,-.015,0),.045)]; s.at['mouth']=.2
            else:
                b=S['beak']; up,lo=dict(hooked=([(.125,.055,.075),(.190,.045,.062),(.232,.000,.040),(.238,-.055,.012)],[(.125,-.035,.055),(.175,-.060,.032)]),small=([(.13,.040,.045),(.185,.025,.028),(.232,.008,.007)],[(.13,.005,.036),(.205,-.004,.008)]),long=([(.13,.045,.045),(.24,.03,.026),(.40,.01,.007)],[(.13,.01,.036),(.37,-.004,.007)]),flat=([(.12,.035,.062),(.20,.010,.044),(.30,-.005,.034)],[(.12,-.005,.045),(.28,-.030,.022)]))[b]
                m_=np.array([[1,0],[0,1]])
                parts['bk2']=[(h(x,y-.10*mo*(x-.09)*3,0),r) for x,y,r in lo]; parts['muz']=[(h(x,y,0),r) for x,y,r in up]; s.at=dict(nose=(.2,.05),mouth=.2,eye=(.150,.095,.080),en=(.84,.15,.52),er=.036)
            if S['eyes']=='side': s.at.update(eye=(.070,.100,.142),en=(.34,.10,.94))
            if S['plan']=='fish': s.at.update(eye=(.055,.035,.105),en=(.25,.12,.95))
        for sd,z in(('l',-1),('r',1)):
            k_=S['ears']
            if k_=='none': continue
            if k_=='floppy' and S['skull']=='puff':
                a=np.array([-.04,.12,z*.200]); d1=np.array([-.06*e-.015,-.095+.12*max(-e,0)*1.2,z*(.040+.05*abs(e))])*es; parts['ear'+sd]=[(hc+HR@(a+d1*k)*hs,r*es**.5) for k,r in((.2,.080),(1.,.098),(1.7,.100),(2.3,.075))]; continue
            Q=dict(floppy=[(-.03,.15,.13,.055),(-.045,.08,.185,.075),(-.055,-.02,.205,.078),(-.05,-.11,.200,.050)],drop=[(-.03,.165,.125,.050),(-.04,.10,.175,.066),(-.045,.02,.190,.064),(-.035,-.055,.185,.036)],pointy=[(-.025,.175,.092,.068),(-.035,.265,.108,.044),(-.045,.355,.118,.010)],long=[(-.035,.19,.060,.046),(-.070,.31,.075,.052),(-.115,.45,.090,.048),(-.150,.565,.098,.018)],round=[(-.02,.20,.120,.050),(-.022,.235,.135,.058)],fold=[(-.02,.185,.105,.060),(-.012,.245,.125,.040),(.035,.215,.150,.030),(.065,.165,.160,.012)])[k_]
            q0=np.array(Q[0][:3]); L=[]
            for i,(x,y,zz,r) in enumerate(Q):
                k=i/(len(Q)-1); o=np.array([-.05*e*k,-.02*abs(e)*k if k_!='floppy' and k_!='drop' else (.11*max(-e,0)+.02*abs(e))*k,.035*abs(e)*k]); v=q0+(np.array([x,y,zz])-q0+o)*(es if i else 1); L.append((h(v[0],v[1],v[2]*z),r*hs*es**.6))
            parts['ear'+sd]=L
        if S['horns']:
            for sd,z in(('l',-1),('r',1)): parts['hn'+sd]=[(h(*q),r*hs) for q,r in(((-.0,.21,.055*z),.030),((-.03,.30,.075*z),.024),((-.09,.37,.095*z),.016),((-.16,.40,.105*z),.006))]
        if S['crest']:
            comb=S['crest']=='comb'; parts['crest']=[(h(x,y,0),r) for x,y,r in(((.09,.23,.030),(.05,.275,.034),(.0,.27,.032),(-.045,.285,.032),(-.09,.235,.026)) if comb else ((.05,.21,.045),(.0,.30,.040),(-.07,.38,.030),(-.14,.43,.012)))]
        s.hc=hc; return hd
    def _tail(s,root,p,back=(-1,0)):
        """a chain that starts at the rump; it keeps its own time"""
        S=s.sp; k=S['tail']; t=ink.CTX[1]; z=S['tail_size']; w=math.sin(t*(7 if p['fly']>.3 else 3.1))*(.5 if p['blink']<.6 else .12); low=1-min(1,max(0,(p['hip']-.22)/.25)); up=p['fly']
        if k in('stub','none','pom','fan','short'): return None
        n=9; out=[]; pos=np.array([-.13*S['body'],.055,0]); 
        A=dict(long=(2.75-.35*up,-.11,.105,[.050,.046,.043,.040,.038,.036,.034,.031,.018]),bushy=(2.95-.15*up,-.06,.090,[.055,.078,.094,.102,.104,.096,.078,.050,.016]),curl=(2.2,-.42,.080,[.055,.066,.076,.082,.084,.080,.070,.052,.026]),horse=(3.7-.55*up,.16,.105,[.046,.060,.070,.074,.074,.070,.060,.044,.016]))[k]; a,cv,st,R=A
        a=a+(.75*low if k!='curl' else 0); cv=cv*(1-low)+(.02*low)
        for i in range(n):
            out.append((root+pos*1.,R[i]*z**.5)); pos=pos+np.array([math.cos(a),math.sin(a),w*.35*(i/n)*(.5 if k=='curl' else 1)])*st*z; a+=cv+.05*math.sin(t*3+i*.7)*(1-low)
            if (root+pos)[1]<.045: pos[1]=.045-root[1]
        return out
    def rig(s,p,age=0.):
        """ordered parts -> centres and radii, in the world"""
        p=dict(stand(),**p); S=s.sp; plan=S['plan']; th=1-.20*age*(1 if plan=='quad' else .5); g=S['body']; R=ry(p['yaw'])@rz(p['pitch'])@rx(p['roll']); parts={}; flats={}; t=ink.CTX[1]; c=float(np.clip((p['hip']-.20)/.32,-.05,1.1)); fly=p['fly']; lift=0.
        prof=[.200,.215,.205,.195,.195,.205,.220,.225,.205]
        if plan=='quad':
            lg=S['legs']; L=p['len']*S['length']; rb=.205; Y=lambda y:rb*g+(y-rb)*lg if y>rb else y*g; hip=np.array([-L/2,Y(p['hip']),p['sway']]); sho=np.array([L/2,Y(p['sho']),0.])
            B=lambda t_:hip*(1-t_)+sho*t_+np.array([0,p['arch']*math.sin(math.pi*t_),0])
            if S['skull']!='puff' and S['coat']!='curly': prof=[.182,.196,.186,.178,.182,.196,.208,.206,.180]
            if S['shell']: prof=[.17,.25,.30,.325,.33,.32,.29,.24,.16]
            parts['body']=[(B(u),r*th*g) for u,r in zip(np.linspace(0,1,9),prof)]
            if S['tail'] in('stub','pom'): parts['pom']=[(B(0)+np.array([-.17*g,.10,0]),.062 if S['tail']=='stub' else .085)]
            tl=s._tail(B(0),p); 
            if tl: parts['tail']=tl
            na=p['neck']; nk=sho+np.array([.06,.05*g,0]); nd=np.array([math.cos(na),math.sin(na),0]); nl=.30*S['neck']+(0 if S['skull']=='puff' else .02); r0=.185 if S['skull']=='puff' else .150; n_=3 if S['neck']<1.4 else 5
            parts['neck']=[(nk+nd*nl*k,r0*(1-.20*k/.75)*th*g**.5*(1 if S['neck']<1.4 else 1.12-.35*k)) for k in np.linspace(.07,.74,n_)]
            s._head(parts,flats,p,nk,nd,nl,th)
            if S['mane']:
                P0=[c_ for c_,_ in parts['neck']]; off=np.array([-math.sin(na),math.cos(na),0]); parts['mane']=[(q+off*.125*g**.5,.060) for q in np.linspace(P0[0],P0[-1],5)]+[(s.hc+s.HR@np.array([-.02,.20,0])*S['head'],.055),(s.hc+s.HR@np.array([.07,.17,0])*S['head'],.042)]
            fat=(1 if S['skull']=='puff' else .80)*(.55+.45*g)*(1 if lg<1.2 else .92)
            for n,(bx,bend) in dict(fl=(1,-1),fr=(1,-1),hl=(0,1),hr=(0,1)).items():
                z=(-.115 if n[1]=='l' else .115)*g; j=(sho+np.array([-.02,-.10*g,z])) if bx else (hip+np.array([.0,-.07*g,z])); ly=lg if lg<1 else 1+(lg-1)*.6
                ft=np.array([j[0]+p[n][0]*(.6+.4*lg)+(.0 if bx else -.03),.045+p[n][1]*ly,z*1.05]); ft[1]-=p['y']/s.k if p[n][1]<.02 else 0
                kn,ft=ik(j,ft,(.222 if bx else .250)*lg+.02*(1-lg),(.226 if bx else .258)*lg+.02*(1-lg),bend)
                if bx: seg=[(j,.115),((j+kn)/2,.092),(kn,.075),((kn+ft)/2,.070),(ft,.082)]
                else: hk=kn*.35+ft*.65+np.array([-.075,.045,0])*min(1,lg); seg=[(j,.150),((j+kn)/2,.130),(kn,.100),((kn+hk)/2,.078),(hk,.064),((hk+ft)/2,.062),(ft,.078)]
                if S['skull']!='puff': seg=[(q,r*(1. if i==0 else .80 if i<3 else .74)) for i,(q,r) in enumerate(seg)]
                t2=(1-.30*age)*fat; seg=[(q,r*t2) for q,r in seg]; seg.append((ft+np.array([.05,-.01,0]),.066*t2)); parts[n]=seg
        elif plan=='bird':
            a=S['upright']*(1-fly)*(.55+.45*min(1,c))+.10*fly; ax=np.array([math.cos(a),math.sin(a),0]); up=np.array([-math.sin(a),math.cos(a),0]); lg=S['legs']; Cb=np.array([0,.20*g+(.17*lg)*max(c,0)*(1-.3*fly)+.10*math.sin(a),0]); lift=.22*fly
            B=lambda u:Cb+ax*(u-.5)*.46*S['length']+np.array([0,.02*math.sin(math.pi*u),0]); prof=[.070,.115,.150,.175,.190,.196,.190,.172,.145]; parts['body']=[(B(u),r*th*g) for u,r in zip(np.linspace(0,1,9),prof)]
            nl=.17*S['neck']; na=p['neck']*.8+.45-.35*fly; nk=B(1)+np.array([0,.02,0]); nd=np.array([math.cos(na),math.sin(na),0]); parts['neck']=[(nk+nd*nl*k,.135*g**.5*(1-.15*k)*(.8 if S['neck']>1.4 else 1)) for k in(.1,.5,.9)]; s._head(parts,flats,p,nk,nd,nl,th)
            for n,z in(('hl',-.075),('hr',.075)):
                j=Cb+np.array([.02,-.12*g,z]); ft=np.array([j[0]+.03+p[n][0]*.55,.022+p[n][1]*.7,z]); ft[1]-=p['y']/s.k if p[n][1]<.02 else 0; tk=j+np.array([-.13,-.05,0]); ft=ft*(1-fly)+tk*fly; kn=(j+ft)/2+np.array([-.02,0,0]); parts[n]=[(j,.052),(kn,.026),(ft,.021),(ft+np.array([.060,-.004,0]),.017)]
            sz=S['tail_size']; tl={'long':.52,'short':.24,'fan':.40}.get(S['tail'],.24)*sz; w={'fan':.17,'long':.075,'short':.07}.get(S['tail'],.07); tu=-ax*math.cos(.10)+up*(.75 if S['tail']=='fan' else .02); r_=B(.06); O=[(0,-w*.5),(.45,-w),(.92,-w*.95),(1,-w*.45),(1.03,0),(1,w*.45),(.92,w*.95),(.45,w),(0,w*.5)]; vert=S['tail']=='fan'
            flats['tail']=(np.array([r_+tu*tl*u+(np.array([0,v,0]) if vert else np.array([0,0,v])+up*v*.45) for u,v in O]),[(1,4),(2,4),(6,4),(7,4)],None)
            for sd,z in(('l',-1),('r',1)):
                f=.95*p['flap']; root=B(.80)+up*.06*g+np.array([0,0,z*.135*g]); S0=-ax*.50*(.7+.3*S['length'])+up*(-.05); C0=-up*.24*g+np.array([0,0,z*.03]); S1=np.array([-.16,math.sin(f)*.72,z*math.cos(f)*.72]); C1=-ax*.36+np.array([0,.03,0]); k=fly*fly*(3-2*fly); Sx=S0*(1-k)+S1*k; Cx=C0*(1-k)+C1*k
                O=[(0,.02),(.30,-.10),(.70,-.06),(1.0,.12),(1.04,.32),(.93,.50),(.86,.62),(.74,.74),(.66,.84),(.52,.90),(.42,.96),(.26,.92),(.10,.80),(0,.55)]; flats['w'+sd]=(np.array([root+Sx*u+Cx*v for u,v in O]),[(4,1),(6,1),(8,1),(10,0)],z)
        elif plan=='fish':
            lift=.0; Cb=np.array([0,.20*g+.30*max(c,0)+.03*math.sin(t*2.2),0]); sw=.55+.45*fly; B=lambda u:Cb+np.array([(u-.5)*.62*S['length'],0,.16*sw*(1-u)**2*math.sin(t*(5+6*fly)-u*2)]); parts['body']=[(B(u),r*g*(1-.1*age)) for u,r in zip(np.linspace(0,1,9),[.040,.075,.115,.150,.175,.185,.182,.170,.150])]; s._head(parts,flats,p,B(1),np.array([1.,0,0]),.02,th)
            sz=S['tail_size']; q=math.sin(t*(5+6*fly)+.6)*.5*sw; bk=np.array([-math.cos(q),0,math.sin(q)]); U=np.array([0,1.,0]); O=[(0,-.03),(.12,-.12),(.30,-.27),(.36,-.24),(.24,0),(.36,.24),(.30,.27),(.12,.12),(0,.03)]; r_=B(0); flats['tail']=(np.array([r_+(bk*u+U*v)*sz for u,v in O]),[(2,0),(3,0),(5,8),(6,8)],None)
            top=lambda u,h_:B(u)+U*(np.interp(u,np.linspace(0,1,9),[.04,.075,.115,.15,.175,.185,.182,.17,.15])*g*.85+h_); flats['dorsal']=(np.array([top(.85,-.02),top(.72,.11*sz),top(.45,.15*sz),top(.22,.11*sz),top(.25,0)]),[(1,4),(2,4)],None)
            for sd,z in(('l',-1),('r',1)): f=.35*math.sin(t*5+z)+.3; r_=B(.74)+np.array([0,-.05*g,z*.155*g]); S1=np.array([-.17,-.09,z*(.05+.16*f)])*sz; C1=np.array([-.03,-.12,0])*sz; flats['w'+sd]=(np.array([r_+S1*u+C1*v for u,v in((0,-.1),(.5,-.25),(1,.1),(1.05,.6),(.7,1.),(.2,.7))]),[(2,0),(3,0),(4,0)],z)
        else:
            n=26; k=max(0,min(1,c)); u=np.linspace(0,1,n); ph=t*(1.5+4*fly); line=np.stack([-1.05+1.25*u,np.full(n,.062),.13*np.sin(u*11-ph)*(1-u*.5)],1); an=u*4.4*math.pi; rad=.42-.30*u; coil=np.stack([rad*np.cos(an),.062+.10*u,rad*np.sin(an)],1); q=coil*(1-k)+line*k; parts['body']=[(q[i],g*(.028+.050*min(1,i/9))) for i in range(n)]; e0=q[-1]; hgt=.06+.40*k*max(0,min(1.2,p['neck'])); P0,P1,P2=e0,e0+np.array([.16,.04,0]),e0+np.array([.12,hgt,0]); parts['neck']=[((1-v)**2*P0+2*v*(1-v)*P1+v*v*P2,.074*g) for v in np.linspace(0,1,8)]; s._head(parts,flats,p,P2,np.array([1.,.0,0]),.01,th)
        o=np.array([p['x'],p['y']+lift*s.k,p['z']],float)
        out={k:(np.array([o+R@q*s.k for q,_ in v]),np.array([r for _,r in v])*p['sq']*s.k) for k,v in parts.items()}
        s.flat={k:(np.array([o+R@q*s.k for q in v]),ln,z) for k,(v,ln,z) in flats.items()}
        s.R=R; s.hc=o+R@s.hc*s.k; s.H=R@s.HR; s.o=o; s.nose_px=None; return out
    def face_pt(s,x,y,z): return s.hc+s.H@np.array([x,y,z],float)*s.hs
    def top(s,p,x,age=0.):
        C_,R_=s.rig(p,age)['body']; C_,R_=C_[:9] if s.sp['plan']!='snake' else C_,R_[:9] if s.sp['plan']!='snake' else R_; i=np.argsort(C_[:,0]); return float(np.interp(x,C_[i,0],(C_[:,1]+R_)[i]))
    def surf(s,part,i,n):
        k=(part,i,n)
        if k not in s.pts: s.pts[k]=(fib(n),np.random.default_rng(abs(hash_(part))*31+i).random((n,4)))
        return s.pts[k]
    # ------------------------------------------------------------ marks: the colours it was born with
    def _marks(s,pg,cam,part,parts,m,p,U):
        S=s.sp; C_,Rr=parts.get(part,(None,None)); 
        def dot(l,pt,r,nrm=None):
            if nrm is not None:                  # it goes round the body, it does not switch off
                v=cam.p-pt; r=r*min(1.,max(0.,(v@nrm)/(np.linalg.norm(v)*np.linalg.norm(nrm)+1e-6)+.22)/.4)
                if r<=0: return
            (x,y),z=cam(pt); cv2.circle(l,(int(x*16),int(y*16)),int(r*cam.k/z*16),1.,-1,cv2.LINE_AA,4)
        def rough(l):
            if l.max()<=0: return l
            if mk.get('on') in('stripes','spots'): return np.clip(cv2.GaussianBlur(l,(0,0),max(1.,U*.004))*1.25,0,1)*np.clip(1.25-cached('mk2',lambda:fnoise((H,W),260,78,2))*.6,0,1)
            n=cached('mk',lambda:fnoise((H,W),150,77,2)-.5); return np.clip((cv2.GaussianBlur(l,(0,0),max(1.5,U*.022))+n*.55*(l*0+1)-.42)/.12,0,1)*(cv2.GaussianBlur(l,(0,0),max(1.5,U*.022))>.10)
        isleg=part in LEGS; ring=lambda c0,ax,r,a:c0+(np.cos(a)[:,None]*ax[1]+np.sin(a)[:,None]*ax[2])*r
        for mk in S['marks']:
            on,col=mk.get('on'),cfg.rgb(mk['color']); l=np.zeros((H,W),np.float32); whole=False
            if on==part or (on=='head' and part in('head','muz') and not S['beak']) or (on=='ears' and part.startswith('ear')) or (on=='legs' and isleg) or (on=='wings' and part in('wl','wr')) or (on=='tail' and part=='pom') or (on=='beak' and part in('muz','bk2') and S['beak']) or (on=='muzzle' and part=='muz' and not S['beak']) or (on=='horns' and part.startswith('hn')) or (on=='shell' and part=='body' and S['shell']) or (on=='fins' and part in('tail','dorsal','wl','wr') and S['plan']=='fish'): l[:]=1; whole=True
            elif C_ is None: continue
            elif on=='muzzle' and part=='head' and not S['beak']:
                for z in(-1,1): dot(l,s.face_pt(.10,-.06,.05*z),.085)
            elif on=='feet' and isleg:
                for i in(-1,-2): dot(l,C_[i],Rr[i]*1.35)
            elif on=='tail_tip' and part=='tail':
                for i in range(6,len(C_)): dot(l,C_[i],Rr[i]*1.5)
            elif on=='belly' and part in('body','neck'):
                d=-s.R[:,1]
                for i in range(1,len(C_)): dot(l,C_[i]+d*Rr[i]*.62+(s.R[:,0]*Rr[i]*.35 if part=='neck' or S['plan']=='bird' else 0),Rr[i]*.72)
            elif on=='chest' and part in('body','neck'):
                for i in((-1,-2) if part=='body' else (0,1)): dot(l,C_[i]+(s.R[:,0]*.75-s.R[:,1]*.35)*Rr[i],Rr[i]*.75)
            elif on=='back' and part in('body','neck'):
                for i in(range(1,8) if part=='body' else (0,)): dot(l,C_[i]+s.R[:,1]*Rr[i]*.55,Rr[i]*.80)
            elif on=='mask' and part=='head':
                x,y,z0=s.at['eye']
                for z in(-1,1): dot(l,s.face_pt(x*.9,y,z0*z),.078*s.hs,s.H@np.array([s.at['en'][0],.1,z*s.at['en'][2]]))
            elif on=='eyepatch' and part=='head': x,y,z0=s.at['eye']; z=-1 if mk.get('side')=='left' else 1; dot(l,s.face_pt(x*.85,y+.015,z0*z*1.05),.105*s.hs,s.H@np.array([.5,.1,z*.8]))
            elif on=='blaze' and part in('head','muz') and not S['beak']:
                for x,y,r in((.09,.21,.030),(.15,.15,.034),(.18,.08,.036),(.20,.02,.044)): dot(l,s.face_pt(x,y,0),r*s.hs,s.H@np.array([1,.4,0]))
            elif on=='lips' and part in('head','muz') and not S['beak']:
                for x,y,r in((s.at['mouth']-.015,-.105,.036),(s.at['mouth']-.06,-.115,.034)): [dot(l,s.face_pt(x,y,z),r*s.hs) for z in(-.03,.03)]
            elif on=='cap' and part=='head':
                for x,y,z in((-.04,.17,0),(.05,.19,.04),(.05,.19,-.04),(-.08,.10,.08),(-.08,.10,-.08)): dot(l,s.face_pt(x,y,z),.085*s.hs)
            elif on=='collar_ring' and part=='neck': dot(l,C_[len(C_)//2],Rr[len(C_)//2]*.9)
            elif on=='stripes' and (part in('body','tail') or isleg):
                n=len(C_); T_=np.linspace(.6,n-1.4,9 if part=='body' else 5)
                for j,x in enumerate(T_):
                    i=int(x); f=x-i; c0=C_[i]*(1-f)+C_[i+1]*f; r=(Rr[i]*(1-f)+Rr[i+1]*f)*1.02; ax=C_[i+1]-C_[i]; ax/=np.linalg.norm(ax)+1e-6; v=np.cross(ax,s.R[:,2]); v*=1 if v@s.R[:,1]>0 or not part=='body' else -1; w=np.cross(ax,v)
                    if isleg and i<1: continue
                    ang=(1.75+.35*math.sin(j*2.3)) if part=='body' else 3.1; a=np.linspace(-ang,ang,36); wd=(.020+.012*math.sin(j*1.7+1))*(1 if part=='body' else .75)*(1-abs(a/ang))**.6; P=ring(c0,(ax,v,w),r,a)+ax*(.03*np.sin(a*2+j))[:,None]; nn=(P-c0); vis=((cam.p-P)*nn).sum(1)>0; e1,_=cam(P-ax*wd[:,None]); e2,_=cam(P+ax*wd[:,None])
                    for k in range(35):
                        if vis[k] and vis[k+1]: poly(l,[e1[k],e1[k+1],e2[k+1],e2[k]])
            elif on=='stripes' and part=='head':
                for z in(-.055,0,.055):
                    q,_=cam(np.array([s.face_pt(.13,.165,z*.8),s.face_pt(.07,.225,z*1.1),s.face_pt(-.03,.235,z*1.4)]))
                    if (cam.p-s.face_pt(.05,.2,z))@(s.H@np.array([.5,1,z*6]))>0: stroke(l,q,U*.020,'both')
            elif on=='spots' and (part in('body','neck','head') or isleg):
                for i in range(len(C_)):
                    D,rv=s.surf('sp'+part,i,14 if part=='body' else 8)
                    for d,r in zip(D,rv):
                        if r[0]<mk.get('density',.55): N=s.R@d; dot(l,C_[i]+N*Rr[i],mk.get('size',.032)*(.6+.8*r[1]),N)
            elif on=='patches' and part in('body','neck','head'):
                g=np.random.default_rng(int(mk.get('seed',3))+hash_(part))
                for i in range(len(C_)):
                    d=fib(9)[g.integers(9)]; r=Rr[i]*(.75+.5*g.random())
                    if g.random()<mk.get('density',.45): N=s.R@d; dot(l,C_[i]+N*Rr[i]*.8,r,N)
            elif on=='patch' and part==mk.get('part','body'):      # one spot exactly where the photo shows it: t along (0 rump, 1 chest), a around (0 spine, 90 its right side, -90 its left, 180 belly)
                x=mk.get('t',.5)*(len(C_)-1); i=min(int(x),len(C_)-2); f=x-i; c0=C_[i]*(1-f)+C_[i+1]*f; r=Rr[i]*(1-f)+Rr[i+1]*f; a=math.radians(mk.get('a',90)); N=s.R[:,1]*math.cos(a)+s.R[:,2]*math.sin(a) if part!='head' else s.H[:,1]*math.cos(a)+s.H[:,2]*math.sin(a); dot(l,c0+N*r*.92,mk.get('r',.09)*s.k,N)
            else: continue
            l=(l if whole else rough(l))*m
            if l.max()>0: pg.paint(l,col)
    def _flat(s,pg,cam,k,parts,p,U,lw,age,sil,boil):
        Q,ln,z=s.flat[k]; q,_=cam(Q); m=np.zeros((H,W),np.float32); sm=smooth(q,6,True); poly(m,sm); pg.knock(m)
        if sil: return m
        if s.sp['fur']: pg.paint(m,cfg.rgb(s.sp['fur']))
        s._marks(pg,cam,k,parts,m,p,U)
        stroke(s._pen(pg,sm.mean(0)),np.vstack([sm,sm[:2]]),lw*1.05,'flat',1.,boil+3)
        for a,b in ln:
            a_,b_=q[a],q[b]; v=b_-a_; pts=np.stack([a_+v*.06,a_+v*.36+np.array([-v[1],v[0]])*.03,a_+v*(.62-.2*age)]); stroke(s._pen(pg,pts[1]),smooth(pts,6),lw*.72,'in',.95,a+boil,.1)
        if k[0]=='w' and s.sp['plan']=='bird':
            c=q[:3].mean(0)*.5+q.mean(0)*.5
            for j in range(5): u=c+(q[(3+j*2)%len(q)]-c)*.42; r=U*.030; a=np.linspace(.3,2.8,8); stroke(s._pen(pg,u),np.stack([u[0]+np.cos(a)*r,u[1]+np.sin(a)*r*.8],1),lw*.6,'both',.9,j)
        return m
    def _pen(s,pg,xy):
        """the pen is ink, except over a mark as dark as ink: there it scratches"""
        if pg.CR is None: return pg.fine
        x,y=int(np.clip(xy[0],0,W-1)),int(np.clip(xy[1],0,H-1))
        return pg.L if pg.C[y,x]>.5 and abs(cfg.lum(pg.CR[y,x])-cfg.lum(INK))<.20 else pg.fine
    # ------------------------------------------------------------ the drawing
    def draw(s,pg,cam,p,age=0.,line=1.,harness=1.,hair=1.,boil=None,shade=(-.35,.8,.3),pink=0.,sil=False,cont=None):
        S=s.sp; pink=pink*S['thin']; coat=S['coat']; puff=coat=='curly'; coat0=coat; cont=age if cont is None else cont; p=dict(stand(),**p)
        boil=pg.boil if boil is None else boil; parts=s.rig(p,age); sh=np.array(shade,float); sh/=np.linalg.norm(sh)
        q0,z0=cam(s.o+np.array([0,.5,0])); U=s.U0=cam.k/z0      # px per unit
        fluff=1-.45*age; lw=max(1.6,U*.0125)*line
        def zm(k): return cam(parts[k][0] if k in parts else s.flat[k][0])[1].mean()
        legs=sorted([k for k in LEGS if k in parts],key=lambda k:-zm(k)); ears=sorted([k for k in('earl','earr') if k in parts],key=lambda k:-zm(k)); hn=sorted([k for k in('hnl','hnr') if k in parts],key=lambda k:-zm(k)); front=zm('head')<zm('body')
        far=[l for l in legs if zm(l)>zm('body')]; near=[l for l in legs if l not in far]
        beak=['bk2','muz'] if 'bk2' in parts else ['muz']; erect=S['ears'] in('pointy','long','round','fold'); toward=(s.H[:,0]@cam.f)<.25; cr=['crest'] if 'crest' in parts else []; mn=['mane'] if 'mane' in parts else []
        if S['skull']=='puff': H1=['neck',ears[0] if ears else None,'head','muz',ears[1] if ears else None]; H0=([ears[0]] if ears else [])+['head','muz']+([ears[1]] if ears else [])+['neck']; Hb=['neck','muz','head']+ears
        else: e0,e1=(ears+[None,None])[:2]; H1=['neck']+mn+hn[:1]+cr+([e0,'head'] if erect else ['head',e0] if e0 and toward and False else [e0,'head'])+beak+[e1]+hn[1:]; H0=['neck']+mn+hn[:1]+cr+[e0,'head']+beak+[e1]+hn[1:]; Hb=['neck']+beak+['head']+mn+cr+[e0,e1]+hn
        tails=[k for k in('tail','pom') if k in parts or k in s.flat]; tb=[k for k in tails if k in s.flat or k in parts]; behind=[k for k in tb if zm(k)>zm('body')-.02 or not front and False]; infront=[k for k in tb if k not in behind]
        wings=sorted([k for k in('wl','wr') if k in s.flat],key=lambda k:-zm(k)); wf=[w for w in wings if zm(w)>zm('body')]; wn=[w for w in wings if w not in wf]; dz=[k for k in('dorsal',) if k in s.flat]
        order=(far+behind+wf+dz+(['body'] if front else H0+['body'])+near+infront+(H1 if front else [])+wn)
        if front and (s.H[:,0]@cam.f)>.25: order=far+behind+wf+dz+['body']+near+infront+Hb+wn
        order=[k for k in order if k and (k in parts or k in s.flat)]
        full=np.zeros((H,W),np.float32); s.mask=full
        for part in order:
            if part in s.flat: full[:]=np.maximum(full,s._flat(pg,cam,part,parts,p,U,lw,age,sil,boil)); continue
            C_,Rr=parts[part]; P,Z=cam(C_); m=np.zeros((H,W),np.float32); isleg=part in legs; bone=part[:2] in('hn','bk') or (part=='muz' and S['beak']) or part=='crest' or (isleg and S['plan']=='bird')
            for c,z,r in zip(P,Z,Rr): cv2.circle(m,tuple(np.round(c.clip(-3e4,3e4)*16).astype(int).tolist()),int(r*cam.k/z*16*.93),1.,-1,cv2.LINE_AA,4)
            for a in range(len(P)-1):      # hull between neighbours
                if part=='head' or (part=='muz' and not S['beak'] and S['skull']=='puff'): break
                r1,r2=Rr[a]*cam.k/Z[a]*.92,Rr[a+1]*cam.k/Z[a+1]*.92; d=P[a+1]-P[a]; n=np.array([-d[1],d[0]])/(np.linalg.norm(d)+1e-6); poly(m,[P[a]+n*r1,P[a+1]+n*r2,P[a+1]-n*r2,P[a]-n*r1])
            curls=[]; long_=part=='mane' or (part=='tail' and S['tail'] in('horse','bushy')); coat='fluffy' if long_ else S['coat']
            for i,(c,r) in enumerate(zip(C_,Rr)):
                if bone or coat=='bare' or (part=='tail' and coat=='smooth') or r*cam.k/Z[i]<3: continue
                n=int(np.clip((r/.2)**1.4*(74 if part in('body','neck') else 60 if part=='head' else 34),10,90)); D,rv=s.surf(part,i,n)
                keep=rv[:,0]<(1-.62*age)*hair if part!='head' and not part.startswith('ear') else rv[:,0]<(1-.35*age)*hair
                N=D@s.R.T; X=c+N*r*(1.0+.10*(rv[:,1:2]-.3)*(1 if puff else .3)); x2,z=cam(X); view=(cam.p-X); view/=np.linalg.norm(view,axis=1,keepdims=True); nv=(N*view).sum(1)
                dd=np.linalg.norm(X[:,None]-C_[None],axis=2)-Rr[None]*.94; dd[:,i]=1; vis=(nv>-.05)&(dd.min(1)>0)&keep
                px=cam.k/z; calm=np.zeros(len(X),bool)
                if part in('head','muz') and (age>.5 or not puff): ql=(X-s.hc)@s.H/s.hs; calm=(ql[:,0]>.05)&(ql[:,1]>-.09)&(ql[:,1]<.19)
                for j in np.flatnonzero(vis):
                    fr=(.030+.028*rv[j,2])*px[j]*fluff*(1.25 if part=='head' and N[j,1]>.3 else 1)
                    if nv[j]<.55 and puff: cv2.circle(m,tuple(np.round(x2[j]*16).astype(int).tolist()),int(max(fr,1)*16),1.,-1,cv2.LINE_AA,4)
                    if nv[j]<(.42 if not long_ else .7) and coat in('fluffy','spines') and part!='muz' and not(part=='head' and calm[j]):      # tufts break the edge
                        fl=N[j]*(.6 if not long_ else .5)-s.R[:,0]*.55-s.R[:,1]*(.45 if not long_ else 1.1) if coat=='fluffy' else N[j]*1.-s.R[:,0]*.25; e,_=cam(X[j]+fl*(.055+.045*rv[j,2])*(1.5*min(1.,r/.075) if long_ else 1)*(1.25 if coat=='spines' else 1)*(.6 if isleg or part=='head' else 1)); b_=x2[j]; v=e-b_; w=np.array([-v[1],v[0]])*(.42 if coat=='fluffy' else .16); poly(m,[b_-v*.5+w*1.4,b_+w,e,b_-w,b_-v*.5-w*1.4])
                    if nv[j]>.12 and not calm[j]: curls.append((x2[j],fr,N[j],rv[j],nv[j],N[j]@sh,X[j]))
            if part=='head' and S['topknot'] and not S['beak']:      # loose strands that never lay down
                g_=np.random.default_rng(int(S['topknot']*100)); hp=(C_-s.hc)@s.H; it=int(np.argmax(hp[:,1]+Rr)); ty_=(hp[it,1]+Rr[it])/s.hs; tx_=hp[it,0]/s.hs
                for i in range(int(6+7*S['topknot'])):
                    a=g_.uniform(-1,1); z_=g_.uniform(-.10,.10); l_=(.08+.09*g_.random())*S['topknot']; d_=a*.55+.10*math.sin(ink.CTX[1]*3+i); x0,y0=tx_+a*.13,ty_-.05*a*a-.01; q_=np.array([s.face_pt(x0,y0-.05,z_),s.face_pt(x0+d_*l_*.35,y0+l_*.55,z_*1.1),s.face_pt(x0+d_*l_*1.3-.03,y0+l_*(1.+.2*g_.random()),z_*1.3)]); x3,_=cam(q_); poly(m,ribbon(smooth(x3,7),np.linspace(1,.12,15)*U*.052))
            S0=pg.S.copy() if (pink>0 and isleg) else None; pg.knock(m)
            if S0 is not None: pg.S=np.maximum(pg.S,S0*.8)
            if part in s.keep: s.keep[part]=m.copy()
            if sil: full[:]=np.maximum(full,m); continue
            if part in('muz','bk2') and S['beak'] and S['beak_color']: pg.paint(m,cfg.rgb(S['beak_color']))
            if part=='crest' and S['crest']=='comb': pg.O=np.maximum(pg.O,m)
            if S['fur'] and not(part in('muz','bk2') and S['beak']) and part!='crest': pg.paint(m,cfg.rgb(S['fur']))
            s._marks(pg,cam,part,parts,m,p,U)
            # contour
            mm=(m>.5).astype(np.uint8); cs,_=cv2.findContours(mm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); soft=None
            if isleg or part in('neck','muz','tail','pom','mane') or (part.startswith('ear') and erect) or (S['skull']!='puff' and part in('head','body')): soft=cv2.erode(cv2.resize(full,(W//4,H//4)),np.ones((3,3)),iterations=max(1,int(U*(.055 if part!='muz' or S['skull']=='puff' else .02)/4)))
            if S['beak'] and part=='muz': soft=None
            for ci,c in enumerate(cs):
                if len(c)<20: continue
                c=c[:,0,:].astype(np.float32); st=max(1,int(U*.010)); c=c[::st]; L=len(c)
                if L<8: continue
                cc=np.vstack([c[-3:],c,c[:3]]); c=(cc[:-6]+cc[1:-5]+cc[2:-4]*2+cc[3:-3]*2+cc[4:-2]+cc[5:-1])[:L]/8 if len(cc)-6==L else c
                t=np.roll(c,-2,0)-np.roll(c,2,0); nrm=np.stack([t[:,1],-t[:,0]],1); nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-6
                wv=wob(L,boil*17+ci+abs(hash_(part))%97,7); low=np.clip(nrm[:,1]*(1 if cv2.contourArea(c[:,None].astype(np.float32),True)>0 else -1),-1,1)
                w=lw*(1.0+.75*low+.45*wv)*(1 if puff else 1.12); on=((wv+.45*low)>(-.62+.55*cont*.6-(0 if puff else .22)))&(c[:,0]>6)&(c[:,0]<W-7)&(c[:,1]>6)&(c[:,1]<H-7)
                if soft is not None: yy=np.clip(c[:,1]/4,0,H//4-1).astype(int); xx=np.clip(c[:,0]/4,0,W//4-1).astype(int); on&=soft[yy,xx]<.5
                ix=np.flatnonzero(np.diff(np.concatenate([[0],on.astype(int),[0]])))
                for a,b in zip(ix[::2],ix[1::2]):
                    if b-a>3: poly(pg.fine,ribbon(c[a:b],np.maximum(w[a:b],.8)*pressure(b-a,'flat')))
            if S['shell'] and part=='body': s._shell(pg,cam,C_,Rr,m,U,lw)
            else:
                for x2,fr,N,rv,nv,li,X in curls: s._hair(pg,cam,coat,part,x2,fr,N,rv,nv,li,X,lw,boil,isleg)
            if pink>0 and part=='body' and S['coat'] in('curly','fluffy','smooth') and cfg.lum(PAPER)>.7:      # skin showing through the thinnest places
                pm=np.zeros((H,W),np.float32)
                for q_,rr,v_ in((1,.12,.9),(3,.15,1.),(4,.13,.8),(6,.10,.55)):
                    n_=cam.p-C_[q_]; n_/=np.linalg.norm(n_); c2,zz=cam(C_[q_]+n_*.1+np.array([0,.035,0])); cv2.ellipse(pm,((float(c2[0]),float(c2[1])),(float(U*rr*2.0),float(U*rr*1.35)),0),v_,-1,cv2.LINE_AA)
                pm=cv2.GaussianBlur(pm,(0,0),max(2,U*.045))*(.55+.9*np.clip(grain()-.2,0,1)); pg.S=np.maximum(pg.S,pm*m*.52*pink)
            if harness>0 and S['collar']=='harness' and part=='body' and S['plan']=='quad': s._band(pg,cam,parts['body'],6.5,1.05,(-.09,.085),m,harness,True)
            if harness>0 and S['collar']=='collar' and part=='neck': s._band(pg,cam,parts['neck'],.55*(len(C_)-1),1.10,(-.030,.030),np.maximum(m,0),harness,False)
            if part=='muz' and S['beak']: s.beak_px=m.copy()
            if part in s.keep: s.keep[part]=m.copy()
            if part=='muz': s._face(pg,cam,p,U,lw,age,boil)
            elif part=='head' and order.index('head')>order.index('muz'): pass
            full[:]=np.maximum(full,m)
        s.U=U; pg.W=np.maximum(pg.W,full); return full
    def _hair(s,pg,cam,coat,part,x2,fr,N,rv,nv,li,X,lw,boil,isleg):
        dark=np.clip(.50-li*.62,0,1)
        if coat=='curly':
            if rv[3]>.20+.85*dark: return
            a0=rv[1]*6.283+.5*math.sin(boil*2.1+rv[2]*40); g=fr*(.75+.6*rv[2]); tt=np.linspace(0,1,9); ang=a0+tt*(3.6+1.8*rv[0]); rad=g*(1-.62*tt)
            q=np.stack([x2[0]+np.cos(ang)*rad,x2[1]+np.sin(ang)*rad*.9],1); stroke(s._pen(pg,x2),q,lw*(.42+.62*dark),'both',.95,int(rv[0]*999),.1); return
        lim={'smooth':-.06+.42*dark,'fluffy':.12+.70*dark,'feathers':.16+.60*dark,'scales':.20+.62*dark,'spines':.75+.3*dark}[coat]
        if rv[3]>lim: return
        fl=-s.R[:,0]*.80-s.R[:,1]*(.55 if not isleg else 1.2); fl=fl-N*(fl@N); L_=np.linalg.norm(fl)+1e-6; fl/=L_
        if coat in('smooth','fluffy','spines'):
            l={'smooth':.060,'fluffy':.095,'spines':.10}[coat]*(.6+.8*rv[2])*(.6 if part in('head','muz') or isleg else 1)
            if coat=='spines': fl=fl*.7+N*.7
            sd=np.cross(N,fl)*(rv[1]-.5)*.5; q,_=cam(np.stack([X,X+(fl+sd*.4)*l*.5,X+(fl+sd)*l])); stroke(s._pen(pg,x2),smooth(q,5),lw*(.45+.65*dark)*(1.15 if coat!='smooth' else 1),'in',.95,int(rv[0]*999),.1)
        else:
            r=(.030 if coat=='feathers' else .026)*(.8+.5*rv[2]); sd=np.cross(N,fl); a=np.linspace(-1.25,1.25,8); q,_=cam(X+np.outer(np.cos(a),fl)*r+np.outer(np.sin(a),sd)*r); stroke(s._pen(pg,x2),q,lw*(.45+.55*dark),'both',.95,int(rv[0]*999),.1)
    def _shell(s,pg,cam,C_,Rr,m,U,lw):
        l=np.zeros((H,W),np.float32); up=s.R[:,1]; sd=s.R[:,2]; ax=s.R[:,0]; c0=C_[4]; r=Rr[4]
        P=lambda u,a:c0+ax*u*r*1.35*math.cos(a*.55)+(up*math.cos(a)+sd*math.sin(a))*r*math.sqrt(max(.05,1-(u*.78)**2))
        def seg(q):
            q=np.array(q); n=q-c0; v=((cam.p-q)*n).sum(1)>0
            if v.all(): stroke(l,cam(q)[0],lw*1.0,'flat',1.,3,.1)
        for a0,off in((0,0),(-.95,.5),(.95,.5),(-1.6,0),(1.6,0)):
            for k in range(-2,3):
                u=(k+off)*.42; w=.21
                for A,B_ in(((u-w,a0),(u-w*.5,a0+.46)),((u-w*.5,a0+.46),(u+w*.5,a0+.46)),((u+w*.5,a0+.46),(u+w,a0)),((u-w,a0),(u-w*.5,a0-.46)),((u+w*.5,a0-.46),(u+w,a0))):
                    if max(abs(A[0]),abs(B_[0]))<1.05: seg([P(A[0]+(B_[0]-A[0])*k_,A[1]+(B_[1]-A[1])*k_) for k_ in np.linspace(0,1,5)])
        dk=pg.C>.5; pen=pg.fine; l*=m; pen[:]=np.maximum(pen,l)
        if pg.CR is not None and dk.any():
            lum_=(pg.CR@np.array([.299,.587,.114],np.float32))/255; d=(dk&(abs(lum_-cfg.lum(INK))<.2)).astype(np.float32); pg.L=np.maximum(pg.L,l*d); pen*=1-d*(l>0)
    def _band(s,pg,cam,part,at,k,off,m,h,edge):
        C_,Rr=part; i=int(at); f=at-i; c=C_[i]*(1-f)+C_[i+1]*f; r=(Rr[i]*(1-f)+Rr[i+1]*f)*k; ax=C_[i+1]-C_[i]; ax/=np.linalg.norm(ax)+1e-9; ax=s.R[:,0] if edge else ax; v=np.cross(s.R[:,2],ax); v/=np.linalg.norm(v)+1e-9; w=np.cross(ax,v)
        a=np.linspace(0,2*np.pi,60); n=np.cos(a)[:,None]*v+np.sin(a)[:,None]*w; ring=lambda o:c+ax*o+n*r; v1,_=cam(ring(off[0])); v2,_=cam(ring(off[1])); vis=((cam.p-ring(0))*n).sum(1)>0; bk=np.zeros((H,W),np.float32); mg=bk.copy(); e=.20 if edge else .12
        for i in range(59):
            if vis[i] or vis[i+1]:
                poly(bk,[v1[i],v1[i+1],v2[i+1],v2[i]])
                if math.cos(a[i])>-.55 or not edge: poly(mg,[v1[i]*(1-e)+v2[i]*e,v1[i+1]*(1-e)+v2[i+1]*e,v2[i+1]*(1-e)+v1[i+1]*e,v2[i]*(1-e)+v1[i]*e])
        bk*=(m>.5); mg*=(m>.5); pg.knock(bk); pg.fine[:]=np.maximum(pg.fine,np.clip(bk-mg,0,1)*h); cc=s.sp['collar_color']
        if cc: pg.paint(mg*h,cfg.rgb(cc))
        else: pg.M[:]=np.maximum(pg.M,mg*h)
        if s.sp['bandana'] and not edge:                    # a kerchief knotted behind, its point on the chest
            q0=c+n[int(np.argmin(np.abs(np.cos(a)+1)))]*0; dn=s.R[:,0]*.75-s.R[:,1]*.65; w_=s.R[:,2]; tri=np.array([c+dn*r*.75+w_*r*.95,c+dn*r*2.0-s.R[:,1]*r*.55,c+dn*r*.75-w_*r*.95]); T_,_=cam(tri); t_=np.zeros((H,W),np.float32); poly(t_,smooth(np.vstack([T_[0],(T_[0]+T_[1])/2+[0,2],T_[1],(T_[2]+T_[1])/2+[0,2],T_[2]]),5,True)); pg.knock(t_); pg.paint(t_,cfg.rgb(s.sp['bandana'])); stroke(pg.fine,np.vstack([smooth(T_,1,True),T_[:1]]),max(1.6,s.U0*.011),'flat',1.,4)
    def _face(s,pg,cam,p,U,lw,age,boil):
        S=s.sp; h=s.face_pt; at=s.at; hs=s.hs; col=cfg.rgb(S['nose_color']); nx,ny=at['nose']; mx0=at['mouth']
        def vis(pt,n): v=cam.p-pt; return (v/np.linalg.norm(v))@(s.H@np.array(n,float)/np.linalg.norm(n))
        kind=S['nose']; puff=S['skull']=='puff'
        c=h(nx,ny,0); (x,y),z=cam(c); r=cam.k/z*.047*hs*(1 if puff else {'cat':.62,'pig':1.5}.get(kind,.86)); vv=vis(c,(1,.1,0))
        if kind!='none' and not S['beak'] and vv>-.35:
            side=s.H@np.array([0,0,1.]); sx=abs(side@cam.r); a=np.linspace(0,2*np.pi,20,endpoint=False); wx=r*(.62+.50*sx); tri=.12 if kind!='cat' else .35
            q=np.stack([np.cos(a)*wx*(1+tri*np.sin(a)),-np.sin(a)*r*.78],1)+[x,y]
            if kind!='horse':
                nm=_m(q); s.nose_px=nm; pg.knock(nm); pg.paint(nm,col); stroke(pg.fine if cfg.lum(col)>.25 or cfg.DARK else pg.fine,np.vstack([q,q[:2]]),lw*.95,'flat',1.,3)
            nl=pg.fine if abs(cfg.lum(col)-cfg.lum(INK))>.2 else pg.L
            for zz in(-1,1):
                w_=.018 if kind!='horse' else .042*S['snout']; n_=h(nx+.033*(kind!='horse')-.01*(kind=='horse'),ny-.004,zz*w_)
                if vis(n_,(1,0,zz*(.36 if kind!='horse' else 1.2)))>.1: (ax_,ay),_=cam(n_); f=1 if kind!='horse' else 1.5; cv2.ellipse(nl if kind!='horse' else pg.fine,((float(ax_),float(ay)),(max(2.,r*.42*f),max(1.5,r*.30*f)),20 if zz>0 else -20),1.,-1,cv2.LINE_AA)
        if not S['beak']:
            dy=0 if puff else ny+.022; k=1 if puff else .55+.45*min(1.3,S['muzzle']); m1=[h(nx,ny-.043,0),h(nx-.013,ny-.083,0)]
            for zz in(-1,1):
                pts=[*(m1 if S['plan']=='quad' else []),h(nx-.040,ny-.108 if S['plan']=='quad' else ny-.02,zz*.030),h(nx-.040-.050*k,ny-.088,zz*.072*(1 if puff else .85*S['snout'])),*([] if puff else [h(nx-.05-.11*k,ny-.055,zz*.082*S['snout'])])]; P,_=cam(np.array(pts))
                if vis(h(nx-.055,ny-.08,zz*.05),(.7,0,zz*.8))>.0: stroke(s._pen(pg,P[1]),smooth(P,6),lw*.9,'flat',1.,4)
            if p['mouth']>.35 and S['plan'] in('quad','fish'):
                c3=h(mx0 if puff else nx-.045,ny-.096-.022*p['mouth'],0); f_=vis(c3,(1,-.1,0))
                if f_>.30:
                    (mx,my),mz=cam(c3); R_=cam.k/mz*hs*(1 if puff else .80*S['snout']**.5); up=cam.r@(s.H@np.array([0,1.,0])); ang=math.degrees(math.asin(np.clip(up,-1,1))); wd=R_*.082*(.35+.65*f_); ht=R_*(.030+.055*p['mouth'])
                    a=np.linspace(0,2*np.pi,30,endpoint=False); e=np.stack([np.cos(a)*wd,np.sin(a)*ht*np.where(np.sin(a)<0,.45,1.)],1); t_=math.radians(ang); Rm=np.array([[np.cos(t_),-np.sin(t_)],[np.sin(t_),np.cos(t_)]]); q=e@Rm.T+[mx,my]; mk=_m(q); pg.knock(mk); pg.paint(mk,INK*.9 if not cfg.DARK else rgb_(30,20,26)); 
                    q2=np.stack([np.cos(a)*wd*.62,ht*.50+np.sin(a)*ht*.52],1)@Rm.T+[mx,my]; pg.paint(_m(q2),rgb_(226,60,112)); stroke(pg.fine,np.vstack([q2,q2[:1]]),lw*.55,'flat',1.,8); stroke(pg.fine,np.stack([[0,0],[ht*.2,ht*.62]],1)@Rm.T+[mx,my],lw*.5,'both',.9,2)
            if S['plan']=='snake' and p['mouth']>.3: q,_=cam(np.array([h(nx-.02,ny-.03,0),h(nx+.10,ny-.05,0),h(nx+.17,ny-.03,.03)])); stroke(pg.O,smooth(q,6),lw*1.5,'in')
        elif S['beak']=='hooked':                                 # cere and the line of the bite
            for zz in(-1,1):
                P,_=cam(np.array([h(.115,-.012,zz*.055),h(.17,-.018,zz*.045),h(.215,-.03,zz*.018)]))
                if vis(h(.16,0,zz*.05),(.2,0,zz))>0: stroke(s._pen(pg,P[1]),smooth(P,5),lw*.7,'both',.9,3)
        if S['whiskers']:
            for zz in(-1,1):
                b=h(nx-.045,ny-.045,zz*.050*S['snout'])
                if vis(b,(.5,0,zz))<-.25: continue
                for j in(-1,0,1): P,_=cam(np.array([b,b+s.H@np.array([-.03,.012+.030*j,zz*.10])*hs,b+s.H@np.array([-.09,-.005+.060*j,zz*.20])*hs])); stroke(pg.fine,smooth(P,6),max(1.3,lw*.38),'in',.9,j+5,.05)
        ex,ey,ez=at['eye']; en=at['en']; es=S['eye_size']; iris=S['eye_color']
        for zz in(-1,1):
            c=h(ex,ey,zz*ez); vv=vis(c,(en[0],en[1],zz*en[2]))
            if vv<.08: continue
            (x,y),z=cam(c); r=cam.k/z*at['er']*es*hs**.5; sq=.55+.45*min(1,vv*1.3); pen=s._pen(pg,(x,y))
            if p['blink']>.6: a=np.linspace(.15,np.pi-.15,10); stroke(pen,np.stack([x+np.cos(a)*r*1.35*sq,y+np.sin(a)*r*.55],1),lw*1.25,'both',1.,5); continue
            op=1-p['blink']*.8; El=lambda k_,dx=0,dy=0,sx=1:(lambda l:(cv2.ellipse(l,((float(x+dx),float(y+dy)),(max(2,2*r*sq*k_*sx),max(2,2.15*r*op*k_)),0),1.,-1,cv2.LINE_AA),l)[1])(np.zeros((H,W),np.float32))
            if iris or cfg.DARK or pen is pg.L:
                pg.paint(El(1.28),rgb_(16,13,18)); pg.paint(El(1.06),cfg.rgb(iris or '#8a5a2c')); pg.paint(El(.66 if S['nose']!='cat' else .80,sx=1 if S['nose']!='cat' or age>.5 else .55),rgb_(16,13,18))
                if pen is pg.L or cfg.DARK: a=np.linspace(0,2*np.pi,24); stroke(pg.fine if cfg.DARK else pg.L,np.stack([x+np.cos(a)*r*1.36*sq,y+np.sin(a)*r*1.42*op],1),lw*.6,'flat',.9,5)
            else: d=El(1.); pg.paint(d,INK) if pg.C[int(np.clip(y,0,H-1)),int(np.clip(x,0,W-1))]>.5 else None; pg.fine[:]=np.maximum(pg.fine,d)
            if r>5:
                g=np.zeros((H,W),np.float32); cv2.circle(g,(int((x-r*.28)*16),int((y-r*.38*op)*16)),int(r*.34*16),1.,-1,cv2.LINE_AA,4); cv2.circle(g,(int((x+r*.32)*16),int((y+r*.36*op)*16)),int(r*.15*16),1.,-1,cv2.LINE_AA,4); pg.paint(g,cfg.WHITE)
            if S['plan']=='quad' and S['coat']!='scales': sl=.70*age*(1 if (s.H@np.array([0,0,zz*1.]))@cam.r>0 else -1); u=np.linspace(-1,1,9); stroke(pen,np.stack([x+u*r*1.55*sq,y-r*(1.75-.35*age)-(1-u*u)*r*(.55-.25*age)+u*r*sl],1),lw*.7,'both',.9,6)
def rgb_(*c): return np.array(c,np.float32)
def _m(q): m=np.zeros((H,W),np.float32); poly(m,q); return m
def hash_(s): return sum(ord(c)*(i*7+3) for i,c in enumerate(s))
Dog=Animal

"""Ink-on-paper drawing engine. Everything in the film is a stroke, a wash or a hole left in the ink."""
import numpy as np, cv2, math
import cfg; cv2.setNumThreads(1); CTX=['',0.,1.]      # CTX: scene, time, length
W,H=1920,1080
PAPER,INK,ORANGE,MAG=cfg.PAPER,cfg.INK,cfg.ACCENT,cfg.ACCENT2     # the paper is the colour of the animal
SKIN=np.array([240,168,160],np.float32)*.55+PAPER*.45
def fnoise(shape,cells,seed,octv=1,pers=.5):
    r=np.random.default_rng(seed); out=np.zeros(shape,np.float32); a=1;s=0
    for o in range(octv):
        c=cells*2**o; g=r.random((int(c*shape[0]/shape[1])+3,c+3)).astype(np.float32)
        out+=a*cv2.resize(g,(shape[1],shape[0]),interpolation=cv2.INTER_CUBIC); s+=a; a*=pers
    return out/s
_c={}
def cached(k,f):
    if k not in _c:_c[k]=f()
    return _c[k]
def edge_noise(i): return cached(('e',i%4),lambda:cv2.GaussianBlur(np.random.default_rng(90+i%4).random((H,W)).astype(np.float32),(0,0),.9)*2.2+fnoise((H,W),240,7+i%4,2)*.9-1.55)
def paper(): 
    def f():
        g=fnoise((H,W),6,1,3)-.5; f1=cv2.GaussianBlur(np.random.default_rng(3).random((H,W)).astype(np.float32),(0,0),.8)-.5
        f2=cv2.GaussianBlur(np.random.default_rng(4).random((H,W)).astype(np.float32),(0,0),sigmaX=5,sigmaY=.7)-.5
        return (1+g*.035+f1*.10+f2*.16)[...,None]
    return cached('p',f)
def grain(): return cached('g',lambda:fnoise((H,W),500,11,2)*.5+fnoise((H,W),30,12,4)*.5)
def wob(n,seed,scale=6):
    r=np.random.default_rng(abs(int(seed))); k=max(2,int(n/scale)+2); return np.interp(np.linspace(0,k-1,n),np.arange(k),r.random(k)*2-1).astype(np.float32)
def smooth(pts,n=24,closed=False):
    """Catmull-Rom through the points."""
    p=np.asarray(pts,np.float32)
    if closed: p=np.vstack([p[-1:],p,p[:2]])
    else: p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    out=[]; t=np.linspace(0,1,n,endpoint=False)[:,None]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]; out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o=np.vstack(out); return o if closed else np.vstack([o,p[-2:-1]])
def ribbon(pts,w):
    p=np.asarray(pts,np.float32); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6
    n=np.stack([-d[:,1],d[:,0]],1)*(np.asarray(w,np.float32)[:,None]/2); return np.vstack([p+n,(p-n)[::-1]])
SH=4
def poly(layer,pts,v=1.):
    p=np.asarray(pts,np.float32)
    if not np.isfinite(p).all() or abs(p).max()>30000: p=np.nan_to_num(p).clip(-30000,30000)
    cv2.fillPoly(layer,[np.round(p*(1<<SH)).astype(np.int32)],float(v),cv2.LINE_AA,SH)
def pressure(n,kind='both'):
    t=np.linspace(0,1,n)
    if kind=='both': return np.sin(np.pi*t)**.6
    if kind=='in': return np.minimum(1,(1-t)*1.6)**.8*np.minimum(1,t*8+.25)
    if kind=='flat': return np.minimum(1,np.minimum(t,1-t)*12+.35)
    return np.ones(n)
def stroke(layer,pts,w,kind='both',v=1.,seed=0,rough=.18):
    p=np.asarray(pts,np.float32); n=len(p)
    if n<2:return
    poly(layer,ribbon(p,w*pressure(n,kind)*(1+rough*wob(n,seed,5))),v)
def dry(layer,pts,w,seed=0,dens=.75,v=1.,kind='in',bris=None):
    """Dry brush: the bristles separate and run out of ink along the stroke."""
    p=np.asarray(pts,np.float32); n=len(p)
    if n<8: u=np.linspace(0,n-1,16); p=np.stack([np.interp(u,np.arange(n),p[:,i]) for i in(0,1)],1).astype(np.float32); n=16
    d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; nn=np.stack([-d[:,1],d[:,0]],1)
    r=np.random.default_rng(abs(int(seed))); B=bris or int(np.clip(w/3.2,5,70)); pr=pressure(n,kind); t=np.linspace(0,1,n)
    for b in range(B):
        o=(b+.5)/B*2-1; q=p+nn*((o*w/2*(.55+.45*pr)+wob(n,seed*97+b,14)*w*.012)[:,None])
        ink=wob(n,seed*131+b,9)*.55+dens*1.25-t*(1.1-dens)*1.3-abs(o)**3*.45+r.random()*.35-.12
        on=ink>.1; i=0
        bw=w/B*(1.15+.6*r.random())
        idx=np.flatnonzero(np.diff(np.concatenate([[0],on.astype(int),[0]])))
        for a,e in zip(idx[::2],idx[1::2]):
            if e-a>2: poly(layer,ribbon(q[a:e],bw*pressure(e-a,'flat')),v)
def splat(layer,x,y,r,seed=0,v=1.,arms=9,dirv=None,spread=1.):
    g=np.random.default_rng(seed); n=64; a=np.linspace(0,2*np.pi,n,endpoint=False); rad=np.ones(n)*r*(.8+.12*g.random(n))
    for _ in range(arms):
        c=g.random()*2*np.pi; l=g.random()**2*1.1; k=np.exp(-((np.angle(np.exp(1j*(a-c))))/(.07+.08*g.random()))**2); rad*=1+k*l
    poly(layer,np.stack([x+np.cos(a)*rad,y+np.sin(a)*rad],1),v)
    for _ in range(int(arms*3)):
        c=g.random()*2*np.pi if dirv is None else dirv+g.normal()*.45; d=r*(1.1+g.exponential(.9)*spread); s=r*.16*g.random()**2.2+.8
        ex,ey=x+np.cos(c)*d,y+np.sin(c)*d; L=s*(1+2.2*g.random()); aa=np.linspace(0,2*np.pi,12,endpoint=False)
        q=np.stack([np.cos(aa)*L,np.sin(aa)*s],1); R=np.array([[np.cos(c),-np.sin(c)],[np.sin(c),np.cos(c)]]); poly(layer,q@R.T+[ex,ey],v)
class Page:
    """One drawing. K ink masses, G diluted ink, O and M the two spot colours, S skin, fine the pen line,
    L the pen line scratched light over a dark mark, W what is bare paper on purpose, Hd hands,
    C and CR any other colour an animal wears (alpha and rgb)."""
    def __init__(s,boil=0):
        for n in('K','G','O','M','S','fine','W','Hd','L','C'): setattr(s,n,np.zeros((H,W),np.float32))
        s.CR=None; s.boil=boil
    def layers(s): return (s.K,s.G,s.O,s.M,s.S,s.fine,s.L,s.C)
    def knock(s,mask):
        k=1-mask
        for l in s.layers(): l*=k
        s.W*=k; s.Hd*=k
    def paint(s,mask,col):
        """gouache: an opaque colour, for the marks an animal is born with"""
        if mask.max()<=0: return
        if s.CR is None: s.CR=np.zeros((H,W,3),np.float32)
        m=mask[...,None]; s.CR+=m*(np.asarray(col,np.float32)-s.CR); s.C=np.maximum(s.C,mask); 
        for l in(s.fine,s.L): l*=1-mask*.999
    def take(s,q,k=1.,lines=1.,names=('S','M','W')):
        """lay another drawing on top; k fades its colours, lines its pen"""
        for n in names: setattr(s,n,np.maximum(getattr(s,n),getattr(q,n)*k))
        for n in('fine','L'): setattr(s,n,np.maximum(getattr(s,n),getattr(q,n)*lines))
        if q.CR is not None:
            if s.CR is None: s.CR=np.zeros((H,W,3),np.float32)
            a=(q.C*k); m=(a>=s.C)[...,None]; s.CR=np.where(m,q.CR,s.CR); s.C=np.maximum(s.C,a)
    def wash(s,mask,v,soft=2.,edge=.35):
        """Diluted ink: pools darker at its edges."""
        m=cv2.GaussianBlur(mask,(0,0),soft); inner=cv2.GaussianBlur(mask,(0,0),14); e=np.clip(m-inner,0,1)*m
        s.G=np.maximum(s.G,m*v)+e*edge*v
    def render(s,invert=False,reg=(3,-2)):
        n=edge_noise(s.boil); g=grain()
        k=cv2.GaussianBlur(s.K,(0,0),1.5)+n*.30*(cv2.GaussianBlur(s.K,(0,0),5)>.004); k=np.clip((k-.36)/.26,0,1)
        f=np.clip(s.fine*1.12+np.minimum(n,0)*.55*(s.fine>.02),0,1); k=np.maximum(k,f)
        def riso(l):
            m=np.roll(cv2.GaussianBlur(l,(0,0),1.1),reg,(1,0)); return np.clip(m,0,1)*np.clip(1.12-np.clip(.47-g,0,1)*3.2,.45,1)
        P=np.repeat(paper(),3,2)*PAPER; im=P
        G=(np.clip(s.G*(.72+.56*g),0,1)*(.60 if cfg.DARK else .93))[...,None]; im=im*(1-G)+INK*G
        if s.CR is not None and s.C.max()>0:
            a=(np.clip(cv2.GaussianBlur(s.C,(0,0),.9),0,1)*np.clip(1.06-np.clip(.42-g,0,1)*1.6,.70,1))[...,None]; im=im*(1-a)+s.CR*paper()*a
        for l,c in((s.S,SKIN),(s.O,ORANGE),(s.M,MAG)):
            if l.max()>0: a=riso(l)[...,None]; im=im*(1-a)+c*paper()*a
        kk=(k*(.955+.09*(g-.5)))[...,None]; ink=INK+(-14 if cfg.DARK else 18)*np.clip(g-.55,0,1)[...,None]
        im=im*(1-kk)+ink*kk
        if s.L.max()>0: a=np.clip(s.L*1.1,0,1)[...,None]; im=im*(1-a)+(INK if cfg.DARK else np.maximum(PAPER,cfg.WHITE*.86))*a
        if invert: lp,li=cfg.lum(PAPER),cfg.lum(INK); x=np.clip((im@np.array([.299,.587,.114],np.float32)/255-li)/(lp-li),0,1)[...,None]; im=PAPER*(1-x)+INK*x
        return im.clip(0,255).astype(np.uint8)
def save(p,im): cv2.imwrite(p,im[...,::-1])

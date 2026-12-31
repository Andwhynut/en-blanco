"""The last sky: every cloud is somebody's dog, and somebody is still riding it."""
from figs import *
import figs
# silhouettes, one unit = about half a body. x to the right is where they look
SIL=dict(
 # a poodle, sitting: topknot, long ear, thin muzzle, and a pompom at every end
 caniche=([(-.60,-.05),(-.78,.14),(-.72,.46),(-.50,.78),(-.26,1.02),(-.30,1.30),(-.36,1.58),(-.20,1.86),(.08,1.96),(.34,1.84),(.42,1.62),(.60,1.50),(.92,1.44),(.94,1.32),(.62,1.27),(.40,1.20),(.38,.96),(.42,.66),(.32,.40),(.36,.26),(.56,.20),(.62,.04),(.50,-.07),(.0,-.07)],[(-.66,.10),(-.92,.22),(-1.02,.44),(-1.20,.50),(-1.26,.70),(-1.08,.84),(-.90,.74),(-.88,.54),(-.80,.34),(-.62,.24)]),
 # a husky, lying: two sharp ears and the tail thrown over its back
 husky=([(-1.0,-.02),(-1.12,.22),(-1.0,.46),(-.62,.56),(-.1,.54),(.22,.62),(.38,.84),(.40,1.10),(.47,1.36),(.62,1.10),(.74,1.12),(.86,1.36),(.90,1.06),(.99,.90),(1.24,.78),(1.28,.64),(1.04,.55),(.88,.42),(.84,.22),(1.20,.14),(1.22,-.02),(.4,-.06),(-.5,-.07)],[(-.98,.30),(-1.24,.46),(-1.36,.76),(-1.20,1.02),(-.92,1.02),(-.76,.84),(-.84,.66),(-.98,.74),(-1.08,.76),(-1.08,.62),(-.92,.50),(-.80,.42)]),
 lobo=([(-1.0,-.02),(-1.12,.22),(-1.0,.46),(-.62,.56),(-.1,.52),(.22,.60),(.40,.84),(.43,1.10),(.49,1.30),(.62,1.07),(.72,1.09),(.84,1.28),(.86,1.02),(.95,.88),(1.24,.76),(1.27,.62),(1.02,.55),(.88,.42),(.84,.22),(1.20,.14),(1.22,-.02),(.4,-.06),(-.5,-.07)],[(-1.0,.12),(-1.32,.12),(-1.60,.34),(-1.66,.60),(-1.52,.62),(-1.42,.42),(-1.18,.36),(-1.0,.34)]),
 sabueso=([(-.62,-.05),(-.80,.20),(-.74,.55),(-.48,.90),(-.22,1.18),(-.20,1.50),(-.02,1.70),(.26,1.72),(.44,1.56),(.74,1.46),(.78,1.30),(.50,1.24),(.30,1.16),(.30,.80),(.34,.40),(.42,.08),(.62,.02),(.60,-.06),(.1,-.08)],[(-.66,.05),(-1.0,-.02),(-1.30,.14),(-1.38,.34),(-1.24,.36),(-1.06,.20),(-.78,.24)]),
 salchicha=([(-1.35,.26),(-1.42,.50),(-1.20,.66),(-.4,.62),(.5,.64),(.92,.74),(1.06,.98),(1.28,1.04),(1.46,.94),(1.80,.84),(1.82,.72),(1.52,.66),(1.34,.50),(1.16,.30),(1.10,-.02),(.90,-.02),(.86,.24),(.0,.22),(-.86,.22),(-.92,-.02),(-1.14,-.02),(-1.18,.24)],[(-1.36,.50),(-1.62,.72),(-1.90,1.0),(-1.80,1.06),(-1.52,.84),(-1.28,.62)]),
 galgo=([(-.92,.52),(-.98,.74),(-.70,.90),(-.1,.84),(.40,.92),(.66,1.12),(.84,1.30),(1.06,1.28),(1.46,1.12),(1.46,1.02),(1.10,1.02),(.94,.84),(.80,.62),(1.18,.52),(1.56,.44),(1.54,.34),(1.06,.38),(.62,.46),(.1,.56),(-.42,.56),(-.86,.30),(-1.36,.14),(-1.42,.24),(-1.06,.42)],[(-.92,.74),(-1.30,.90),(-1.72,.86),(-1.74,.96),(-1.30,1.04),(-.86,.90)]),
 ovillo=([(-.95,.0),(-1.08,.30),(-.86,.66),(-.36,.86),(.20,.84),(.62,.70),(.82,.76),(.92,.60),(1.10,.42),(1.22,.18),(1.04,.0),(.3,-.07),(-.4,-.07)],[(-.9,.05),(-1.18,.02),(-1.40,.20),(-1.36,.40),(-1.16,.34),(-.95,.30)]),
)
def _geo(name,body,tail,seed):
    """turn an outline into puffs: round where the dog is wide, small where it is an ear"""
    S=220; oX,oY=2.2,.5; R=np.zeros((int(2.8*S),int(4.6*S)),np.uint8); px=lambda q:np.round((np.asarray(q,float)*[1,1]+[oX,oY])*S).astype(np.int32); g=np.random.default_rng(seed); out=[]
    for k,c in enumerate((body,tail)):
        if c is None: continue
        q=smooth(c,10,True); L=R*0; cv2.fillPoly(L,[px(q)],1); D_=cv2.distanceTransform(L,cv2.DIST_L2,5)/S; D_=cv2.dilate(D_,np.ones((3,3)),iterations=int(.10*S)); 
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([q,q[:1]]),axis=0),axis=1))]; s=0.
        while s<d[-1]-.03:
            i=min(np.searchsorted(d,s),len(q)-1); p=q[i]; u,v=px(p); w=D_[np.clip(v,0,R.shape[0]-1),np.clip(u,0,R.shape[1]-1)]; r=float(np.clip(w*.74,.040,.250))*(.72+.55*g.random())*(.66 if p[1]<.05 else 1); out.append((p[0],p[1],r,g.random()*6.28,k)); s+=r*(1.25+.40*g.random())
        out.append(None)
    return dict(polys=[(smooth(c,8,True),k) for k,c in enumerate((body,tail)) if c is not None],puffs=[o for o in out if o],pivot=np.mean(np.asarray(tail)[[0,-1]],0) if tail is not None else np.zeros(2))
GEO={}
def geo(n,seed=3):
    if n not in GEO: GEO[n]=_geo(n,*SIL[n],seed)
    return GEO[n]
def cloud(pg,G_,x,y,s,t,f=1,lw=6.,a=1.,seed=0,wag=.0,shade=.15,rot=0.,inner=1.,dark=False):
    """white first: knock the sky away, then as few lines as a cloud can bear"""
    wa=wag*math.sin(t*5.2+seed); Rw=np.array([[math.cos(wa),-math.sin(wa)],[math.sin(wa),math.cos(wa)]]); pv=G_['pivot']; c,si=math.cos(rot),math.sin(rot)
    def A(q,k):
        q=np.asarray(q,float).reshape(-1,2)
        if k==1: q=(q-pv)@Rw.T+pv
        q=q*[f,-1]; return np.stack([q[:,0]*c-q[:,1]*si,q[:,0]*si+q[:,1]*c],1)*s+[x,y]
    m=mask(); arcs=[]
    for q,k in G_['polys']: poly(m,A(q,k))
    g=np.random.default_rng(seed+50)
    for px,py,r,ph,k in G_['puffs']:
        R=r*(1+.055*math.sin(t*.9+ph)); (u,v),=A((px,py),k); 
        if -300<u<W+300 and -300<v<H+300: cv2.circle(m,(int(u*16),int(v*16)),int(R*s*16),1.,-1,cv2.LINE_AA,4)
        arcs.append((u,v,R*s,g.random(4)))
    pg.knock(m)
    if shade: 
        d=max(3,int(s*.085)); b=np.clip(m-np.roll(m,(-d,-int(d*.5*f)),(0,1)),0,1)*m; b=cv2.GaussianBlur(b,(0,0),max(1.5,s*.018)); pg.G=np.maximum(pg.G,b*shade*a*m)
    ln=mask(); outline(pg,m,lw,seed*3+pg.boil,-.52,ln)
    er=cv2.erode(cv2.resize(m,(W//4,H//4)),np.ones((3,3)),iterations=max(1,int(s*.030/4)))
    for u,v,r,q in arcs:                    # the inside of a puff: one hook, sometimes two
        if q[0]>.80*inner or r<5: continue
        a0=-2.5+q[1]*1.2 if f>0 else -1.8+q[1]*1.2; aa=np.linspace(a0+.15,a0+1.5+1.3*q[2],12); rr=r*(1.0-.22*np.linspace(0,1,12)); p=np.stack([u+np.cos(aa)*rr*.96,v+r*.34+np.sin(aa)*rr*.96],1)
        ii=(p/4).astype(int); ok=(ii[:,0]>=0)&(ii[:,0]<W//4)&(ii[:,1]>=0)&(ii[:,1]<H//4)
        if ok.all() and er[ii[:,1],ii[:,0]].min()>.5: stroke(ln,p,lw*.72,'both',1.,int(q[3]*99),.1)
    if dark:                                # a storm cloud: the same dog, printed the other way round
        rim=np.clip(m-np.roll(m,(max(3,int(s*.10)),int(s*.05*f)),(0,1)),0,1)*m; rim=cv2.GaussianBlur(rim,(0,0),max(1.5,s*.03)); inn=cv2.erode((m>.5).astype(np.uint8),np.ones((3,3)),iterations=max(1,int(lw*.8))).astype(np.float32); w=np.clip(ln*inn,0,1); pg.K=np.maximum(pg.K,m*(1-w*.92)); pg.W=np.maximum(pg.W,w*.92); pg.blk=m; return m
    pg.fine=np.maximum(pg.fine,ln*a); pg.W=np.maximum(pg.W,m); return m
def _put(q,x,y,s,f): return np.asarray(q,float)*[s*f,-s]+[x,y]
def husky_marks(pg,m,x,y,s,f,t):
    """the grey he wears: a cap that leaves the face white, a saddle, the top of the tail"""
    c=mask(); A=lambda q:_put(q,x,y,s,f); g=np.random.default_rng(5)
    for q in([(.30,.70),(.36,1.1),(.46,1.42),(.63,1.13),(.73,1.15),(.86,1.42),(.94,1.06),(1.06,.92),(1.18,.86),(1.15,.79),(1.00,.80),(.92,.90),(.80,.86),(.70,.92),(.58,.84),(.60,.66),(.52,.50),(.30,.42),(-.2,.38),(-.8,.34),(-1.15,.30),(-1.12,.55),(-.62,.72),(-.1,.68),(.18,.76)],[(-1.40,.70),(-1.24,1.08),(-.88,1.08),(-.74,.92),(-.90,.86),(-1.10,.90),(-1.20,.74),(-1.22,.56)]):
        q=smooth(A(q),8,True); poly(c,q)
        for i in range(0,len(q),5): cv2.circle(c,(int(q[i][0]*16),int(q[i][1]*16)),int(s*(.030+.040*g.random())*16),1.,-1,cv2.LINE_AA,4)
    c=cv2.GaussianBlur(c,(0,0),max(1.,s*.010))*m; pg.G=np.maximum(pg.G,c*.62); pg.tint=np.maximum(getattr(pg,'tint',0.),c)
    e=A([(.905,.835)])[0]; r=s*.030; poly(pg.fine,circ(e[0],e[1],r,14,.05,2,1.15,.95)); h=mask(); poly(h,circ(e[0]-r*.3,e[1]-r*.4,r*.36,10)); pg.knock(h); pg.W=np.maximum(pg.W,h)
    n=A([(1.27,.735)])[0]; poly(pg.fine,circ(n[0],n[1],s*.052,16,.08,4,1.05,.85)); stroke(pg.fine,smooth(A([(1.24,.66),(1.12,.615),(1.00,.64)]),6),s*.020,'both')
def caniche_marks(pg,m,x,y,s,f,t):
    """one long ear, a closed eye and a nose, scratched out of the black"""
    A=lambda q:_put(q,x,y,s,f); w=mask(); stroke(w,smooth(A([(-.10,1.62),(-.24,1.40),(-.27,1.12),(-.14,.94),(.02,1.02),(.08,1.26),(.04,1.52)]),7),max(2.,s*.034),'both',1.,3); stroke(w,smooth(A([(.27,1.55),(.34,1.50),(.42,1.54)]),6),max(1.8,s*.030),'both'); stroke(w,smooth(A([(.80,1.45),(.90,1.44),(.92,1.37)]),6),max(1.8,s*.026),'both'); w=np.clip(w,0,1)*m; pg.knock(w); pg.W=np.maximum(pg.W,w)
def merge(pg,q,lay='O',halo=0):
    """put a small figure, drawn on its own sheet, over the page; its scarf can be another colour"""
    c=np.clip(q.K+q.O+q.Hd+q.fine,0,1)
    if halo: h=np.clip(cv2.dilate(c,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*halo+1,)*2)),0,1); pg.knock(h); pg.W=np.maximum(pg.W,h*(1-c))
    pg.knock(c); pg.K=np.maximum(pg.K,q.K); pg.Hd=np.maximum(pg.Hd,q.Hd); pg.fine=np.maximum(pg.fine,q.fine); l=getattr(pg,lay); setattr(pg,lay,np.maximum(l,q.O))
def arm_up(q,x,y,s,f,k,t,sh=(.10,-.86),acc=True):
    """a raised arm that says hello: k 0..1"""
    if k<=0: return
    a=-.35-1.25*k+.34*k*math.sin(t*9.5); p0=np.array(sh); el=p0+np.array([math.cos(a*.75),math.sin(a*.75)])*.24; ha=el+np.array([math.cos(a),math.sin(a)])*.25
    P_=T([p0,el,ha],x,y,s,f); stroke(q.K,smooth(P_,8),s*.125,'flat',1.,2); u=P_[2]-P_[1]; u/=np.linalg.norm(u); stroke(q.O,[P_[2]-u*s*.03,P_[2]+u*s*.035],s*.125,'flat'); h=mask(); hc=P_[2]+u*s*.095; poly(h,circ(hc[0],hc[1],s*.066,14,.12,3)); 
    n=np.array([-u[1],u[0]])
    for j in(-1,-.33,.33,1): stroke(h,[hc+n*j*s*.036,hc+n*j*s*.060+u*s*.125],s*.030,'flat')
    q.knock(np.clip(h,0,1)*0+(h>.5)); q.Hd=np.maximum(q.Hd,np.clip(h,0,1)); outline(q,h,max(1.6,s*.012),2)
def folk(pg,kind,x,y,s,t,f=1,lay='M',wave=0.,seed=0,halo=0):
    q=Page(pg.boil); br=math.sin(t*1.3+seed)
    if kind=='sit': arm_up(q,x,y,s*.62,f,wave,t+seed,(.05,-1.02)); owner_sit(q,x,y,s*.62,f,br,seed)
    elif kind=='stand': owner_walk(q,x,y,s*.80,0.02,f,seed+1); arm_up(q,x,y,s*.80,f,wave,t+seed)
    elif kind=='old':          # she leans on a stick and on nothing else
        r=T([(.02,-.46),(.02,0)],x,y,s*.74,f); owner_walk(q,x,y,s*.74,.03,f,seed+2); stroke(q.K,T([(.10,-.62),(.30,-.55),(.40,-.50)],x,y,s*.74,f),s*.075,'flat'); stroke(q.K,smooth(T([(.33,-.57),(.40,-.60),(.44,-.54),(.45,.02)],x,y,s*.74,f),6),max(2,s*.022),'flat')
    elif kind=='kid':          # legs hanging off the edge, swinging
        z=s*.60
        for o in(0,1): a=.5*math.sin(t*3.2+o*1.9); k0=np.array([.34+.05*o,-.18]); e=k0+np.array([math.sin(a)*.34+.05,.36*math.cos(a)]); stroke(q.K,smooth(T([(.05,-.16),k0,e,e+[.12,.0]],x,y,z,f),6),z*.13,'flat',1.,o)
        robe(q,T([(-.26,.0),(-.28,-.40),(-.20,-.70),(-.26,-.90),(-.22,-1.12),(-.04,-1.26),(.18,-1.20),(.27,-1.02),(.22,-.84),(.20,-.68),(.27,-.40),(.26,-.05)],x,y,z,f),None,seed,s>70,s/300); c=mask(); poly(c,smooth(T([(-.21,-.80),(.0,-.74),(.22,-.80),(.23,-.68),(.0,-.60),(-.23,-.68)],x,y,z,f),6,True)); q.knock(c); q.O=np.maximum(q.O,c); arm_up(q,x,y,z,f,wave,t+seed,(.14,-.58))
    elif kind=='lie':          # face down, hugging as much as fits
        robe(q,T([(-1.0,.06),(-.98,-.08),(-.55,-.20),(-.1,-.28),(.30,-.30),(.42,-.44),(.60,-.50),(.76,-.40),(.78,-.22),(.66,-.10),(.80,.04),(.92,.22),(.84,.27),(.62,.12),(.36,.02)],x,y+s*.05,s*.62,f),None,seed,s>70,s/300); c=mask(); poly(c,smooth(T([(.27,-.30),(.42,-.36),(.52,-.10),(.40,-.05)],x,y+s*.05,s*.62,f),6,True)); q.knock(c); q.O=np.maximum(q.O,c)
    merge(pg,q,lay,halo)
    if kind=='pair':
        for j,(dx,z,l) in enumerate(((-.17,.80,'O' if lay=='M' else 'M'),(.15,.72,lay))): q=Page(pg.boil); owner_walk(q,x+dx*s,y,s*z,.02,-1 if j else 1,seed+j); merge(pg,q,l)
def wisps(pg,t,n=16,seed=4,y0=860,y1=1060,v=12,k=1.):
    g=np.random.default_rng(seed); m=mask()
    for i in range(n):
        y=y0+(y1-y0)*g.random(); l=(260+900*g.random())*(.5+(y-y0)/(y1-y0)); x=(g.random()*3200-v*t*(1+(y-y0)/90))%3400-900; u=np.linspace(0,1,12); dry(m,np.stack([x+u*l,y+wob(12,i,5)*5],1),(8+26*g.random())*k,i,.85,kind='both',bris=5)
    m=np.clip(m,0,1)*k; pg.knock(m*.9); pg.W=np.maximum(pg.W,m*.9)

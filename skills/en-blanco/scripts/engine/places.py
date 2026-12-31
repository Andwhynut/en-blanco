"""Where it happened: silhouettes that scroll behind the animal, and the three moments of the comic strip."""
from lettering import *
import props
_city=props.skyline
def _tile(off,base,scale,seed,gap,fn,wmin,wmax,span=4000):
    span*=scale; x0=-(off%span)
    for rep in(0,1,2):
        g=np.random.default_rng(seed); X=x0+rep*span; end=X+span-1; i=0
        while X<end:
            w=(wmin+(wmax-wmin)*g.random())*scale; r=g.random(6); sd=int(g.integers(1e6))
            if X<W+200 and X+w>-200: fn(X,w,r,sd)
            X+=w*(1+gap*r[5]); i+=1
def _village(l,base,s,v,win,hm):
    def f(X,w,r,sd):
        h=(110+110*r[0])*s*hm; roof=(60+60*r[1])*s*hm
        if r[2]>.90: h*=2.1; w*=.45; roof*=1.9
        poly(l,[(X,base),(X,base-h),(X+w*.5,base-h-roof),(X+w,base-h),(X+w,base)],v); poly(l,[(X-10*s,base-h+6*s),(X+w*.5,base-h-roof-12*s),(X+w+10*s,base-h+6*s),(X+w*.5,base-h-roof+8*s)],v)
        if r[3]>.5: poly(l,[(X+w*.70,base-h-roof*.2),(X+w*.70,base-h-roof),(X+w*.80,base-h-roof),(X+w*.80,base-h)],v)
        if win:
            for k in range(3):
                x=X+w*(.16+.27*k); y=base-h*.70
                if np.random.default_rng(sd+k).random()<.7: poly(l,[(x,y),(x+20*s,y),(x+20*s,y+30*s),(x,y+30*s)],0.)
    return f,190,300,.35
def _hills(l,base,s,v,win,hm):
    def f(X,w,r,sd):
        h=(110+150*r[0])*s*hm; u=np.linspace(0,1,24); poly(l,np.vstack([np.stack([X-w*.3+u*w*1.6,base-h*np.sin(u*np.pi)**1.2],1),[(X+w*1.3,base+4),(X-w*.3,base+4)]]),v)
        g=np.random.default_rng(sd)
        for k in range(int(3*r[1]+1)): x=X+w*g.random(); y=base-h*math.sin(np.clip((x-X+w*.3)/(w*1.6),0,1)*math.pi)**1.2; t=(70+80*g.random())*s*hm; poly(l,smooth([(x-t*.13,y+6),(x-t*.15,y-t*.4),(x,y-t),(x+t*.15,y-t*.4),(x+t*.13,y+6)],6,True),v)
    return f,420,760,.0
def _mount(l,base,s,v,win,hm):
    def f(X,w,r,sd):
        h=(260+300*r[0])*s*hm; g=np.random.default_rng(sd); px=X+w*(.4+.2*r[1]); L=[(X-w*.25,base),(X+w*.02,base-h*.38),(X+w*.12,base-h*.42),(px-w*.10,base-h*.86),(px,base-h),(px+w*.09,base-h*.80),(px+w*.2,base-h*.62),(X+w*.98,base-h*.25),(X+w*1.25,base)]; poly(l,L,v)
        m=mask(); q=[(px,base-h*.97),(px-w*.075,base-h*.80),(px-w*.035,base-h*.74),(px-.005*w,base-h*.80),(px+w*.03,base-h*.70),(px+w*.07,base-h*.80)]; poly(m,q); np.multiply(l,1-m*(.9 if win else .6),out=l)
    return f,460,820,.0
def _pines(l,base,s,v,win,hm):
    def f(X,w,r,sd):
        h=(260+330*r[0])*s*hm; c=X+w/2; poly(l,[(c-h*.025,base),(c-h*.015,base-h*.4),(c+h*.015,base-h*.4),(c+h*.025,base)],v)
        for k in range(5): y=base-h*(.14+.17*k); z=h*(.23-.037*k); g=np.random.default_rng(sd+k); poly(l,[(c-z,y+g.normal()*4),(c-z*.45,y-h*.10),(c,y-h*.27),(c+z*.45,y-h*.10),(c+z,y+g.normal()*4),(c+z*.3,y-h*.02),(c-z*.3,y-h*.02)],v)
    return f,110,210,.25
def _sea(l,base,s,v,win,hm):
    def f(X,w,r,sd):
        u=np.linspace(0,1,30); y=base-26*s-10*s*np.sin(u*2*np.pi*3); poly(l,np.vstack([np.stack([X+u*w*1.02,y],1),[(X+w*1.02,base+4),(X,base+4)]]),v)
        if r[0]>.45: z=(150+150*r[1])*s*hm; x=X+w*.5; b=base-34*s; poly(l,smooth([(x-z*.42,b-z*.10),(x+z*.46,b-z*.12),(x+z*.28,b+z*.06),(x-z*.30,b+z*.06)],6,True),v); poly(l,[(x-z*.02,b-z*.12),(x,b-z*1.05),(x+z*.02,b-z*.12)],v); poly(l,smooth([(x+z*.05,b-z*1.0),(x+z*.38,b-z*.40),(x+z*.36,b-z*.20),(x+z*.05,b-z*.20)],6,True),v); poly(l,[(x-z*.05,b-z*.92),(x-z*.30,b-z*.20),(x-z*.05,b-z*.20)],v)
        elif r[0]<.12: x=X+w*.5; z=420*s*hm; poly(l,[(x-z*.09,base),(x-z*.055,base-z*.80),(x+z*.055,base-z*.80),(x+z*.09,base)],v); poly(l,[(x-z*.075,base-z*.80),(x-z*.05,base-z*.93),(x,base-z),(x+z*.05,base-z*.93),(x+z*.075,base-z*.80)],v); poly(l,[(x-z*.03,base-z*.90),(x+z*.03,base-z*.90),(x+z*.03,base-z*.84),(x-z*.03,base-z*.84)],0.)
    return f,360,620,.0
def _home(l,base,s,v,win,hm):
    def f(X,w,r,sd):
        k=int(r[0]*6); h=hm; z=s
        R=lambda x0,y0,x1,y1,val=v:poly(l,[(x0,base-y0*z*h),(x1,base-y0*z*h),(x1,base-y1*z*h),(x0,base-y1*z*h)],val); c=X+w/2
        if k==0:                                   # bookshelf
            R(X,0,X+w*.8,430)
            for j in range(4): R(X+12*z,22+100*j,X+w*.8-12*z,102+100*j,0.); g=np.random.default_rng(sd+j); x=X+16*z
            for j in range(4):
                g=np.random.default_rng(sd+j); x=X+18*z
                while x<X+w*.8-50*z: b=(12+16*g.random())*z; hh=45+30*g.random(); (R(x,22+100*j,x+b,22+100*j+hh) if g.random()<.85 else None); x+=b+3*z
        elif k==1:                                 # floor lamp
            R(c-5*z,0,c+5*z,400); R(c-46*z,0,c+46*z,12); poly(l,[(c-42*z,base-510*z*h),(c+42*z,base-510*z*h),(c+78*z,base-385*z*h),(c-78*z,base-385*z*h)],v)
        elif k==2:                                 # sofa
            for x0,x1,y in((0,1.35,120),(.06,1.29,215),(-.05,.12,165),(1.23,1.40,165)): poly(l,smooth([(X+w*x0,base-14*z),(X+w*x0,base-y*z*h),(X+w*x1,base-y*z*h),(X+w*x1,base-14*z)],2,True),v) if False else R(X+w*x0,14,X+w*x1,y)
            R(X+w*.05,0,X+w*.09,16); R(X+w*1.25,0,X+w*1.29,16)
        elif k==3:                                 # plant
            poly(l,[(c-46*z,base-110*z*h),(c+46*z,base-110*z*h),(c+32*z,base),(c-32*z,base)],v); g=np.random.default_rng(sd)
            for j in range(9): a=-math.pi/2+(j-4)*.27+g.normal()*.08; ln=(190+150*g.random())*z*h; e=np.array([c+math.cos(a)*ln,base-100*z*h+math.sin(a)*ln]); m_=np.array([c+math.cos(a)*ln*.45,base-100*z*h+math.sin(a)*ln*.6]); stroke(l,smooth([(c,base-100*z*h),m_,e],8),30*z,'both',v,j)
        elif k==4:                                 # window
            R(X,210,X+w,560); [R(X+w*a,225+165*b,X+w*(a+.42),225+165*b+150,0.) for a in(.05,.53) for b in(0,1)]
        else:                                      # table and chair
            R(X,205,X+w*1.1,226); [R(X+w*a,0,X+w*(a+.05),206) for a in(.06,.98)]; R(X+w*.35,226,X+w*.47,290); R(X+w*.62,226,X+w*.88,246)
        R(X-4*z,-4,X+w*2,0)
    return f,240,360,.45
_P=dict(pueblo=_village,campo=_hills,montana=_mount,bosque=_pines,mar=_sea,playa=_sea,casa=_home,jardin=_hills)
def plain(x): return str(x).lower().translate(str.maketrans('áéíóúñ','aeioun')).strip()
def skyline(pg,off,base,scale,seed,layer,v=1.,win=True,gap=.15,hmax=1.):
    k=plain(cfg.PLACE)
    if k not in _P: return _city(pg,off,base,scale,seed,layer,v,win,gap,hmax)
    if hmax<=.02: return
    f,a,b,g=_P[k](layer,base,scale,v,win,hmax); _tile(off,base,scale,seed,g,f,a,b)
DARKP=('lluvia','noche','tormenta')
def moment(q,kind,i,t,rain=2600):
    """fill one frame of the strip; i is its place (0,1,2), t its clock"""
    kind=plain(kind); xa=(-100,560,1180)[i]; g=np.random.default_rng(i); GY_=880; r=mask(); mid=xa+490+(110 if i==0 else 0)
    if kind in('lluvia','tormenta'):
        q.K[:]=1
        for j in range(90): x=xa+g.random()*1000; y=(g.random()*1500+t*rain*(.7+.6*g.random()))%1500-250; l=60+150*g.random(); stroke(r,[(x,y),(x-l*.13,y+l*.5),(x-l*.26,y+l)],2+4*g.random(),'both')
        for j in range(16): x=xa+100+g.random()*800; f=(t*3+g.random())%1; stroke(r,circ(x,GY_+g.random()*130,f*46,20,0,0,1,.3),4*(1-f)+.5,'flat')
        q.knock(np.clip(r,0,1))
    elif kind=='noche':
        q.K[:]=1
        for j in range(60): poly(r,circ(xa+g.random()*1000,g.random()*820,(1.5+5*g.random()**3)*(.7+.3*math.sin(t*4+j)),8))
        poly(r,[(xa-200,GY_+20),(xa+1200,GY_+14),(xa+1200,H),(xa-200,H)]); q.knock(np.clip(r,0,1)); o=mask(); poly(o,circ(mid,300,150,70,.012,1)); q.knock(o); q.O=np.maximum(q.O,o)
    elif kind in('nieve','invierno','navidad'):
        q.G[:]=.62; skyline(q,300,GY_,1.1,14,q.K,1.,True,.3,.8); sn=mask(); poly(sn,smooth([(xa-80,1200),(xa-30,880),(xa+220,868),(xa+470,884),(xa+820,872),(xa+820,1200)],8,True)); q.knock(sn); q.W=np.maximum(q.W,sn)
        for j in range(110): x=xa+(g.random()*900-t*160*(1+g.random())+40*math.sin(t*2+j))%900; y=(g.random()*1100+t*210*(.6+g.random()))%1100; poly(r,circ(x,y,3+10*g.random()**2,9,.2,j))
        r=np.clip(r,0,1); q.knock(r); q.W=np.maximum(q.W,r)
    elif kind in('playa','mar','verano','sol'):
        o=mask(); poly(o,circ(mid,330,190,80,.012,1)); q.O=np.maximum(q.O,o); q.G[560:GY_]=.42; q.G*=1-o
        for j in range(16): y=580+290*g.random(); x=xa+(g.random()*1000+t*60*(1+g.random()))%1000; l=(60+240*g.random())*(y-500)/380; dry(q.K,np.stack([np.linspace(x,x+l,10),y+3*np.sin(np.linspace(0,6,10)+t*3)],1),5+14*(y-560)/320,j,.8,kind='both',bris=3)
        poly(q.K,smooth([(xa-200,1200),(xa-150,GY_+6*math.sin(t*2)),(xa+300,GY_-8),(xa+800,GY_+8*math.sin(t*2+1)),(xa+1200,GY_),(xa+1200,1200)],8,True))
        for j in range(3): x=xa+(200+260*j+t*70)%1000; y=170+70*j; a=.4+.25*math.sin(t*6+j); stroke(q.K,smooth([(x-44,y-20*a*2),(x-18,y-24*a),(x,y),(x+18,y-24*a),(x+44,y-20*a*2)],6),8,'both')
    elif kind in('primavera','flores','jardin','campo'):
        q.G[:]=.10; o=mask(); poly(o,circ(mid+150,240,110,60,.012,1)); q.O=np.maximum(q.O,o); poly(q.K,[(xa-200,GY_),(xa+1200,GY_-8),(xa+1200,H),(xa-200,H)])
        for j in range(26):
            x=xa+g.random()*960; hh=90+330*g.random()**1.5; sw=14*math.sin(t*2.4+j); e=(x+sw,GY_-hh); stroke(q.K,smooth([(x,GY_+6),(x+sw*.3,GY_-hh*.5),e],6),6,'in',1.,j); lay=q.O if j%3 else q.M; rr=16+20*g.random()
            for k in range(6): a=k/6*6.283+j; poly(lay,circ(e[0]+math.cos(a)*rr*.72,e[1]+math.sin(a)*rr*.72,rr*.52,10,.1,k))
            poly(q.K,circ(*e,rr*.30,10))
    elif kind in('hogar','casa','sofa'):
        q.K[:]=1; m=mask(); x0=mid-210; poly(m,[(x0,170),(x0+420,166),(x0+424,640),(x0-4,644)]); q.knock(m); o=mask(); poly(o,circ(mid+80,330,88,50,.02,1)); q.O=np.maximum(q.O,o*m); [stroke(q.K,a,16,'flat') for a in([(mid,160),(mid,650)],[(x0-10,405),(x0+430,402)])]
        poly(r,[(xa-200,GY_),(xa+1200,GY_-4),(xa+1200,GY_+12),(xa-200,GY_+14)]); q.knock(r)
    else:                                          # otoño
        q.O[:]=1; tree(q,xa+590 if i else 520,880,900,6,1.3); poly(q.K,[(0,880),(W,872),(W,H),(0,H)])
        for j in range(46):
            x=xa+(g.random()*900-t*230*(1+g.random()))%900; y=(g.random()*1100+t*330*(.6+g.random()))%1100; a=t*5*(g.random()-.5)+g.random()*6; l=16+22*g.random(); c_=np.array([math.cos(a),math.sin(a)])*l; pt=smooth([(x-c_[0],y-c_[1]),(x+c_[1]*.4,y-c_[0]*.4),(x+c_[0],y+c_[1]),(x-c_[1]*.4,y+c_[0]*.4)],5,True)
            if j%3: poly(q.K,pt)
            else: m=mask(); poly(m,pt); q.knock(m)
    return kind in DARKP or kind in('hogar','casa','sofa')
def tuft(pg,x,y,ang,r3,k,i,w):
    """what falls from an old animal: a curl, a hair, a feather, a scale"""
    c=SPEC['coat']
    if c=='curly': tt=np.linspace(0,1,10); a=ang+tt*4.6; rad=(11+12*r3)*(1-.6*tt); stroke(pg.fine,np.stack([x+np.cos(a)*rad,y+np.sin(a)*rad],1),w,'both',1.,i)
    elif c=='feathers': l=22+22*r3; v=np.array([math.cos(ang),math.sin(ang)]); n=np.array([-v[1],v[0]]); q=smooth([np.array([x,y])-v*l,np.array([x,y])+n*l*.34,np.array([x,y])+v*l*.9,np.array([x,y])-n*l*.30],6,True); m=mask(); poly(m,q); pg.knock(m); stroke(pg.fine,np.vstack([q,q[:1]]),w*.6,'flat',1.,i); stroke(pg.fine,[np.array([x,y])-v*l*1.4,np.array([x,y]),np.array([x,y])+v*l*.7],w*.5,'in')
    elif c in('scales','bare'): a=np.linspace(-1.3,1.3,8)+ang; stroke(pg.fine,np.stack([x+np.cos(a)*(9+7*r3),y+np.sin(a)*(9+7*r3)],1),w*.9,'both',1.,i)
    else: l=20+20*r3; a=np.linspace(0,1,8); stroke(pg.fine,np.stack([x+np.cos(ang)*l*a-np.sin(ang)*l*.35*np.sin(a*3),y+np.sin(ang)*l*a+np.cos(ang)*l*.35*np.sin(a*3)],1),w*.8,'both',1.,i)

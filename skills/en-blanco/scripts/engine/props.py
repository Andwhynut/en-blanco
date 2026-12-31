from animal import *
def ease(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def eout(t,p=3): return 1-(1-np.clip(t,0,1))**p
def ein(t,p=3): return np.clip(t,0,1)**p
def seg(t,a,b): return float(np.clip((t-a)/(b-a),0,1))
def circ(x,y,r,n=60,wb=.0,seed=0,sx=1.,sy=1.):
    a=np.linspace(0,2*np.pi,n,endpoint=False); w=1+wb*np.interp(a,np.linspace(0,2*np.pi,14),np.r_[(v:=np.random.default_rng(seed).random(13)*2-1),v[0]]); return np.stack([x+np.cos(a)*r*w*sx,y+np.sin(a)*r*w*sy],1)
def mask(): return np.zeros((H,W),np.float32)
def outline(pg,m,lw,seed=0,gap=-.75,layer=None,seeds=0):
    layer=pg.fine if layer is None else layer
    cs,_=cv2.findContours((m>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    for ci,c in enumerate(cs):
        if len(c)<16: continue
        c=c[::3,0,:].astype(np.float32); L=len(c)
        e=(c[:,0]>3)&(c[:,0]<W-4)&(c[:,1]>3)&(c[:,1]<H-4); wv=wob(L,seed*19+ci,9); on=(wv>gap)&e
        k=np.ones(5)/5; q=np.stack([np.convolve(np.r_[c[-2:,i],c[:,i],c[:2,i]],k,'valid') for i in(0,1)],1)
        ix=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0]))
        for a,b in zip(ix[::2],ix[1::2]):
            if b-a>3: poly(layer,ribbon(q[a:b],lw*(1+.5*wv[a:b])*pressure(b-a,'flat')))
def speed(pg,cx,cy,r0,n=90,seed=0,w=9,layer=None,ang=None,v=1.):
    g=np.random.default_rng(seed); L=pg.K if layer is None else layer
    for i in range(n):
        a=g.random()*6.283; ra=r0*(1+.6*g.random()); q=np.array([[cx+np.cos(a)*ra,cy+np.sin(a)*ra*.62],[cx+np.cos(a)*1700,cy+np.sin(a)*1700*.75]]); q=q[0]+(q[1]-q[0])*np.linspace(0,1,8)[:,None]
        poly(L,ribbon(q,np.linspace(.3,w*(1+3*g.random()**3),8)),v)
def streaks(pg,y0,y1,n,seed,w=5,lmin=300,lmax=1500,off=0,layer=None,v=1.,slope=0):
    g=np.random.default_rng(seed); L=pg.K if layer is None else layer
    for i in range(n):
        y=y0+(y1-y0)*g.random(); l=lmin+(lmax-lmin)*g.random(); x=(g.random()*(W+lmax*2)-off*(1+.5*g.random()))%(W+lmax*2)-lmax; t=np.linspace(0,1,14); q=np.stack([x+t*l,y+slope*t*l+wob(14,seed+i,6)*2],1)
        stroke(L,q,w*(.3+g.random()**2*1.6),'both',v,i)
def hand(pg,x,y,s,ang=0.,curl=0.,spread=.5,flip=1,sleeve=700,lw=7,boil=0,color=True):
    """Owner's hand, back view, fingers pointing along +x before rotation. s = palm width in px."""
    c,q=np.cos(ang),np.sin(ang); R=np.array([[c,-q],[q,c]])
    T=lambda p:(np.asarray(p,np.float32)*[1,flip])@R.T*s+[x,y]
    m=mask(); fg=[]
    base=[(-.95,-.30),(-.45,-.42),(.05,-.52),(.42,-.44),(.50,-.10),(.48,.22),(.36,.42),(-.05,.50),(-.5,.40),(-.95,.30)]
    poly(m,smooth(T(base),8,True)); 
    F=[((.36,-.36),-.20,.80,.150),((.46,-.12),-.06,.95,.158),((.45,.13),.08,.88,.152),((.33,.35),.24,.66,.132)]
    for (bx,by),a,l,w in F:
        a=a*spread*1.6; p=[(bx-.12,by)]; cur=a; px,py=bx,by; p.append((px,py))
        for k,f in enumerate((.42,.33,.25)):
            cur+=curl*.75; px+=math.cos(cur)*l*f*(1-.25*curl); py+=math.sin(cur)*l*f; p.append((px,py))
        P=smooth(T(p),8); ww=np.interp(np.linspace(0,1,len(P)),[0,.3,.85,1],[1.05,1.,.86,.60])*w*2*s*.92; fm=mask(); poly(fm,ribbon(P,ww)); cv2.circle(fm,tuple(np.round(P[-1]*16).astype(int)),int(ww[-1]*.55*16),1.,-1,cv2.LINE_AA,4); fg.append((fm,P,ww))
    th=smooth(T([(-.45,-.30),(-.10,-.62),(.20,-.88),(.48,-.98+.3*curl)]),8); tw=np.interp(np.linspace(0,1,len(th)),[0,.5,.9,1],[.42,.36,.28,.16])*s; tm=mask(); poly(tm,ribbon(th,tw))
    full=np.maximum(m,tm); 
    for fm,_,_ in fg: full=np.maximum(full,fm)
    pg.knock(full); pg.Hd=np.maximum(pg.Hd,full)
    outline(pg,full,lw,3+boil)
    for fm,P,ww in fg:
        for sd in(-1,1):
            d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; n=np.stack([-d[:,1],d[:,0]],1); e=P+n*ww[:,None]/2*sd*.96; k=len(e); stroke(pg.fine,e[int(k*.28):int(k*.62)],lw*.7,'in',.9,boil+sd)
        k=int(len(P)*.56); d=P[k+1]-P[k]; d/=np.linalg.norm(d)+1e-6; n=np.array([-d[1],d[0]]); 
        for o in(-.012,.018): stroke(pg.fine,np.array([P[k]+d*s*o-n*ww[k]*.22,P[k]+d*s*(o+.012),P[k]+d*s*o+n*ww[k]*.22]),lw*.45,'both',.9,1)
        e=P[-1]-d*ww[-1]*.35; 
    # shade: hatching at the wrist
    for i in range(7): a=-.80+i*.045; stroke(pg.fine,T([(a,.34),(a+.05,.14+.03*i),(a+.12,.02+.04*i)]),lw*.5,'in',.9,i+boil)
    # orange cuff, black robe
    cm=mask(); poly(cm,smooth(T([(-1.25,-.46),(-.93,-.40),(-.90,0),(-.93,.40),(-1.25,.46),(-1.35,0)]),8,True)); pg.knock(cm); pg.O[:]=np.maximum(pg.O,cm); outline(pg,cm,lw*.8,5+boil)
    for i in range(6): yy=-.32+i*.13; stroke(pg.fine,T([(-1.2,yy),(-.97,yy*1.02)]),lw*.4,'both',.9,i)
    sl=sleeve/s; rb=mask(); g=np.random.default_rng(2+boil); n=26; up=[(-1.12-sl*i/n,-.62-.35*i/n+g.normal()*.015) for i in range(n)]; dn=[(-1.12-sl*i/n,.62+.45*i/n+g.normal()*.015) for i in range(n)]
    poly(rb,T(up+dn[::-1])); pg.knock(rb); pg.K[:]=np.maximum(pg.K,rb)
    for i in range(int(16)):   # fleece: dry marks along the sleeve edge
        t=g.random()*.8; yy=(-.62-.35*t) if i%2 else (.62+.45*t); a=T([(-1.12-sl*t,yy),(-1.05-sl*t,yy*1.05),(-.99-sl*t,yy*1.12)]); stroke(pg.K,a,lw*1.1,'in',1.,i)
    return full
def robe(pg,shape,orange=None,seed=0,fur=True,s=1.,lay='K'):
    """Owner's body: one black mass, one orange wound of colour."""
    m=mask(); q=smooth(shape,12,True); poly(m,q); pg.knock(m); L=getattr(pg,lay); L[:]=np.maximum(L,m)
    if fur:
        g=np.random.default_rng(seed); d=np.roll(q,-1,0)-np.roll(q,1,0); nn=np.stack([d[:,1],-d[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-6
        a=.5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]); nn*=1 if a>0 else -1
        for i in g.integers(0,len(q),int(len(q)*.5)):
            p=q[i]; dd=d[i]/(np.linalg.norm(d[i])+1e-6); k=g.choice([-1,1]); e=p+nn[i]*s*(2+6*g.random())+dd*k*s*(9+12*g.random()); stroke(L,np.array([p-nn[i]*3*s,(p+e)/2+nn[i]*s*2,e]),5*s*(.5+g.random()),'in',1.,i)
    if orange is not None:
        o=mask(); poly(o,smooth(orange,10,True)); pg.knock(o); pg.O[:]=np.maximum(pg.O,o); return m,o
    return m,None
LET={'E':[[(.85,.02),(.12,.0),(.10,.5),(.12,1.),(.90,.98)],[(.12,.5),(.68,.47)]],'N':[[(.10,1.02),(.12,.0)],[(.12,.0),(.80,1.)],[(.80,1.),(.84,-.03)]],
 'B':[[(.14,1.0),(.13,.0)],[(.05,.02),(.55,.0),(.76,.22),(.52,.46),(.16,.47)],[(.16,.47),(.68,.50),(.88,.74),(.62,.99),(.05,1.0)]],'L':[[(.16,-.02),(.13,.6),(.14,1.),(.84,.97)]],
 'A':[[(.02,1.02),(.46,-.03)],[(.46,-.03),(.92,1.02)],[(.18,.66),(.78,.64)]],'C':[[(.86,.16),(.56,-.02),(.20,.18),(.08,.52),(.22,.88),(.58,1.02),(.90,.82)]],
 'O':[[(.50,-.01),(.16,.16),(.06,.52),(.20,.90),(.54,1.01),(.86,.78),(.92,.42),(.76,.10),(.44,.0)]],'G':[[(.84,.14),(.54,-.02),(.18,.18),(.07,.54),(.24,.92),(.60,1.),(.86,.80),(.86,.55),(.54,.55)]],
 'U':[[(.12,-.02),(.10,.60),(.28,.96),(.58,.98),(.80,.66),(.84,-.03)]],'!':[[(.42,-.04),(.40,.70)],[(.38,.94),(.42,1.0)]],'P':[[(.14,1.02),(.13,.0)],[(.05,.02),(.55,.0),(.80,.26),(.55,.54),(.16,.55)]],'R':[[(.14,1.02),(.13,.0)],[(.05,.02),(.55,.0),(.78,.24),(.52,.50),(.16,.51)],[(.40,.51),(.88,1.02)]]}
def letters(layer,txt,x,y,h,w,seed=0,prog=99.,space=.92,dens=.95,jit=.03,rot=0.,wd=.86):
    g=np.random.default_rng(seed); k=0
    for ci,ch in enumerate(txt):
        if ch==' ': x+=h*.42; continue
        jx,jy,ja=g.normal(0,jit,3)
        for st in LET[ch]:
            if len(st)==2: st=[st[0],(st[0][0]*.5+st[1][0]*.5+g.normal()*.015,st[0][1]*.5+st[1][1]*.5+g.normal()*.01),st[1]]
            p=np.array(st)*[h*wd*.9,h]+[x+jx*h,y+jy*h]; q=smooth(p,16); f=np.clip(prog-k,0,1); k+=1
            if f<=0: continue
            q=q[:max(3,int(len(q)*f))]; dry(layer,q,w*(.9+.2*g.random()),seed*50+k,dens,kind='flat'); stroke(layer,q,w*.72,'flat',1.,k,.12)
        x+=h*wd*space*(.55 if ch in'!I' else 1)
    return x
def tree(pg,x,y,h,seed,lw=1.,leaf=None,wind=0.,v=1.,layer=None):
    g=np.random.default_rng(seed); L=pg.K if layer is None else layer
    def br(p,a,l,w,d):
        q=[p]; 
        for i in range(5): a+=g.normal()*.13+wind*.03; p=p+np.array([math.cos(a),math.sin(a)])*l/5; q.append(p)
        poly(L,ribbon(np.array(q),np.linspace(w,w*.62,6)),v)
        if d>0:
            for s in(-1,1): br(p,a+s*(.28+.32*g.random()),l*(.66+.16*g.random()),w*.60,d-1)
            if g.random()<.4: br(q[3],a+(.9 if g.random()<.5 else -.9),l*.5,w*.4,d-1)
        elif leaf is not None:
            for _ in range(5): e=p+g.normal(0,h*.045,2); poly(leaf,circ(*e,h*.022*(.5+g.random()),9,.3,int(g.integers(99)),1.5,.9),1.)
    br(np.array([x,y],float),-math.pi/2,h*.34,h*.055*lw,4)
def skyline(pg,off,base,scale,seed,layer,v=1.,win=True,gap=.15,hmax=1.):
    x=-(off%(4000*scale)); 
    for rep in(0,1):
        g=np.random.default_rng(seed); X=x+rep*4000*scale
        while X<x+(rep+1)*4000*scale:
            w=(90+190*g.random())*scale; h=(160+520*g.random()**1.6)*scale*hmax; k=g.random(); ws=int(g.integers(1e6))
            if X<W and X+w>0:
                j=g.normal(0,5*scale,8); poly(layer,[(X+j[0],base),(X+j[1],base-h+j[2]),(X+w+j[3],base-h+j[4]),(X+w+j[5],base)],v)
                if k>.6: poly(layer,[(X+w*.2,base-h),(X+w*.2,base-h-40*scale),(X+w*.42,base-h-40*scale),(X+w*.42,base-h)],v)
                if k<.35: stroke(layer,[(X+w*.6,base-h),(X+w*.62,base-h-90*scale)],4*scale+1,'flat',v)
                if win:
                    gg=np.random.default_rng(ws); mm=[]
                    for yy in np.arange(base-h+24*scale,base-20,34*scale):
                        for xx in np.arange(X+16*scale,X+w-20*scale,28*scale):
                            if gg.random()<.42: poly(layer,[(xx,yy),(xx+12*scale,yy+gg.normal()),(xx+12*scale,yy+17*scale),(xx,yy+17*scale)],0.)
            else: g.normal(0,1,8)
            X+=w*(1+gap*g.random())
def sheet(names,out,cols=2,w=960):
    ims=[cv2.resize(cv2.imread(n),(w,int(w*9/16)),interpolation=cv2.INTER_AREA) for n in names]
    while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[cv2.IMWRITE_JPEG_QUALITY,88])

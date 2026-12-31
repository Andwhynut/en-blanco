from places import *
def hair(pg,x,y,r,f=1,who=0,back=False):
    """the owner is a silhouette, so all that tells people apart is the shape of the head"""
    k=plain(cfg.PEOPLE[min(who,len(cfg.PEOPLE)-1)].get('hair','corto')); A=lambda q:np.asarray(q,float)*[r*f,r]+[x,y]; g=np.random.default_rng(4); L=pg.K
    if k=='largo': m=mask(); poly(m,smooth(A([(.1,-1.10),(-.72,-.92),(-1.08,-.25),(-1.02,.45),(-1.38,1.10),(-1.22,1.75),(-1.62,2.15),(-.95,2.10),(-.62,1.35),(-.30,.6),(.2,.2)]+([(.30,.6),(.62,1.35),(.95,2.10),(1.62,2.15),(1.22,1.75),(1.38,1.10),(1.02,.45),(1.08,-.25),(.72,-.92)] if back else [])),8,True)); L[:]=np.maximum(L,m)
    elif k in('mono','recogido'): poly(L,circ(*A([(-.45 if not back else 0,-1.28)])[0],r*.50,18,.10,2))
    elif k=='coleta': stroke(L,smooth(A([(-.6,-.7),(-1.35,-.6),(-1.65,.4),(-1.45,1.4)]),8),r*.55,'in')
    elif k=='rizado': [poly(L,circ(x+math.cos(a)*r*.92,y-r*.12+math.sin(a)*r*.92,r*(.30+.16*g.random()),12,.15,i)) for i,a in enumerate(np.linspace(math.pi*.92,math.pi*2.08,11))]
    elif k in('gorra','sombrero'): poly(L,A([(-1.05,-.35),(-.95,-.98),(0,-1.28),(.95,-.98),(1.05,-.35)])); poly(L,A([(-1.0 if k=='gorra' else -1.9,-.45),(1.95,-.45),(1.9,-.26),(-1.0 if k=='gorra' else -1.9,-.26)]))
def sit(age=0.): return dict(stand(age),hip=.25,sho=.52,len=.40,neck=1.15-.3*age,head=-.05,hl=(.24,0),hr=(.27,0),fl=(-.02,0),fr=(.03,0),arch=.05)
def sleep(): return dict(stand(1.),hip=.20,sho=.18,len=.58,neck=-.55,head=.25,hl=(.26,0),hr=(.30,0),fl=(.34,0),fr=(.40,0),arch=.10,blink=1.)
def bow(): return dict(stand(),hip=.52,sho=.28,len=.62,neck=1.0,head=.0,fl=(.24,0),fr=(.29,0),mouth=.9)
def collapse(): return dict(stand(1.),hip=.19,sho=.40,len=.60,neck=.0,head=-.25,hl=(.20,0),hr=(-.22,0),fl=(.08,0),fr=(-.02,0),arch=.04,roll=.10,blink=.4)
def scratch(pg,pts,w,seed=0):
    m=mask(); q=smooth(pts,10); dry(m,q,w,seed,.9,kind='both',bris=max(2,int(w/3))); pg.knock(np.clip(m,0,1)*.95)
def T(p,x,y,s,f=1): return np.asarray(p,np.float32)*[s*f,s]+[x,y]
def owner_sit(pg,x,y,s,f=1,br=0.,seed=0):
    b=br*.02
    body=[(.78,0),(.86,-.42),(.74,-.88-b),(.50,-1.22-b),(.40,-1.44-b),(.20,-1.64-b),(-.08,-1.64-b),(-.27,-1.46-b),(-.31,-1.26-b),(-.24,-1.10-b),(-.44,-1.08),(-.70,-.98),(-.80,-.78),(-.72,-.42),(-.80,-.10),(-1.02,-.05),(-1.02,0),(-.2,.02)]
    robe(pg,T(body,x,y,s,f),None,seed+int(s),True,s/260); hair(pg,x+.05*s*f,y-1.42*s,.23*s,f)
    m=mask(); poly(m,smooth(T([(-.24,-1.13-b),(-.08,-1.10-b),(.16,-1.16-b),(.38,-1.34-b),(.36,-1.24-b),(.14,-1.04-b),(-.10,-1.00-b),(-.26,-1.06-b)],x,y,s,f),8,True)); pg.knock(m); pg.O=np.maximum(pg.O,m)
    scratch(pg,T([(.42,-1.02),(.22,-.72),(-.12,-.58),(-.46,-.62)],x,y,s,f),s*.030,3); scratch(pg,T([(.30,-.12),(.10,-.42),(-.22,-.78),(-.48,-.92)],x,y,s,f),s*.026,4)
    c=mask(); poly(c,smooth(T([(-.42,-.70),(-.56,-.74),(-.60,-.54),(-.45,-.50)],x,y,s,f),6,True)); pg.knock(c); pg.O=np.maximum(pg.O,c)
    h=mask(); poly(h,smooth(T([(-.57,-.74),(-.74,-.78),(-.88,-.68),(-.86,-.56),(-.70,-.52),(-.59,-.55)],x,y,s,f),6,True)); pg.knock(h); pg.Hd=np.maximum(pg.Hd,h); outline(pg,h,max(2,s*.018),2)
    return x,y
def owner_walk(pg,x,y,s,ph=0.,f=1,seed=0):
    a=math.sin(ph*2*math.pi); b=abs(math.cos(ph*2*math.pi))*.02
    for q in(a,-a): stroke(pg.K,T([(.02,-.45),(.02+.13*q,-.22),(.02+.24*q,.0),(.09+.24*q,.0)],x,y,s,f),s*.11,'flat',1.,1)
    body=[(-.20,-.32),(-.23,-.62-b),(-.20,-.88-b),(-.12,-1.02-b),(-.13,-1.16-b),(-.02,-1.27-b),(.12,-1.22-b),(.15,-1.10-b),(.10,-.99-b),(.18,-.84-b),(.20,-.60-b),(.21,-.32)]
    robe(pg,T(body,x,y,s,f),None,seed,s>60,s/300); hair(pg,x+.01*s*f,y-1.14*s,.135*s,f)
    c=mask(); poly(c,smooth(T([(-.14,-1.04-b),(.02,-1.0-b),(.14,-1.04-b),(.15,-.93-b),(.0,-.88-b),(-.16,-.93-b)],x,y,s,f),6,True)); pg.knock(c); pg.O=np.maximum(pg.O,c)
    stroke(pg.K,T([(.0,-.86-b),(-.05-.12*a,-.64),(-.02-.22*a,-.46)],x,y,s,f),s*.12,'flat',1.,2); cu=T([(-.02-.22*a,-.46),(-.01-.24*a,-.41)],x,y,s,f); stroke(pg.O,cu,s*.11,'flat'); 
def owner_open(pg,x,y,s,op=1.):
    """From behind, arms wide."""
    o=op; body=[(-.34,.1),(-.36,-.5),(-.33,-.80),(-.62*o-.2,-.98-.10*o),(-1.12*o-.1,-1.22*o-.1),(-1.18*o-.08,-1.36*o),(-.95*o-.1,-1.30),(-.40,-1.16),(-.17,-1.20),(-.19,-1.42),(0,-1.60),(.19,-1.42),(.17,-1.20),(.40,-1.16),(.95*o+.1,-1.30),(1.18*o+.08,-1.36*o),(1.12*o+.1,-1.22*o-.1),(.62*o+.2,-.98-.10*o),(.33,-.80),(.36,-.5),(.34,.1)]
    robe(pg,T(body,x,y,s),None,3,True,s/260); hair(pg,x,y-1.41*s,.19*s,1,0,True); 
    for f in(-1,1): c=mask(); poly(c,T([(1.12*o+.06,-1.21*o-.12),(1.18*o+.05,-1.37*o),(1.27*o+.05,-1.42*o),(1.21*o+.07,-1.25*o-.12)],x,y,s,f)); pg.knock(c); pg.O=np.maximum(pg.O,c); 
    for f in(-1,1):
        h=mask(); b=np.array([1.25*o+.055,-1.335*o-.06]); poly(h,smooth(T(b+np.array([(-.02,.09),(.06,.11),(.15,.06),(.16,-.05),(.07,-.10),(-.03,-.08)]),x,y,s,f),6,True))
        for k,a in enumerate((-1.35,-.95,-.62,-.30,.25)): p0=b+[.08,.0]; e=p0+np.array([math.cos(a),math.sin(a)])*(.26 if k<4 else .20); ln=np.linspace(0,1,6)[:,None]; poly(h,ribbon(T(p0+(e-p0)*ln,x,y,s,f),np.linspace(.070,.045,6)*s))
        pg.knock(h); pg.Hd=np.maximum(pg.Hd,h); outline(pg,h,max(2,s*.013),2)
    c=mask(); poly(c,smooth(T([(-.18,-1.24),(0,-1.18),(.18,-1.24),(.20,-1.12),(0,-1.06),(-.20,-1.12)],x,y,s),6,True)); pg.knock(c); pg.O=np.maximum(pg.O,c)
def flood(pg,R,seed=2,cx=W/2,cy=H/2,rough=420):
    f=cached(('fl',seed),lambda:(fnoise((H,W),7,seed,4,.55)-.5)); yy,xx=cached('xy',lambda:np.mgrid[0:H,0:W].astype(np.float32)); d=np.hypot(xx-cx,yy-cy)+f*rough
    return np.clip((R-d)/3+.5,0,1)
def wave(pg,x0,h,t,seed=1,front=1,curl=1.,lay=None):
    """Great wave coming from the left: body, crest with claws, scratched foam lines. x0 = x of the crest tip."""
    b=H+40; w=h*1.25
    back=[(x0-w*1.6,b),(x0-w*1.7,b-h*.55),(x0-w*1.15,b-h*.80),(x0-w*.72,b-h*1.02),(x0-w*.36,b-h*1.10),(x0-w*.06,b-h*1.02),(x0+w*.10*curl,b-h*.84),(x0+w*.13*curl,b-h*.66)]
    inn=[(x0-w*.02,b-h*.76),(x0-w*.18,b-h*.80),(x0-w*.32,b-h*.68),(x0-w*.36,b-h*.45),(x0-w*.26,b-h*.20),(x0+w*.05,b)]
    m=mask(); q=smooth(np.array(back+inn),14); poly(m,q); pg.knock(m); pg.K=np.maximum(pg.K,m); g=np.random.default_rng(seed)
    crest=smooth(np.array(back[3:]+inn[:1]),22); n=len(crest)          # claws
    for i in range(0,n,3):
        p=crest[i]; k=i/n; a=-.9+2.4*k+g.normal()*.35+math.sin(t*5+i)*.12; l=h*(.05+.10*g.random())*(.5+k); q2=[p]
        for j in range(4): a+=.38; q2.append(q2[-1]+np.array([math.cos(a),math.sin(a)])*l/4)
        stroke(pg.K,smooth(q2,5),h*.045*(.5+g.random()),'in',1.,i)
        for _ in range(2): e=q2[-1]+g.normal(0,h*.05,2)+[h*.04,h*.02]; poly(pg.K,circ(*e,h*.010*(.4+1.4*g.random()),8))
    for i in range(15):                                               # scraped lines follow the curl
        f=.06+.9*i/15; A=np.array(back[1:8]); B=np.array([inn[5],inn[5],inn[4],inn[3],inn[2],inn[1],inn[0]],float); c=A*(1-f)+B*f; c=c+g.normal(0,h*.006,c.shape); c=smooth(c,10); s0=int(len(c)*(.05+.35*g.random())); e0=int(len(c)*(.62+.33*g.random()))
        mm=mask(); dry(mm,c[s0:e0],h*(.010+.018*g.random()),i+7,.8,kind='both',bris=4); pg.knock(np.clip(mm,0,1)*.95)

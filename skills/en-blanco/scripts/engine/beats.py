"""Scenes that only this animal lived. Each one is a small stage; film.json says who, where, with what.
Anything these do not cover is drawn from zero in <project>/scenes.py with the same tools."""
from scenes import *
import scenes
GR=880
def param(b,k,d): return plain(b.get(k,d))
def floor_(pg,x0=60,x1=W-60,y=GR,w=20): dry(pg.K,[(x0,y+8),((x0+x1)/2,y+14),(x1,y+6)],w,3,.75,kind='both')
def sees(pg,poly_,lay='K',v=1.,lw=0,col=None):
    """an object: takes its place out of the page, then is ink, a spot colour or any colour"""
    m=mask(); poly(m,poly_); pg.knock(m)
    if col is not None: pg.paint(m,cfg.rgb(col))
    elif lay: setattr(pg,lay,np.maximum(getattr(pg,lay),m*v))
    if lw: outline(pg,m,lw,3+pg.boil,-2)
    return m
def box_(x0,y0,x1,y1,j=0,seed=0):
    g=np.random.default_rng(seed); q=np.array([(x0,y0),((x0+x1)/2,y0),(x1,y0),(x1,(y0+y1)/2),(x1,y1),((x0+x1)/2,y1),(x0,y1),(x0,(y0+y1)/2)],float); return q+g.normal(0,j,q.shape)
def thing(pg,k,x,y,s,a=0.,col=None):
    """the object of its life, about s pixels across, centred"""
    k=plain(k); c,si=math.cos(a),math.sin(a); R=lambda q:(np.asarray(q,float)@np.array([[c,si],[-si,c]]))*s+[x,y]; lw=max(3,s*.075); C=lambda q,lay='O',w=lw:sees(pg,R(q),lay,1.,w,col); o=circ(0,0,.5,40)
    L=lambda q,w=lw:stroke(pg.fine,smooth(R(q),6),w,'flat',1.,3)
    if k in('pelota','bola'): C(o); L([(-.42,-.26),(-.12,-.05),(-.10,.48)]); L([(.42,-.26),(.14,-.06),(.12,.48)])
    elif k in('palo','rama'): stroke(pg.K,smooth(R([(-1.,.08),(-.3,-.04),(.3,.05),(1.,-.05)]),8),s*.20,'flat'); stroke(pg.K,R([(.25,.0),(.42,-.28)]),s*.12,'in')
    elif k=='hueso': C(np.vstack([smooth([(-.55,-.10),(-.62,-.26),(-.80,-.24),(-.82,-.06),(-.74,.0),(-.82,.08),(-.78,.26),(-.60,.26),(-.54,.10),(.54,.10),(.60,.26),(.78,.26),(.82,.08),(.74,.0),(.82,-.06),(.80,-.24),(.62,-.26),(.55,-.10)],5,True)]),None)
    elif k in('peluche','muneco','oso'):
        for q in(circ(0,.24,.32,24),circ(-.22,-.42,.13,14),circ(.22,-.42,.13,14),circ(0,-.18,.30,24)): C(q)
        L([(-.10,-.20),(-.09,-.17)]); L([(.10,-.20),(.11,-.17)]); L([(-.07,-.04),(0,-.01),(.07,-.04)])
    elif k in('hilo','ovillo','lana'): C(o,'M'); [L([(-.42+.1*i,-.22+.12*i),(.0,-.05+.14*i-.2),(.42-.05*i,.1*i-.1)],lw*.7) for i in range(4)]; L([(.4,.3),(.8,.45),(1.3,.38),(1.7,.5)],lw*.8)
    elif k in('raton','pluma','juguete'): C(smooth([(-.6,.1),(-.3,-.18),(.2,-.24),(.6,.06),(.3,.18),(-.3,.18)],6,True)); L([(-.58,.1),(-.9,-.05),(-1.2,.1)]); 
    elif k in('calcetin','calcetines'): C(smooth([(-.02,-.62),(.36,-.60),(.34,.0),(.72,.22),(.70,.52),(.30,.56),(-.10,.34),(-.08,-.10)],6,True),None); [stroke(pg.O,R([(x0_,y_),(x1_,y_+.02)]),s*.11,'flat') for x0_,x1_,y_ in((.02,.31,-.42),(.0,.30,-.18),(-.01,.32,.06))]; stroke(pg.O,R([(.50,.22),(.52,.48)]),s*.13,'flat')
    elif k in('zapatilla','zapato'): C(smooth([(-.7,-.35),(-.35,-.38),(-.28,-.08),(.25,.02),(.70,.12),(.72,.30),(-.70,.30),(-.76,.0)],5,True)); L([(-.74,.20),(.72,.22)]); L([(-.15,-.02),(-.02,-.14)]); L([(.05,.02),(.16,-.10)])
    elif k in('zanahoria','fruta','lechuga'): C(smooth([(-.7,.02),(-.1,-.18),(.42,-.20),(.52,.0),(.42,.18),(-.1,.14)],6,True)); [stroke(pg.K,smooth(R([(.48,.0),(.75,-.14+.14*i),(.98,-.26+.26*i)]),5),lw*1.3,'in') for i in range(3)]
    elif k in('pescado','pez','sardina'): C(smooth([(-.6,.0),(-.2,-.20),(.3,-.16),(.52,.0),(.3,.16),(-.2,.20)],6,True)); C([(-.55,.0),(-.85,-.20),(-.78,.0),(-.85,.20)]); L([(.34,-.05),(.36,-.03)],lw*1.4)
    elif k in('salchicha','chorizo','croqueta','galleta','jamon','pollo','carne'): 
        if k in('jamon','pollo','carne'): C(smooth([(-.55,-.05),(-.35,-.36),(.1,-.36),(.40,-.05),(.32,.12),(-.2,.34),(-.50,.24)],6,True)); stroke(pg.fine,R([(.36,.02),(.72,.18)]),s*.16,'flat'); sees(pg,R(circ(.76,.14,.10,12)),None,1,lw*.7); sees(pg,R(circ(.72,.26,.10,12)),None,1,lw*.7)
        elif k=='galleta': C(o); [L([(x_,y_),(x_+.02,y_+.03)],lw*1.6) for x_,y_ in((-.2,-.15),(.15,-.2),(.05,.1),(-.18,.22),(.25,.14))]
        else: C(smooth([(-.8,.05),(-.7,-.14),(.0,-.02),(.7,-.14),(.8,.05),(.5,.20),(-.5,.20)],6,True))
    elif k in('tarta','pastel','pan','queso'): C(smooth([(-.6,.30),(-.6,-.10),(.6,-.10),(.6,.30)],2,True)); L([(-.58,.02),(-.3,.10),(.0,.02),(.3,.10),(.58,.02)]); [stroke(pg.K,R([(x_,-.12),(x_,-.36)]),lw,'flat') for x_ in((-.3,0,.3) if k!='pan' else ())]
    else:
        if k not in _said: _said.add(k); print(f"thing '{k}' has no drawing yet: a plain ball is used. Draw it in scenes.py if it matters.")
        C(o)
_said=set()
def bg(pg,b,X,y=GR,v=.55):
    """its own place, sliding by"""
    pl=b.get('place'); old=cfg.PLACE
    if pl: cfg.PLACE=pl
    skyline(pg,X*.10+300,y+4,.62,3,pg.G,.24,False,.1,.8); skyline(pg,X*.28+900,y+6,.95,8,pg.G,v,True,.4,.8); cfg.PLACE=old
def sun(pg,x,y,r,lay='O'): o=mask(); poly(o,circ(x,y,r,60,.012,1)); pg.knock(o); setattr(pg,lay,np.maximum(getattr(pg,lay),o))
def at(p,x,y,s,**k): return side(p,(x,y),s,**k)
# ---------------------------------------------------------------- how it came
def arrive(b,t):
    pg=P(t); how=param(b,'from','caja'); s=430 if b.get('puppy') else 520
    if how in('calle','campo','lluvia','abandono'):
        bg(pg,b,0,GR,.7); rain(pg,t,90,1,3.); q=mask(); poly(q,[(0,GR),(W,GR-4),(W,H),(0,H)]); pg.knock(q); pg.wash(q,.40)
        k=ease(seg(t,.6,3.0)); x=2150-k*1010; sees_=t>3.0
        if not sees_: owner_walk(pg,x,GR+10,560,(t*1.1),-1,1)
        else: owner_sit(pg,1330,GR+14,330,1,math.sin(t*1.9),0)
        if t>.6:                              # an umbrella, and then both of them under it
            ux,uy=(x-60,GR-700) if not sees_ else (1130-30*ease(seg(t,3.,3.6)),GR-610); u=smooth([(ux-330,uy+110),(ux-250,uy-60),(ux,uy-150),(ux+250,uy-60),(ux+330,uy+110),(ux+220,uy+70),(ux+110,uy+112),(ux,uy+70),(ux-110,uy+112),(ux-220,uy+70)],6,True); stroke(pg.K,[(ux,uy-160),(ux+20,uy+330)],12,'flat'); m=sees(pg,u,'O',1.,9); dr=mask(); poly(dr,[(ux-300,uy+110),(ux+300,uy+110),(ux+200,GR-10),(ux-200,GR-10)]); 
        p=lerp(dict(sit(),neck=.35,head=-.25,blink=.4),dict(sit(),neck=1.2,head=.12,turn=.0),ease(seg(t,3.2,3.9))); p['roll']=.02*math.sin(t*40)*(1-seg(t,3.2,3.8)); p['ear']=.6*(t<3.3); D.draw(pg,at(p,900,GR+4,330 if b.get('puppy') else 430),p,harness=0); return pg.render()
    pop=eout(seg(t,1.7,2.05)); wb=math.sin(t*30)*(.5<t<.9 or 1.2<t<1.6)*.03; out=ease(seg(t,4.5,5.0)); floor_(pg)
    p=dict(sit(),blink=1. if 3.1<t<3.22 or 3.9<t<4. else 0.); p['turn']=-1.0*ease(seg(t,2.2,2.5))*(1-ease(seg(t,3.5,3.8))); p['tilt']=.3*ease(seg(t,3.4,3.7))*(1-ease(seg(t,4.1,4.4)))
    if t>4.5: p=dict(gallop(.35+.35*seg(t,4.5,5.1)),y=.0) if t<5.1 else dict(sit(),mouth=ease(seg(t,5.2,5.5)))
    bx=960; hop=math.sin(math.pi*seg(t,4.5,5.1))
    inside=lambda:(t>1.5 or how in('jaula','refugio','protectora','tienda')) and D.draw(pg,at(p,bx+(505 if s>500 else 560)*out*(t>4.5),GR+(330 if how!='jaula' else 0)*(1-pop)*(t<4.5)-(90 if how not in('jaula','refugio','protectora','tienda') else 0)*(1-out)*pop-330*hop*.55,s*.92),p,harness=0)
    c,si=math.cos(wb),math.sin(wb); A=lambda q:(np.asarray(q,float)-[bx,GR])@np.array([[c,si],[-si,c]])+[bx,GR]
    if how in('jaula','refugio','protectora','tienda'): pop=1.
    if t<5.0: inside()
    if how in('cesta','cesto'):
        m=sees(pg,A(smooth([(bx-330,GR-215),(bx+330,GR-215),(bx+262,GR+8),(bx-262,GR+8)],3,True)),None,1,11)
        for i in range(5): y=GR-190+42*i; stroke(pg.fine,np.stack([np.linspace(bx-318+i*13,bx+318-i*13,40),y+9*np.sin(np.linspace(0,30,40)+i*3.1)],1),6,'flat')
    elif how in('jaula','refugio','protectora','tienda'):
        up=ein(seg(t,2.3,3.1),2)*1100
        for i in range(13): x=bx-470+i*78; stroke(pg.K,[(x,GR-660-up),(x+2,GR+6-up)],15,'flat',1.,i)
        for y in(-660,6): stroke(pg.K,[(bx-500,GR+y-up),(bx+500,GR+y+2-up)],24,'flat')
    else:
        f=eout(seg(t,1.65,1.9)); m=sees(pg,A(box_(bx-340,GR-235,bx+340,GR+6,3,2)),None,1,12); stroke(pg.fine,A([(bx-52,GR-232),(bx-54,GR-140)]),7,'flat'); stroke(pg.fine,A([(bx+52,GR-232),(bx+50,GR-140)]),7,'flat')
        for sg in(-1,1): a=-.12-2.0*f; e=np.array([sg*math.cos(a+math.pi),math.sin(a+math.pi)*-1])*330; q=A([(bx+sg*340,GR-235),(bx+sg*340+e[0],GR-235-abs(e[1])*(1 if f>0 else .1)),(bx+sg*340+e[0]+10,GR-222-abs(e[1])*(1 if f>0 else .1)),(bx+sg*338,GR-222)]); sees(pg,q,None,1,10)
        dry(pg.O,A([(bx-330,GR-120),(bx+330,GR-116)]),34,4,.9,kind='flat')
    if t>=5.0: inside()
    return post(pg.render(),1,*shake(t,1.7,8,7))
# ---------------------------------------------------------------- the game that never ended
def play(b,t):
    pg=P(t,12); k=b.get('thing','pelota'); col=b.get('thing_color'); fx=t<3.4; X=0 if t<.7 else 900*(min(t,3.4)-.7); bg(pg,b,X); 
    sun(pg,1500-X*.03,260,130); poly(pg.K,[(0,GR+4),(W,GR+4),(W,H),(0,H)]); m=mask(); g=np.random.default_rng(5)
    for i in range(14): yy=GR+30+150*g.random(); x=(g.random()*3000-X*(1+(yy-GR)/150))%3400-700; dry(m,np.stack([np.linspace(x,x+300,10),np.full(10,yy)],1),7,i,.7,bris=3)
    pg.knock(np.clip(m,0,1)*.9)
    if t<3.4:
        u=seg(t,.45,3.05); ox=330-X; owner_walk(pg,ox,GR+8,620,.04,1,2) if ox>-400 else None
        if t<.45: bx,by=ox+110,GR-560
        else: bx,by=ox+110+u*(1350+X-ox),GR-560-1150*u*(1-u)*1.1+300*u
        p=dict(sit(),neck=1.3,head=.15) if t<.5 else dict(gallop(t*3.4)); px=620+470*seg(t,.7,3.0) if t<3 else 1090+0
        if t>2.45: h=math.sin(math.pi*seg(t,2.45,3.4)); p=dict(gallop(.42+.2*seg(t,2.45,3.4)),y=.62*h,pitch=.45*(1-seg(t,2.45,3.4)*1.6),mouth=1.4)
        c=at(p,px,GR+4,480); D.draw(pg,c,p); q,_=c(D.face_pt(D.at['nose'][0]+.03,-.10,0))
        if t>2.98: bx,by=q
        thing(pg,k,bx,by,92,t*9 if t<2.98 else .1,col)
        if .5<t<2.9: speed_=[stroke(pg.fine,[(bx-60-50*i,by+18*i-12),(bx-150-60*i,by+30*i-4)],6,'both') for i in range(3)]
    else:                                   # and back, very proud of itself
        u=seg(t,3.4,5.3); owner_sit(pg,1500,GR+12,330,1,math.sin(t*1.9),0); p=walk(t*2.6) if t<5.3 else dict(bow(),yaw=.05*math.sin(t*24)); p['neck']=1.15; p['head']=.12; p['mouth']=.5 if t<5.3 else 1.; c=at(p,260+720*u,GR+4,480); D.draw(pg,c,p); q,_=c(D.face_pt(D.at['nose'][0]+.03,-.10,0)); f=eout(seg(t,5.3,5.6)); thing(pg,k,q[0]+f*120,q[1]*(1-f)+(GR-42)*f,92,.1+f*2,col)
    return post(pg.render(),1.02,0,0)
# ---------------------------------------------------------------- the trip
def trip(b,t):
    pg=P(t,12); v=param(b,'vehicle','coche'); X=1100*t; jig=5*math.sin(t*21)+3*math.sin(t*13); y0=GR+20
    p=dict(stand(),neck=.95,head=.06,mouth=1.,ear=-(1.0+.35*math.sin(t*19)),blink=ease(seg(t,2.2,2.5))*(1-ease(seg(t,4.0,4.3))),turn=-.55*abs(math.sin(t*1.1)))
    if v in('barco','barca','lancha'):
        sun(pg,1420,330,170); bg(pg,dict(b,place='mar'),X*.4,700,.35); rk=.05*math.sin(t*1.9); yb=690+22*math.sin(t*1.9+1); c_,s_=math.cos(rk),math.sin(rk); A=lambda q:(np.asarray(q,float)-[960,yb])@np.array([[c_,s_],[-s_,c_]])+[960,yb]
        stroke(pg.K,A([(700,yb+60),(706,yb-620)]),17,'flat'); sees(pg,A(smooth([(690,yb-600),(620,yb-330),(270,yb-40),(690,yb-36)],7,True)),'O',1,9); p['roll']=rk; D.draw(pg,at(p,1130,yb+70,470),p); owner_sit(pg,560,yb+66,250,-1,math.sin(t*1.9),0)
        sees(pg,A(smooth([(180,yb),(500,yb+22),(960,yb+26),(1350,yb+16),(1710,yb-46),(1560,yb+190),(960,yb+260),(420,yb+230)],7,True)),None,1,13); stroke(pg.fine,A([(230,yb+62),(960,yb+92),(1640,yb+36)]),7,'flat')
        g=np.random.default_rng(3); poly(pg.K,np.vstack([np.stack([np.linspace(-20,W+20,60),yb+165+20*np.sin(np.linspace(0,26,60)-t*5)],1),[(W+20,H+20),(-20,H+20)]])); m=mask()
        for i in range(20): x=(g.random()*2600-X*.6*(.6+g.random()))%2600-400; y=yb+210+220*g.random(); dry(m,np.stack([np.linspace(x,x+320,12),y+8*np.sin(np.linspace(0,7,12)+t*3)],1),9,i,.7,kind='both',bris=3)
        pg.knock(np.clip(m,0,1)*.9)
    elif v in('bici','bicicleta','moto'):
        bg(pg,b,X); sun(pg,360,280,130); poly(pg.K,[(0,y0+4),(W,y0+4),(W,H),(0,H)]); r=215; hub=[(620,y0-r),(1290,y0-r)]; bx,by=1350,y0-660+jig
        D.draw(pg,at(p,bx+10,by+190,440),p)
        q=T([(-.05,-.98),(.10,-.55),(.02,-.05)],820,by+560,1); owner_walk(pg,830,y0-170+jig*.5,560,(t*1.2)%1*.35,1,2)
        stroke(pg.K,smooth([(842,y0-640+jig),(960,y0-566+jig),(1095,y0-602)],8),58,'flat',1.,2); stroke(pg.O,[(1072,y0-596),(1094,y0-602)],56,'flat')
        for x,y in hub:
            stroke(pg.fine,np.vstack([circ(x,y,r,60),circ(x,y,r,60)[:2]]),17,'flat'); poly(pg.fine,circ(x,y,20,14))
            for i in range(9): a=t*11+i*.7; stroke(pg.fine,[(x,y),(x+math.cos(a)*r,y+math.sin(a)*r)],3.5,'flat')
        for l in([(620,y0-r),(760,y0-430),(1190,y0-440),(960,y0-r+30),(620,y0-r)],[(960,y0-r+30),(745,y0-500)],[(1290,y0-r),(1170,y0-560),(1090,y0-600)]): stroke(pg.O,l,24,'flat')
        stroke(pg.K,[(690,y0-508),(810,y0-512)],34,'flat'); sees(pg,smooth([(bx-185,by+30),(bx+200,by+30),(bx+160,by+235),(bx-145,by+235)],3,True),None,1,11); [stroke(pg.fine,[(bx-165+8*i,by+75+44*i),(bx+182-10*i,by+75+44*i)],6,'flat') for i in range(4)]
    else:
        bg(pg,b,X); poly(pg.K,[(0,y0+4),(W,y0+4),(W,H),(0,H)]); m=mask(); [dry(m,[(x,1000),(x+250,1000)],16,i,.8,kind='flat') for i,x in enumerate((np.arange(8)*420-X*1.3)%3360-500)]; pg.knock(np.clip(m,0,1)); A=lambda q:np.asarray(q,float)+[0,jig]
        sees(pg,A(smooth([(330,560),(520,330),(760,268),(1130,268),(1330,360),(1480,560)],7,True)),'O',1,0)
        for q in([(560,540),(660,372),(850,334),(850,545)],[(910,545),(910,332),(1120,334),(1270,395),(1370,548)]): m=mask(); poly(m,A(smooth(q,2,True))); pg.knock(m); outline(pg,m,8,3,-2)
        h=mask(); wm=mask(); poly(wm,A([(560,540),(660,372),(850,334),(850,545)])); q=Page(pg.boil); owner_sit(q,740,690+jig,215,1,0,0); h=np.clip(q.K,0,1)*wm; pg.K=np.maximum(pg.K,h); pg.O=np.maximum(pg.O,q.O*wm)
        q=Page(pg.boil); D.draw(q,at(p,1130,800+jig,520),p); cl=mask(); cl[:,915:]=1; pg.knock(D.mask*cl)          # only what leans out of the front window
        for l in(*q.layers(),q.W): l*=cl
        pg.take(q)
        sees(pg,A(smooth([(150,610),(330,548),(900,556),(1480,552),(1690,600),(1760,700),(1750,826),(960,838),(160,826),(120,720)],7,True)),'O',1,13); stroke(pg.fine,A([(880,560),(884,820)]),6,'flat'); stroke(pg.fine,A([(960,640),(1030,642)]),12,'flat'); sees(pg,A(circ(1690,680,36,20,0,0,.7,1.1)),None,1,8)
        for x in(470,1410):
            sees(pg,circ(x,y0-90,128,50),'K',1,0); m=mask(); poly(m,circ(x,y0-90,62,30)); pg.knock(m); [stroke(pg.fine,[(x,y0-90),(x+math.cos(t*13+i*1.257)*60,y0-90+math.sin(t*13+i*1.257)*60)],12,'flat') for i in range(5)]
    streaks(pg,120,700,12,int(t*12),5,300,1300,X*1.4); return post(pg.render(),1.03,0,3*math.sin(t*7))
# ---------------------------------------------------------------- it always knew the time you came home
def wait(b,t):
    pg=P(t); pg.K[:]=1; day=seg(t,.3,4.3); w=[(560,110),(1240,104),(1246,640),(554,646)]; m=mask(); poly(m,w); pg.knock(m); q=Page(pg.boil); cfgp=cfg.PLACE; skyline(q,500,650,.62,3,q.G,.5,False,.1,.62); pg.G=np.maximum(pg.G,q.G*m)
    a=math.pi*(1-day); o=mask(); poly(o,circ(900-430*math.cos(math.pi*day),560-370*math.sin(math.pi*day),82,50,.012,1)); pg.O=np.maximum(pg.O,o*m); nt=ease(seg(t,3.3,4.5)); pg.G=np.maximum(pg.G,m*.82*nt)
    if nt>0: s_=mask(); g=np.random.default_rng(3); [poly(s_,circ(570+660*g.random(),120+420*g.random(),2+4*g.random()**2,8)) for _ in range(46)]; pg.knock(s_*nt*m)
    for l in([(900,106),(900,644)],[(556,372),(1244,370)]): stroke(pg.K,l,22,'flat')
    lt=eout(seg(t,4.7,5.1)); f=mask(); poly(f,[(500,GR-40),(1300,GR-40),(1500,H+20),(300,H+20)]); pg.knock(f*.0); fl=mask(); [dry(fl,[(120+i*11,GR+6+i*13),(1000,GR+10+i*13),(1820-i*10,GR+6+i*13)],10,i,.5,kind='both',bris=4) for i in range(0,14,2)]; pg.knock(np.clip(fl,0,1)*.9)
    if lt>0: d=mask(); poly(d,[(1560,150),(1560+250*lt,150),(1560+250*lt,GR+12),(1560,GR+12)]); poly(d,[(1560,GR+12),(1560+250*lt,GR+12),(1500+200*lt,H+10),(900,H+10)],.999); pg.knock(d); owner_walk(pg,1690,GR+8,470,(t*1.2 if t<5.4 else .02),-1,2) if t>4.95 else None
    p=dict(sit(),neck=1.1-.35*day,head=.12-.2*day,yaw=math.pi*0,ear=0); p['ear']=.0
    if 2.6<t<4.5: p=lerp(p,dict(sleep(),blink=.6),ease(seg(t,2.6,3.4)))
    if t>4.5: p=dict(stand(),neck=1.25,head=.15,ear=-.5+.4*math.sin(t*20)) if t<5.1 else dict(gallop(t*3.3),mouth=1.)
    x=800+(0 if t<5.1 else 470*ein(seg(t,5.1,5.8),1.4)); hop=.4*abs(math.sin((t-5.8)*6)) if t>5.8 else 0
    if t>5.8: p=dict(stand(),y=hop,neck=1.3,mouth=1.,ear=.8*math.sin(t*15))
    D.draw(pg,at(p,x,GR+10,430),p,harness=1); return pg.render()
# ---------------------------------------------------------------- the crime
def steal(b,t):
    pg=P(t); k=b.get('thing','salchicha'); col=b.get('thing_color'); ty=640; up=ease(seg(t,.7,1.5))-.55*ease(seg(t,2.2,2.4))*(1-ease(seg(t,2.9,3.1)))+.10*ease(seg(t,3.2,3.5)); dn=ein(seg(t,3.95,4.25),2); c0=dict(place='casa'); bg(pg,c0,200,ty+260,.30)
    p=dict(stand(),neck=.9,head=.05,turn=-1.*math.sin(seg(t,1.5,2.2)*math.pi)-.9*math.sin(seg(t,2.9,3.4)*math.pi),blink=0.,mouth=1.2*(3.5<t<3.85)); reach=ease(seg(t,3.4,3.75)); p['neck']-=.35*reach
    y=ty+470-330*up+520*dn; s=620; c=at(p,640+190*reach,y,s); D.draw(pg,c,p); q,_=c(D.face_pt(D.at['nose'][0]+.02,-.12,0))
    if t>4.6: k2=ease(seg(t,4.6,5.1)); owner_walk(pg,W+250-k2*640,ty+330,700,(t*1.2 if t<5.1 else .02),-1,2)
    tb=mask(); poly(tb,[(60,ty),(W-60,ty-4),(W-60,ty+34),(60,ty+38)]); dr=mask(); poly(dr,smooth([(110,ty+20),(W-110,ty+18),(W-150,ty+190),(W-420,ty+168),(W-760,ty+205),(760,ty+172),(430,ty+206),(150,ty+176)],6,True)); pg.knock(np.clip(dr+tb,0,1)); outline(pg,dr,11,3,-2); [dry(pg.O,[(x,ty+30),(x+4,ty+168)],40,i,.8,kind='flat') for i,x in enumerate(range(170,W-140,118))]; pg.knock(tb); pg.K=np.maximum(pg.K,tb)
    ub=mask(); poly(ub,[(110,ty+205),(W-110,ty+205),(W-110,H),(110,H)]); pl=smooth([(1010,ty-34),(1330,ty-34),(1270,ty-2),(1070,ty-2)],4,True); sees(pg,pl,None,1,9)
    thing(pg,k,*((1170,ty-78) if t<3.72 else (q[0],q[1])),170,.05,col) if t<4.25 else None
    if 3.95<t<4.7:
        for i in range(7): a=-math.pi/2+(i-3)*.38; r0,r1=90+260*seg(t,3.95,4.4),140+420*seg(t,3.95,4.5); stroke(pg.K,[(850+math.cos(a)*r0,ty-40+math.sin(a)*r0),(850+math.cos(a)*r1,ty-40+math.sin(a)*r1)],12*(1-seg(t,4.2,4.7)),'both')
    return post(pg.render(),1,*shake(t,3.72,7,8))
# ---------------------------------------------------------------- the water
def swim(b,t):
    pg=P(t,12); yl=640; bg(pg,dict(b,place=b.get('place','mar')),300+t*120,yl-30,.40); sun(pg,1400,270,160); jump=t<1.35; wy=lambda x,o=0:yl+16*math.sin(x/105-t*4+o)+7*math.sin(x/41+t*3)
    if jump: k=seg(t,.15,1.35); p=dict(gallop(.35+.25*k),mouth=1.2,pitch=.35-.9*k); D.draw(pg,at(p,120+700*k,yl+70-300*math.sin(math.pi*(.18+.82*k)),450),p)
    else: p=dict(gallop(t*2.2),y=0.,pitch=.16,neck=1.0,head=-.05,mouth=.5); p['fly']=p['fly']*.4; D.draw(pg,at(p,820+60*(t-1.35),wy(860)+250,540),p)
    xs=np.linspace(-20,W+20,90); m=mask(); poly(m,np.vstack([np.stack([xs,[wy(x) for x in xs]],1),[(W+20,H+20),(-20,H+20)]])); pg.knock(m*(1-.0)); pg.K=np.maximum(pg.K,m); r=mask(); g=np.random.default_rng(3)
    for i in range(30): y=yl+50+400*g.random()**1.2; l=140+420*g.random(); x=(g.random()*2700-t*150*(1+g.random()))%2700-450; dry(r,np.stack([np.linspace(x,x+l,14),y+9*np.sin(np.linspace(0,8,14)+t*3+i)],1),7+11*(y-yl)/400,i,.7,kind='both',bris=3)
    if not jump:
        cx=900+60*(t-1.35)
        for i in range(4): f=((t*.9+i/4)%1); a=np.linspace(.1,math.pi-.1,24); stroke(r,np.stack([cx-40-220*f+np.cos(a)*(170+430*f)*1.2,yl+20+np.sin(a)*(20+90*f)],1),11*(1-f)+1,'both')
    pg.knock(np.clip(r,0,1)*.94)
    if 1.2<t<2.3:
        u=seg(t,1.2,2.2)
        for i in range(34): a=-math.pi/2+(g.random()-.5)*2.0; v=300+900*g.random(); x=820+math.cos(a)*v*u; y=yl+math.sin(a)*v*u+900*u*u; splat(pg.K,x,y,(8+34*g.random()**2)*(1-u*.7),i,1.,6)
    return post(pg.render(),1.02,*shake(t,1.3,12,6))
# ---------------------------------------------------------------- the other one
_fr={}
def other(b):
    """a second animal, wearing its own colour because this paper is not its colour"""
    k=json.dumps(b,sort_keys=True)
    if k not in _fr: a={x:v for x,v in b.items() if x in BASE or x=='species'}; a.setdefault('fur',b.get('color')); _fr[k]=Animal(make_spec(a))
    return _fr[k]
def friend(b,t):
    pg=P(t,12); f=b.get('friend') or (FRIENDS[0] if FRIENDS else dict(species='gato',color='#6b6670')); F=other(f); size=float(f.get('size',1.)); bg(pg,b,300); sun(pg,960,300,170*eout(seg(t,.2,.7))); floor_(pg,40,W-40,GR,26); c0=lambda p,x:at(p,x,GR+4,470); c1=lambda p,x:at(p,x,GR+4,470*size,az=-.15)
    def reach(A,pz,s): A.rig(dict(pz,yaw=0)); return A.face_pt(A.at['nose'][0]+.03,0,0)[0]*s
    na,nb=960-reach(D,stand(),470),960+reach(F,stand(),470*size)
    if t<1.5: k=ease(t/1.5); a,q=walk(t*2.4),walk(t*2.2+.3); xa,xb=140+(na-160)*k,W-140-(W-nb-160)*k
    elif t<3.2: a=dict(stand(),neck=.55-.05*math.sin(t*14),head=-.05); q=dict(stand(),neck=.50+.05*math.sin(t*12),head=-.05); u=seg(t,1.5,2); xa,xb=na-20+20*u,nb+20-20*u
    elif t<5.0: h=abs(math.sin((t-3.2)*5.2)); a=dict(bow(),y=.18*h); q=dict(stand(),y=.18*abs(math.cos((t-3.2)*5.2)),mouth=.8,ear=.5*math.sin(t*12)); u=seg(t,3.2,3.5); xa,xb=na-70*u,nb+70*u
    else: k=ease(seg(t,5.,5.9)); a=lerp(stand(),sleep(),k); q=lerp(stand(),sleep(),ease(seg(t,5.2,6.1))); a['sq']=q['sq']=1+.012*math.sin(t*2.4); xa,xb=na-70+(960-reach(D,sleep(),420)-na+70)*k,nb+70+(960+reach(F,sleep(),420*size)-nb-70)*k
    q['yaw']=math.pi; F.draw(pg,c1(q,xb),q,harness=1); D.draw(pg,c0(a,xa),a); return post(pg.render(),1+.10*ease(seg(t,4.8,7)),0,-30*ease(seg(t,4.8,7)))
# ---------------------------------------------------------------- it had rhythm
def dance(b,t):
    pg=P(t,12); g=np.random.default_rng(3); bt=t*2*math.pi/.62; sun(pg,960,560,430+26*max(0,math.sin(bt)))
    for i in range(18):
        f=(t*.33+g.random())%1; a=g.random()*6.28; r=380+720*f; x,y=960+math.cos(a)*r,560+math.sin(a)*r*.6-120*f; s=.7+.7*g.random(); L=pg.K; poly(L,circ(x,y,20*s,16,0,0,1.25,.9)); stroke(L,[(x+22*s,y),(x+24*s,y-92*s)],7*s,'flat'); stroke(L,smooth([(x+23*s,y-92*s),(x+44*s,y-70*s),(x+52*s,y-40*s)],5),9*s,'in') if i%2 else None
    p=dict(stand(),y=.05*abs(math.sin(bt/2)),neck=1.05+.22*math.sin(bt),head=.10*math.sin(bt+.6),roll=.12*math.sin(bt/2),tilt=.30*math.sin(bt/2),ear=.7*math.sin(bt/2),mouth=.9*(math.sin(bt)>0)); 
    if int(t/2.48)%2: p['yaw']=-2*math.pi*ease(seg(t%2.48,.0,1.0)); p['hip']-=.05*math.sin(bt)
    floor_(pg,420,1500); D.draw(pg,at(p,930,GR+4,700),p); return post(pg.render(),1.02,0,6*math.sin(bt))
#           name       draws  length  step  music     where it goes if nobody says
BEATS=dict(llegada=(arrive,6.2,2,'tierno','primero'),juego=(play,6.4,1,'alegre','vida'),viaje=(trip,5.6,1,'alegre','vida'),espera=(wait,7.0,2,'tierno','vida'),travesura=(steal,5.8,2,'alegre','vida'),agua=(swim,5.8,1,'alegre','vida'),amigo=(friend,7.2,2,'tierno','vida'),baile=(dance,5.6,1,'alegre','vida'))
WHEN=dict(primero=('01',),pronto=('n1','02'),vida=('07',),mayor=('11','10','07'),final=('n3','14','07'))
MOOD={}; SLOT={}; TEXT={}
def install():
    """put the chosen beats, and whatever the project wrote itself, into the running order"""
    on=cfg.scenes(); order=list(on); have={x[0][:2] for x in SHOTS}
    for i,b in enumerate(cfg.STORY.get('beats',[])):
        k=plain(b.get('type','')); 
        if k not in BEATS: raise SystemExit(f"film.json: unknown beat '{k}'. Valid: {', '.join(BEATS)}. For anything else write it in scenes.py (see references/own-scenes.md).")
        fn,d,st,mood,wh=BEATS[k]; n=f'b{i+1}'
        if n not in have: SHOTS.append((f'{n}_{k}',d,st,(lambda f,b:lambda t:f(b,t))(fn,b)))
        MOOD[n]=b.get('mood',mood); SLOT[n]=plain(b.get('when',wh)); TEXT[n]=b.get('caption')
    own=os.path.join(cfg.PROJECT,'scenes.py')
    if os.path.exists(own):
        ns={}; exec(compile('from beats import *\n'+open(own,encoding='utf8').read(),own,'exec'),ns)
        for i,(name,d,st,fn,mood,wh,cap) in enumerate(ns.get('OWN',[])): n=f'x{i+1}'; SHOTS.append((f'{n}_{name}',d,st,fn)); MOOD[n]=mood; SLOT[n]=plain(wh); TEXT[n]=cap
    for n in MOOD:
        if n in order: continue
        a=next((x for x in WHEN.get(SLOT[n],WHEN['vida']) if x in order),'07'); j=order.index(a)+1
        while j<len(order) and order[j][0] in 'bx': j+=1
        order.insert(j,n)
    SHOTS[:]=sorted([x for x in SHOTS if x[0][:2] in order],key=lambda x:order.index(x[0][:2])); TEXT.update({k:v for k,v in cfg.CAPTIONS.items()})
OWN=[]
def scene(name,dur,when='vida',mood='tierno',step=2,caption=None):
    """decorator for <project>/scenes.py"""
    def w(f): OWN.append((name,dur,step,f,mood,when,caption)); return f
    return w
def draw(i,t):
    n,d,s,f=SHOTS[i]; ink.CTX[:]=[n[:2],t,d]; im=f(t); c=TEXT.get(n[:2]); return caption(im,c,t,d,3) if c else im

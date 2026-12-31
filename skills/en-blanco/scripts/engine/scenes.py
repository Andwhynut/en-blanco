from clouds import *; from clouds import _geo; import sys,os,json,time
from cfg import NAME,TITLE,DEDICATION,SHOUT,MOMENTS,PEOPLE,FRIENDS
D=Animal(); SP=D.sp; QUAD=SP['plan']=='quad'; FPS=24
SHOTS=[]
def shot(name,dur,step=2):
    def w(f): SHOTS.append((name,dur,step,f)); return f
    return w
def P(t,r=8): return Page(int(t*r)%4)
def post(im,zoom=1.,dx=0,dy=0,rot=0.,col=(243,237,224)):
    if zoom==1 and dx==0 and dy==0 and rot==0: return im
    M=cv2.getRotationMatrix2D((W/2,H/2),rot,zoom); M[:,2]+=[dx,dy]; return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def shake(t,t0,amp,dec=6): 
    d=t-t0
    if d<0: return 0,0
    a=amp*math.exp(-d*dec); g=np.random.default_rng(int(t*24)); return g.normal()*a,g.normal()*a
def ground(pg,y,seed=0,off=0,w=5,n=3):
    streaks(pg,y,y+10,n,seed,w,900,2600,off)
def dogpage(pg,cam,p,fade=0.,keep=0.,**k):
    """draw her on her own sheet, so her lines can leave before she does"""
    q=Page(pg.boil); m=D.draw(q,cam,p,**k); pg.knock(m)
    pg.take(q,1-keep,1-fade)
    return m
# ---------------------------------------------------------------- 1. a drop
C1=Cam((2.7,.78,1.75),(.10,.52,0),50,shift=(0,150))
def pup(t):
    p=dict(sit(),blink=1.,len=.33,neck=1.25,hip=.27); 
    if t>4.55: p['blink']=1-ease(seg(t,4.55,4.85))
    if 5.35<t<5.5: p['blink']=1.
    p['tilt']=.38*ease(seg(t,5.6,5.9))*(1-ease(seg(t,6.35,6.5))); p['turn']=.25*ease(seg(t,4.95,5.2))
    if t>6.4:
        a=seg(t,6.4,6.55)*(1-ease(seg(t,7.5,7.8))); f=2*math.pi*4.4*(t-6.4); p['roll']=.42*a*math.sin(f); p['tilt']=.65*a*math.sin(f-.9); p['ear']=1.5*a*math.sin(f-1.5); p['blink']=1. if t<7.6 else 0.; p['neck']=1.15-.2*a
    if t>7.7: p['mouth']=ease(seg(t,7.8,8.0))
    if 8.5<t<9.15: a=seg(t,8.5,8.62)*(1-ease(seg(t,8.9,9.15))); f=2*math.pi*4.6*(t-8.5); p['roll']+=.34*a*math.sin(f); p['tilt']+=.5*a*math.sin(f-.9); p['ear']+=1.3*a*math.sin(f-1.5)
    return p
def name_out(t):
    m=mask(); g=np.random.default_rng(29)
    for i in range(120): x,y,r=290+1340*g.random(),100+240*g.random(),30+70*g.random(); splat(m,x,y,r*eout(seg(t,8.62+.22*g.random(),9.0)),i,1.,6)
    return m if t<9.0 else m*0+1
def white_out(t):
    """what she shakes off: holes thrown through the ink"""
    m=mask(); g=np.random.default_rng(12)
    for i in range(230):
        t0=6.52+i/230*1.0; 
        a=g.random()*6.283; d=120+1250*g.random()**.75; r=26+150*g.random()**2; x0,y0=W/2,640
        if t<t0: g.integers(9); continue
        k=eout((t-t0)/.22); sd=int(g.integers(9)); splat(m,x0+math.cos(a)*d*k,y0+math.sin(a)*d*.72*k,r*(.35+.65*k)*1.25,i,1.,7,a)
    return np.clip(m,0,1)
@shot('01_drop',10.4)
def s1(t):
    pg=P(t)
    if t<.9: return pg.render()
    if t<1.42:
        k=ein(seg(t,.9,1.42),2); y=-60+k*(600+60); q=smooth([(960,y-120-160*k),(972,y-40),(984,y),(960,y+26),(936,y),(948,y-40)],8,True); poly(pg.K,q); return pg.render()
    R=1500*ein(seg(t,1.42,4.2),1.7)+70*eout(seg(t,1.42,1.6)); f=flood(pg,R,2,960,600,520)
    letters_=mask(); 
    pg.K=np.maximum(pg.K,f); splat(pg.K,960,600,95*eout(seg(t,1.42,1.62)),4,1.,16)
    if t>6.5:
        w=white_out(t); 
        L=mask(); centred(L,TITLE,960,120,196,4)
        if t>8.62: L*=1-np.clip(name_out(t),0,1)          # she shakes once more, and what is left is her name
        if t>8.95: centred(L,NAME,960,96,230,6,prog=(t-8.95)*max(15,strokes(clean(NAME))/.75),maxw=1560,space=1.0,fat=.20)
        pg.K*=1-w*(1-np.clip(L,0,1)); e=ease(seg(t,7.35,7.75)); pg.K=np.maximum(pg.K*(1-e),L*(1 if t>7.0 else 0))
        if 8.62<t<9.3:
            g=np.random.default_rng(31)
            for i in range(60): a_=g.random()*6.28; x0,y0=330+1260*g.random(),130+170*g.random(); k=eout(seg(t,8.62+.25*g.random(),9.25)); d=90+420*g.random(); splat(pg.K,x0+math.cos(a_)*d*k,y0+math.sin(a_)*d*.6*k,(4+20*g.random()**2)*(1-k)*(k>0),i,1.,3,a_)
    seen=cv2.dilate(np.maximum(f,0),np.ones((9,9))) if t<4.2 else 1.
    q=Page(pg.boil); D.draw(q,C1,pup(t),harness=0); m=(D.mask); pg.knock(m)
    pg.take(q,seen,seen)
    if t>6.45 and t<7.7:                     # loose drops, dark on the opened paper
        g=np.random.default_rng(int(t*12))
        for i in range(26): a=g.random()*6.28; d=200+700*g.random(); splat(pg.K,960+math.cos(a)*d,640+math.sin(a)*d*.7,5+22*g.random()**2,i,1.,4,a)
    return post(pg.render(),1,*shake(t,1.42,7))
# ---------------------------------------------------------------- 2. a hand
@shot('02_hand',5.8)
def s2(t):
    pg=P(t); cam=Cam((1.35,.74,2.6),(.42,.50,0),36); b=stand(); s=sit()
    p=lerp(s,dict(b,neck=.75,head=.05),ease(seg(t,.9,1.4))); p['turn']=0
    reach=ease(seg(t,1.3,1.8))*(1-ease(seg(t,2.9,3.2))); p['neck']-=.30*reach; p['x']=.10*reach+.02*math.sin(t*17)*reach; p['head']+=.10*reach
    pet=ease(seg(t,3.1,3.5))*(1-ease(seg(t,4.5,4.65))); p['neck']-=.12*pet; p['head']+=.10*pet; p['blink']=pet; p['ear']=.5*math.sin(t*9)*pet; p['y']=-.03*pet
    if t>4.6: p=lerp(p,bow(),eout(seg(t,4.6,4.9))); p['yaw']=.06*math.sin(t*26)
    if t>5.35: k=seg(t,5.35,5.8); g=gallop(.15+k*.4); g['x']=3.4*ein(k,1.6); g['y']+=.25*math.sin(k*3); p=g
    dry(pg.K,[(330,868),(760,874),(1130,866)],16,3,.7,kind='both'); D.draw(pg,cam,p,harness=ease(seg(t,3.4,3.5)))
    hx=2250-ease(seg(t,.35,1.2))*640; hy=560; a=math.pi-.05; c=.30
    if t>2.9: k=ease(seg(t,2.9,3.35)); hx-=k*265+18*math.sin(t*8)*pet; hy-=k*425; a=math.pi-.32*k; c=.30+.35*k
    if t>4.5: k=ein(seg(t,4.5,5.0),2); hx+=k*1100; hy-=k*300
    hand(pg,hx,hy,150,a,c,.5,-1,1400,7,pg.boil)
    if t>5.4: 
        for i in range(9): x=700-60*i*seg(t,5.4,5.8); splat(pg.K,520+i*40,862-10*(i%3),8+16*eout(seg(t,5.4,5.6)),i,1.,8,math.pi+.5)
    return pg.render()
# ---------------------------------------------------------------- 3. she draws the world
@shot('03_run',5.4,1)
def s3(t):
    pg=P(t); sp=1050.; st=3.4; k=ease(seg(t,.5,2.2)); X=sp*t; y0=850
    sky=mask(); sky[:]=1; pg.G=sky*.10*k
    if k>0: skyline(pg,X*.10,y0+4,.62,3,pg.G,.30*k,False,.1,.25+.75*eout(seg(t,.6,1.8))); skyline(pg,X*.28,y0+6,.95,8,pg.K,1.,True,.35,eout(seg(t,1.3,2.6)))
    if t>2.6: sun=circ(1420-t*40,330,185*eout(seg(t,2.6,3.0)),50,.02); o=mask(); poly(o,sun); pg.O=np.maximum(pg.O,o*(1-pg.K))
    ph0=t*st; xs=960
    for n in range(-1,int(ph0)+1):       # every landing leaves a drop; every drop becomes something
        tn=(n+.78)/st
        if tn>t or tn<0: continue
        x=xs+130-(t-tn)*sp; 
        if x<-700: continue
        g=np.random.default_rng(n+40); splat(pg.K,x,y0+6,30*eout((t-tn)/.10),n,1.,14,-math.pi/2)
        h=(330+360*g.random())*eout((t-tn)/.42,2.5)
        if h>30 and tn>.25: tree(pg,x,y0+8,h,n+5,1.1,pg.O if n%3 else pg.M if n%2 else pg.O,-3)
        for j in range(6): xx=x+g.normal()*120; hh=(14+34*g.random())*eout((t-tn)/.2); stroke(pg.K,[(xx,y0+8),(xx-4,y0-hh*.5),(xx-16,y0-hh)],5,'in',1.,j)
    poly(pg.K,[(0,y0+4),(W,y0+4),(W,y0+10+ (H-y0)*eout(seg(t,1.2,2.4))),(0,y0+10+(H-y0)*eout(seg(t,1.2,2.4)))]) if t>.15 else None
    if t>1.6: 
        m=mask(); g=np.random.default_rng(5)
        for i in range(22): yy=y0+30+200*g.random(); l=160+500*g.random(); x=(g.random()*3000-X*(1.+ (yy-y0)/150))%3400-700; q=np.stack([np.linspace(x,x+l,10),np.full(10,yy)],1); dry(m,q,5+7*g.random(),i,.7,bris=3)
        pg.knock(np.clip(m,0,1)*.9)
    streaks(pg,120,800,int(16*seg(t,1.0,2.0)),8,4,200,900,X*2.6)
    p=gallop(ph0); z=3.7-.5*ease(seg(t,2,5)); D.draw(pg,Cam((-.5+.9*ease(t/5.4),.62,z),(.12,.62*z/3.7,0),34),p)
    return post(pg.render(),1.03,0,5*math.sin(ph0*2*math.pi),.5*math.sin(t*1.7))
# ---------------------------------------------------------------- 4. straight at us
@shot('04_front',2.3,1)
def s4(t):
    pg=Page(int(t*12)%4); st=3.4; bark=t>1.25; kk=seg(t,0,1.25)
    if bark: d=1.62; p=dict(gallop(.40+.18*seg(t,1.25,1.5)),mouth=1.6); p['y']=.10; p['ear']=-1.2; D.rig(p,0.); hy=float(D.hc[1]); hh=D.hs; d=max(1.62,D.hc[0]+1.32*hh)
    else: d=5.2-3.3*kk; p=gallop(t*st)
    speed(pg,W/2,H*.50,330+140*bark,170,int(t*12),11+16*bark)
    D.draw(pg,Cam((d+.3,hy-.10 if bark else .45,.10*d),(.3,hy-.11*hh if bark else .44+.22*kk,0),44 if bark else 40,roll=.10*math.sin(t*5)),p,shade=(.2,.9,.3))
    if bark:
        k=eout(seg(t,1.25,1.42)); q=mask(); centred(q,SHOUT,880,735+150*(1-k),300*(.5+.5*k),2+int(t*12)%2,maxw=1300,fat=.187); 
        halo=cv2.dilate(q,np.ones((21,21))); pg.knock(halo); pg.M=np.maximum(pg.M,np.roll(q,(12,12),(0,1))); pg.K=np.maximum(pg.K,q)
    inv=1.25<=t<1.33 
    return post(pg.render(invert=inv),1.+.05*bark*math.exp(-(t-1.25)*8),*shake(t,1.25,26,5))
# ---------------------------------------------------------------- 5. all the seasons, breaking the frames
@shot('05_panels',5.0,1)
def s5(t):
    pg=P(t); sl=130; e=[(-200,W/3-18),(W/3+18,2*W/3-18),(2*W/3+18,W+200)]; T0=[0.,1.15,2.3]
    for i,(a,b) in enumerate(e):
        k=eout(seg(t,T0[i],T0[i]+.16)); 
        if k<=0: continue
        oy=(1-k)*(-1200 if i%2==0 else 1200); m=mask(); poly(m,np.array([(a+sl,26),(b+sl,26),(b-sl,H-26),(a-sl,H-26)],float).clip([26,0],[W-26,H])+[0,oy]); q=Page(pg.boil); g=np.random.default_rng(i)
        moment(q,MOMENTS[i],i,t)
        for n in('K','G','O','M','fine'): l=getattr(pg,n); l*=1-m; l+=getattr(q,n)*m
        outline(pg,m,11,i,-2,pg.K)
    xx=-2.35+4.7*(t/5.0)**1.0; jump=max(0,math.sin((t*1.3)%math.pi))
    p=gallop(t*3.3); p['x']=xx; p['y']+=.05+.24*max(0,math.sin(t*2.7)); D.draw(pg,Cam((0,.62,4.5),(0,.62,0),34),p)
    s_=[shake(t,a+.12,16,9) for a in T0]; return post(pg.render(),1.02,sum(a for a,_ in s_),sum(b for _,b in s_))
# ---------------------------------------------------------------- 6. over the city
@shot('06_leap',5.4,1)
def s6(t):
    pg=P(t); k=ease(seg(t,.55,4.9)); a=-.95+2.3*k; pg.K[:]=1; r=mask(); g=np.random.default_rng(3)
    for j in range(90): poly(r,circ((g.random()*2600-a*330)%2300-200,g.random()*760,1.5+4*g.random()**3,8))
    pg.knock(np.clip(r,0,1)); R=375+45*k; sx,sy=960-(a-.2)*95,470; m=mask(); poly(m,circ(sx,sy,R,90,.012,1)); pg.knock(m); pg.O=np.maximum(pg.O,m)
    c=mask(); g=np.random.default_rng(8)
    for j in range(7): y=sy-R*.4+g.random()*R*1.1; dry(c,[(sx-R*1.3+j*60-a*120,y),(sx-R*.2-a*120,y-8),(sx+R*.8*g.random()-a*120,y+3)],16+30*g.random(),j,.55,kind='both')
    pg.O*=1-np.clip(c,0,1)*.0; pg.K=np.maximum(pg.K,np.clip(c,0,1)*m)
    dy=140*math.sin(k*math.pi); skyline(pg,900+a*420,H+60+dy*.6,1.0,8,pg.K,1.,True,.2,.95); skyline(pg,300+a*900,H+190+dy,1.75,21,pg.K,1.,True,.15,.62)
    ph=.34+.36*k if t>.55 else .1+.24*seg(t,0,.55); p=gallop(ph); p['y']=.10+.42*math.sin(math.pi*min(1,seg(t,.25,5.4)*1.0)); p['ear']=-.6+.5*math.sin(t*2.3); p['head']=.10-.25*k; p['blink']=ease(seg(t,2.3,2.6))*(1-ease(seg(t,3.5,3.8))); p['mouth']=1.
    d=3.45-.55*math.sin(k*math.pi); D.draw(pg,Cam((.1+d*math.sin(a),.80-.25*k,d*math.cos(a)),(.12,.82+.22*math.sin(k*math.pi),0),37,roll=.16*math.sin(a*1.3)),p)
    m2=mask(); g=np.random.default_rng(int(t*24)); 
    return post(pg.render(),1.02)
# ---------------------------------------------------------------- 7. home is a person
@shot('07_arms',4.9,1)
def s7(t):
    if t>=1.62: pg=P(t); embrace(pg,t-1.62); return post(pg.render(),1.0+.05*seg(t,1.6,4.9),*shake(t,1.62,10,6))
    pg=P(t); pg.K[:]=1; k=seg(t,0,1.35); R=700+160*k+2600*ein(seg(t,1.30,1.9),2); m=mask(); poly(m,circ(960,520,R,90,.012,1)); pg.knock(m); pg.O=np.maximum(pg.O,m)
    if t<2.0: owner_open(pg,960,1240+0*k,560+50*k,.72+.16*eout(k))
    if t<1.42:
        z=3.0-4.3*k**.9; p=gallop(.36+.22*k); p['yaw']=math.pi/2-.25*(1-k); p['z']=z; p['x']=-.9*(1-k); p['y']=.1+.80*math.sin(k*2.62); D.draw(pg,Cam((0,1.25,6.6),(0,1.15,0),34),p)
    if t>=1.35:
        pg2=mask(); speed(pg,960,560,240,120,int(t*24),26,pg.K if t<1.6 else pg2)
        for i in range(14): splat(pg.K,960,560,10,i) if False else None
    if t>2.0: pg.K[:]=0; pg.fine[:]=0; pg.O[:]=1
    return post(pg.render(invert=1.36<=t<1.40),1,*shake(t,1.36,22,5))
# ---------------------------------------------------------------- 8. the bad years
def rain(pg,t,n,seed=1,w=3.): 
    g=np.random.default_rng(seed)
    for j in range(n): x=g.random()*2300-100; v=1700*(.7+.6*g.random()); y=(g.random()*1500+t*v)%1500-250; l=70+130*g.random(); stroke(pg.K,[(x,y),(x-l*.10,y+l*.5),(x-l*.2,y+l)],w*(.4+g.random()),'both',1.,j)
GY=960
@shot('08_sit',4.0)
def s8a(t):
    pg=P(t); k=seg(t,0,1.6); pg.G[:]=.30
    if k<1:                          # the colour drains out of the page
        g=np.random.default_rng(3); xs=np.linspace(-20,W+20,40); y=1300*ein(k,1.5)-120+np.interp(xs,np.linspace(-20,W+20,24),g.random(24))*520*k; yy_=smooth(np.stack([xs,y],1),6); m=mask(); poly(m,np.vstack([yy_,[(W+20,H+20),(-20,H+20)]])); pg.O=m; pg.G*=1-m
        for x,yy in zip(xs[::2],y[::2]): 
            if g.random()<.6: stroke(pg.O,[(x,yy-300*g.random()-20),(x+1,yy-10),(x+2,yy+14)],14,'in')
    rain(pg,t,int(90*seg(t,.8,2.4)),1,3.2); q=mask(); poly(q,[(0,GY),(W,GY-6),(W,H),(0,H)]); pg.knock(q); pg.wash(q,.42)
    c0=pg.O.copy(); owner_sit(pg,1290,GY+14,330+18*ease(t/4.6),1,math.sin(t*1.9),0); 
    dry(pg.K,[(820,GY+18),(1200,GY+22),(1700,GY+16)],30,3,.8,kind='both')
    return post(pg.render(),1+.05*ease(t/4.6),-20*ease(t/4.6))
SC=Cam((0,1.33,5.6),(0,1.33,0),34)      # storm camera
def xw(x): return (x-W/2)/(SC.k/5.6)
@shot('09_storm',9.6,1)
def s8b(t):
    pg=P(t,10); pg.G[:]=.30+.12*seg(t,2,5); T2=6.5; grow=ease(seg(t,1.4,6.2)); amp=ein(seg(t,6.2,6.55),1.6)
    rain(pg,t,110,1,3.2+2*grow); q=mask(); poly(q,[(0,GY),(W,GY-6),(W,H),(0,H)]); pg.knock(q); pg.wash(q,.42)
    if t<T2+.08: wave(pg,130+520*grow+620*amp,330+760*grow-120*amp,t,1,1,1.)
    hole=None
    if t>T2:
        k=seg(t,T2,T2+.22); R=455+26*math.sin((t-T2)*2.2)+90*math.exp(-(t-T2)*5); cx,cy=1090,760; f=cached('nh',lambda:fnoise((H,W),9,33,3)-.5); yy,xx=cached('xy',lambda:np.mgrid[0:H,0:W].astype(np.float32)); d=np.hypot((xx-cx)*.88,yy-cy)+f*70*math.sin(t*3+0)+f*60; hole=np.clip((R-d)/3,0,1); fl=np.clip((k*2600-xx)/40,0,1)
        pg.knock(fl); pg.K=np.maximum(pg.K,fl*(1-hole)); m=mask(); g=np.random.default_rng(4)
        for j in range(46):
            r=(R/.88)*(1.10+1.5*g.random()**1.4); a0=g.random()*6.28+t*2.6*(520/r)**1.3*math.exp(-(t-T2)*.28); l=.35+.9*g.random(); aa=np.linspace(a0,a0+l,26); dry(m,np.stack([cx+np.cos(aa)*r,cy+np.sin(aa)*r*.90],1),7+26*g.random()**2,j,.62,kind='both')
        pg.knock(np.clip(m,0,1)*fl*(1-hole)*.95)
    owner_sit(pg,1330,GY+14,330,1,math.sin(t*1.9),0)
    p=stand()
    if t<2.0: p=walk(t*2.0); p['x']=xw(330)+(xw(850)-xw(330))*t/2.0; p['neck']=.6
    elif t<3.0: p=dict(stand(),x=xw(850)); k=ease(seg(t,2.0,2.3))*(1-ease(seg(t,2.75,3.0))); p['neck']=.95+.25*k; p['head']=.12*k; p['turn']=0
    else:
        p=dict(stand(),x=xw(840)-.10*ease(seg(t,3,3.4))); p['yaw']=math.pi*ease(seg(t,3.0,3.35)); p['neck']=.72; p['ear']=.9+.25*math.sin(t*22); 
        for b in(4.1,4.75,5.35,5.85): 
            z=t-b
            if 0<=z<.34: q_=math.exp(-z*9); p['mouth']=1.5; p['x']-=.07*q_; p['neck']=.72+.22*q_; p['pitch']=.10*q_; rr=60+1500*z; hx,hy=560,690; stroke(pg.K,circ(hx,hy,rr,60,.03,int(t*24))[22:42],20*(1-z/.34),'both')
        if t>T2: p['pitch']=-.03; p['fl']=(.10,0); p['hl']=(-.12,0); p['blink']=1. if t<T2+1.2 else 0.; p['mouth']=0; p['y']=-.03
        if t>8.2: 
            k=ease(seg(t,8.2,8.7)); p['yaw']=math.pi*(1-k); p['neck']=.72-.45*ease(seg(t,8.8,9.3)); p['x']+=.62*ease(seg(t,8.5,9.2)); p['blink']=ease(seg(t,9.0,9.4)); p['ear']=.0
    D.draw(pg,SC,p,harness=1); 
    dry(pg.K,[(620,GY+18),(1200,GY+22),(1740,GY+16)],26,3,.8,kind='both')
    if t>T2 and t<T2+.5:
        g=np.random.default_rng(int(t*24)); 
        for i in range(16): splat(pg.K,g.random()*W,g.random()*H,10+36*g.random()**2,i,1.,8)
    im=pg.render(invert=T2+.04<=t<T2+.13); s1_=shake(t,T2,34,4.5); bz=sum(math.exp(-(t-b)*12)*.02 for b in(4.1,4.75,5.35,5.85) if t>=b)
    return post(im,1.05+bz+.16*ease(seg(t,7.2,9.6)),*(np.array(s1_)+[-150*ease(seg(t,7.2,9.6)),-110*ease(seg(t,7.2,9.6))]))
# ---------------------------------------------------------------- 9. the lines leave her
@shot('10_years',15.6)
def s9(t):
    pg=P(t); T1=10.8; a=ease(seg(t,.6,10.2))*.98; y0=850; kv=1-ease(seg(t,1.2,8.0)); v=900*kv+150; X=900*(min(t,8)-.0)-0
    # distance travelled (numeric, so it never jumps)
    ts=np.arange(0,min(t,T1),1/48); X=float(np.sum(900*(1-ease(np.clip((ts-1.2)/6.8,0,1)))+135))/48; ph=float(np.sum(3.2*(1-ease(np.clip((ts-1.2)/6.8,0,1)))+.95))/48
    fade=1-ease(seg(t,3.5,10.0)); gs=np.random.default_rng(9)
    if fade>0: g_=mask(); skyline(pg,X*.10,y0+4,.62,3,pg.G,.26*fade,False,.1,1.); skyline(pg,X*.25,y0+6,.8,8,pg.G,.70*fade,True,.35,.9*fade)
    for n in range(5):               # trees bare themselves, then are only trunks, then nothing
        x=700+n*760-X*.8
        if -500<x<W+500:
            life=1-n/7.; 
            if life>.12: tree(pg,x,y0+8,520+120*(n%2),n+5,.9*life+.15,pg.O if life>.55 else None,-1.5)
    ground(pg,y0+4,3,X,6 if t<6 else 4,5)
    g=np.random.default_rng(77)      # her curls, one by one
    for i in range(170):
        tb=.9+g.random()**.8*9.4; r=g.random(5); dt=t-tb
        if 0<dt<3.4:
            Xb=float(np.interp(tb,ts,np.cumsum(900*(1-ease(np.clip((ts-1.2)/6.8,0,1)))+135)/48)) if len(ts)>1 else 0; x=740+430*r[0]-(X-Xb)*.55-60*dt-40*math.sin(dt*2+r[1]*6); y=560+170*r[2]-70*dt+55*dt*dt*.55+26*math.sin(dt*3+r[3]*6); tuft(pg,x,y,r[4]*6+dt*3.4*(r[1]-.5)*2,r[3],1,i,5.5*(1-dt/3.6))
    run=1-ease(seg(t,3.0,4.6)); wb=ease(seg(t,6.5,9.5)); p=lerp(walk(ph*.9,a,wb),gallop(ph),run) if run>0 else walk(ph*.9,a,wb)
    if t>7: p['roll']+=.10*wb*math.sin(t*2.1); p['hip']-=.035*wb*(1+math.sin(t*3.3)); p['pitch']+=.03*wb*math.sin(t*2.1+1)
    if t>T1:                          # she falls. she gets up. she looks the other way.
        st=stand(1.); c=collapse(); tr=.008*math.sin(t*41)
        K=[(10.8,p),(11.15,c),(12.0,c),(12.7,dict(st,hip=.40,roll=.05)),(13.0,dict(c,hip=.24)),(13.45,c),(14.2,st),(15.6,st)]
        for (ta,A),(tb,B) in zip(K[:-1],K[1:]):
            if ta<=t<=tb: k=seg(t,ta,tb); p=lerp(A,B,ease(k) if tb not in(11.15,13.0) else ein(k,2))
        if 12<t<14.4: p['hip']+=tr*2; p['pitch']+=tr
        p['turn']=-1.05*ease(seg(t,14.35,14.9)); p['neck']+=.22*ease(seg(t,14.3,14.8)); p['blink']=1. if (15.15<t<15.3 or 11.1<t<11.4) else .35
        for tb in(11.12,12.98):
            if tb<t<tb+.4: 
                for i in range(7): q=(t-tb)/.4; x=700+(i-3)*46*(1+q); stroke(pg.K,[(x,y0+2),(x+(i-3)*6,y0-18*q-6)],6*(1-q),'both')
    D.draw(pg,Cam((-.1,.62,3.7),(.12,.62,0),34),p,age=a,harness=1-seg(t,4.2,4.4) if t<4.4 else 0,pink=ease(seg(t,5,10)))
    z=ease(seg(t,10.6,15)); return post(pg.render(),1+.16*z,20*z,-60*z)
# ---------------------------------------------------------------- 10. now it is my turn
@shot('11_hold',9.2)
def s10(t):
    pg=P(t); rise=ease(seg(t,0,3.0)); a=.95; pg.G[:]=.16
    br=math.sin(t*1.7); cam=Cam((3.0,.66,.35),(.1,.50,0),35,shift=(0,150)); tr=.006*math.sin(t*43)*(1-ease(seg(t,3.2,4.2)))
    # the same tide, coming back
    f=cached('tide',lambda:fnoise((H,W),8,51,3)-.5); xx=cached('xy',lambda:np.mgrid[0:H,0:W].astype(np.float32))[1]; e=np.minimum(xx,W-xx)+f*420; cl=ease(seg(t,3.0,4.6)); tide=np.clip((60+rise*560-e-cl*0)/4,0,1); pg.K=np.maximum(pg.K,tide)
    arms=ease(seg(t,2.4,3.6)); by=1250-arms*250
    if t>1.6:                         # owner arrives behind her, larger than the storm
        u=1500*(1-eout(seg(t,1.6,2.6))); b=br*5
        body=[(250,1200),(270,820),(400,560),(640,400+b),(745,300+b),(770,130+b),(960,20+b),(1150,130+b),(1175,300+b),(1280,400+b),(1520,560),(1650,820),(1670,1200)]
        robe(pg,np.array(body,float)+[0,u],None,3,True,2.0); hair(pg,960,175+b+u,165,1,0,True); c=mask(); poly(c,smooth(np.array([(735,318+b),(960,400+b),(1185,318+b),(1230,420+b),(1100,520+b),(960,560+b),(820,520+b),(690,420+b)],float)+[0,u],8,True)); pg.knock(c); pg.O=np.maximum(pg.O,c)
        for i in range(9): x=770+i*48; scratch(pg,np.array([(x,392+b+40*math.sin(i/8*3.14)),(x+(i-4)*3,455+b+48*math.sin(i/8*3.14)),(x+(i-4)*5,500+b+40*math.sin(i/8*3.14))])+[0,u],7,i)
        for sx in(-1,1): scratch(pg,np.array([(960+sx*330,540),(960+sx*430,760),(960+sx*420,1000)])+[0,u],16,5)
    p=dict(stand(a),neck=.62,head=.10,hip=.40,y=tr); p['blink']=.35+.65*ease(seg(t,3.9,4.6)); p['neck']-=.06*br*.3; p['roll']=.04*math.sin(t*2.3)*(1-arms); p['tilt']=.22*ease(seg(t,4.4,5.2)); p['y']+=.012*br+.05*arms
    D.draw(pg,cam,p,age=a,harness=0,pink=1,shade=(.2,.9,.3))
    if arms>0:                        # one arm around her, one hand on her head
        k=(1-arms); hand(pg,985+k*1150,905+k*160+br*5,165,math.pi+.10,.42,.45,-1,1300,8,pg.boil)
    if t>4.7:
        k=eout(seg(t,4.7,5.6)); s_=20*math.sin((t-5.6)*1.6)*seg(t,5.6,6); hand(pg,790+s_-(1-k)*560,170-(1-k)*420-abs(s_)*.2+br*4,150,.10+.02*s_/10,.42,.42,1,1100,8,pg.boil)
    z=ease(t/9.2); im=post(pg.render(),1+.12*z,0,-10*z)
    if t>8.2: im=(im*(1-ein(seg(t,8.2,9.1),1.5))+INK*ein(seg(t,8.2,9.1),1.5)).astype(np.uint8)
    return im
# ---------------------------------------------------------------- 11. the door
DC=Cam((0,1.35,6.4),(0,1.02,0),36)
def door(pg,o=1.,grow=0.):
    pg.K[:]=1; x=.56*o+grow*9; y=2.35+grow*6; q,_=DC([(-x,-grow*4,-2),(-x,y,-2),(x,y,-2),(x,-grow*4,-2)]); m=mask(); q=q+np.array([(0,0),(3,-2),(-2,2),(1,0)]); poly(m,q)
    f=mask(); fl,_=DC([(-x,0,-2),(x,0,-2),(x*2.6,0,4.2),(-x*2.6,0,4.2)]); g=np.random.default_rng(3)
    for i in range(34): u=(i+.5)/34; a=fl[0]*(1-u)+fl[1]*u; b=fl[3]*(1-u)+fl[2]*u; ln=np.linspace(0,1,24)[:,None]; dry(f,a+(b-a)*ln,(fl[1][0]-fl[0][0])/34*1.9,i,.62+.2*g.random(),kind='in',bris=5)
    pg.knock(np.clip(m+f*o,0,1)); return m
def path(t):
    """from the owner's feet to the door: walk, a stumble, walk, stop"""
    u=np.interp(t,[0,2.6,3.2,5.6,6.0],[0,.42,.46,.86,.86]); return u
def dp(t):
    u=path(t); a=np.array([-.62,2.35]); b=np.array([-.02,-1.75]); q=a*(1-u)+b*u; p=walk(t*1.25,.98,1.); st=1. if 2.55<t<3.2 or t>5.5 else 0.
    if st: s_=stand(.98); k=math.sin(seg(t,2.55,3.2)*math.pi) if t<3.3 else 0; s_['hip']-=.20*k; s_['pitch']=.10*k; p=s_
    p.update(x=q[0],z=q[1],yaw=1.30); p['hip']-=.02*math.sin(t*5); p['roll']+=.05*math.sin(t*2.6); return p
def owner_dark(pg,t):
    b=3*math.sin(t*1.8); sc=.80; A=lambda q:(np.array(q,float)+[0,b])*sc+[-20,216]
    body=A([(40,1300),(60,760),(120,560),(250,455),(300,380),(318,250),(420,160),(520,250),(540,380),(590,455),(715,560),(770,760),(790,1300)])
    m,_=robe(pg,body,None,3,True,1.5); (hx_,hy_),=A([(420,272)]); hm=Page(0); hair(hm,hx_,hy_,92,1,0,True); m=np.maximum(m,hm.K); q=mask(); outline(pg,cv2.erode(m,np.ones((9,9))),6.5,3+pg.boil,-.45,q); pg.knock(np.clip(q,0,1)*.96)
    c=mask(); poly(c,smooth(A([(296,398),(420,436),(545,398),(556,452),(420,492),(284,452)]),8,True)); pg.knock(c); pg.O=np.maximum(pg.O,c)
    for i in range(9): x=316+i*26; d=30*math.sin(i/8*math.pi); scratch(pg,A([(x,412+d),(x+(i-4)*1.5,434+d),(x+(i-4)*2.5,456+d)]),6,i)
    for q_,w in(([(560,575),(592,760),(585,1010)],8),([(270,575),(236,760),(246,1010)],8),([(420,520),(428,760),(420,1080)],6)): scratch(pg,A(q_),w,int(w))
@shot('12_door',6.4)
def s11(t):
    pg=P(t); door(pg,ease(seg(t,.3,1.7)))
    q=Page(pg.boil); D.draw(q,DC,dp(t),age=.98,harness=0,pink=.8,shade=(.0,.6,-.8)); m=D.mask; pg.knock(m)
    pg.take(q)
    owner_dark(pg,t); z=ease(t/6.4); return post(pg.render(),1+.10*z,-30*z,0)
@shot('13_look',5.6)
def s11b(t):
    pg=P(t); pg.K[:]=1; m=mask(); poly(m,[(1130,-20),(W+20,-20),(W+20,H+20),(1120,H+20)]); f=mask()
    for i in range(16): dry(f,[(1130,860+i*16),(700-i*20,900+i*17),(150-i*30,950+i*20)],22,i,.55,bris=5)
    pg.knock(np.clip(m+f,0,1)); k=ease(seg(t,.7,1.7))*(1-ease(seg(t,4.7,5.4))); p=dict(stand(.98),neck=.50+.25*k,head=.02+.06*k,turn=-2.02*k,yaw=0); p['tilt']=.16*ease(seg(t,2.6,3.2))*k; p['blink']=.25
    for a,b in((1.0,1.25),(2.9,3.5)): 
        if a<t<b: p['blink']=1.
    p['roll']=.02*math.sin(t*2.2); p['hip']+=.006*math.sin(t*37); p['y']=.006*math.sin(t*2); p['x']=.06*ein(seg(t,5.0,5.6),2)
    kz=ease(seg(t,1.3,4.4)); D.draw(pg,Cam((-1.25,.80,2.35),(.12+.26*kz,.46+.22*kz,0),31-12*kz),p,age=.98,harness=0,pink=1,shade=(.9,.5,.0),line=.82,cont=-.4); return pg.render()
@shot('14_through',7.4)
def s11c(t):
    pg=P(t); g_=ein(seg(t,4.3,6.6),2.6); door(pg,1.,g_); q=Page(pg.boil); k=ease(seg(t,.2,3.0)); p=walk(t*1.2,.98,.7); p.update(x=-.05+.05*k,z=-1.75-1.25*k,yaw=1.30+.27*k); 
    if t<3.4:
        D.draw(q,DC,p,age=.98,harness=0,pink=.8*(1-k),shade=(0,.6,-.8)); m=D.mask; inside=seg(k,.18,.80); gg=cached('nf',lambda:fnoise((H,W),60,71,2)); dis=np.clip((gg-.16-inside*1.0)/.06+0,0,1) if inside>0 else 1.
        pg.knock(m); 
        pg.take(q,dis,dis)
    if g_<.5: owner_dark(pg,t)
    else: owner_dark(pg,t); 
    if t>5.6: 
        e=ein(seg(t,5.6,6.7),1.5)
        for l in pg.layers(): l*=1-e
    return post(pg.render(),1.10+.0*t,-30,0)
# ---------------------------------------------------------------- 15. she is the page
PUFF_PX=[(735,948),(652,900),(612,815),(618,700),(660,590),(728,508),(820,456),(930,432),(1045,452),(1110,492),(1165,452),(1255,418),(1345,436),(1408,500),(1432,590),(1450,680),(1484,718),(1500,770),(1486,826),(1440,862),(1520,872),(1600,888),(1636,926),(1606,962),(1480,972),(1200,966),(900,962)]
PUFF_EAR=[(1150,540),(1092,630),(1064,742),(1078,842),(1138,890),(1200,856),(1226,752),(1212,640),(1192,556)]
def _own(what):
    """her own silhouette, asleep, turned once into weather"""
    def f():
        c=CAM15(1.); (ox,oy),z=c(np.array([.1,.0,0.])); U=c.k/z*.62
        if SP['skull']=='puff' and SP['ears']=='floppy' and SP['tail']=='stub': px=np.array(PUFF_PX if what=='body' else PUFF_EAR,float)-[40,0]
        else:                                       # anybody else is measured from its own sleeping shape
            A=Animal(SP); near='earr'; A.keep={near:None} if what=='ear' else {}; m=A.draw(Page(1),c,dict(sleep(),y=0.),age=.18,harness=0,sil=True); m=m if what=='body' else A.keep[near]
            if m is None or (what=='ear' and SP['ears'] not in('floppy','drop')): return None
            px=blob(m,9 if what=='body' else 3)
        return _geo(what,[((x-ox)/U,-(y-oy)/U) for x,y in px],None,8)
    return cached(what,f)
def CAM15(z,t=99.):
    d=.62*(2.95/.62)**z; look=np.array([-.02,.47,0])*(1-z)+np.array([.10,.30,0])*z; az=.10+.55*z
    return Cam((look[0]+d*math.sin(az)*z,look[1]+.10+.45*z,d*math.cos(az*z)),look,33,shift=(-40*z,62*z))
#      who    dog        x    y    size flip  arrives from  person   where on the dog   height  scarf  wave
SKY=[('ovillo',268,424,80,1,0,12.0,'sit',(-.2,.88),84,'M',0),('galgo',1690,250,70,-1,0,12.4,'sit',(-.15,.90),74,'O',0),('lobo',1560,520,92,-1,0,12.7,'pair',(-.35,.56),104,'M',0),('salchicha',345,205,70,1,0,13.0,'kid',(.1,.68),76,'M',0),('ovillo',575,330,40,1,0,13.2,'stand',(-.1,.88),52,'O',0),('galgo',1500,88,32,-1,0,13.6,'sit',(-.1,.90),42,'M',0),('lobo',166,728,96,1,0,13.4,'old',(-.35,.56),112,'M',0),('salchicha',1850,420,40,-1,0,13.9,'lie',(.1,.70),56,'M',0),
     ('sabueso',1762,1012,198,-1,560,14.6,'sit',(-.38,.94),180,'M',19.4),('salchicha',302,1044,214,1,-1000,15.4,'kid',(-.30,.66),228,'M',17.4)]
DOGS=('perro','labrador','pastor','husky','galgo','salchicha','carlino','chihuahua','lanudo','caniche')
def _cast():
    own=SP['species']; o=list(SKY); fam=own in DOGS; put=lambda i,k,**x:o.__setitem__(i,(k,)+o[i][1:])
    if not fam:
        for i,pose in((0,'stand'),(1,'gallop'),(4,'stand'),(6,'sit'),(8,'sit'),(9,'stand')): put(i,own+':'+pose)
        put(2,'gato:sit' if own!='gato' else 'lobo'); put(7,'conejo:stand' if own!='conejo' else 'gato:sleep')
    else: put(7,'gato:sit')
    for j,(f,i) in enumerate(zip(FRIENDS,(9,8,6,2,0,1,3))):   # the ones who really were there get the clouds you can see best
        k=ALIAS.get(_n(f.get('species','perro')),_n(f.get('species','perro'))); put(i,('friend',j,k,_n(f.get('pose','sit'))))
    return o
def _n(x): return plain(x)
def _shape(k):
    """who a cloud is: a hand-cut silhouette, or any animal the engine can draw"""
    if isinstance(k,tuple): k=k[2] if k[2] in SIL and k[2] in('husky','caniche') else f'{k[2]}:{k[3]}'
    if ':' not in k: return geo(k)
    def f():
        sp,ps=k.split(':'); A=Animal(SP if sp==SP['species'] else make_spec(dict(species=sp))); p=dict(stand=stand(),sit=sit(),sleep=sleep(),gallop=gallop(.55))[ps]; p=dict(p,y=0.); ct=ink.CTX[1]; ink.CTX[1]=.4; c=Cam((.12,.62,8.),(.12,.5,0),14); m=A.draw(Page(1),c,p,harness=0,sil=True); ink.CTX[1]=ct; (ox,oy),z=c(np.array([.1,0.,0.])); U=c.k/z*(.50 if ps!='sit' else .54); return _geo(k,[((x-ox)/U,-(y-oy)/U) for x,y in blob(m,7)],None,5)
    return cached(('shape',k),f)
def blob(m,soft):
    """the outline of a mask as a few round-cornered points"""
    b=cv2.GaussianBlur(cv2.morphologyEx((m>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((soft*2+1,)*2)).astype(np.float32),(0,0),soft); cs,_=cv2.findContours((b>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea)[:,0,:].astype(float); n=max(14,min(70,int(len(c)/26))); return c[np.linspace(0,len(c),n,endpoint=False).astype(int)]
CAST=None
def cast():
    global CAST
    if CAST is None: CAST=_cast()
    return CAST
@shot('15_paper',29.0)
def s12(t):
    pg=P(t,6); z=ease(seg(t,2.6,11.5)); br=math.sin(t*1.35); p=dict(sleep(),y=.0); p['arch']=.10+.012*br; p['sq']=1+.012*br; cam=CAM15(z)
    if 22.4<t<22.8: p['ear']=.8*math.sin((t-22.4)*20)
    # the sky soaks in from the margins, the way the first drop of ink did, and again it leaves her out
    k=seg(t,9.0,13.6); drift=max(0.,t-9.0)
    if k>0:
        f=cached('sk15',lambda:(fnoise((H,W),6,33,4,.55)-.5)); yy,xx=cached('xy',lambda:np.mgrid[0:H,0:W].astype(np.float32)); d=np.hypot((xx-W/2)*.80,yy-H*.52)+f*520; R=1130-1500*ease(k)
        sk=np.clip((d-R)/14,0,1); wet=np.exp(-((d-R-26)/26)**2)*(1-ease(seg(t,12.4,14.2))); pg.sky=sk; v=.50-.36*np.clip(yy/H*1.15,0,1)
        cl=cached('sk16',lambda:fnoise((H,W),5,71,3)); pg.G[:]=(v*(.80+.40*cl)+.16*wet)*sk
        sr=eout(seg(t,11.6,16.5)); 
        if sr>0: o=mask(); poly(o,circ(1235-3*drift,800-330*sr,205,80,.012,1)); o*=sk; pg.knock(o); pg.O=np.maximum(pg.O,o)
        wisps(pg,t,18,4,700,1070,10,ease(seg(t,12.2,14.5)))
    def one(c):
        dog,x,y,s,f_,fr,t0,who,(ux,uy),h,lay,wv=c; e=ease(seg(t,t0,t0+(1.6 if fr==0 else 4.6))); 
        if e<=0: return
        depth=s/190.; x=x+fr*(1-e)-f_*0+(-1 if fr<=0 else 1)*0-6.5*depth*(t-t0-4)*(1 if x>960 else -1)*.55; y=y+(26*(1-e) if fr==0 else 0)+4.5*depth*math.sin(t*.7+x*.01); 
        fd=FRIENDS[dog[1]] if isinstance(dog,tuple) else {}; kd=dog[2] if fd else dog; col=fd.get('color'); black=bool(col) and cfg.lum(col)<.30 and not cfg.DARK; hk=kd=='husky' and bool(fd); poo=kd=='caniche' and bool(fd)
        m_=cloud(pg,_shape(dog),x,y,s,t,f_,max(1.6,min(8.5,s*.036)),min(1,.42+s/170)*(e if fr==0 else 1),int(s),.16 if dog in('lobo','salchicha','sabueso') or hk or poo else 0.,dark=black)
        if hk: husky_marks(pg,m_,x,y,s,f_,t)
        elif black and poo: caniche_marks(pg,m_,x,y,s,f_,t)
        elif col and not black: ln_=pg.fine*m_; pg.paint(m_,cfg.rgb(col)); pg.fine=np.maximum(pg.fine,ln_)
        if fr==0 and e<.55: return
        w=ease(seg(t,wv,wv+.5))*(1-ease(seg(t,wv+2.6,wv+3.1))) if wv else 0.
        folk(pg,who,x+ux*s*f_,y-uy*s-h*.02,h*(1 if fr else ease(seg(e,.55,1.))),t,f_,lay,w,int(c[1])%7,3 if black or (col and cfg.lum(col)<.45) else 0)
    for c in cast():
        if c[5]==0: one(c)
    # her
    lines=ease(seg(t,1.6,4.0)); kc=ease(seg(t,10.2,13.4)); q=Page(pg.boil); m=D.draw(q,cam,p,age=.18,line=.62+.38*z,harness=0,shade=(-.3,.85,.35))
    if kc>0:
        (ox,oy),zz=cam(np.array([.1,.0,0.])); U=cam.k/zz*.62; u_=(U*(1+.006*br)); cloud(pg,_own('body'),ox,oy+3*br*kc,u_,t,1,9.5,kc,8,0.,.16,0.,1.)
    pg.knock(m if kc<1 else m*0); pg.W=np.maximum(pg.W,m); nose=D.nose_px if D.nose_px is not None else D.beak_px if D.beak_px is not None else mask(); nose=nose.copy()
    if kc>0: er=cached('ner',lambda:None); q.fine*=(1-.72*kc); q.fine*=1-kc*np.clip(1-cv2.erode(m,np.ones((3,3)),iterations=14),0,1)
    pg.take(q,lines*(1-.45*kc),lines); pg.take(q,np.maximum(nose,1e-3*0),0,('S',)) if lines>0 else None
    if kc>0: twe=.05*math.sin((t-22.4)*19)*(22.4<t<23.0); _own('ear') and cloud(pg,_own('ear'),ox,oy+3*br*kc-4,u_,t,1,8.,kc,4,0.,.10,twe,.7)
    if kc>0:                       # what is left of the dog: a sleeping eye, a pink nose
        D.rig(p,.18); e_=D.at['eye']; c=D.face_pt(*e_); (x,y),zz=cam(c); r=cam.k/zz*.040*D.k*D.sp['eye_size']; a=np.linspace(.15,np.pi-.15,12); stroke(pg.fine,np.stack([x+np.cos(a)*r*1.5,y+np.sin(a)*r*.62],1),r*.26,'both',kc,5)
        outline(pg,nose,4.5*kc,3,-2)
    # and the one who never got off
    C,R_=D.rig(p,.35)['body']; xa,xb=C[:,0].min(),C[:,0].max(); wx=xa-.05*D.k+(.80*(xb-xa)-.014)*min(t,8.2)/8.2; top=max(D.top(p,wx,.35),.05); (x,y),zz=cam(np.array([wx,top-.018+.030*kc,.05])); s=cam.k/zz*.088
    if t<8.4: owner_walk(pg,x,y,s,t*.95,1,3)
    else:
        gr=1+1.05*ease(seg(t,11,15)); h=Page(pg.boil); w=ease(seg(t,20.0,20.5))*(1-ease(seg(t,22.0,22.5))); arm_up(h,x+s*.1,y+s*.04,s*.62*gr,1,w,t,(.05,-1.02)); owner_sit(h,x+s*.1,y+s*.04,s*.62*gr,1,br,3); merge(pg,h,'O')
        for i,who in enumerate(PEOPLE[1:4]):          # the rest of the family, along the back
            e=ease(seg(t,12.6+.7*i,13.8+.7*i)); wx2=wx+(-.13,.12,-.25)[i]*D.k*(xb-xa)/.58
            if e>0: (x2,y2),_=cam(np.array([wx2,max(D.top(p,wx2,.35),.05)-.018+.030*kc,.05])); folk(pg,who.get('kind','sit'),x2,y2,s*1.05*gr*e,t,1 if i!=1 else -1,'M',ease(seg(t,20.3+.2*i,20.7+.2*i))*(1-ease(seg(t,22.0,22.5))),i+2)
    for c in cast():
        if c[5]!=0: one(c)
    if t>21.6:
        L=mask(); centred(L,DEDICATION,960,64,104,7,prog=(t-21.6)*max(9,strokes(clean(DEDICATION))/2.4),maxw=860,space=1.0,fat=.145); L=np.clip(L,0,1); pg.knock(L); pg.W=np.maximum(pg.W,L); pg.pure=L
        if cfg.DARK: pg.pure=None; pg.K=np.maximum(pg.K,L)          # on dark paper the words are light
    im=pg.render()
    if t>27.2:                    # everything goes back to being paper; the last thing to go is her nose
        e=ease(seg(t,27.2,28.2)); e2=ease(seg(t,28.3,28.85)); pp=(paper()*PAPER).clip(0,255); a=e*(1-np.clip(cv2.GaussianBlur((nose>.3).astype(np.float32),(0,0),2),0,1)[...,None]*(1-e2)); im=(im*(1-a)+pp*a).astype(np.uint8)
    return im
# ---------------------------------------------------------------- helpers for the new scenes
def cs(cam,x): return x
def side(p,xy,s,az=.15,el=.45,dist=6.,head=None,age=0.):
    """a camera that puts the floor under her (or her head) at a point of the page, s pixels per unit"""
    pos=(math.sin(az)*dist+p['x'],el+.3,math.cos(az)*dist); lk=(p['x'],.35,0); fov=2*math.degrees(math.atan(H/2/(s*dist)))
    c=Cam(pos,lk,fov)
    if head: D.rig(p,age); q,_=c(D.hc)
    else: q,_=c(np.array([p['x'],0,0]))
    return Cam(pos,lk,fov,shift=(xy[0]-q[0],xy[1]-q[1]))
# ---------------------------------------------------------------- 7b. trust: she lets go because someone is there
def embrace(pg,t):
    pg.K[:]=0; pg.fine[:]=0; pg.W[:]=0; pg.Hd[:]=0; pg.O[:]=1; k=eout(seg(t,0,.5)); r=mask(); g=np.random.default_rng(4); sw=math.sin(t*1.9)
    for i in range(26): a=i/26*6.283+t*.10; b=a+.06+.05*g.random(); poly(r,[(960+math.cos(a)*250,560+math.sin(a)*200),(960+math.cos(a)*1700,560+math.sin(a)*1700),(960+math.cos(b)*1700,560+math.sin(b)*1700)])
    pg.knock(r*.55); L=lambda q:(np.array(q,float)-[960,1080])@np.array([[math.cos(.02*sw),-math.sin(.02*sw)],[math.sin(.02*sw),math.cos(.02*sw)]])*(.94+.06*k)+[960,1080+30*(1-k)]
    p=dict(stand(),neck=.95,head=-.10,blink=ease(seg(t,.55,.9)),tilt=-.34*ease(seg(t,.3,.9))+.03*sw,ear=.35*math.sin(t*9)*(1-seg(t,.4,1.1)),mouth=.7*(1-seg(t,.5,.8))); hx,hy=L([(1205,372+8*sw)])[0]
    c=side(p,(hx,hy),760,az=1.32,el=.62,dist=4.,head=True); D.draw(pg,c,p,harness=0,shade=(.2,.9,.3))
    body=L([(300,1300),(330,960),(400,720),(560,560),(770,470),(800,380),(790,230),(860,110),(975,70),(1085,130),(1130,260),(1118,400),(1150,470),(1360,560),(1520,720),(1590,960),(1620,1300)]); robe(pg,body,None,5,True,2.2); (hx_,hy_),=L([(962,235)]); hair(pg,hx_,hy_,150,1,0,True)
    cc=mask(); poly(cc,smooth(L([(780,440),(870,500),(965,520),(1060,500),(1140,440),(1165,540),(1070,610),(960,630),(850,610),(755,540)]),8,True)); pg.knock(cc); pg.O=np.maximum(pg.O,cc)
    for i in range(10): x=795+i*37; d=60*math.sin(i/9*math.pi); scratch(pg,L([(x,456+d),(x+(i-4.5)*2,512+d),(x+(i-4.5)*4,556+d)]),7,i)
    scratch(pg,L([(620,640),(560,820),(560,1040)]),15,2); scratch(pg,L([(1330,660),(1400,830),(1395,1040)]),15,3); scratch(pg,L([(960,660),(972,860),(960,1060)]),9,4)
    for x,y in((1225,548),(1345,592)) if QUAD and not SP['shell'] else ():            # her two paws, over the shoulder
        q=L(circ(x,y+6*sw,56,40,.05,int(x),.92,1.15)); m=mask(); poly(m,q); pg.knock(m); pg.W=np.maximum(pg.W,m); [pg.paint(m,cfg.rgb(k_['color'])) for k_ in SP['marks'] if k_.get('on') in('feet','legs')]; outline(pg,m,9,3,-2)
        for j in(-1,1): stroke(pg.fine,L([(x+j*17,y+34+6*sw),(x+j*19,y+60+6*sw)]),7,'both')
# ---------------------------------------------------------------- 2b. the first night: she sleeps on a mountain that breathes
HILL=[(-1.62,.0),(-1.56,.15),(-1.30,.20),(-1.0,.25),(-.72,.37),(-.50,.50),(-.30,.52),(-.12,.41),(.05,.36),(.22,.43),(.42,.60),(.58,.64),(.72,.55),(.80,.50),(.88,.60),(1.03,.66),(1.18,.58),(1.26,.36),(1.20,.12),(1.12,.0)]
@shot('n1_nest',9.4)
def s2b(t):
    pg=P(t,6); br=math.sin(t*1.55); z=ease(seg(t,3.1,8.2)); s=1650*(650/1650)**z; wx=float(np.interp(ease(seg(t,.0,2.4)),[0,1],[-1.05,-.02])); cx=(wx*.85-.06)*(1-z)-.16*z; cy=.66*(1-z)+.50*z; A=lambda q:np.stack([W/2+(np.asarray(q,float)[...,0]-cx)*s,H*.60-(np.asarray(q,float)[...,1]-cy)*s],-1)
    pg.G[:]=.50; st=mask(); g=np.random.default_rng(6)
    for i in range(120): x,y=g.random()*1.15-.07,g.random()*.8; tw=.6+.4*math.sin(t*3+i*2.3); poly(st,circ(x*W-(cx+.5)*60,y*H,(1.4+4.6*g.random()**4)*tw,7))
    mo=A(np.array([.62,1.38])*[1,1]) if False else np.array([1450-130*z,250+40*z]); poly(st,circ(mo[0],mo[1],118,70,.012,1)); pg.knock(np.clip(st,0,1)); pg.W=np.maximum(pg.W,np.clip(st,0,1))
    gy=A(np.array([0.,0.]))[1]; gd=mask(); poly(gd,[(0,gy-3),(W,gy+4),(W,H+50),(0,H+50)]); pg.knock(gd); pg.wash(gd,.78,2.)
    hill=np.array(HILL); up=np.exp(-((hill[:,0]-.25)/.5)**2)*.018*br; hill[:,1]+=up*(hill[:,1]>.05); hx=smooth(hill,12)
    top=lambda x:float(np.interp(x,hx[:,0][np.argsort(hx[:,0])],hx[:,1][np.argsort(hx[:,0])]))
    sl=math.atan2(top(wx+.10)-top(wx-.10),.20); p=dict(walk(t*2.1),neck=.9,head=.05)
    if t>2.3:
        c=stand(); tn=ease(seg(t,2.45,3.45)); p=dict(walk((t-2.3)*1.9),yaw=-2*math.pi*tn,neck=.55); slp=dict(sleep(),head=.10); 
        if t>3.5: k=ease(seg(t,3.5,4.3)); p=lerp(dict(stand(),neck=.55),slp,k)
        if t>4.3: p['blink']=1.; p['sq']=1+.012*math.sin(t*2.6)
        elif t>3.5: p['blink']=seg(t,3.5,4.2)
    p['pitch']=p.get('pitch',0)+sl*(1-seg(t,2.2,2.6))+.04*seg(t,3.5,4.3); xy=A(np.array([wx,top(wx)-.012-.022*seg(t,3.4,4.2)])); robe(pg,A(hill),None,7,True,s/520)
    poly_=lambda q,l:(poly(l,smooth(A(q),8,True)),l)[1]
    c=poly_([(.69,.575+up[11]),(.78,.515),(.875,.59),(.925,.40),(.915,.20),(.80,.165),(.775,.36)],mask()); pg.knock(c); pg.O=np.maximum(pg.O,c)
    for i in range(8): f=i/7; y=.50-.29*f; bx=.05*math.sin(f*3.1); scratch(pg,A([(.755+.045*f+bx*.35,y),(.83+.03*f+bx*.5,y+.012),(.885+.02*f+bx*.7,y+.03)]),s*.007,i)
    for q,w in(([(-.42,.42),(-.62,.26),(-1.02,.12)],.014),([(-.30,.30),(-.70,.13),(-1.3,.07)],.012),([(.62,.47),(.50,.30),(.56,.12)],.013),([(.05,.24),(-.12,.18),(-.2,.05)],.010)): scratch(pg,A(q),s*w,3)
    D.draw(pg,side(p,xy,s*.40,az=.10,el=.5),p,harness=0,shade=(-.2,.9,.3))
    if t>5.0:                         # the mountain has a hand
        k=ease(seg(t,5.0,6.4)); an=-1.25*(1-k)+.02*br; Q=np.array([.60,.47]); Rr_=np.array([[math.cos(an),-math.sin(an)],[math.sin(an),math.cos(an)]]); U_=lambda q:A((np.array(q,float)-Q)@Rr_.T+Q+[0,.008*br])
        ar=mask(); poly(ar,smooth(U_([(.66,.42),(.68,.58),(.56,.625),(.42,.622),(.315,.612),(.305,.500),(.42,.490),(.54,.44)]),8,True)); pg.knock(ar); pg.K=np.maximum(pg.K,ar)
        hd=mask(); poly(hd,smooth(U_([(.30,.590),(.235,.600),(.165,.580),(.115,.530),(.095,.470),(.120,.452),(.155,.490),(.185,.505),(.200,.470),(.222,.468),(.232,.510),(.30,.520)]),8,True)); pg.knock(hd); pg.Hd=np.maximum(pg.Hd,hd); outline(pg,hd,max(3,s*.0068),2+pg.boil,-2)
        for q in([(.205,.578),(.160,.545),(.128,.490)],[(.225,.555),(.190,.530),(.165,.505)]): stroke(pg.fine,smooth(U_(q),6),max(2,s*.0045),'in')
        cu=mask(); poly(cu,U_([(.292,.606),(.326,.614),(.322,.500),(.290,.508)])); pg.knock(cu); pg.O=np.maximum(pg.O,cu)
    im=post(pg.render(),1.0)
    if t>8.9: e=ein(seg(t,8.9,9.35),1.4); im=(im*(1-e)+PAPER*e).astype(np.uint8)
    return im
# ---------------------------------------------------------------- 11b. now my legs are yours
def runner(pg,x,gy,h,ph,run,t,dogf):
    """The owner runs. ph in steps/2 (one cycle = two steps)."""
    L1,L2=.235*h,.245*h; legs=[]
    for o in(.5,0.):
        f=2*math.pi*(ph+o); th=.18+.78*math.sin(f)*run; kn=.16+1.35*max(0,math.cos(f+.35))**1.2*run; hip=np.array([.0,0.]); k=hip+[math.sin(th)*L1,math.cos(th)*L1]; a=th-kn; ft=k+[math.sin(a)*L2,math.cos(a)*L2]; to=ft+np.array([math.cos(a*.7),-math.sin(a*.7)*.8])*.085*h; legs.append((hip,k,ft,to))
    low=max(l[2][1] for l in legs); fl=.055*h*run*max(0,math.cos(4*math.pi*ph+.5)); hy=gy-low-fl-.02*h; le=.20*run; R=np.array([[math.cos(le),math.sin(le)],[-math.sin(le),math.cos(le)]])
    A=lambda q:(np.asarray(q,float)*[h,-h])@R.T*[1,1]+[x,hy]
    lg=lambda l:(stroke(pg.K,smooth(np.array([l[0],l[1],l[2]])+[x,hy],8),h*.098,'flat',1.,1,.05),stroke(pg.K,np.array([l[2]-[h*.01,0],(l[2]+l[3])/2,l[3]])+[x,hy],h*.062,'flat',1.,2))
    w1,w2=.03*math.sin(t*13),.035*math.sin(t*13-1.1); lg(legs[0])
    arm=lambda pts,w:(stroke(pg.K,smooth(A(pts),8),h*w,'flat',1.,3,.05))
    hold=A([(.33,.185)])[0]+[0,6*math.sin(4*math.pi*ph)]
    arm([(.08,.34),(.16,.16),(.37,.17)],.10)
    dogf(hold)
    lg(legs[1]); body=[(.09,-.07),(.13,.03),(.15,.16),(.20,.31),(.19,.40),(.27,.46),(.275,.54),(.20,.605),(.10,.60),(.045,.50),(.03,.43),(-.07,.32),(-.12,.14),(-.22-.08*run,.0+w1),(-.32*run-.10,-.07+w2),(-.20,-.10+w1),(-.03,-.10)]
    robe(pg,A(body),None,int(t*12)%3,True,h/420); (hx_,hy_),=A([(.175,.515)]); hair(pg,hx_,hy_,h*.085)
    c=mask(); poly(c,smooth(A([(.04,.43),(.12,.40),(.22,.42),(.225,.355),(.12,.335),(.02,.375)]),6,True)); pg.knock(c); pg.O=np.maximum(pg.O,c)
    m=mask(); arm([(.05,.33),(.055,.13),(.20,.095),(.40,.135)],.105); q=A([(.05,.33),(.055,.13),(.20,.095),(.40,.135)]); e=smooth(q,10)
    stroke(m,e[4:-3]+[0,-h*.043],h*.010,'both',1.,4); stroke(m,e[8:-2]+[0,h*.046],h*.007,'both',1.,5); pg.knock(np.clip(m,0,1)*.95)
    cu=mask(); stroke(cu,A([(.385,.133),(.42,.143)]),h*.105,'flat'); pg.knock(cu); pg.O=np.maximum(pg.O,cu); hd=mask(); poly(hd,smooth(A([(.42,.095),(.50,.10),(.56,.15),(.555,.19),(.50,.185),(.47,.20),(.42,.19)]),6,True)); pg.knock(hd); [stroke(pg.fine,A([(.555-.006*j,.172-.022*j),(.50,.166-.020*j)]),h*.006,'in') for j in range(3)]; pg.Hd=np.maximum(pg.Hd,hd); outline(pg,hd,h*.008,2,-2)
    return hy
@shot('n2_carry',10.6,1)
def s11x(t):
    pg=Page(int(t*12)%4); gy=930; slow=lambda u:1-.62*ease(seg(u,5.0,5.5))*(1-ease(seg(u,7.0,7.5))); ts=np.arange(0,t+1e-6,1/96); rt=float(sum(slow(u)*(.35+.65*ease(seg(u,0,1.2))) for u in ts)/96); X=1180*rt; ph=rt*1.47; young=ease(seg(t,1.4,5.2))*(1-ease(seg(t,8.2,9.6))); k=ease(seg(t,.4,2.4))
    pg.G[:]=.16*(1-k)+.05*k
    if k>0: skyline(pg,X*.08,gy+4,.62,3,pg.G,.16*(1-k)+.17*k,False,.1,.9); skyline(pg,X*.24,gy+6,.95,8,pg.G,.16*(1-k)+.40*k,k>.5,.45,.80*eout(seg(t,.8,2.6)))
    sr=eout(seg(t,2.2,4.2))
    if sr>0: o=mask(); poly(o,circ(1330,640-300*sr,215,60,.02,1)); pg.knock(o*(pg.G<.2)); pg.O=np.maximum(pg.O,o*(pg.G<.2))
    xs=760; ns=int(rt*2.94)+1            # every step of theirs plants what hers used to
    tab=np.cumsum([slow(u)*(.35+.65*ease(seg(u,0,1.2)))/96 for u in ts])
    for n in range(0,ns):
        rn=(n+.35)/2.94
        if rn>rt: continue
        tn=float(np.interp(rn,tab,ts)); x=xs+40-(rt-rn)*1180
        if x<-700: continue
        g=np.random.default_rng(n+140); splat(pg.K,x,gy+6,30*eout((t-tn)/.10),n,1.,14,-math.pi/2); h=(360+380*g.random())*eout((t-tn)/.5,2.5)
        if h>30: tree(pg,x,gy+8,h,n+5,1.1,pg.O if n%3 else pg.M,-3)
        for j in range(8): xx=x+g.normal()*130; hh=(16+44*g.random())*eout((t-tn)/.2); stroke(pg.K,[(xx,gy+8),(xx-4,gy-hh*.5),(xx-16,gy-hh)],5,'in',1.,j); (poly(pg.M if j%2 else pg.O,circ(xx-16,gy-hh,7+6*g.random(),9,.2,j)) if j%2==0 or n%2 else None)
    poly(pg.K,[(0,gy+4),(W,gy+4),(W,H),(0,H)]); m=mask(); g=np.random.default_rng(5)
    for i in range(16): yy=gy+26+120*g.random(); l=160+500*g.random(); x=(g.random()*3000-X*(1.+(yy-gy)/150))%3400-700; q=np.stack([np.linspace(x,x+l,10),np.full(10,yy)],1); dry(m,q,5+7*g.random(),i,.7,bris=3)
    pg.knock(np.clip(m,0,1)*.9); streaks(pg,90,560,int(16*k),int(t*12),5,300,1300,X*1.5)
    act=ease(seg(t,1.7,3.6))*(1-ease(seg(t,8.0,9.2))); a=.98*(1-.80*young)
    def dogf(hold):
        b=dict(stand(.98),fl=(.24,.22),fr=(.18,.16),hl=(-.12,.10),hr=(-.05,.05),neck=.62,head=.02); gl=dict(gallop(rt*3.0),y=0.); p=lerp(b,gl,.92*act); p['y']=0; p['neck']=.55+.45*k; p['head']=.12*act; p['ear']=-(.95+.35*math.sin(t*17))*k; p['mouth']=1.*ease(seg(t,2.0,2.8))*(1-ease(seg(t,8.6,9.4))); p['blink']=.3*(1-k)+.95*ease(seg(t,5.3,5.8))*(1-ease(seg(t,6.8,7.2))); p['pitch']=.10; p['fl']=(p['fl'][0],max(.12,p['fl'][1])); p['fr']=(p['fr'][0],max(.08,p['fr'][1])); p['hl']=(p['hl'][0],max(.10,p['hl'][1])); p['hr']=(p['hr'][0],max(.06,p['hr'][1]))
        D.draw(pg,side(p,(hold[0]+36,hold[1]+.34*300),300,az=.22,el=.55),p,age=a,harness=0,pink=1-young,hair=1.)
    runner(pg,xs,gy,790,ph,1.,t,dogf)
    g=np.random.default_rng(78)      # the curls come back
    for i in range(130):
        ta=1.8+3.6*g.random(); r=g.random(5); d=ta-t
        if 0<d<1.5: q=d/1.5; x=1040+160*r[0]+q*1150; y=470+130*r[1]+math.sin(q*5+r[2]*6)*110*q-q*170*(r[3]-.3); tuft(pg,x,y,r[4]*6+t*5,r[3],1,i,6)
    if t>8.7:                         # and the dark comes up to meet them
        f=cached('tide2',lambda:fnoise((H,W),8,57,3)-.5); xx=cached('xy',lambda:np.mgrid[0:H,0:W].astype(np.float32))[1]; e=ein(seg(t,8.7,10.3),1.4); d=np.clip(((xx+f*520)-(W+300-2700*e))/4,0,1); pg.knock(d); pg.K=np.maximum(pg.K,d)
    z=ease(seg(t,4.8,5.8))*(1-ease(seg(t,7.0,7.8))); return post(pg.render(),1+.28*z,-30*z,205*z)
# ---------------------------------------------------------------- 14b. every white thing is her
@shot('n3_white',11.0,2)
def s14b(t):
    pg=P(t); sl=130; e=[(-200,W/3-18),(W/3+18,2*W/3-18),(2*W/3+18,W+200)]; T0=[.25,1.55,2.85]; tq=t*.55; cam=Cam((0,.62,4.5),(0,.62,0),34,shift=(0,97)); PX=392.
    ox=float(np.interp(t,[0,6.6,7.6,11],[-160,1370,1450,2060])); oph=ox/205.; ow=Page(pg.boil); owner_walk(ow,ox,884,520,oph,1,3); rain0=mask()
    for i,(a,b) in enumerate(e):
        k=eout(seg(t,T0[i],T0[i]+.55)); 
        if k<=0: continue
        oy=(1-k)*(-1200 if i%2==0 else 1200); m=mask(); poly(m,np.array([(a+sl,26),(b+sl,26),(b-sl,H-26),(a-sl,H-26)],float).clip([26,0],[W-26,H])+[0,oy]); q=Page(pg.boil); g=np.random.default_rng(i)
        dk=moment(q,MOMENTS[i],i,tq)
        for n in('K','G','O','M','fine','W'): l=getattr(pg,n); l*=1-m; l+=getattr(q,n)*m
        if dk: rain0=np.maximum(rain0,m)
        outline(pg,m,11,i,-2,pg.K)
    om=np.clip(ow.K+ow.O,0,1); im_=pg.K.copy(); 
    for n in('K','O'): l=getattr(pg,n); l*=1-om; l+=getattr(ow,n)*om
    pg.G*=1-om; pg.W*=1-om; pg.fine*=1-om
    if t>.25: ln=mask(); outline(pg,om,6,3+pg.boil,-.5,ln); pg.knock(np.clip(ln,0,1)*np.clip(im_*1.,0,1)*rain0)
    # her: no line, no colour, only the place where the ink is not
    X=lambda px:(px-W/2)/PX
    if 2.6<t:
        if t<4.9: px=float(np.interp(t,[2.6,4.7,4.9],[-330,1560,1640])); p=gallop(t*2.9); p['y']+=.10*max(0,math.sin(t*2.7))
        elif t<7.9:
            px=1640; k=ease(seg(t,4.9,5.3))*(1-ease(seg(t,7.5,7.9))); p=stand(); p['yaw']=math.pi*k; bw=ease(seg(t,5.5,5.8))*(1-ease(seg(t,6.5,6.7))); p=lerp(p,dict(bow(),yaw=math.pi*k),bw); p['y']=.16*abs(math.sin((t-6.7)*5.2)) if 6.7<t<7.3 else 0; p['ear']=.5*math.sin(t*9); p['neck']+=.15*(1-bw)
        else: px=1640+(t-7.9)*235; p=walk((t-7.9)*1.7); p['neck']=.9; p['turn']=0
        p['x']=X(px); m=D.draw(pg,cam,p,harness=0,sil=True); pg.knock(m); pg.W=np.maximum(pg.W,m)
    im=pg.render(); e=ein(seg(t,10.1,10.95),1.3)
    return (im*(1-e)+(paper()*PAPER).clip(0,255)*e).astype(np.uint8) if e>0 else im
def _m(q): m=mask(); poly(m,q); return m

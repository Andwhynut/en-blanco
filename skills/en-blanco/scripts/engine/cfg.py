"""Reads the project's film.json once and turns it into plain values the drawing code can use."""
import json, os, colorsys
import numpy as np
PROJECT=os.environ.get('EB_PROJECT','.')
def _load():
    p=os.path.join(PROJECT,'film.json')
    return json.load(open(p,encoding='utf8')) if os.path.exists(p) else {}
C=_load()
def rgb(x):
    """'#d08a4c' or [208,138,76] -> float triple"""
    if isinstance(x,str): x=x.lstrip('#'); x=[int(x[i:i+2],16) for i in(0,2,4)]
    return np.array(x,np.float32)
def lum(c): return float(np.dot(rgb(c),[.299,.587,.114])/255)
def dist(a,b): a,b=rgb(a),rgb(b); m=(a[0]+b[0])/2; d=a-b; return float(((2+m/256)*d[0]**2+4*d[1]**2+(2+(255-m)/256)*d[2]**2)**.5)
_col=C.get('colors',{})
PAPER=rgb(_col.get('paper','#f3ede0')); DARK=lum(PAPER)<.34
def _ink():
    if DARK: return rgb('#f3ede0')
    h,l,s=colorsys.rgb_to_hls(*(PAPER/255)); r=colorsys.hls_to_rgb(h,.075,min(.30,s*.45)) if s>.25 and lum(PAPER)<.86 else (19/255,17/255,22/255); return np.array(r,np.float32)*255
INK=rgb(_col['ink']) if _col.get('ink') else _ink()
def _pick(cands,away,least=0): return max(cands,key=lambda c:min(dist(c,a) for a in away))
_A=['#ec541c','#ffc62e','#0f8f95','#c8102e','#2a55c8']
def _first(cands,away,least):    # the warmest one that can still be told apart
    return next((rgb(c) for c in cands if min(dist(c,a) for a in away)>least),None)
def _acc():                    # orange unless the animal is already near it
    c=_first(['#ec541c'],[PAPER],250)
    if c is None: c=_first(['#c8102e','#ffc62e','#0f8f95','#2a55c8'],[PAPER,INK],215)
    return c if c is not None else rgb(_pick(_A,[PAPER,INK]))
ACCENT=rgb(_col['accent']) if _col.get('accent') else _acc()
def _acc2():
    if dist('#e22670',PAPER)>250 and dist('#e22670',ACCENT)>110: return rgb('#e22670')
    return rgb(_pick(_A+['#e22670'],[PAPER,INK,ACCENT]))
ACCENT2=rgb(_col['accent2']) if _col.get('accent2') else _acc2()
WHITE=rgb('#fbf8f0')
NAME=str(C.get('name','AMIGO')).upper()
TITLE=str(C.get('title','EN BLANCO')).upper()
DEDICATION=str(C.get('dedication') or 'PARA '+NAME).upper()
SHOUT=str(C.get('shout','GUAU!')).upper()
STORY=C.get('story',{}); PLACE=STORY.get('place','ciudad'); MOMENTS=(list(STORY.get('moments',[]))+['lluvia','otoño','nieve'])[:3] if STORY.get('moments') else ['lluvia','otoño','nieve']
PEOPLE=C.get('people') or [{}]
FRIENDS=C.get('friends',[]); CAPTIONS=C.get('captions',{})
GROUPS=dict(noche=['n1'],tormenta=['08','09'],anos=['10'],abrazo=['11'],llevar=['n2'],puerta=['12','13','14'],huella=['n3'])
CORE=['01','02','03','04','05','06','07','15']
ORDER='01 02 n1 03 04 05 06 07 08 09 10 11 n2 12 13 14 n3 15'.split()
def scenes():
    if STORY.get('scenes'): g=STORY['scenes']
    else: g={'gone':list(GROUPS),'old':['noche','tormenta','anos','abrazo','llevar'],'young':['noche','tormenta']}[STORY.get('now','old')]
    on=set(CORE)|{s for k in g for s in GROUPS[k.replace('ñ','n')]}; return [s for s in ORDER if s in on]

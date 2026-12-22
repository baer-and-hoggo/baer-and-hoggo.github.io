"""Cut the farmer and the animals out of their studio picture, for the website's grass scenes.

    python tools/art/lineup.py [path to aVoxelFarm]

Writes assets/farmion/lineup.webp and lineup-s.webp. The pale floor goes, the soft shadows stay. The numbers fit this one
picture: a new one needs the boxes, the seed points and the traced outlines checked by eye.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
def joined(area, seed):
    """The parts of `area` that hold a seed point."""
    lab, n = nd.label(area); hit = np.zeros(n + 1, bool); hit[np.unique(lab[seed & area])] = True; hit[0] = False
    return hit[lab]


def filled(shape):
    """`shape` with its holes closed: everything that is not joined to the picture's border from outside."""
    rim = np.zeros_like(shape); rim[[0, -1]] = True; rim[:, [0, -1]] = True
    return ~joined(~shape, rim)


ROOT = Path(__file__).resolve().parents[2]
GAME = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / 'aVoxelFarm'
im=Image.open(GAME / 'Tools/devlog/media/2026-12-22--the-farmer-with-a-few-of-the-new-animals-in-the-studio.png').convert('RGB')
a=np.asarray(im).astype(float); H,W,_=a.shape
yy,xx=np.mgrid[0:H,0:W]; u,v=xx/W*2-1,yy/H*2-1
grad=nd.gaussian_gradient_magnitude(a.mean(-1),2.0); calm=nd.binary_erosion(grad<.55,iterations=6)
lab,n=nd.label(calm); edge=lab[30,W//2]; bg=lab==edge   # the calm area joined to the top edge
B=np.stack([u**i*v**j for i in range(6) for j in range(6-i)],-1); m=bg&((xx+yy)%7==0)
fit=np.stack([B@np.linalg.lstsq(B[m],a[...,c][m],rcond=None)[0] for c in range(3)],-1)
d=a-fit; lum=d.mean(-1); chroma=np.abs(d-lum[...,None]).sum(-1)
hard=(chroma>8)|(lum>5)|(lum<-40)|(grad>5.5)
hard=nd.binary_closing(hard,iterations=3); hard=filled(hard); hard=nd.binary_opening(hard,iterations=2)
lab,n=nd.label(hard); size=nd.sum(hard,lab,range(1,n+1)); keep=np.isin(lab,[i+1 for i,s in enumerate(size) if s>700]); 
r=a/np.maximum(fit,1); rm=r.mean(-1); even=np.abs(r-rm[...,None]).max(-1)
soft=nd.gaussian_gradient_magnitude(a.mean(-1),1.2)
floor=(even<.05)&(rm>.55)&(rm<1.07)&(soft<3.2)&((yy>.5*H)|((xx>1735)&(xx<1840)&(yy>.44*H)))
cat=(xx>1236)&(xx<1402)&(yy>860)&(yy<1046)&~((xx>1352)&(yy>908)); floor&=~cat
flat=nd.binary_opening((np.abs(d).max(-1)<3.5)&(soft<1.0)&(yy>.55*H)&(~((xx<.2*W)&(yy<.62*H))),iterations=4)
seed=(~keep)|flat
for x,y in [(1377,948),(1384,970),(1953,1046),(1536,902),(1957,1051),(1775,630)]: seed[y-6:y+7,x-4:x+5]=True
ground=joined(floor,seed)
ground=nd.binary_dilation(ground,iterations=2)&(even<.09)&(yy>.44*H)&~cat
keep=keep&~ground
keep=nd.binary_opening(keep,iterations=2); lab,n=nd.label(keep); size=nd.sum(keep,lab,range(1,n+1)); keep=np.isin(lab,[i+1 for i,q in enumerate(size) if q>700])
holes=filled(keep)&~keep; lab,n=nd.label(holes); size=nd.sum(holes,lab,range(1,n+1)); keep|=np.isin(lab,[i+1 for i,q in enumerate(size) if q<260])
WHITE=[(133,130,520,790),(1350,575,1700,830)]
# Outlines traced by eye where the character is the backdrop's own white: (left, top, scale, points).
TRACED=[
    (1190,830,900/290,[(137,95),(152,84),(170,90),(268,198),(300,193),(345,191),(410,197),(436,209),(490,156),(500,118),(515,99),(545,74),(580,64),(610,66),(640,84),(665,114),(679,150),(681,180),(673,203),(655,212),(638,208),(623,195),(627,175),(615,151),(595,141),(578,142),(567,153),(569,255),(545,302),(552,320),(557,370),(560,430),(586,462),(574,472),(546,476),(586,511),(560,518),(532,531),(540,535),(536,600),(533,685),(527,702),(510,716),(480,721),(474,714),(475,740),(465,758),(430,766),(390,760),(375,745),(376,716),(388,690),(385,620),(366,617),(373,665),(371,690),(360,704),(340,711),(318,708),(316,735),(305,750),(270,755),(235,752),(216,738),(217,714),(227,690),(229,640),(215,571),(190,555),(163,528),(130,510),(104,485),(127,459),(100,441),(104,432),(130,419),(132,370),(138,322),(160,280),(136,230),(134,150)]),
    (455,900,440/190,[(80,125),(100,90),(135,85),(133,60),(150,51),(175,57),(188,75),(200,90),(235,82),(290,97),(325,95),(350,115),(365,145),(385,160),(397,190),(395,225),(378,248),(355,252),(350,285),(320,308),(270,322),(225,327),(180,318),(130,300),(95,275),(60,280),(42,262),(40,235),(48,210),(42,175),(50,167),(80,172),(110,165),(95,150)]),
    (750,990,4.4,[(80,316),(213,318),(205,400),(198,428),(165,430),(120,420),(92,398),(78,360)]),
    (750,990,4.4,[(205,270),(225,270),(270,290),(310,330),(365,362),(379,400),(372,430),(335,448),(285,453),(240,449),(208,437),(197,415)]),
    (750,990,4.4,[(205,170),(440,170),(440,362),(385,362),(345,345),(310,330),(270,290),(225,270)]),
    (1690,1020,2.75,[(122,160),(180,160),(184,200),(170,214),(140,217),(118,210),(111,196)]),
    (1690,1020,2.75,[(224,165),(285,165),(288,205),(272,221),(240,221),(219,212),(218,195)]),
    (1690,1020,2.75,[(288,160),(300,148),(345,143),(365,150),(368,170),(350,190),(330,199),(298,194),(287,178)]),
    (1690,1020,2.75,[(97,140),(110,130),(126,132),(126,180),(112,181),(98,175),(93,160)]),
    (675,860,4.5,[(42,145),(200,108),(318,20),(310,90),(298,225),(180,255),(60,235),(44,200),(40,170)]),
    (860,1040,4.5,[(38,185),(105,196),(190,185),(218,245),(213,280),(150,294),(90,290),(45,270),(30,235),(32,200)]),
    (560,900,7.5,[(150,250),(200,262),(250,290),(360,370),(360,440),(150,440)]),
    (1400,960,4.5,[(155,480),(170,440),(250,395),(330,388),(380,430),(385,470),(370,495),(150,495)]),
    (1400,960,4.5,[(260,330),(380,350),(450,340),(450,495),(385,495),(375,440),(345,400),(290,380)]),
    (1390,860,2.069,[(470,370),(520,365),(530,400),(524,440),(470,440)])]
# Backdrop that shows through where nothing else tells it apart: between the goat's legs, under the duck's feet.
THROUGH=[(1880,810,4.5,[(197,130),(283,130),(285,150),(255,180),(232,212),(232,245),(197,262)]),
    (1895,1010,4.5,[(55,228),(190,243),(215,225),(215,280),(55,280)]),(1895,1010,4.5,[(208,240),(345,259),(375,215),(375,295),(208,295)])]
WHISKERS=[((128,118,124),(1190,830,900/290),[(45,479),(125,493),(205,500)]),((128,118,124),(1190,830,900/290),[(60,520),(212,520)]),
    ((128,118,124),(1190,830,900/290),[(417,513),(585,512)]),((128,118,124),(1190,830,900/290),[(415,533),(575,552)]),
    ((238,228,220),(1400,960,4.5),[(72,262),(170,325),(430,380)]),((238,228,220),(1400,960,4.5),[(42,357),(170,390),(440,410)]),
    ((238,228,220),(1400,960,4.5),[(75,452),(440,437)])]


def drawn(left,top,scale,points,width=0):
    """How much of each pixel a traced outline covers, or with a width a line."""
    big=Image.new('L',(W,H)); x0,y0=int(left)-4,int(top)-4; part=Image.new('L',(400*4,400*4)); pen=ImageDraw.Draw(part)
    at=[((left+x/scale-x0)*4,(top+y/scale-y0)*4) for x,y in points]
    pen.line(at,fill=255,width=width) if width else pen.polygon(at,fill=255)
    big.paste(part.resize((400,400),Image.BOX),(x0,y0)); return np.asarray(big)/255


# The mask runs a few pixels into the studio's pale backdrop. Peel that off from outside, then split each edge pixel into the
# character's own colour and the backdrop's share of it, so no pale rim is left on a coloured background. The white animals are
# close to the backdrop's own colour and keep more of it.
_,near=nd.distance_transform_edt(nd.binary_dilation(keep,iterations=5),return_indices=True)
behind=np.stack([nd.gaussian_filter(a[...,c][tuple(near)],1.5) for c in range(3)],-1); apart=np.linalg.norm(a-behind,axis=-1)
white=np.zeros_like(keep)
for x0,y0,x1,y1 in WHITE: white|=(xx>x0)&(xx<x1)&(yy>y0)&(yy<y1)
light=a.mean(-1); dark=nd.binary_opening(light<135,iterations=1); under=np.zeros_like(keep)
for s in range(1,13): under[s:]|=dark[:-s]
below=under&(yy>.5*H)&(even<.07)&(light>150)&~white        # the lit floor right under a dark hoof or boot
like=(apart<np.where(white,7,20))|below
deep=nd.binary_erosion(keep,iterations=24); shallow=nd.binary_erosion(keep,iterations=6)
keep&=~(joined(like&~(white&shallow)&~deep|~keep,~keep))
calm=nd.gaussian_gradient_magnitude(light,1.0)<4
gaps,n=nd.label((apart<12)&calm&keep&~white&~deep&(yy<.62*H)); size=nd.sum(gaps>0,gaps,range(1,n+1)); keep&=~nd.binary_dilation(np.isin(gaps,1+np.flatnonzero(size>40)),iterations=1)
shape=np.max([drawn(*s) for s in TRACED],0); cat=drawn(*TRACED[0])>.5
keep&=~(nd.binary_dilation(cat,iterations=14)&~cat&(light>150)&(apart<70))
for x0,y0,x1,y1 in [(1448,876,1470,904),(1586,884,1604,917)]: keep&=~((xx>x0)&(xx<x1)&(yy>y0)&(yy<y1)&(light>205))   # between the sheep's legs
keep&=~((xx>1100)&(xx<1172)&(yy>269)&(yy<286)&(a.max(-1)-a.min(-1)<55))         # the sparrow's shadow on the hat
keep=nd.binary_opening(keep,iterations=1)|(keep&(yy<.25*H)&~white)
lab,n=nd.label(keep); size=nd.sum(keep,lab,range(1,n+1)); keep=np.isin(lab,1+np.flatnonzero(size>300))
keep|=shape>.5; keep&=~(np.max([drawn(*s) for s in THROUGH],0)>.5)
core=nd.binary_erosion(keep,iterations=3); core|=nd.binary_erosion(keep,iterations=1)&~nd.binary_dilation(core,iterations=5)
_,near=nd.distance_transform_edt(~core,return_indices=True); own=a[tuple(near)]
gap=own-behind; far=np.linalg.norm(gap,axis=-1); share=((a-behind)*gap).sum(-1)/np.maximum(far**2,1)
plain=nd.gaussian_filter(nd.binary_erosion(keep,iterations=1).astype(float),.8); sure=np.clip((far-40)/40,0,1)
alpha=np.where(core,1,np.where(nd.binary_dilation(keep,iterations=1),np.clip(share,0,1)*sure+plain*(1-sure),0))
true=(a-behind*(1-alpha[...,None]))/np.maximum(alpha,.05)[...,None]; mix=np.clip((alpha-.35)/.4,0,1)[...,None]
a=np.where(core[...,None],a,(true*mix+own*(1-mix)).clip(0,255)); alpha=np.maximum(alpha,shape)
for tint,at,line in WHISKERS:
    hair=drawn(*at,line,width=5)*(alpha<1)*.85; total=hair+alpha*(1-hair)
    a=(np.array(tint)*hair[...,None]+a*(alpha*(1-hair))[...,None])/np.maximum(total,1e-4)[...,None]; alpha=total
shade=np.clip((1-rm)*1.5-.015,0,.75)*(yy>.5*H)*(~keep)*(even<.12); shade=nd.gaussian_filter(np.where(nd.binary_dilation(keep,iterations=3)&~keep,nd.maximum_filter(shade*(even<.05),5),shade),2.2)
A=alpha+shade*(1-alpha); C=(a*alpha[...,None]+np.array([14,34,8])*(shade*(1-alpha))[...,None])/np.maximum(A,1e-4)[...,None]
c=Image.fromarray(np.dstack([C.clip(0,255),A*255]).astype('u1')); b=c.getbbox(); c=c.crop(b); 
for name, width, quality in [('lineup', 1700, 86), ('lineup-s', 860, 84)]:
    target = ROOT / f'assets/farmion/{name}.webp'; part = target.with_suffix('.part')
    c.resize((width, round(width*c.height/c.width)), Image.LANCZOS).save(part, 'WEBP', quality=quality, method=6)
    part.replace(target)

"""Draw background.jpg: an original storm scene (castle on a cliff, lightning, clouds, sea, rain).

uv run --with numpy --with pillow python pieces/ballade/background.py pieces/ballade/background.jpg
"""

import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
rng=np.random.default_rng(15); W,H=1920,1080; HOR=745
def noise(w,h,sx,sy,oct=6):
    out=np.zeros((h,w));amp=1
    for o in range(oct):
        g=rng.random((max(2,int(sy*2**o))+1,max(2,int(sx*2**o))+1))
        out+=amp*np.asarray(Image.fromarray((g*255).astype('u1')).resize((w,h),Image.BICUBIC),float)/255;amp*=.5
    return (out-out.min())/(out.max()-out.min())
Y,X=np.mgrid[0:H,0:W].astype(float)
top,bot=np.array([9,8,26.]),np.array([48,38,84.])
img=top+(bot-top)*np.clip(Y/HOR,0,1)[...,None]**1.4
c=noise(W,H,4,5); c=np.clip((c-.35)/.5,0,1)
img=img*(.45+.75*c[...,None])+c[...,None]*np.array([14,12,30])
bx,by=1385,120
glow=np.exp(-(((X-bx)/420)**2+((Y-by-120)/300)**2))
img+=(glow*(.35+.65*c))[...,None]*np.array([70,66,120])
im=Image.fromarray(np.clip(img,0,255).astype('u1'))
# lightning
def bolt(x0,y0,x1,y1,rough):
    p=[(x0,y0),(x1,y1)]
    while rough>1.5:
        q=[p[0]]
        for a,b in zip(p,p[1:]): q+=[((a[0]+b[0])/2+rng.normal(0,rough),(a[1]+b[1])/2+rng.normal(0,rough*.35)),b]
        p=q;rough*=.55
    return p
L=Image.new('L',(W,H));d=ImageDraw.Draw(L)
m=bolt(bx,40,1330,HOR,55); d.line(m,fill=255,width=4)
for f,dx,dy in((.25,-120,190),(.42,110,170),(.6,-80,120)):
    s=m[int(len(m)*f)]; d.line(bolt(*s,s[0]+dx,s[1]+dy,26),fill=170,width=2)
a=np.asarray(im,float)
for r,k in((40,1.6),(12,1.0),(1,.8)): a+=np.asarray(L.filter(ImageFilter.GaussianBlur(r)),float)[...,None]/255*k*np.array([165,160,235])
# sea
sea=noise(W,H-HOR,6,40,4); t=np.linspace(0,1,H-HOR)[:,None]
base=np.array([26,24,56.])*(1-.6*t[...,None])
refl=np.exp(-((X[HOR:]-1335)/(60+170*t))**2)*np.clip(sea-.45,0,1)*2.2
a[HOR:]=base*(.6+.7*sea[...,None])+refl[...,None]*np.array([130,125,200])
im=Image.fromarray(np.clip(a,0,255).astype('u1')); d=ImageDraw.Draw(im)
# far hills
def ridge(x0,x1,y0,amp,col,seed):
    n=noise(x1-x0,2,7,1,6)[0]; xs=np.arange(x0,x1); e=np.minimum(1,np.minimum(xs-x0+(x0<=0)*999,x1-xs+(x1>=W)*999)/260)
    d.polygon([(x0,HOR+4)]+[(int(x),HOR+4-(y0+amp*v)*k) for x,v,k in zip(xs,n,e)]+[(x1,HOR+4)],fill=col)
ridge(0,760,20,90,(24,21,50),1)
# cliff
col=(8,7,18); n=noise(620,2,14,1,5)[0]
xs=np.arange(1300,1920); prof=[HOR+130-(np.clip((x-1300)/210,0,1)**.7)*(275+45*(v-.5))-18*(v-.5) for x,v in zip(xs,n)]
d.polygon([(1300,HOR+130)]+list(zip(xs.tolist(),prof))+[(1920,H),(1240,H)],fill=col)
# castle
G=640
def tower(x,w,h,roof):
    d.rectangle((x,G-h,x+w,G+40),fill=col); d.rectangle((x-5,G-h-9,x+w+5,G-h+5),fill=col)
    if roof: d.polygon([(x-10,G-h-8),(x+w/2,G-h-8-roof),(x+w+10,G-h-8)],fill=col)
    else:
        for i in range(x-5,x+w+4,14): d.rectangle((i,G-h-18,i+7,G-h-8),fill=col)
d.rectangle((1545,G-85,1850,G+60),fill=col)
for i in range(1545,1850,16): d.rectangle((i,G-95,i+8,G-85),fill=col)
for q in((1530,42,140,75),(1605,50,205,105),(1690,74,165,0),(1790,38,225,95),(1845,48,120,60)): tower(*q)
wl=Image.new('L',(W,H));w=ImageDraw.Draw(wl)
for x,y in((1547,540),(1626,475),(1626,530),(1715,520),(1737,520),(1805,455),(1865,560)):
    w.rectangle((x,y,x+6,y+13),fill=255); w.pieslice((x,y-4,x+6,y+4),180,360,fill=255)
a=np.asarray(im,float)
for r,k in((9,1.3),(.6,.9)): a+=np.asarray(wl.filter(ImageFilter.GaussianBlur(r)),float)[...,None]/255*k*np.array([255,170,70])
# rain
R=Image.new('L',(W,H));d=ImageDraw.Draw(R)
for _ in range(900):
    x,y,l=rng.integers(0,W+200),rng.integers(-40,H),rng.integers(14,46); d.line((x,y,x-l*.28,y+l),fill=int(rng.integers(25,75)))
a+=np.asarray(R.filter(ImageFilter.GaussianBlur(.6)),float)[...,None]*np.array([.42,.42,.55])
# calmer centre and left for notes and cards
a*=(1-.38*np.exp(-((X-900)/420)**4))[...,None]*(1-.2*np.exp(-((X-200)/350)**4))[...,None]
Image.fromarray(np.clip(a+rng.normal(0,1.2,a.shape),0,255).astype('u1')).save(sys.argv[1],quality=93)

"""Cinema typography, atmospherics, and motion helpers for the pilot."""
import os,math,functools,random
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import cv2 as cv, numpy as np
from PIL import Image,ImageFont,ImageDraw
from math import sin,cos,pi,exp,sqrt
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
cache=functools.lru_cache
W,H=1920,1080
def rgb(s):return tuple(bytes.fromhex(s)[::-1])
IV=rgb('f8ecce');GOLD=rgb('f0c888');TEA=rgb('daa465');RED=rgb('a9331e'); LIGHT=rgb('fff6e7');DARK=rgb('091414');PAT=rgb('8c3925')
def clip(x):return min(1.,max(0.,x))
def mix(a,b,u):return a+(b-a)*u
def ease(u):u=clip(u);return u*u*(3-2*u)
def sw(t,a,b):return ease((t-a)/(b-a))
def on(t,a,b,f=.4):return sw(t,a,a+f)*(1-sw(t,b-f,b))
def pos(p):return int(round(p[0])),int(round(p[1]))
def poly(im,p,col):cv.fillPoly(im,[np.int32(p)],col,cv.LINE_AA)
def line(im,p,q,col,w=1):cv.line(im,pos(p),pos(q),col,w,cv.LINE_AA)
def ell(im,x,y,w,h,c,a=0):cv.ellipse(im,pos((x,y)),(max(1,int(w)),max(1,int(h))),a,0,360,c,-1,cv.LINE_AA)
def col(c,k):return tuple(min(255,max(0,int(l*k))) for l in c)
def mesh_noise(h,w,seed=188,octaves=(2,5,14,38,95,200,450),p=.68):
    rng=np.random.default_rng(seed)
    m=np.zeros((h,w),np.float32)
    for i,f in enumerate(octaves):
        s=rng.normal(size=(max(2,round(f*h/w)),f)).astype(np.float32)
        m+=cv.resize(s,(w,h),interpolation=cv.INTER_CUBIC)*p**i
    return (m-m.mean())/(m.std()+.00001)
@cache(28)
def font(size,f='reg'):
    if f=='kai':return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',size,0)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto'+{'reg':'SerifCJK-Regular','bold':'SerifCJK-Bold','black':'SerifCJK-Black','sans':'SansCJK-Regular','medium':'SansCJK-Medium','slim':'SerifCJK-Light'}[f]+'.ttc',size,2)
@cache(250)
def letters(txt,sz,f,spacing,stroke):
    ft=font(sz,f)
    advances=[ft.getlength(ch) for ch in txt]
    im=Image.new('L',(int(sum(advances)+spacing*(len(txt)-1))+2*sz,int(sz*2.5)))
    d=ImageDraw.Draw(im)
    x=sz
    for ch,w in zip(txt,advances):
        d.text((x,sz*1.14),ch,font=ft,fill=255,stroke_width=stroke,stroke_fill=255,anchor='lm')
        x+=w+spacing
    box=im.getbbox()
    im=im.crop(box)
    a=np.array(im)
    pad=int(sz*.18)+3
    a=cv.copyMakeBorder(a,pad,pad,pad,pad,cv.BORDER_CONSTANT,value=0)
    return a,cv.GaussianBlur(cv.dilate(a,np.ones((3,3),np.uint8)),(0,0),sz*.055+1)
def over(dst,pic,x,y,mask,alpha=1.):
    if alpha<=0:return
    x,y=round(x),round(y);h,w=mask.shape[:2]
    a=max(0,-x);b=max(0,-y);c=min(w,dst.shape[1]-x);d=min(h,dst.shape[0]-y)
    if c<=a or d<=b:return
    roi=dst[y+b:y+d,x+a:x+c]; m=mask[b:d,a:c]
    if isinstance(pic,tuple):pic=pic+(0,)
    else:pic=pic[b:d,a:c]
    weight=cv.cvtColor(m,cv.COLOR_GRAY2BGR)
    if alpha!=1:weight=cv.convertScaleAbs(weight,alpha=alpha)
    img=cv.multiply(weight,pic,scale=1/255)
    cv.add(img,cv.multiply(roi,cv.bitwise_not(weight),scale=1/255),dst=roi)
def tx(im,s,x,y,sz=40,c=IV,k=1,f='reg',sp=0,align='c',shadow=.64,stroke=0):
    if k<.004:return
    a,b=letters(s,sz,f,sp,stroke)
    x-= a.shape[1]/2 if align=='c' else a.shape[1] if align=='r' else int(sz*.18)+3
    y-= a.shape[0]/2
    if shadow>0:over(im,(1,3,5),x,y+max(1,sz*.03),b,shadow*k)
    over(im,c,x,y,a,k)
@cache(6)
def inkTile(n):return mesh_noise(n,n,18,(4,10,30,100,n),.77)
def brush(im,s,x,y,size,k,dist=0,spacing=.08,c=IV,vert=False):
    # Each calligraphic character blooms as its own uneven, fibrous ink stroke.
    if k<=0:return
    for i,ch in enumerate(s):
        u=clip(k*(1.+.3*(len(s)-1))-.30*i)
        if u<=0:continue
        z=size+round(dist*sin(i*1.4))
        a,shad=letters(ch,z,'kai',0,round(z*.010))
        h,w=a.shape
        cx=x+(0 if vert else 1)*(i-.5*(len(s)-1))*size*(1+spacing)
        cy=y+(1 if vert else 0)*(i-.5*(len(s)-1))*size*(1+spacing)+dist*cos(4*i)
        xx,yy=round(cx-w/2),round(cy-h/2)
        n=cv.resize(inkTile(288),(w,h))
        if u<1:
            grid=np.linspace(0,1,h,dtype='f')[:,None]*.72+np.linspace(0,1,w,dtype='f')[None,:]*.28
            ra=np.minimum(1,np.maximum(0,(1.68*u-.29-grid+n*.11)*12))
            a=(a*ra).astype('uint8');shad=(shad*ra).astype('uint8')
        over(im,(6,8,8),xx+2,yy+4,shad,.78)
        v=np.clip(a.astype(float)*(1-np.clip((n-.65)*.098,0,.36)),0,255).astype('uint8')
        over(im,c,xx,yy,v)
def canvas(c,w=W,h=H):
    a=np.empty((h,w,3),np.uint8);a[:]=c;return a
def patch(im,x,y,w,h,color,k=1):
    if k<=0:return
    x,y=round(x),round(y);sl=im[max(0,y):min(y+h,H),max(0,x):min(x+w,W)]
    if not sl.size:return
    cv.addWeighted(sl,1-k,canvas(color,sl.shape[1],sl.shape[0]),k,0,dst=sl)
def cartouche(im,small,name,x,y,t,a,b,sz=80):
    k=on(t,a,b,.45)
    if not k:return
    dx=x-18*(1-sw(t,a,a+.75))
    patch(im,dx,y-64,6,117,RED,k)
    tx(im,small,dx+26,y-51,26,GOLD,k,'medium',6,'l')
    tx(im,name,dx+24,y+20,sz,IV,k,'bold',11,'l')
def stamp(im,name,x,y,size,k):
    if k<=.01:return
    h=size*len(name)+25;w=size+15
    patch(im,x-w//2,y-h//2,w,h,RED,k*.95)
    for i,c in enumerate(name):tx(im,c,x,y+size*(i-.5*(len(name)-1)),size-2,IV,k,'bold',0,'c',0)
def mark(im,caption,t,a,b,x=103,y=94):
    k=on(t,a,b,.28)
    if not k:return
    patch(im,x,y-18,5,36,RED,k)
    tx(im,caption,x+17,y,28,IV,k,'medium',3,'l',.95)
@cache(15)
def plate(name):
    p=cv.imread(name+'.png')
    if p is None:raise RuntimeError(name)
    return p
def camera(pic,zoom,cx=.5,cy=.5):
    """Framed rostrum camera. Input is a stationary painting, never puppet-warped."""
    h,w=pic.shape[:2];z=max(W/w,H/h)*zoom
    dx=min(0.,max(W-w*z,W*.5-cx*w*z))
    dy=min(0.,max(H-h*z,H*.5-cy*h*z))
    m=np.array([[z,0,dx],[0,z,dy]],np.float32)
    return cv.warpAffine(pic,m,(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
@cache(8)
def lightmap(radius):
    a=np.linspace(-1,1,2*radius,dtype='f')
    return np.uint8(255*np.maximum(1-np.sqrt(a[:,None]**2+a[None,:]**2),0)**2)
def glow(im,x,y,r,c,k):
    if k<=0:return
    x=round(x);y=round(y); l=max(x-r,0);t=max(y-r,0);h=min(y+r,H);w=min(x+r,W)
    if w<=l or h<=t:return
    sl=im[t:h,l:w];v=lightmap(r)[t-(y-r):h-(y-r),l-(x-r):w-(x-r)]
    cv.add(sl,cv.multiply(cv.cvtColor(v,cv.COLOR_GRAY2BGR),(*c,0),scale=k/255),dst=sl)
@cache(1)
def fogtex():
    v=mesh_noise(460,1600,102,(10,24,67,190),.62)
    return np.clip((v+1.3)*53,0,255).astype('uint8')
def fog(im,t,val=.09,y=.74):
    s=int(t*18)%955
    f=fogtex()[:,s:s+621]
    m=np.exp(-((np.linspace(0,1,460)-y)/.185)**2)[:,None]
    v=cv.resize(np.uint8(m*f),(W,H))
    cv.add(im,cv.multiply(cv.cvtColor(v,cv.COLOR_GRAY2BGR),(186.,213.,239.,0),scale=val/255),dst=im)
@cache(4)
def dots(seed):
    return np.random.default_rng(seed).uniform(0,1,(175,5)).tolist()
def particles(im,t,w=.52,seed=12,wind=1):
    for i,(px,py,z,v,z1) in enumerate(dots(seed)):
        x=int((W*px+wind*t*(15+v*64)+16*sin(t*1.62+z*99))%(W+20)-10)
        y=int((py*H+(-32+v*20)*t+31*cos(t*.73+v*17))%(H+14)-7)
        k=w*(.4+.4*sin(t*(.72+z1)+i*11))*(.40+.6*z)
        if k<.08:continue
        if i%9==0:glow(im,x,y,14,(92,184,249),k*.45)
        glow(im,x,y,[3,4,5][i%3],(150,215,252),k)
def leaves(im,t,k=1):
    for i,(px,py,z,v,j) in enumerate(dots(322)[:34]):
        u=(t*(.13+v*.1)+py)%1
        x=W*px+140*cos(t*(.8+v)+i*3)+u*230-130
        y=u*H*.9-5+20*sin(t*2+i)
        if u>.92:continue
        s=(4+11*z)*(1-u*.28)
        r=t*(2.2+j)+py*7; h1=s*(.2+.7*abs(sin(r*1.1)))
        k1=k*min(1,(.92-u)*12)
        pts=[(x+xx*cos(r)-yy*sin(r),y+yy*cos(r)+xx*sin(r)) for xx,yy in [(s,0),(s*.10,-.46*h1),(-s,0),(-.16*s,.5*h1)]]
        pad=int(2*s)+2
        if k1>.3 and 0<x<W and 0<y<H:
            poly(im,pts,col((32,120,220),.47+z*.7));line(im,pts[2],pts[0],col((60,163,250),.51+z*.67))
def glint(im,x,y,t,strength=1):
    glow(im,x,y,120,(64,186,255),strength*.49)
    glow(im,x,y,22,(236,250,255),strength)
    for l in (95,55,20):
        a=.05*l+.16
        if strength>.18:line(im,(x-l*strength,y+l*.33*strength),(x+l*strength,y-l*.33*strength),col((159,223,253),.7+strength*.32),1)
@cache(1)
def edge():
    x=np.linspace(-1,1,W,dtype='f')[None,:]
    y=np.linspace(-1,1,H,dtype='f')[:,None]
    m=1-np.clip(.12*x*x+.13*y*y+.16*x*x*y*y,0,.65)
    m*=1-.54*np.clip((y-.58)/.34,0,1)**1.45
    return cv.cvtColor(np.uint8(m*255),cv.COLOR_GRAY2BGR)
def shade(im):
    cv.multiply(im,edge(),scale=1/255,dst=im)
def cross(a,b,u):return cv.addWeighted(a,1-clip(u),b,clip(u),0)
@cache(2)
def revealing(horizontal):
    x=np.linspace(0,1,W,dtype='f')[None,:];y=np.linspace(0,1,H,dtype='f')[:,None]
    m=mesh_noise(H,W,16,(2,4,10,35,95,300,700),.74)
    return (x*.8+y*.14+m*.084 if horizontal else np.sqrt((x-.5)**2+((y-.5)*.85)**2)+.11*m).astype('f')
def ink(a,b,u,horizontal=True):
    n=revealing(horizontal)
    m=np.uint8(np.clip((u*1.8-.4-n)*14,0,1)*255)
    over(a,b,0,0,m)
    return a

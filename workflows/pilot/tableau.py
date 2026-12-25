from fx import *
# Oblique pinhole projection of a palace courtyard and two groups of carved figures.
STONE=rgb('3b3731');WOOD=rgb('653a24');PALE=rgb('ceb797')
def project(x,y,z=0):
    f=2300/(2300-y*.56+z*.45)
    return W/2+x*f,606+(y*.68-z*.76)*f
def rect(im,x,y,z,w,d,h,color):
    a,b,c,e=[project(x+ox,y+oy,z) for ox,oy in ((0,0),(w,0),(w,d),(0,d))]
    aa,bb,cc,ee=[project(x+ox,y+oy,z+h) for ox,oy in ((0,0),(w,0),(w,d),(0,d))]
    if x>0:poly(im,(a,aa,ee,e),col(color,.78))
    else:poly(im,(b,c,cc,bb),col(color,.6))
    poly(im,(e,c,cc,ee),col(color,.86))
    poly(im,(aa,bb,cc,ee),col(color,1.28))
    line(im,ee,cc,col(color,1.7))
def eave(im,x,y,z,w,d,h):
    def P(u,r):
        return project(x+u*(w/2-r*72),y+d*(1-r),z+r*h+22*abs(u)**9*(1-r))
    N=int(w/7)
    base=rgb('434c4a')
    for i in range(N):
        u=2*i/N-1;v=u+2/N
        poly(im,[P(u,0),P(v,0),P(v,1),P(u,1)],col(base,.62+.15*sin(i*140)))
        line(im,P(u,0),P(u,1),col(base,1.38),2)
        ell(im,*P(u,0),4,2,rgb('ae9168'))
    rect(im,x-w/2+65,y-8,z+h,w-130,18,13,rgb('746041'))
    for sign in [-1,1]:
        a,b=P(sign,1)
        poly(im,[(a,b),(a-9*sign,b-31),(a+20*sign,b-24),(a+6*sign,b-13),(a+9*sign,b)],rgb('574833'))
def grain(im,seed=220):
    h,w=im.shape[:2]
    rng=np.random.default_rng(seed)
    m=(1+mesh_noise(h//2,w//2,seed,(4,10,33,130),.72)*.085).astype('f')
    m=cv.resize(m,(w,h))
    m+=rng.normal(0,.036,(h,w)).astype('f')
    return cv.convertScaleAbs(cv.multiply(im,cv.cvtColor(m,cv.COLOR_GRAY2BGR),dtype=cv.CV_32F))
@cache(1)
def yard():
    im=canvas((34,35,33))
    rng=random.Random(1183)
    for j,y in enumerate(range(-1450,720,69)):
        for x in range(-1650+(j%2)*58,1650,116):
            tile=[project(x+dx,y+dy) for dx,dy in ((1,1),(114,1),(114,67),(1,67))]
            base=col(rgb('907e63'),rng.uniform(.77,.99))
            poly(im,tile,base);line(im,tile[0],tile[1],col(base,1.42),2);line(im,tile[1],tile[2],col(base,.7))
    for y in (-900,-322,285,388):
        for x in range(-1400,1400,114):
            rect(im,x,y,0,112,37,7,rgb('73654c'))
    for x in range(-1450,1450,135):
        rect(im,x,-780,0,133,201,300,rgb('48352a'))
    for sign in (-1,1):
        center=sign*965
        rect(im,center-565,-620,0,1130,180,170,WOOD)
        for i in range(-7,8):
            rect(im,center+i*72-12,-442,0,25,19,168,rgb('8e4a31'))
        eave(im,center,-630,166,1210,245,111)
    for n in reversed(range(7)):
        rect(im,-480+n*4,-670-n*16,0,960-n*8,323-n*27,16+n*14,rgb('817760'))
    rect(im,-475,-486,85,950,18,167,WOOD)
    for xc in [-410,-295,-169,169,295,410]:
        rect(im,xc-20,-462,88,40,38,167,rgb('953a25'))
        rect(im,xc-30,-466,84,60,46,11,rgb('baa17f'))
        for j in range(3):rect(im,xc-19-j*10,-477-j*9,202+j*12,38+j*20,49+j*20,10,WOOD)
    p1=project(-143,-480,95);p2=project(143,-480,229)
    poly(im,[project(i,-481,k) for i,k in [(-143,95),(143,95),(143,230),(-143,230)]],(13,19,22))
    for z in [233,246,265]:rect(im,-502,-522,z,1004,124,14,rgb('774328'))
    eave(im,0,-605,270,1210,295,150)
    for sx in (-1,1):
        for xx in (490,630,770):
            rect(im,sx*xx-18,-388,0,36,35,127,STONE)
            rect(im,sx*xx-24,-391,127,48,40,8,rgb('ad8550'))
            for t in (0,1,2):
                line(im,project(sx*(xx-69),-382,13+t*30),project(sx*(xx+69),-382,13+t*30),rgb('8a7251'),5)
        for x in range(24,1044,130):
            rect(im,sx*x-32,430,0,60,54,115,rgb('3a3830'))
            rect(im,sx*x-38,425,115,75,62,12,rgb('655a43'))
            line(im,project(sx*x-70,440,50),project(sx*x+70,440,50),STONE,16)
    im=grain(im)
    # Directional shadow cast by the eaves
    m=np.zeros((H,W),np.uint8)
    poly(m,[(0,0),(W,0),(W,167),(1250,268),(260,427),(0,466)],130)
    poly(m,[(0,0),(0,1080),(523,1080),(230,420),(104,0)],72)
    poly(m,[(1560,1080),(W,1080),(W,558)],99)
    m=cv.GaussianBlur(m,(51,51),12)
    over(im,rgb('03161c'),0,0,m)
    im[:220]=cv.GaussianBlur(im[:220],(9,9),2.0)
    im[-160:]=cv.GaussianBlur(im[-160:],(15,15),3.5)
    return im
def token(im,px,py,k,red,commander,phase,dir=1):
    """Handpainted bronze soldier miniature with spear, round stand and moving silk standard."""
    def point(x,y):return (px+x*k*dir,py+y*k)
    def part(p,c):poly(im,[point(*z) for z in p],c)
    def bar(x,y,X,Y,c,w=1):line(im,point(x,y),point(X,Y),c,max(1,int(w*k)))
    def oval(x,y,w,h,c):ell(im,*point(x,y),w*k,h*k,c)
    c=rgb('af3c24') if red else rgb('326973');br=rgb('d9a85e');black=rgb('171b19')
    if commander:
        bar(-15,0,-15,-142,black,5);bar(-13,0,-13,-145,br,2)
        for i in range(36):
            xx=-15-i*2
            dy=5*sin(phase-0.16*i)*i/32
            bar(xx,-139+dy,xx,-101+dy-(i>26)*abs(i-31)*3,col(c,1+.34*cos(.19*i-phase)),3)
            bar(xx,-138+dy,xx,-137+dy,br,1)
        oval(-15,-145,3,4,br)
    oval(0,0,22,10,black);oval(0,-5,21,10,col(br,.66));oval(0,-6,18,8,col(c,.65))
    oval(0,-7,16,6,black)
    part([(-14,-12),(-8,-30),(-7,-49),(7,-49),(15,-10)],col(c,.62))
    part([(-12,-17),(1,-49),(6,-49),(12,-15),(0,-12)],c)
    bar(-13,-13,10,-11,br,2)
    for z in (-33,-29,-25,-21):bar(-7,z,7,z+1,col(br,.64))
    part([(-4,-52),(-16,-45),(-18,-33),(-4,-29),(13,-35),(12,-45),(5,-51)],col(c,.92))
    part([(-4,-52),(-16,-45),(-18,-33),(-6,-38)],col(c,.47))
    oval(0,-53,8,8,rgb('956038'));oval(2,-55,9,7,black)
    oval(-2,-58,6,4,col(c,1.4))
    bar(-6,-57,10,-55,br)
    bar(-10,-32,16,-30,br,2)
    oval(-5,-64,3,5,br if commander else c)
    if commander:
        bar(4,-42,36,-65,IV,3);bar(11,-51,17,-43,br,2)
    else:
        bar(13,-6,25,-87,black,3);bar(14,-6,26,-87,br)
        part([(21,-84),(26,-98),(28,-83)],rgb('d5c49b'))
    oval(7,-33,9,12,col(c,.44));oval(7,-34,8,11,col(br,.74));oval(8,-35,7,9,c);oval(9,-35,3,3,br)
def battle(t):
    im=yard().copy()
    rng=random.Random(601)
    advance=sw(t,18.15,22.2)
    retreat=sw(t,24.80,26.80)
    figures=[]
    for side in [1,-1]:
        red=side>0
        for j in range(5):
            for i in range(6):
                ix=rng.uniform(-5,5);iy=rng.uniform(-5,5)
                delay=i*.034+rng.random()*.19
                adv=sw(t-delay,18.15,21.64)
                go=sw(t-delay,24.66,26.45)
                x=-side*(450-285*adv+i*64)+ix
                y=(j-2)*77+iy
                if red:
                    x+=go*178
                    y+=go*14*sin(i+j)
                else:
                    x+=go*(420+rng.random()*220)
                    y+=(1 if j>=2 else -1)*go*(40+170*rng.random())
                figures.append((x,y,red,False,i*8+j*3))
        xx=-side*(355-282*advance)+(201 if red else 627)*retreat
        figures.append((xx,4+(0 if red else -166*retreat),red,True,1.8))
    figures.sort(key=lambda row:row[1])
    shadows=np.zeros((H,W),np.uint8)
    for x,y,r,cmd,ph in figures:
        a,b=project(x,y)
        ell(shadows,a+22,b+5,53 if cmd else 42,13 if cmd else 9,140,12)
    shadows=cv.GaussianBlur(shadows,(15,15),4)
    over(im,(6,9,16),0,0,shadows)
    for x,y,r,cmd,ph in figures:
        a,b=project(x,y)
        if -150<a<W+150 and 238<b<H+200:
            b-=abs(sin(t*7+ph))*(2+7*retreat)
            token(im,a,b,(1+y*.0005)*(1.46 if cmd else 1.02),r,cmd,t*3.8+ph,1 if r or retreat>.22 else -1)
    zoom=1.04+.085*sw(t,18,24)-.09*retreat
    im=camera(im,zoom,.48+.026*advance+.01*retreat,.503+.047*advance)
    fog(im,t,.15)
    particles(im,t,.45)
    # Labels are fixed in screen space so a forward dolly never obscures them.
    for x,tag,c in [(510,'曹髦一行',rgb('882d1b')),(1405,'司马伷部',rgb('13444a'))]:
        v=on(t,18.54,26.38 if x<900 else 25.32,.47)
        if v:
            patch(im,x-130,238,260,74,c,.94*v)
            tx(im,tag,x,275,39,IV,v,'bold',5)
            line(im,(x,313),(x,328+38*v),col(GOLD,.86),2)
            ell(im,x,328+38*v,4,4,GOLD)
    mark(im,'东止车门   /   阵势示意',t,18.12,26.52)
    tx(im,'据《三国志》裴注引《汉晋春秋》',W//2,838,26,IV,on(t,18.6,24,.45),'reg',3)
    return im

from tableau import *
def pathchain(coords,n=700):
    pts=np.asarray(coords,dtype='f')
    w=np.linspace(0,len(pts)-1,n)
    A=np.column_stack([np.interp(w,np.arange(len(pts)),pts[:,d]) for d in (0,1)]).astype('f')
    return cv.GaussianBlur(A,(1,55),0,sigmaY=8)
def trail(im,lst,f=1,c=GOLD,th=2,dashes=0):
    sel=lst[:round(len(lst)*clip(f))]
    if len(sel)>1:
        if dashes:
            cv.polylines(im,[np.int32(sel[i:i+dashes]) for i in range(0,len(sel),dashes+6)],False,c,th,cv.LINE_AA)
        else:cv.polylines(im,[np.int32(sel)],False,c,th,cv.LINE_AA)
def waterway(im,pts,scale,seed):
    v=pathchain(pts,1800)
    rng=np.random.default_rng(seed)
    for n,sz in [(64,3.7),(387,1.15),(1200,.39)]:
        v+=cv.resize(rng.standard_normal((n,2),dtype=np.float32),(2,1800),interpolation=cv.INTER_CUBIC)*sz
    trail(im,v,1,rgb('111e22'),int(scale+5))
    trail(im,v,1,rgb('617777'),int(scale+2))
    trail(im,v,1,rgb('244850'),int(scale))
    trail(im,v,1,rgb('4c737c'),max(1,int(scale*.32)))
    for i in range(0,len(v),43):
        trail(im,v[i:i+20]+np.array([0,scale*.30]),1,rgb('92a599'),1)
@cache(1)
def atlas():
    rng=np.random.default_rng(188);y,x=np.mgrid[:H,:W].astype('f')
    im=canvas(rgb('1f3636'))
    # Schematic drainage and hand-designed shaded mountain chains. Not a measured DEM.
    terrain=mesh_noise(H,W,7,(6,17,37,86,197,510,1080),.59)
    relief=0.
    for xx,yy,u,v,a in [(338,455,517,78,.115),(185,631,358,101,.2),(675,131,338,65,-1.25),(990,765,260,72,-.19),(554,780,338,89,-1.2),(1481,895,570,130,-.18),(1126,320,212,55,-.35),(37,110,375,103,.16),(620,390,142,69,.15)]:
        A=(x-xx)*cos(a)+(y-yy)*sin(a)
        B=(y-yy)*cos(a)-(x-xx)*sin(a)
        relief=relief+np.exp(-((A/u)**2+(B/v)**2))
    rock=np.abs(mesh_noise(H,W,11,(5,18,55,147,365,874),.67))
    height=relief*(47-16*rock+terrain*8)
    dx=cv.Sobel(height,-1,1,0,ksize=3);dy=cv.Sobel(height,-1,0,1,ksize=3)
    light=np.clip((dx*.7+dy)*.018,-.64,.8)
    im=np.uint8(np.clip(im.astype('f')*(1+terrain[:,:,None]*.095)+(height*.78+light*52)[:,:,None]*np.array([.48,.91,1.28],np.float32),10,255))
    # The coastline and rivers are deliberately broken at the edges.
    coast=pathchain([(1380,-50),(1355,72),(1403,112),(1466,175),(1525,242),(1661,208),(1740,206),(1689,279),(1625,319),(1570,382),(1610,436),(1644,527),(1683,582),(1785,675),(1755,717),(1764,755),(1697,791),(1741,841),(1695,956),(1654,1117)])
    poly(im,coast.tolist()+[(2111,1120),(2111,-40)],rgb('11262c'))
    trail(im,coast,1,rgb('697a70'),2)
    for u in range(12,240,15):
        trail(im,coast+[u,u*.12],1,rgb('23373c'),1)
    # time-specific decisions involve points and direction only, no borders.
    for xx in range(80,1940,130):line(im,(xx,0),(xx,H),rgb('354748'),1)
    for yy in range(18,H,130):line(im,(0,yy),(W,yy),rgb('354748'),1)
    branches=[[(178,43),(312,111),(383,247),(497,313),(592,363),(688,380)],[(110,514),(306,498),(472,462),(500,439),(600,411)],[(142,509),(291,605),(512,611),(618,712),(847,758)],[(985,1080),(1055,865),(1027,828)],[(1238,730),(1085,610),(1093,684),(1218,658)],[(843,442),(939,510),(1053,542),(1234,506),(1322,594),(1513,547)]]
    for j,z in enumerate(branches[:3]+branches[5:]):waterway(im,z,3,50+j)
    waterway(im,[(-80,350),(68,260),(122,177),(182,-36),(448,-20),(524,97),(509,243),(527,381),(605,410),(729,388),(757,386),(853,368),(969,354),(1084,252),(1204,197),(1355,166)],7,29)
    waterway(im,[(-40,849),(160,788),(271,785),(408,725),(580,779),(670,848),(841,758),(1008,839),(1101,844),(1221,750),(1312,761),(1434,630),(1473,665),(1544,634),(1612,641),(1708,660),(1794,691)],13,34)
    im=grain(im,90)
    m=np.clip(1.1-1.26*((x/W-.52)**2+(y/H-.5)**2),.25,1)
    im=cv.convertScaleAbs(cv.multiply(im,cv.cvtColor(m,cv.COLOR_GRAY2BGR),dtype=cv.CV_32F))
    tx(im,'黄  河',922,308,29,rgb('bcceb8'),.9,'kai',5)
    tx(im,'长  江',1073,758,38,rgb('ccdcc9'),.94,'kai',8)
    tx(im,'淮  水',1346,531,27,rgb('aecec2'),.88,'kai',5)
    return im
def city(im,x,y,txt,k,dx,dy,t):
    if k<.01:return
    glow(im,x,y,80,GOLD,k*.3)
    cv.circle(im,(x,y),int(15+4*sin(t*2)),col(GOLD,k),2,cv.LINE_AA)
    ell(im,x,y,6,6,col(IV,k))
    line(im,(x,y),(x+dx*.48,y+dy*.53),col(IV,k),1)
    tx(im,txt,x+dx,y+dy,47,IV,k,'bold',8)
def route(im,points,t,a,z,c):
    p=pathchain(points,530)
    u=sw(t,a,z)
    if u<.005:return
    trail(im,p,u,rgb('281e16'),7,14)
    trail(im,p,u,c,3,14)
    x,y=p[int(529*u)]
    aa,bb=p[max(0,int(529*u)-17)]
    ang=math.atan2(y-bb,x-aa)
    glow(im,x,y,42,c,.69)
    poly(im,[(x-22*cos(ang-0.47),y-22*sin(ang-0.47)),(x+4*cos(ang),y+4*sin(ang)),(x-22*cos(ang+0.47),y-22*sin(ang+0.47))],c)
def mapshot(t):
    im=atlas().copy()
    u=sw(t,64.3,72.9)
    tx(im,'中   原',800,240,59,rgb('96a69b'),.68,'kai',12)
    tx(im,'江   南',1450,862,60,rgb('bda875'),.80,'kai',12)
    city(im,765,425,'洛阳',sw(t,64.20,64.83),-111,74,t)
    route(im,[(850,388),(917,462),(1058,543),(1211,590),(1350,675),(1440,694)],t,68.3,72.18,GOLD)
    city(im,1462,683,'建康',sw(t,70.94,71.6),91,65,t)
    im=camera(im,1.16-.13*u,.395+.163*u,.47+.06*u)
    fog(im,t,.07,.57);particles(im,t,.35)
    mark(im,'人口南渡方向示意',t,64.05,73.25)
    if t<68.3:
        k=on(t,64.45,68.28,.47)
        tx(im,'曹魏',315,383,63,IV,k,'bold',9)
        line(im,(315,443),(315,443+int(sw(t,65,66.3)*72)),col(GOLD,k),2)
        tx(im,'西晋',315,585,83,GOLD,k*sw(t,66.0,66.63),'bold',10)
        tx(im,'司马氏',315,674,32,IV,k*sw(t,66.05,66.67),'medium',8)
    else:
        k=on(t,68.28,73.23,.54)
        tx(im,'东晋',310,494,92,IV,k,'bold',9)
        tx(im,'公元 317 年',310,382,36,GOLD,k,'medium',4)
        tx(im,'司马睿 称晋王',310,595,33,IV,k,'reg',6)
    return im
@cache(1)
def doors():
    h,w=H,974
    x=np.arange(w)[None,:];y=np.arange(h)[:,None]
    im=canvas(rgb('4e241a'),w,h)
    m=mesh_noise(h,w,43,(3,11,98,555),.77)
    n=mesh_noise(90,w,331,(170,601),.88)
    m+=cv.resize(n,(w,h))*.63
    val=.76+.14*m+.12*np.sin(x/124)+.27*x/w-.12*(y/h)
    im=np.uint8(np.clip(im.astype('f')*val[:,:,None],0,255))
    for i in range(94,950,116):line(im,(i,0),(i,H),rgb('391a11'),4);line(im,(i+3,0),(i+3,H),rgb('81402a'),1)
    for z in (95,480,891):
        poly(im,[(0,z),(w,z),(w,z+106),(0,z+106)],rgb('281a15'))
        line(im,(0,z+2),(w,z+2),rgb('a77245'),3)
        for xx in range(60,w-3,137):
            for r in range(28,0,-1):
                ell(im,xx,z+56-12*(1-r/28),r,r,col(rgb('ab743c'),.29+.68*(1-r/28)))
            ell(im,xx+6,z+34,8,4,rgb('d6ab71'))
    for xx in [875,940,958,963]:
        line(im,(xx,0),(xx,H),rgb('c0844a') if xx==958 else rgb('281a10'),3)
    cv.circle(im,(758,667),99,rgb('160f0c'),36,cv.LINE_AA)
    cv.circle(im,(758,661),99,rgb('57341f'),21,cv.LINE_AA)
    cv.ellipse(im,(758,661),(105,105),0,181,325,rgb('ce9153'),5,cv.LINE_AA)
    return grain(im)
def threshold(im,t):
    if t>2.32:return
    u=sw(t,.08,2.32);rot=u*1.538
    extent=int(950*(1-u*.92)*cos(rot)**.36)
    w=max(2,extent)
    pts=np.float32([[0,0],[973,0],[973,H],[0,H]])
    dest=np.float32([[0,0],[w,-360*u],[w,H+360*u],[0,H]])
    M=cv.getPerspectiveTransform(pts,dest)
    d=cv.warpPerspective(doors(),M,(w,H))
    im[:,:w]=d;im[:,W-w:]=d[:,::-1]
    line(im,(w-1,0),(w-1,H),GOLD,3)
    line(im,(W-w,0),(W-w,H),GOLD,3)
    glow(im,W//2,724,600,rgb('ffa351'),.60*on(t,.14,1.95,.80))

from scroll import *
import subprocess,sys,time,concurrent.futures,json,os
target=Path('channel/episodes/pilot')
caps=json.loads((target/'timing.json').read_text())['cues']
def still(n,t,a,b,s,e,level=.42,wind=1):
    u=clip((t-a)/(b-a));u=.73*u+.27*ease(u)
    z,x,y=[mix(p,q,u) for p,q in zip(s,e)]
    im=camera(plate(n),z,x,y)
    if n in ('gate','troops','emperor','steppe','river','court'):
        fog(im,t,.075,.64 if n!='gate' else .74)
    particles(im,t,level,seed=12,wind=wind)
    return im
def gate(t):
    im=still('gate',t,0,7,(1,.5,.5),(1.35,.505,.53))
    glow(im,990,702,440,(105,148,230),.17+.03*cos(t))
    threshold(im,t)
    cartouche(im,'洛 阳','东止车门',155,446,t,2.16,5.94,77)
    mark(im,'情境复原',t,.98,5.8,1637,97)
    return im
def king(t):
    if t<9.45:
        im=still('emperor',t,5.6,9.45,(1.40,.44,.48),(1.14,.476,.49))
        cartouche(im,'曹 魏   /   公元 260 年','曹髦',1246,358,t,5.85,9.44,95)
    elif t<11.03:
        im=still('emperor',t,9.45,11.03,(2.08,.756,.645),(1.74,.714,.61),.67,1.7)
        u=clip((t-9.46)/1.43);glint(im,mix(710,1865,u),mix(698,336,u),sin(u*pi)**.52)
    else:
        im=still('emperor',t,11.03,13.74,(1.31,.385,.47),(1.012,.5,.5),1,2.2)
    return im
def troop(t):
    im=still('troops',t,13.6,18.75,(1.03,.508,.5),(1.35,.619,.493),.57,-1)
    cartouche(im,'司马昭之弟','司马伷',200,715,t,14.58,18.34,79)
    return im
def eye(t):
    im=still('emperor',t,26,30.7,(1.48,.452,.39),(1.96,.404,.343),.48)
    glow(im,320,440,380,(42,67,117),.14)
    return im
def gen(t):
    im=still('general',t,30.3,36.5,(1.38,.616,.443),(1.019,.505,.50),.48,-.57)
    cartouche(im,'魏   /   大将军','司马昭',289,507,t,31.56,35.98,96)
    return im
def note(t):
    if t<39.72:
        im=still('edict',t,35.98,39.72,(1.29,.43,.47),(1.06,.494,.474),.49)
        glow(im,488,300,260,(56,97,231),.18+.04*sin(t*10))
    else:
        im=still('edict',t,39.72,44.40,(1.74,.59,.613),(1.49,.53,.587),.46)
        # as the question changes from issuing a command to controlling its execution
        u=sw(t,40.83,44.3)
        patch(im,0,0,W,H,(18,17,15),.27*u)
        tx(im,'诏令出宫',374,365,63,IV,on(t,40.7,44.14,.32),'bold',7)
        v=sw(t,41.5,43.17)
        if v>0:
            line(im,(231,445),(231+v*414,445),GOLD,2)
            ell(im,231+v*414,445,5,5,GOLD)
        tx(im,'谁肯奉诏？',432,539,67,LIGHT,sw(t,42.55,43.1),'bold',8)
    return im
def steel(t):
    im=still('emperor',t,44.15,48.18,(1.25,.57,.55),(1.95,.70,.64),.72,1.45)
    u=clip((t-45.75)/1.6)
    glint(im,940+940*u,742-309*u,sin(pi*u)**.5)
    return im
def memory(t):
    if t<51.5:
        im=still('gate',t,47.92,51.5,(1.87,.50,.65),(1.17,.51,.56),.48)
        patch(im,0,0,W,H,rgb('100d0c'),.44)
        v=sw(t,48.02,49.8)
        y=260-round(6*v)
        tx(im,'公 元',960,344,37,GOLD,1,'medium',10)
        tx(im,str(y),960,489,172,IV,1,'reg',13)
        tx(im,'六 年 前',960,645,54,IV,sw(t,49.15,49.8),'bold',12)
    elif t<54.86:
        im=still('bow',t,51.45,54.86,(1.52,.675,.56),(1.22,.59,.57))
        mark(im,'洛阳   /   西掖门南',t,51.6,54.87)
        leaves(im,t)
    elif t<58:
        im=still('bow',t,54.86,58,(1.013,.5,.5),(1.11,.47,.526));leaves(im,t)
    else:
        im=still('bow',t,58,64.56,(1.47,.371,.54),(1.87,.316,.48),.43)
        leaves(im,t)
        k=on(t,59.63,64.5,.43)
        if k>0:
            w=sw(t,59.55,60.34)
            # Soft falloff leaves the court context visible
            over(im,rgb('171717'),790,0,rightmask(),w*.62)
            brush(im,'吾人臣也',1374,457,111,clip((t-59.96)/2.04),2,.03)
            tx(im,'《三国志》卷四',1374,602,30,GOLD,k,'reg',6)
    return im
@cache(1)
def rightmask():return np.tile(np.linspace(0,255,W-790,dtype=np.uint8),(H,1))
def palace(t):
    im=still('court',t,72.9,86.6,(1.20,.48,.524),(1.009,.5,.5),.32)
    k=on(t,73.2,77.72,.46);k2=on(t,74.45,77.85,.44)
    cartouche(im,'东晋','司马睿',1460,670,t,73.32,77.96,60)
    cartouche(im,'琅琊王氏','王导',169,665,t,74.5,77.96,60)
    v=on(t,77.45,85.9,.66)
    if v>0:
        patch(im,0,0,W,H,rgb('091419'),.67*v)
        if t<82.9:
            for i,(c,u) in enumerate(zip("王与马共天下",[77.95,78.64,78.99,79.95,80.37,80.59])):
                k=sw(t,u,u+.35)*(1-sw(t,82.13,82.87))
                tx(im,c,[418,628,838,1082,1292,1502][i],473,148,IV,k,'kai',0,'c',.85,2)
            tx(im,'《晋书》卷九十八',960,680,31,GOLD,on(t,80.5,82.7,.3),'reg',6)
        if t>82.5:
            v=on(t,82.56,85.88,.5)
            tx(im,'王',557,446,153,IV,v,'kai',0,'c',.8,2)
            tx(im,'马',1362,446,153,IV,v,'kai',0,'c',.8,2)
            tx(im,'琅琊王氏',557,598,36,GOLD,v,'medium',7)
            tx(im,'司马皇室',1362,598,36,GOLD,v,'medium',7)
            tx(im,'共天下',960,475,61,GOLD,v,'bold',9)
    return im
def river1(t):
    im=still('river',t,86,90.6,(1.86,.349,.601),(1.21,.45,.56),.38)
    return im
def plain(t):
    im=still('steppe',t,90.26,95.68,(1.2,.574,.57),(1.01,.5,.5),.61,-1)
    return im
def river2(t):
    im=still('river',t,95.33,103.32,(1.55,.67,.51),(1.013,.506,.503),.47)
    # Far birds circle over the river
    for i in range(8):
        x=1410-59*(t-95.3)+i*26
        y=216+23*sin(.42*t+i*.35)+i*3
        shape=7*sin(t*5.8+i)
        line(im,(x-8,y+shape),(x,y),(36,48,55),2);line(im,(x,y),(x+7,y+shape),(36,48,55),2)
    return im
def compare(t):
    if t<104.62:
        return still('gate',t,102.68,104.62,(1.17,.5,.53),(1.07,.5,.5))
    if t<108.07:
        im=still('bow',t,104.5,108.15,(1.36,.384,.51),(1.64,.334,.52));leaves(im,t)
        mark(im,'公元 254 年   /   入宫',t,104.68,108.2,1350,174)
    else:
        im=still('emperor',t,108.07,112.02,(1.73,.369,.40),(1.15,.46,.48),.72)
        mark(im,'公元 260 年   /   出宫',t,108.1,111.86,1350,174)
    return im
def end(t):
    im=still('gate',t,111.69,120,(1.34,.491,.51),(1.04,.5,.515),.16)
    patch(im,0,0,W,H,rgb('081215'),.75)
    particles(im,t,.68)
    tx(im,'与 谁 共 天 下',960,277,47,GOLD,sw(t,112.24,113.3),'bold',9)
    u=clip((t-113.03)/2.24)
    brush(im,'天子拔剑',937,533,201,u,8,.076,IV)
    stamp(im,'第一集',1463,579,37,sw(t,114.67,115.14))
    w=sw(t,115.08,116.45)
    if w>0:
        line(im,(960-365*w,708),(960+365*w,708),col(GOLD,.77),1)
        tx(im,'公 元  2 2 0  年',960,785,41,GOLD,w,'reg',6)
    return im
chunks=[(0,gate,0),(5.73,king,.28),(13.56,troop,.14),(18.51,battle,.64),(26.16,eye,.31),(30.36,gen,.52),(36.07,note,.58),(44.16,steel,.33),(48,memory,.54),(64.45,mapshot,.8),(72.88,palace,.78),(86.28,river1,.67),(90.25,plain,.82),(95.59,river2,.89),(102.84,compare,.6),(111.96,end,.9)]
def draw(i,sub=True):
    t=i/30
    j=sum(a<=t for a,_,_ in chunks)-1
    if j+1<len(chunks) and t>chunks[j+1][0]-chunks[j+1][2]/2:j+=1
    a,fn,d=chunks[j]
    if j>0 and t<a+d/2:
        u=clip((t-a)/d+.5)
        orig=chunks[j-1][1](t);dest=fn(t)
        if j in (3,7,9,12,14,15):im=ink(orig,dest,u,j not in (9,15))
        else:im=cross(orig,dest,ease(u))
    else:im=fn(t)
    shade(im)
    if sub:
        for row in caps:
            if row['start']<=t<row['end']:
                s=row['text'].rstrip('，。')
                tx(im,s,960,960,50,LIGHT,1,'medium',2,'c',1,1)
                break
    if t<.44 or t>119.12:im=cv.convertScaleAbs(im,alpha=.06+.94*on(t,-.23,120.01,.80))
    return im
def make(n):
    a=n*150
    dest=f'parts/chunk{n:02}.ts'
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24','-framerate','30','-video_size','1920x1080','-i','-','-an','-vf','scale=out_color_matrix=bt709:flags=bilinear,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','17.5','-threads','2','-filter_threads','1','-g','60','-f','mpegts',dest]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(a,a+150):proc.stdin.write(memoryview(draw(i)))
    finally:
        proc.stdin.close()
        if proc.wait():raise RuntimeError(n)
    Path(dest+'.ok').touch()
    return n
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='test':
        Path('check').mkdir(exist_ok=True)
        for t in map(float,sys.argv[2:]):
            im=draw(round(t*30));cv.imwrite(f'check/{t:g}.jpg',cv.resize(im,(800,450),interpolation=cv.INTER_AREA))
    else:
        stamp0=time.time();Path('parts').mkdir(exist_ok=True)
        ids=[int(n) for n in sys.argv[1:]] or [n for n in range(24) if not Path(f'parts/chunk{n:02}.ts.ok').exists()]
        with concurrent.futures.ProcessPoolExecutor(5) as pool:
            for result in pool.map(make,ids): print(result,round(time.time()-stamp0),flush=True)

import sys; sys.path.insert(0,'tools')
import math, random, numpy as np, cv2
from PIL import Image, ImageDraw
from mdgfx import *
Q=4
class CV:
    def __init__(s,w,h,bg=(0,0,0,0)): s.w,s.h=w,h; s.im=Image.new('RGBA',(w*Q,h*Q),bg); s.d=ImageDraw.Draw(s.im)
    def poly(s,p,f): s.d.polygon([(x*Q,y*Q) for x,y in p],fill=f)
    def box(s,x0,y0,x1,y1,f,r=0):
        if x1>x0 and y1>y0: s.d.rounded_rectangle([x0*Q,y0*Q,x1*Q-1,y1*Q-1],r*Q,fill=f)
    def el(s,cx,cy,rx,ry,f): s.d.ellipse([(cx-rx)*Q,(cy-ry)*Q,(cx+rx)*Q-1,(cy+ry)*Q-1],fill=f)
    def line(s,p,f,w=1): s.d.line([(x*Q,y*Q) for x,y in p],fill=f,width=max(1,int(w*Q)),joint='curve')
    def out(s):
        a=np.asarray(s.im).astype(np.float32); al=a[...,3:]/255; f=cv2.resize(np.dstack([a[...,:3]*al,al]),(s.w,s.h),interpolation=cv2.INTER_AREA)
        al=f[...,3]; return np.dstack([np.clip(f[...,:3]/np.maximum(al[...,None],1e-3),0,255),(al>=.5)*255]).astype(np.uint8)
def grad(h,stops):
    ys=[a for a,_ in stops]; return np.stack([np.interp(np.arange(h),ys,[c[k] for _,c in stops]) for k in range(3)],1)
def put(img,rgba,x,y,wrap=True):
    h,w=rgba.shape[:2]; H,Wd=img.shape[:2]
    for i in range(w):
        X=x+i
        if wrap: X%=Wd
        elif not 0<=X<Wd: continue
        y0=max(0,-y); y1=min(h,H-y); col=rgba[y0:y1,i]; m=col[:,3]>0; seg=img[y+y0:y+y1,X]; seg[m]=col[m,:3]
# ================= FONDOS 512x224 =================
BULB=[(255,60,60),(255,220,60),(90,230,255)]   # luces que se animan por paleta (indices 13,14,15)
def bgA():
    """Barrio al atardecer"""
    W,H=512,224; st=[(0,(22,8,60)),(34,(64,20,104)),(62,(140,36,120)),(84,(226,84,100)),(104,(255,160,90)),(124,(255,214,130)),(224,(255,214,130))]
    sky=grad(H,st); img=np.repeat(sky[:,None],W,1)
    img=dither(img,26).astype(np.uint8)
    rnd=random.Random(5)
    for _ in range(26):
        x,y=rnd.randrange(W),rnd.randrange(2,46); img[y,x]=(255,240,220)
    # sol con franjas
    c=CV(96,96); c.el(48,48,40,40,(255,226,120)); c.el(48,44,34,32,(255,244,190)); s=c.out()
    for y,hh in ((58,2),(66,3),(75,4),(84,5)): s[y:y+hh]=0
    put(img,s,206,0)
    # nubes finas
    def cloud(w,h,c1,c2,seed):
        r=random.Random(seed); c=CV(w,h)
        for i in range(5):
            cx=w*(.2+.15*i); rr=h*(.28+.2*r.random()); c.el(cx,h*.62-r.random()*h*.2,rr*1.7,rr,c1)
        c.box(w*.06,h*.6,w*.94,h*.8,c1,h*.1); c.box(w*.14,h*.72,w*.86,h*.86,c2,2); return c.out()
    for x,y,w,h,sd in ((20,48,88,20,1),(340,40,96,22,2),(430,66,70,14,3),(130,70,64,12,4)): put(img,cloud(w,h,(246,120,130),(170,50,120),sd),x,y)
    # ciudad lejana, periodo 256
    c=CV(256,60); r=random.Random(8); x=0; base=(120,44,118)
    while x<256:
        w=r.choice((14,18,22,26)); h=r.randrange(14,41); w=min(w,256-x); c.box(x,60-h-8,x+w,60,base); c.box(x,60-h-8,x+2,60,(176,64,120))
        if r.random()<.4: c.box(x+w/2-.5,60-h-16,x+w/2+.7,60-h-8,base)
        for yy in range(int(60-h-4),56,6):
            for xx in range(int(x)+4,int(x+w)-3,5):
                if r.random()<.45: c.box(xx,yy,xx+2,yy+3,(255,200,110))
        x+=w
    o=c.out()
    for X in (0,256): put(img,o,X,84)
    img[140:]=base
    # azoteas con tanque y guirnalda, periodo 256
    c=CV(256,64); d1=(58,22,88); d2=(88,32,104); x=0; r=random.Random(21); tops=[]
    for w,h in ((52,30),(38,42),(60,24),(46,36),(60,28)):
        y=64-h; c.box(x,y,x+w,64,d1); c.box(x,y,x+w,y+3,d2); c.box(x,y+3,x+2,64,d2); tops.append((x,w,y))
        for yy in range(int(y)+9,60,11):
            for xx in range(int(x)+7,int(x+w)-8,12):
                lit=r.random()<.5; c.box(xx,yy,xx+6,yy+6,(255,200,110) if lit else (34,12,64)); c.box(xx+2.6,yy,xx+3.4,yy+6,d1)
        x+=w
    x,w,y=tops[0]; c.box(x+8,y-14,x+26,y-3,d1,2); c.box(x+10,y-3,x+12,y,d1); c.box(x+22,y-3,x+24,y,d1); c.box(x+8,y-12,x+11,y-4,d2,1)  # tanque de agua
    x,w,y=tops[2]; c.line([(x+40,y),(x+40,y-20)],d1,1.2); c.line([(x+32,y-19),(x+48,y-15)],d1,1); c.line([(x+34,y-14),(x+46,y-11)],d1,1) # antena
    x,w,y=tops[4]; c.box(x+14,y-12,x+24,y,d1); c.box(x+12,y-14,x+26,y-11,d2)
    o=c.out()
    for X in (0,256): put(img,o,X,122)
    img[180:]=d1
    for k in range(4):     # guirnaldas
        x0=k*128; 
        for i in range(0,128,1):
            yy=int(142+9*(1-((i-64)/64)**2)) ; img[yy,(x0+i)%W]=(24,10,50)
        for i in range(0,128,8):
            yy=int(142+9*(1-((i-64)/64)**2)); img[yy+1:yy+4,[(x0+i)%W,(x0+i+1)%W]]=BULB[(i//8)%3 if k%2==0 else (i//8)%3]
    # cercania: muro con plantas, periodo 128
    c=CV(128,44); g1=(26,10,56); g2=(44,18,76); r=random.Random(3)
    for i in range(9): c.el(i*16+r.random()*5,16+r.random()*6,12,11,g1)
    c.box(0,18,128,44,g1)
    for i in range(14): c.el(r.random()*128,14+r.random()*12,4,3,g2)
    o=c.out()
    for X in range(0,512,128): put(img,o,X,180)
    return img,[(0,14,0,0),(14,40,0,0),(54,46,8,24),(100,40,40,0),(140,40,88,0),(180,44,150,0)]
def bgB():
    """Rambla: cielo, nubes, costa y mar en perspectiva"""
    W,H=512,224; sky=grad(H,[(0,(20,96,220)),(40,(60,150,245)),(80,(140,210,255)),(104,(226,246,255)),(224,(226,246,255))]); img=dither(np.repeat(sky[:,None],W,1),22).astype(np.uint8)
    def cloud(w,h,seed):
        r=random.Random(seed); c=CV(w,h+4); pts=[(w*(.16+.17*i),h*(.62-.3*math.sin(math.pi*(i+.5)/5)),h*(.24+.12*r.random()+.1*math.sin(math.pi*(i+.5)/5))) for i in range(5)]
        for x,y,q in pts: c.el(x,y+2.5,q*1.35,q,(150,190,240))
        c.box(w*.06,h*.6,w*.94,h*.94,(150,190,240),h*.16)
        for x,y,q in pts: c.el(x,y,q*1.3,q*.95,(255,255,255))
        c.box(w*.08,h*.58,w*.92,h*.82,(255,255,255),h*.12); return c.out()
    for x,y,w,h,s in ((10,4,104,30,1),(200,10,84,24,2),(360,2,120,32,7)): put(img,cloud(w,h,s),x,y)
    for x,y,w,h,s in ((80,42,72,18,4),(290,44,80,20,5),(440,42,60,16,6)): put(img,cloud(w,h,s),x,y)
    for x,y,w,h,s in ((20,68,48,10,8),(150,70,56,11,9),(270,68,44,10,10),(390,70,60,11,11)): put(img,cloud(w,h,s),x,y)
    c=CV(256,30); r=random.Random(12); a1=(90,140,200); a2=(130,178,225)     # costa lejana
    for i in range(6): c.el(i*50,32,40,10,(70,150,160))
    x=20
    while x<236:
        w=r.choice((6,8,10,12)); h=r.randrange(6,23); c.box(x,28-h,x+w,30,a1); c.box(x,28-h,x+w*.4,30,a2); x+=w+r.choice((0,0,2,5))
    c.box(0,26,256,30,(70,150,160)); o=c.out()
    for X in (0,256): put(img,o,X,82)
    # mar: cada linea tendra su propio scroll
    sea=grad(112,[(0,(60,170,235)),(30,(20,120,220)),(111,(10,60,170))]); m=dither(np.repeat(sea[:,None],W,1),18).astype(np.uint8); r=random.Random(4)
    for y in range(0,112):
        p=y/111; n=int(10-7*p); L=3+22*p
        for k in range(n):
            x0=r.randrange(256); l=int(L*(.5+r.random())); col=((200,240,255) if r.random()<.5 else (110,205,250))
            if y%2==0 or p<.15:
                for X in ((0,256) if y<16 else (0,128,256,384)):
                    for i in range(l): m[y,(X+x0+i)%W]=col
    m[0]=(226,246,255); img[112:]=m
    return img,[(0,40,10,40),(40,26,18,24),(66,16,26,12),(82,30,36,0),(112,112,-1,0)]
def bg_index(img,bulbs):
    """15 colores; los bulbos ocupan 13..15 fijos"""
    if bulbs:
        P=palette(img,15,BULB,it=20); P=np.vstack([P[3:],P[:3]])
        # los colores de bulbo solo donde corresponde
        i=nearest(img,P); fl=img.reshape(-1,3); isb=np.zeros(len(fl),bool)
        for b in BULB: isb|=(fl==b).all(1)
        j=nearest(img,P[:12]); i=np.where(isb,i,j)
    else: P=palette(img,15,it=20); i=nearest(img,P)
    return (i+1).reshape(img.shape[:2]).astype(np.uint8),np.vstack([[0,0,0],P])
def night(P,keep=(),warm=True):
    o=np.array(P,float).copy(); L=o@np.array([.3,.59,.11])/255
    for i in range(1,16):
        if i in keep: continue
        if warm and L[i]>.74: o[i]=snap(np.array([219,219,255]) if L[i]>.92 else np.array([182,182,255])) if L[i]>.85 else snap(o[i])
        else: o[i]=snap(np.array([6,4,44])+(np.array([118,150,236])-np.array([6,4,44]))*L[i]**1.15*.95+(o[i]-L[i]*255)*.16)
    return o
# ================= PRIMER PLANO =================
PIT=0x7FFF
def blk(kind):
    c=CV(32,32); k=(60,16,40)
    if kind=='brick':
        c.box(0,0,32,32,k)
        for y in range(4):
            for x in ((-8,8,24) if y%2 else (0,16)):
                c.box(x+.8,y*8+.8,x+15.4,y*8+7.4,(206,92,56)); c.box(x+.8,y*8+.8,x+15.4,y*8+2.4,(250,156,96)); c.box(x+.8,y*8+6.2,x+15.4,y*8+7.4,(172,70,60))
        for q in ((0,0,32,1),(0,31,32,32),(0,0,1,32),(31,0,32,32)): c.box(*q,k)
    if kind=='gift':
        c.box(0,0,32,32,(70,0,30),3); c.box(1,1,31,31,(214,34,44),2.5); c.box(2,2,30,5,(255,120,110),1.5); c.box(1.5,26,30.5,31,(140,10,40),2)
        c.box(12,1,20,31,(255,206,60)); c.box(1,12,31,20,(255,206,60)); c.box(12,1,14,31,(255,246,190)); c.box(1,12,31,14,(255,246,190))
        for x in (10.5,21.5): c.el(x,16,6.4,5,(70,0,30)); c.el(x,16,5,3.6,(255,206,60)); c.el(x,15.4,2.6,1.6,(214,34,44))
        c.el(16,16,4.2,4.2,(70,0,30)); c.el(16,16,3,3,(255,246,190))
    if kind=='used':
        c.box(0,0,32,32,(30,20,50),3); c.box(1,1,31,31,(110,90,120),2.5); c.box(3,3,29,27,(150,130,150),2)
        for x in (7,25):
            for y in (7,25): c.el(x,y,2,2,(30,20,50))
    if kind=='stone': c.box(0,0,32,32,(150,130,150))
    o=c.out(); o[...,3]=255; return o
class Level:
    def __init__(s,W,base): s.W=W; s.H=np.full(W,PIT,int); s.grid=np.zeros((W//16,14),np.uint8); s.fg=np.zeros((224,W,4),np.uint8); s.ents=[]; s.base=base; s.rows=28; s.cany=(0,0); s.maxcam=0; s.prio=[]; s.loops=[]; s.deco=[]
    def ent(s,t,x,y=None,p=0): s.ents.append((int(x),int(y if y is not None else s.H[min(int(x),s.W-1)]),t,p))
    def paste(s,rgba,x,y): put(s.fg_rgb,rgba,x,y,False)
    def blocks(s,bx,by,txt):
        
        i=bx
        for ch in txt:
            if ch=='=': s.grid[i,by]=5; i+=1; continue
            if ch in 'BGP':
                if ch=='P': s.ent('CHIPBOX',i*16,by*16)
                for qx in (0,1):
                    for qy in (0,1): s.grid[i+qx,by+qy]={'B':2,'G':3,'P':3}[ch]|(qx*2+qy)<<4
            i+=2
def over(dst,src,x,y):
    h,w=src.shape[:2]
    x0=max(0,x);x1=min(dst.shape[1],x+w);y0=max(0,y);y1=min(dst.shape[0],y+h)
    if x1<=x0 or y1<=y0: return
    a=src[y0-y:y1-y,x0-x:x1-x]; m=a[...,3]>0; dst[y0:y1,x0:x1][m]=a[m]
def gifts(L,x,y,n,dx=20,arc=0):
    for i in range(n): L.ent('GIFT',x+i*dx,y-(arc*math.sin(math.pi*i/max(1,n-1)) if arc else 0))
def lamp(h=70):
    c=CV(48,h); k=(30,20,50); g=(96,84,120)
    c.box(22,14,26,h,k); c.box(23,14,24.4,h,g); c.box(19,h-6,29,h,k,1); c.line([(24,14),(10,9)],k,2); c.line([(24,14),(38,9)],k,2)
    for x in (9,39): c.box(x-5,6,x+5,9,k,1); c.el(x,12,4.4,4.6,k); c.el(x,12,3.3,3.5,(255,206,60)); c.el(x-.8,11,1.6,1.7,(255,246,190))
    c.poly([(18,20),(30,20),(27,25),(30,30),(24,27),(18,30),(21,25)],(214,34,44)); return c.out()
def chimney(w,h):
    c=CV(w+8,h); k=(60,16,40); c.box(4,8,w+4,h,k)
    for j,y in enumerate(range(12,h,6)):
        for x in range(-6 if j%2 else 0,w,12): 
            a,b=max(5,x+5),min(w+3,x+16); c.box(a,y+.4,b,y+5.2,(206,92,56) if (x//12+j)%3 else (172,70,60)); c.box(a,y+.4,b,y+1.6,(250,156,96))
    c.box(0,0,w+8,13,k,1); c.box(1,1,w+7,11.5,(220,200,190),1); c.box(1,7,w+7,11.5,(172,148,152),1); c.box(6,2,w+2,4.5,(30,20,50),1)
    return c.out()
def xtree():
    import art; t=art.tree(1); return t
def gate(word="META"):
    """Arco de META con guirnaldas"""
    c=CV(112,112); k=(30,20,50)
    for x in (4,94): 
        c.box(x,24,x+14,112,k,2)
        for i in range(11): y=26+i*8; c.poly([(x+1.5,y+4),(x+12.5,y-1),(x+12.5,y+3.5),(x+1.5,y+8.5)],(214,34,44) if i%2 else (255,246,230))
    c.box(0,4,112,32,k,5); c.box(2,6,110,30,(214,34,44),4); c.box(5,9,107,27,(120,10,40),3)
    # letras META
    P={'M':["X...X","XX.XX","X.X.X","X...X","X...X"],'E':["XXXX.","X....","XXX..","X....","XXXX."],'T':["XXXXX","..X..","..X..","..X..","..X.."],'G':[".XXXX","X....","X..XX","X...X",".XXXX"],'O':[".XXX.","X...X","X...X","X...X",".XXX."],'L':["X....","X....","X....","X....","XXXXX"],'A':[".XXX.","X...X","XXXXX","X...X","X...X"]}
    x=14
    for ch in word:
        for r,row in enumerate(P[ch]):
            for q,z in enumerate(row):
                if z=='X': c.box(x+q*3.6,10.4+r*3.1,x+q*3.6+3.7,10.4+r*3.1+3.2,(255,246,190) if r<2 else (255,206,60))
        x+=22
    for i in range(10): c.el(7+i*11,4.5,2.6,2.6,k); c.el(7+i*11,4.5,1.8,1.8,((255,206,60),(255,246,230))[i%2])
    return c.out()
def levelA():
    n=236; L=Level(n*16,192); H=L.H
    def G(a,b,y): H[a*16:b*16]=y
    G(0,24,192);G(27,46,192);G(46,52,176);G(52,58,160);G(61,76,192);G(80,92,192);G(92,95,176);G(95,98,160);G(98,101,144);G(105,122,192);G(125,134,176);G(137,160,192);G(164,170,176);G(173,179,160);G(182,n,192)
    chim=[(14,2,32),(36,2,32),(68,2,32),(88,2,32),(112,2,32),(148,2,32),(192,2,32)]
    for bx,w,h in chim: H[bx*16:(bx+w)*16]=H[bx*16]-h
    for x,y,t in ((9,6,'P'),(19,6,'BG'),(42,6,'G'),(53,4,'BG'),(63,6,'G'),(73,6,'BB'),(82,6,'P'),(108,6,'BG'),(117,6,'G'),(128,5,'BG'),(139,6,'P'),(154,6,'BG'),(166,5,'G'),(185,6,'GG')): L.blocks(x,y,t)
    for x,y in ((59,8),(77,8),(102,7),(161,8)): L.blocks(x,y,'===')
    gifts(L,150,186,4);gifts(L,24*16-8,150,4,20,24);gifts(L,30*16,186,3);gifts(L,47*16,166,4);gifts(L,58*16-6,130,4,20,22);gifts(L,62*16,186,4);gifts(L,76*16,150,5,18,26);gifts(L,92*16+8,160,3,24);gifts(L,101*16,104,4,20,20)
    gifts(L,107*16,186,5);gifts(L,122*16,140,4,18,24);gifts(L,126*16,166,5);gifts(L,134*16,140,4,18,24);gifts(L,145*16+12,186,4);gifts(L,160*16+4,140,4,20,24);gifts(L,170*16,120,4,18,24);gifts(L,179*16,110,4,18,24);gifts(L,185*16,186,4)
    for x in (23,31,44,66,74,91,109,119,141,156,187): L.ent('TRITU',x*16)
    for x,y in ((40,84),(56,74),(79,86),(100,64),(135,80),(163,84)): L.ent('NUBOT',x*16,y)
    for x in (50,86,110,131,147,158,168): L.ent('IMAN',x*16)
    for x,p in ((26,0),(36,1),(54,2),(70,0),(78,2),(94,3),(104,0),(124,1),(134,2),(146,3),(160,4),(175,2),(183,1)): L.ent('FLY',x*16,0,p)
    L.ent('CHORI',96*16+8); L.ent('CHORI',47*16); L.ent('CHORI',133*16); L.ent('CHORI',197*16); L.ent('TREE',80*16+24); L.ent('TREE',138*16)
    L.boss=204*16; L.goal=230*16; L.end=n*16; L.start=48
    rgb=np.zeros((224,L.W,4),np.uint8)
    for x in (4,30,56,66,90,108,132,156,186,198,224): over(rgb,lamp(),x*16-16,int(H[x*16])-70)
    t=xtree()
    for x in (10,32,71,120,144,222): over(rgb,t,x*16,int(H[x*16])-49)
    L.gate=(L.goal-56,192-112)
    # terreno
    br=blk('brick'); br[:]=np.vstack([br[1:17]]*2) if 0 else br; c=CV(16,32); 
    top=CV(32,12); top.box(0,0,32,12,(30,20,50)); 
    for i in range(4): top.box(i*8+.3,1,i*8+7.5,8,(214,80,70) if i%2 else (190,60,66),2); top.box(i*8+1.2,1.4,i*8+5,3,(255,150,120),1)
    top.box(0,9,32,11,(220,200,190)); top=top.out(); top[...,3]=255
    cimg={w*100+h:chimney(w*16,h+0) for _,w,h in chim}; chx=set()
    for bx,w,h in chim: chx|=set(range(bx*16,(bx+w)*16))
    for x in range(L.W):
        y=int(H[x]) if x not in chx else None
        if y is None: y=192 if True else 0
        if x in chx:
            for bx,w,h in chim:
                if bx*16<=x<(bx+w)*16: y=int(H[bx*16])+h
        if y>=224: continue
        yy=np.arange(y,224); rgb[y:,x]=br[(yy%16)+(8 if 0 else 0),x%32]; dk=yy-y>=28
        rgb[y:,x][dk]=(br[(yy%16)+(8 if 0 else 0),x%32]*np.array([.62,.55,.75,1]))[dk].astype(np.uint8)
        e=min(12,224-y); rgb[y:y+e,x]=top[:e,x%32]
        # bordes
        for s in (-1,1):
            if 0<=x+s<L.W and x not in chx and (x+s) not in chx and H[x+s]>y+8: rgb[y:,x]=(30,20,50,255)
    for bx,w,h in chim: over(rgb,cimg[w*100+h],bx*16-4,int(H[bx*16]))
    L.rgb=rgb; L.fgpal=None; return L
def palm(h,seed=1):
    c=CV(88,h); r=random.Random(seed); k=(20,30,60); cx,cy=44,26
    pts=[(44+math.sin(i/10*1.6)*-7+7*math.sin(1.6),h-(h-cy)*i/10) for i in range(11)]; pts=[(x-pts[-1][0]+44,y) for x,y in pts]
    for i in range(10): c.line([pts[i],pts[i+1]],k,7.4-i*.25)
    for i in range(10): c.line([pts[i],pts[i+1]],(176,112,72),5-i*.2); 
    for i in range(1,10): x,y=pts[i]; c.line([(x-2.4,y),(x+2.4,y-1)],(110,60,60),1.1)
    def frond(a,L,col,w):
        p=[]
        for t in range(9): u=t/8; p.append((cx+math.cos(a)*L*u,cy-math.sin(a)*L*u*.8+22*u*u))
        up=[(x,y-w*math.sin(math.pi*min(1,(i+1)/9))) for i,(x,y) in enumerate(p)]; dn=[(x,y+w*.8*math.sin(math.pi*min(1,(i+.6)/9))) for i,(x,y) in enumerate(p)]
        c.poly(up+dn[::-1],col)
    for a in (2.95,.2,2.4,.75,1.85,1.25): frond(a,40,k,6.2)
    for a in (2.95,.2,2.4,.75,1.85,1.25): frond(a,38.5,(0,130,96),4.6)
    for a in (2.95,.2,2.4,.75,1.85,1.25): frond(a,36,(60,200,110),2)
    for dx,dy,q in ((-4,3,0),(3,4,1),(0,7,2)): c.el(cx+dx,cy+dy,3.2,3.2,k); c.el(cx+dx,cy+dy,2.3,2.3,((214,34,44),(255,206,60),(255,255,255))[q])
    return c.out()
LR,LT=80,20          # radio interior y espesor del rulo
def skin(u,d,tip=99.):
    """color de la pista segun avance u (px) y profundidad perpendicular d (px). Arrays numpy"""
    o=np.empty(d.shape+(3,),np.float32); o[:]=(96,80,130)
    def P(m,c): o[m]=c
    P(d<40,(150,120,160)); P((d>=31)&(d<33),(96,80,130)); P((d>=25)&(d<26.5),(200,170,196)); P((d>=33)&(d<34.4),(200,170,196))
    P(d<24.6,(20,30,60)); P(d<23.2,(250,236,214)); P(np.abs(d-16.2-3.0*np.cos(2*np.pi*u/32))<1.7,(224,36,52))
    P(d<9.4,(0,130,96)); P(d<7,(60,200,110)); P(d<3.4,(190,250,130)); P(d<1.3,(20,30,60)); return o
def rampterrain(rgb,H,n=4):
    """suelo suavizado: la profundidad es la distancia real a la superficie"""
    h,W=rgb.shape[:2]; pit=H>=PIT; Hf=H.astype(np.float64).copy(); ix=np.arange(W); ok=ix[~pit]
    j=np.clip(np.searchsorted(ok,ix),0,len(ok)-1); l=ok[np.clip(j-1,0,None)]; r=ok[j]; near=np.where(abs(ix-l)<=abs(r-ix),l,r); Hf=H[near]; B,M=256,56
    for x0 in range(0,W,B):
        w=min(B,W-x0); xs=x0-M+(np.arange((w+2*M)*n)+.5)/n; i=np.clip(np.floor(xs-.5).astype(int),0,W-1); k=np.clip(i+1,0,W-1); t=np.clip(xs-.5-i,0,1); f=np.clip(np.floor(xs).astype(int),0,W-1)
        y=np.where(abs(Hf[i]-Hf[k])>4,Hf[f],Hf[i]*(1-t)+Hf[k]*t); p=pit[f]
        y0=max(0,int(y.min())-8); H2=h-y0; Y=y0+(np.arange(H2*n)+.5)/n; g=(Y[:,None]>=y[None]).astype(np.uint8)
        d=cv2.distanceTransform(g,cv2.DIST_L2,5)/n; col=skin(np.broadcast_to(xs,d.shape),d); al=g.astype(bool)&~p[None]
        e=np.zeros(len(xs),bool)
        for q in range(1,6): e|=np.roll(p,q)|np.roll(p,-q)
        col[:,e]=(20,30,60); c0=M*n; col=col[:,c0:c0+w*n]; al=al[:,c0:c0+w*n]
        A=al.reshape(H2,n,w,n).mean((1,3)); C_=(col*al[...,None]).reshape(H2,n,w,n,3).sum((1,3))/np.maximum(al.reshape(H2,n,w,n).sum((1,3)),1)[...,None]
        m=A>=.5; rgb[y0:,x0:x0+w][m]=np.dstack([C_,np.full(A.shape,255.)])[m].astype(np.uint8)
def loopimg():
    """rulo que nace del piso: la pista sube curvandose y dos faldones lo unen al suelo. Centro en x=152, piso en la ultima fila"""
    W,H=304,2*LR+LT+2; n=3; yy,xx=np.mgrid[0:H*n,0:W*n].astype(np.float32); x=(xx+.5)/n-152; y=(yy+.5)/n-(H-LR)
    r=np.hypot(x,y); th=np.arctan2(x,y); k=np.array((20,30,60.)); out=np.zeros((H*n,W*n,4),np.float32)
    def put_(m,c): out[m]=np.r_[np.asarray(c,float),255]
    d=r-LR; R2=LR+LT; fr=46.; cxf=math.sqrt((R2+fr)**2-(LR-fr)**2)
    # faldones: zona entre el piso, el circulo exterior y un arco tangente
    rf=np.hypot(abs(x)-cxf,y-(LR-fr)); fil=(r>=R2-1)&(abs(x)<cxf)&(y>(LR-fr))&(rf>fr)&(abs(x)>20)
    fil|=(r>=R2-1)&(abs(x)<cxf)&(y>0)&(rf>fr)&((abs(x)-cxf)*(LR-fr)-(y-(LR-fr))*(-cxf)>0)&(y>LR-fr-30)&(abs(x)<R2+2)
    put_(fil,(150,120,160)); rim=fil&(rf<fr+3.6); put_(rim,(60,200,110)); put_(fil&(rf<fr+1.2),k)
    m=(d>=0)&(d<LT); u=th*16*32/(2*math.pi); S_=skin(u,np.where(d<9.4,d,np.where(d<LT-1.4,9.4+(d-9.4)*(13.8/(LT-10.8)),24)).astype(np.float32)); out[m]=np.dstack([S_,np.full(d.shape,255,np.float32)])[m]
    # pierna izquierda = atras (mas oscura): deja claro por donde se entra
    back=(x<0)&(y>LR*.25)&((r>=LR)|fil); out[...,:3][back]*=np.array((.62,.66,.86))
    a=out.reshape(H,n,W,n,4); al=a[...,3].mean((1,3)); rgb=(a[...,:3]*a[...,3:]).sum((1,3))/np.maximum(a[...,3].sum((1,3)),1)[...,None]
    return np.dstack([np.clip(rgb,0,255),(al>127)*255]).astype(np.uint8)
def terrain(rgb,H,lay,solid,k,depth=40,bot=None):
    h=rgb.shape[0]
    for x in range(rgb.shape[1]):
        y=int(H[x])
        if y>=h: continue
        d=np.arange(h-y); d2_=np.where(d<24,d,24+(d-24)%16); col=lay[np.minimum(d2_,47),x%32].copy(); col[d>=depth]=np.array(solid+(255,),np.uint8); rgb[y:,x]=col
        for q in (-1,1):
            if 0<=x+q<rgb.shape[1] and H[x+q]>y+8: rgb[y:,x]=k+(255,)
class Seg:
    def __init__(s,y): s.H=[]; s.y=y
    def F(s,n): s.H.extend([s.y]*n); return s
    def S(s,n,num,den):
        b=s.y; s.H.extend([int(round(b+(i+1)*num/den)) for i in range(n)]); s.y=s.H[-1]; return s
    RAD=135.8
    def con(s,up=1):   # llano -> 45 grados, concavo (subiendo)  96x40
        b=s.y; s.H+= [b-(s.RAD-math.sqrt(s.RAD**2-(i+.5)**2)) for i in range(96)]; s.y=b-40; return s
    def conv(s):       # 45 -> llano (cresta)
        b=s.y-40; s.H+=[b+(s.RAD-math.sqrt(s.RAD**2-(95.5-i)**2)) for i in range(96)]; s.y=b; return s
    def crest(s):      # llano -> 45 bajando
        b=s.y; s.H+=[b+(s.RAD-math.sqrt(s.RAD**2-(i+.5)**2)) for i in range(96)]; s.y=b+40; return s
    def vall(s):       # 45 bajando -> llano
        b=s.y+40; s.H+=[b-(s.RAD-math.sqrt(s.RAD**2-(95.5-i)**2)) for i in range(96)]; s.y=b; return s
    def line(s,n,dr):  # recta de 45: dr=-1 sube
        b=s.y; s.H+=[b+dr*(i+.5) for i in range(n)]; s.y=b+dr*n; return s
    def wave(s,dr):    # loma suave 96x24
        b=s.y; s.H+=[b+dr*12*(1-math.cos(math.pi*(i+.5)/96)) for i in range(96)]; s.y=b+dr*24; return s
    def P(s,n,y): s.H.extend([PIT]*n); s.y=y; return s
    def X(s): return len(s.H)
def levelB():
    T=Seg(336); F,S,P,X=T.F,T.S,T.P,T.X; mk={}
    up=lambda n=0:(T.con(),T.line(n,-1) if n else 0,T.conv()); dn=lambda n=0:(T.crest(),T.line(n,1) if n else 0,T.vall()); wv=T.wave
    F(384); wv(1); F(64); wv(-1); F(64); up(); F(64); dn(); F(96)
    mk['sp1']=X(); F(192); mk['loop1']=X()+160; F(448)
    T.con(); T.line(32,-1); mk['ramp1']=X(); P(128,336); F(224); wv(-1); wv(1); wv(-1); wv(1); F(64); P(64,312); F(160); wv(1); F(64)
    mk['ck1']=X(); mk['sp2']=X()+60; F(256); mk['loop2']=X()+160; F(448)
    up(); F(160); mk['peak']=X(); mk['ck2']=X()-110
    mk['cx0']=X(); dn(256); mk['bot']=X(); F(224); T.con(); mk['climb']=X(); T.line(320,-1); mk['cx1']=X(); mk['ramp2']=X()
    P(160,336); F(320)
    mk['sp3']=X(); F(192); mk['loop3']=X()+160; F(320); mk['loop4']=X()+160; F(416); up(); F(32); dn(); F(128)
    while X()%16: F(1)
    mk['boss']=X()+60; F(60+320+420)
    while X()%16: F(1)
    HF=np.array(T.H,float); H=np.round(HF).astype(int); print('rambla: alturas',H.min(),H[H<PIT].max(),mk)
    L=Level(len(H),336); L.W=len(H); L.H=H; L.start=60; L.boss=mk['boss']; L.goal=(L.W-110)//8*8; L.rows=80; L.cany=(mk['cx0']-40,mk['cx1']-30); L.maxcam=160; L.nfix=1
    g=lambda x,n,dx=24,up=8:[L.ent('GIFT',x+i*dx,H[min(L.W-1,x+i*dx)]-up) for i in range(n)]
    for k in ('loop1','loop2','loop3','loop4'): L.loops.append((mk[k]//8*8,int(H[mk[k]])))
    for k in ('sp1','sp2','sp3'): L.ent('BOOST',mk[k]+30)
    for x in (200,460,640): g(x,5)
    for cx,b_ in L.loops:
        for i in range(9): a=math.pi*(.25+i*1.5/8); L.ent('GIFT',cx+math.sin(a)*56,b_-LR+math.cos(a)*56+8)
    r1=mk['ramp1']; gifts(L,r1+6,int(H[r1-1])-34,5,22,20)
    pk=mk['peak']; g(pk+60,10,32,14); g(mk['bot']+20,4,30); L.ent('BOOST',mk['bot']+160); cb=mk['climb']
    for q in (32,128,224): L.ent('BOOST',cb+q,None,1)
    g(cb+64,2,24,20); g(cb+160,2,24,20); g(cb+256,2,24,20)
    r2=mk['ramp2']; gifts(L,r2+10,int(H[r2-1])-60,8,26,46)
    for x in (r1+160,r1+720,r2+230,mk['loop4']+260): g(x,4)
    for x,t in ((r1+210,'TRITU'),(r1+600,'TRITU'),(mk['loop1']+250,'TRITU'),(mk['loop2']+230,'TRITU'),(r2+320,'TRITU'),(mk['loop4']+240,'TRITU')): L.ent(t,x)
    for x in (620,mk['loop2']+260,r2+400): L.ent('NUBOT',x,int(H[x])-100)
    for i,x in enumerate((700,r1+440,mk['loop2']+200,mk['loop4']+330)): L.ent('FLY',x,0,(0,1,0,2)[i])
    L.ent('TREE',mk['ck1']+10); L.ent('TREE',mk['ck2']); L.ent('TREE',r2+290); L.ent('CHORI',mk['ck1']-30); L.ent('CHORI',r2+260); L.ent('CHORI',mk['boss']-40)
    rgb=np.zeros((640,L.W,4),np.uint8); p1=palm(92); p2=p1[:,::-1]; t=xtree(); lp=lamp(64)
    flat=lambda x,w:(lambda s:s.max()==s.min() and s.max()<PIT)(H[max(0,x):x+w]); rnd=random.Random(2); x=40
    while x<L.W-190:
        if flat(x-4,40) and not any(abs(x-cx)<175 for cx,_ in L.loops):
            b=int(H[x+10]); q=rnd.randrange(5); Xx=x//8*8
            if q<3: over(rgb,(p2,p1,p1)[q],Xx-36,b-92)
            else: over(rgb,lp,Xx-16,b-64)
            x+=rnd.choice((120,144,168))
        else: x+=24
    rg=loopimg(); L.prio=[]
    for cx,b in L.loops: over(rgb,rg,cx-152,b-rg.shape[0]+1); L.prio.append((cx+40,cx+130,b-LR-LT,b-1))
    L.gate=(L.goal-56,int(H[L.goal])-112); L.rgb=rgb
    rampterrain(rgb,HF); L.grid=np.zeros((1,14),np.uint8); return L
# ================= nivel C: el castillo de la era 3D =================
def ptree(h=72):
    """arbol redondito de copa esponjosa"""
    c=CV(56,h); k=(16,60,40); 
    c.poly([(23,h-26),(33,h-26),(34,h-5),(39,h),(17,h),(22,h-5)],(70,40,40)); c.poly([(25,h-26),(31,h-26),(32,h-4),(24,h-4)],(176,112,72)); c.box(28,h-26,31,h-6,(130,76,60))
    B=[(28,14,12),(15,22,11),(41,22,11),(11,34,10),(45,34,10),(28,30,16),(20,42,10),(36,42,10)]
    for x,y,r in B: c.el(x,y,r+1.2,r*.95+1.2,k)
    for x,y,r in B: c.el(x,y,r,r*.95,(24,130,64))
    for x,y,r in B: c.el(x-1.2,y-2,r*.8,r*.7,(60,186,84))
    for x,y,r in B[:6]: c.el(x-2.4,y-4,r*.46,r*.34,(160,232,110))
    return c.out()
def flowers():
    c=CV(40,14)
    for x,col in ((6,(224,36,52)),(16,(255,206,60)),(26,(250,250,255)),(35,(224,36,52))):
        c.line([(x,14),(x,7)],(24,130,64),1.4)
        for a in range(5): c.el(x+math.cos(a*1.256)*2.6,5+math.sin(a*1.256)*2.6,1.8,1.8,col)
        c.el(x,5,1.4,1.4,(255,246,190) if col!=(255,206,60) else (224,36,52))
    return c.out()
def bgC():
    W,H=512,224; sky=grad(H,[(0,(70,150,240)),(50,(130,200,255)),(96,(206,238,255)),(224,(206,238,255))]); img=dither(np.repeat(sky[:,None],W,1),22).astype(np.uint8)
    def cloud(w,h,sd):
        r=random.Random(sd); c=CV(w,h+3)
        for q,col in ((2.5,(160,200,240)),(0,(255,255,255))):
            rr=random.Random(sd)
            for i in range(6): c.el(w*(.14+.145*i),h*(.6-.28*math.sin(math.pi*(i+.5)/6))+q,h*(.3+.14*rr.random()),h*(.26+.1*rr.random()),col)
            c.box(w*.05,h*.6+q,w*.95,h*.84+q,col,h*.1)
        return c.out()
    for x,y,w,h,sd in ((10,6,96,26,1),(190,10,80,22,3),(380,4,108,28,6)): put(img,cloud(w,h,sd),x,y)
    # colinas facetadas (guino a los poligonos)
    def facets(y0,amp,per,c1,c2,c3,base,hh):
        c=CV(per,hh); pts=[0,.55,1,.4,.8,.15,0]; n=len(pts)-1
        for i in range(n):
            xa,xb=per*i/n,per*(i+1)/n; ya,yb=hh*.75-amp*pts[i],hh*.75-amp*pts[i+1]
            c.poly([(xa,hh),(xa,ya),(xb,yb),(xb,hh)],c2 if i%2 else c1); c.poly([(xa,ya),(xb,yb),((xa+xb)/2,hh)],c3 if i%2 else c2)
        o=c.out()
        for X in range(0,W,per): put(img,o,X,y0)
    facets(84,34,256,(120,196,190),(140,212,196),(104,180,184),0,60); img[138:]=(120,196,190)
    # castillo original: torres de discos, techos violetas, roseton de CD
    c=CV(184,104); k=(60,50,110); st=(226,216,240); sh=(180,168,214); rf=(120,70,190); rl=(170,120,232); g=(255,214,90)
    def tower(x,w,y,rh):
        c.box(x-1,y-1,x+w+1,104,k); c.box(x,y,x+w,104,st); c.box(x+w*.62,y,x+w,104,sh)
        for yy in range(int(y)+10,104,9): c.box(x,yy,x+w,yy+1,sh)
        c.poly([(x-5,y+1),(x+w/2,y-rh-1.5),(x+w+5,y+1)],k); c.poly([(x-3,y),(x+w/2,y-rh),(x+w+3,y)],rf); c.poly([(x-3,y),(x+w/2,y-rh),(x+w*.45,y)],rl)
        c.el(x+w/2,y-rh-2,1.8,1.8,g); c.box(x+w/2-2.5,y+12,x+w/2+2.5,y+21,k,2); c.box(x+w/2-1.5,y+13,x+w/2+1.5,y+20,g,1)
    tower(10,20,50,30); tower(154,20,50,30); tower(44,18,40,26); tower(122,18,40,26)
    c.box(28,61,156,104,k); c.box(29,62,155,104,st)
    for x in range(30,154,10): c.box(x,57,x+6,63,k); c.box(x+1,58,x+5,64,st)
    for yy in (74,84,94): c.box(29,yy,155,yy+1,sh)
    tower(74,36,34,30)
    c.el(92,52,13,13,k); c.el(92,52,11.6,11.6,(236,236,250))
    for a,col in ((-70,(110,214,255)),(-40,(255,170,220)),(-10,g),(110,(110,214,255)),(140,(255,170,220)),(170,g)): c.d.pieslice([(92-11)*Q,(52-11)*Q,(92+11)*Q,(52+11)*Q],a,a+22,fill=col)
    c.el(92,52,4,4,k); c.el(92,52,2.8,2.8,st)
    c.box(82,78,102,104,k,9); c.box(84,80,100,104,(110,64,70),7); c.box(91.4,80,92.6,104,k); c.el(89,94,1,1,g); c.el(95,94,1,1,g)
    for x,y in ((20,20),(164,20),(92,2)): c.line([(x,y),(x,y-1)],k)
    put(img,c.out(),164,42)
    facets(124,14,128,(70,170,100),(90,190,104),(54,150,92),0,30); img[146:]=(70,170,100)
    # arboleda
    c=CV(128,40); r=random.Random(9)
    for i in range(9): x=i*15+r.random()*5; y=14+r.random()*7; c.el(x,y,11,10,(30,110,84)); 
    for i in range(9): x=i*15+r.random()*5; y=13+r.random()*6; c.el(x,y,6,4,(46,140,92))
    c.box(0,18,128,40,(30,110,84)); o=c.out()
    for X in range(0,512,128): put(img,o,X,148)
    # foso con reflejos
    img[176:]=(40,130,220); rr=random.Random(3)
    for y in range(178,224,2):
        for q in range(5):
            x0=rr.randrange(128); l=4+(y-176)//4
            for X in range(0,512,128):
                for i in range(l): img[y,(X+x0+i)%512]=(140,214,255) if q%2 else (206,238,255)
    img[176]=(206,238,255); return img,None
def levelC():
    T=Seg(192); F,S,P,X=T.F,T.S,T.P,T.X; mk={}
    F(384); S(64,-1,4); F(160); S(32,-1,2); mk['h1']=X(); F(192); S(64,1,2); F(176); mk['p1']=X(); P(64,192); F(224); S(64,-1,2); mk['h2']=X(); F(144); mk['p2']=X(); P(96,160); F(160); S(64,-1,4); mk['h3']=X(); F(144); S(96,1,2); mk['f3']=X(); F(272); mk['p3']=X(); P(64,176); F(208); P(64,160); mk['h4']=X(); F(176); S(64,1,2); F(304); S(64,-1,2); F(96); S(64,1,2); F(64)
    while X()%16: F(1)
    mk['boss']=X(); F(60+320+420)
    while X()%16: F(1)
    H=np.array(T.H); L=Level(len(H),192); L.H=H; L.start=60; L.boss=mk['boss']; L.goal=(L.W-110)//8*8; print('castillo',mk)
    c16=lambda x:int(x)//16
    for x,t in ((160,'G'),(288,'BG'),(mk['h1']+80,'G'),(mk['p1']+120,'BG'),(mk['h2']+40,'G'),(mk['p2']+170,'G'),(mk['h3']+50,'GB'),(mk['f3']+100,'BG'),(mk['p3']+120,'G'),(mk['h4']+60,'G'),(mk['h4']+340,'GG')):
        y=int(H[x+16]); L.blocks(c16(x),(y-96)//16,t)
    for k,y in (('p2',10),): L.blocks(c16(mk[k]+16),y,'====')
    g=lambda x,n,dx=22,up=8:[L.ent('GIFT',x+i*dx,min(H[x+i*dx],400)-up) for i in range(n)]
    for x in (210,400,mk['h1']+20,mk['p1']+80,mk['p2']+120,mk['h3']+20,mk['f3']+40,mk['h4']+20,mk['h4']+300): g(x,5)
    for k in ('p1','p2','p3'): gifts(L,mk[k]-10,132,5,20,24)
    for x in (470,mk['f3']+190,mk['h4']+470): gifts(L,x,48,4,22,10)
    for x in (560,mk['p1']+230,mk['f3']+200,mk['h4']+360): L.ent('TRITU',x)
    for x in (mk['h2']+110,mk['p3']+200): L.ent('IMAN',x)
    for x,y in ((mk['h1']+260,90),(mk['h3']+190,74)): L.ent('NUBOT',x,y)
    for x,p in ((700,0),(mk['p1']+320,2),(mk['f3']-20,0),(mk['p3']+100,1),(mk['h4']+250,0)): L.ent('FLY',x,0,p)
    L.ent('TREE',mk['p2']+116); L.ent('TREE',mk['h4']+30); L.ent('CHORI',mk['p1']+90); L.ent('CHORI',mk['h3']+120); L.ent('CHORI',mk['boss']+10); L.ent('SPRING',mk['p1']-60)
    rgb=np.zeros((224,L.W,4),np.uint8); t1=ptree(); t2=ptree(60); fl=flowers(); rnd=random.Random(4); x=24
    flat=lambda x,w:(lambda s:s.max()==s.min() and s.max()<PIT)(H[max(0,x):x+w])
    while x<L.W-190:
        X_=x//8*8
        if flat(X_+6,44):
            b=int(H[X_+20]); q=rnd.randrange(4)
            if q<2: over(rgb,t1 if q else t2,X_,b-(72 if q else 60))
            else: over(rgb,fl,X_+4,b-13)
            x+=rnd.choice((72,96,120))
        else: x+=24
    L.gate=(L.goal-56,int(H[L.goal])-112); L.rgb=rgb
    lay=CV(32,48); k=(24,50,44); lay.box(0,0,32,48,(190,130,84)); lay.box(0,0,32,12,(60,186,84)); lay.box(0,0,32,1,k); lay.box(0,1,32,4,(160,232,110))
    for i in range(3): lay.el(i*16,11,8,6,(24,130,64)); lay.el(i*16,9.6,7.6,5.6,(60,186,84))
    lay.box(0,1,32,4,(160,232,110))
    for x0 in (0,16):
        lay.poly([(x0,24),(x0+16,24),(x0+8,32)],(214,156,100)); lay.poly([(x0,24),(x0+8,32),(x0,32)],(160,104,72)); lay.poly([(x0+8,40),(x0,32),(x0+16,32)],(214,156,100)); lay.poly([(x0+16,24),(x0+16,32),(x0+8,32)],(176,116,78))
    lay=lay.out(); lay[...,3]=255; terrain(rgb,H,lay,(160,104,72),k,depth=48); return L
def finish(L):
    """dibuja bloques estaticos e indexa"""
    over(L.rgb,gate('META'),*L.gate); en=L.rgb[:,L.gate[0]:L.gate[0]+112].copy(); over(en,gate('GOAL'),0,L.gate[1])
    aw=CV(16,16); aw.box(0,0,16,9,(30,20,50)); 
    for i in range(2): aw.box(i*8,1,i*8+4,8,(214,34,44)); aw.box(i*8+4,1,i*8+8,8,(255,246,230))
    aw=aw.out()
    for bx in range(L.grid.shape[0]):
        for by in range(14):
            g=L.grid[bx,by]
            if g==5: over(L.rgb,aw,bx*16,by*16)
    L.rgb=np.hstack([L.rgb,en]); Wm=L.rgb.shape[1]
    extra=np.hstack([blk('brick'),blk('gift'),blk('used')]) ; L.extra=extra
    m=L.rgb[...,3]>0; px=np.vstack([L.rgb[m][::3,:3],np.repeat(extra.reshape(-1,4)[:,:3],40,0)])
    if getattr(L,'extra_px',None) is not None: e_=L.extra_px; px=np.vstack([px,e_[np.random.default_rng(1).integers(0,len(e_),int(len(px)*.9))]])
    P=palette(px,15,[(0,0,36),(255,255,255)]+list(getattr(L,'fix',[]))+([(0,109,73),(0,146,73)] if L.rows==28 and (px[:,1].astype(int)-px[:,0]).mean()<0 else []),it=20); L.pal=np.vstack([[0,0,0],P])
    L.idx=np.where(m,nearest(L.rgb[...,:3],P).reshape(m.shape)+1,0).astype(np.uint8)
    L.xidx=(nearest(extra[...,:3],P)+1).reshape(32,96).astype(np.uint8)
    tl=[L.xidx[y:y+8,b*32+x:b*32+x+8] for b in range(3) for x in range(0,32,8) for y in range(0,32,8)] if L.grid.shape[0]>1 else []  # bloque: col mayor
    d={np.zeros((8,8),np.uint8).tobytes():0}; U=[np.zeros((8,8),np.uint8)]+tl
    for i,t in enumerate(tl): 
        for hv,tt in ((0x800,t[:,::-1]),(0,t)): d.setdefault(tt.tobytes(),(i+1)|hv)
    n=len(U); refs=[]
    for t in tiles_of(L.idx):
        k=t.tobytes()
        if k not in d:
            U.append(t); i=len(U)-1
            for hv,tt in ((0x1800,t[::-1,::-1]),(0x1000,t[::-1]),(0x800,t[:,::-1]),(0,t)): d[tt.tobytes()]=i|hv
        refs.append(d[k])
    L.tiles=U; L.map=np.array(refs).reshape(L.idx.shape[0]//8,-1); return L
def reduce_tiles(L,limit):
    """fusiona tiles casi iguales hasta entrar en el limite"""
    U=L.tiles; n=len(U)
    if n<=limit: return L
    cnt=np.bincount((L.map&0x7ff).ravel(),minlength=n); P=L.pal
    A=np.array([P[t]*(WT) for t in U]); tr=np.array([(t==0) for t in U])
    alive=list(range(n)); A2=A.reshape(n,-1); sub={}
    nf=49 if L.grid.shape[0]>1 else 1; g0=L.gate[0]//8; keep=set() if g0<0 else set((L.map[:,g0:g0+14]&0x7ff).ravel())|set((L.map[:,-14:]&0x7ff).ravel()); cand=[i for i in range(nf,n) if i not in keep]
    import heapq
    V=[(0,A2),(0x800,A[:,:,::-1].reshape(n,-1)),(0x1000,A[:,::-1].reshape(n,-1)),(0x1800,A[:,::-1,::-1].reshape(n,-1))]
    TV=[tr.reshape(n,-1),tr[:,:,::-1].reshape(n,-1),tr[:,::-1].reshape(n,-1),tr[:,::-1,::-1].reshape(n,-1)]
    best=[]
    dead=np.zeros(n,bool); target=np.full(n,-1); th=np.zeros(n,int)
    pairs=[]
    for i in cand:
        for v,(hv,B) in enumerate(V):
            e=((B-A2[i])**2).sum(1)+ (TV[v]!=TV[0][i]).sum(1)*60000.; e[i]=1e18; e[:1]=1e18; e[1:nf]=1e18
            for j in np.argpartition(e,4)[:4]: pairs.append((e[j]*min(cnt[i],40),i,int(j),hv))
    pairs.sort()
    used=set()
    for e,i,j,hv in pairs:
        if n-dead.sum()<=limit: break
        if dead[i] or dead[j] or i in used: continue
        dead[i]=True; target[i]=j; th[i]=hv; used.add(j); worst=e
    print('fusion',n,'->',n-dead.sum(),'err',worst)
    new={}; NU=[]
    for i in range(n):
        if not dead[i]: new[i]=len(NU); NU.append(U[i])
    f=L.map.ravel(); o=[]
    for r in f:
        i=r&0x7ff; hv=r&0x1800
        if dead[i]: hv^=th[i]; i=target[i]
        o.append(new[i]|hv)
    L.map=np.array(o).reshape(L.map.shape); L.tiles=NU; return L
if __name__=='__main__':
    for n,fb,fl in (('A',bgA,levelA),('B',bgB,levelB),('C',bgC,levelC)):
        img,bands=fb(); i,P=bg_index(img,n=='A'); print('bg',n,len(dedupe(tiles_of(i))[0]))
        L=finish(fl()); print('fg',n,len(L.tiles),'ancho',L.W,'ents',len(L.ents)); W=L.idx.shape[1]; h=L.idx.shape[0]
        bgim=np.vstack([np.hstack([P[i]]*(W//512+1))[:,:W]]*(h//224+1))[:h]; o=np.where(L.idx[...,None]>0,L.pal[L.idx],bgim).astype(np.uint8)
        for bx in range(L.grid.shape[0]):
            for by in range(14):
                g=L.grid[bx,by]
                if g in(2,3): o[by*16:by*16+32,bx*16:bx*16+32]=L.pal[L.xidx[:,(g-2)*32:(g-2)*32+32]]
        ww=1600; rows=[np.pad(o[:,x:x+ww],((0,4),(0,max(0,ww-(W-x))),(0,0))) for x in range(0,W,ww)]
        cv2.imwrite(f'out/lev{n}.png',np.vstack(rows)[...,::-1]); cv2.imwrite(f'out/bg{n}.png',cv2.resize(P[i].astype(np.uint8)[...,::-1],None,fx=2,fy=2,interpolation=0))

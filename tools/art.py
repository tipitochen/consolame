# Robots, objetos retro y efectos (arte original)
import math, numpy as np, cv2
from PIL import Image, ImageDraw
from mdgfx import *
S=8
PAL3=np.array([(0,0,0),(36,36,73),(73,73,109),(109,109,146),(182,182,219),(109,0,0),(219,36,36),(255,146,0),(255,219,36),(0,109,73),(36,219,109),(0,109,219),(109,219,255),(146,73,182),(0,0,36),(255,255,255)],float)
K=(8,8,30);DS=(40,40,76);MS=(80,80,116);LS=(124,124,160);HS=(186,186,222);W=(255,255,255)
RD=(112,0,0);R_=(222,40,36);OR=(255,146,0);YE=(255,219,40);GD=(0,109,73);GR=(40,222,110);BL=(0,109,222);CY=(110,222,255);PU=(146,73,182)
class C:
    def __init__(s,w,h): s.w,s.h=w,h; s.im=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); s.d=ImageDraw.Draw(s.im)
    def q(s,p): return [(x*S,y*S) for x,y in p]
    def poly(s,p,f,o=None,lw=1):
        s.d.polygon(s.q(p),fill=f)
        if o: s.d.line(s.q(p+[p[0],p[1]]),fill=o,width=int(lw*S),joint='curve')
    def box(s,x0,y0,x1,y1,f,r=0,o=None,lw=1):
        if x1-x0<.3 or y1-y0<.3: return
        if o: s.d.rounded_rectangle([x0*S,y0*S,x1*S-1,y1*S-1],r*S,fill=o); x0+=lw;y0+=lw;x1-=lw;y1-=lw;r=max(0,r-lw)
        if x1-x0<.3 or y1-y0<.3: return
        s.d.rounded_rectangle([x0*S,y0*S,x1*S-1,y1*S-1],r*S,fill=f)
    def metal(s,x0,y0,x1,y1,r=2,cols=(HS,LS,MS,DS),o=K,hl=W):
        """caja con volumen: luz arriba-izquierda"""
        s.box(x0,y0,x1,y1,o,r); x0+=1;y0+=1;x1-=1;y1-=1;r=max(0,r-1)
        s.box(x0,y0,x1,y1,cols[2],r); s.box(x0,y0,x1-1.2,y1-1.5,cols[1],r)
        s.box(x0+1,y0+1,x1-2.2,y0+(y1-y0)*.42,cols[0],max(0,r-.5)); s.box(x0+1.5,y0+.8,x0+(x1-x0)*.45,y0+1.8,hl,.4)
    def el(s,cx,cy,rx,ry,f,o=None,lw=1):
        if o: s.d.ellipse([(cx-rx)*S,(cy-ry)*S,(cx+rx)*S,(cy+ry)*S],fill=o); rx-=lw;ry-=lw
        s.d.ellipse([(cx-rx)*S,(cy-ry)*S,(cx+rx)*S,(cy+ry)*S],fill=f)
    def ball(s,cx,cy,r,cols=(HS,LS,MS),o=K):
        s.el(cx,cy,r,r,o); r-=1; s.el(cx,cy,r,r,cols[2]); s.el(cx-r*.12,cy-r*.15,r*.82,r*.82,cols[1]); s.el(cx-r*.3,cy-r*.35,r*.45,r*.4,cols[0]); s.el(cx-r*.4,cy-r*.5,r*.16,r*.14,W)
    def line(s,p,f,lw=1): s.d.line(s.q(p),fill=f,width=int(lw*S),joint='curve')
    def arc(s,cx,cy,r,a0,a1,f,lw): s.d.arc([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S],a0,a1,fill=f,width=int(lw*S))
    def out2(s):
        s.w=int(s.w*DSC); s.h=int(s.h*DSC); return s.out()
    def out(s,ang=0,rim=True,sq=False):
        im=s.im
        if sq and s.w!=s.h:
            n=max(s.w,s.h); z=Image.new('RGBA',(n*S,n*S),(0,0,0,0)); z.paste(im,((n-s.w)*S//2,(n-s.h)*S//2)); s.im=im=z; s.w=s.h=n
        if ang: im=im.rotate(-ang,resample=Image.BICUBIC)
        a=np.asarray(im).astype(np.float32); al=a[...,3:]/255; f=np.dstack([a[...,:3]*al,al])
        f=cv2.resize(f,(s.w,s.h),interpolation=cv2.INTER_AREA); al=f[...,3]; rgb=f[...,:3]/np.maximum(al[...,None],1e-3)
        m=al>=.5
        if rim:
            k=np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8); big=cv2.dilate(m.astype(np.uint8),k)>0
            rgb[big&~m]=K; m=big
        return np.dstack([np.clip(rgb,0,255),m*255]).astype(np.uint8)
def eyes(c,xs,y,w=4,h=3,col=R_,ang=1):
    for i,x in enumerate(xs):
        sg=1 if i==0 else -1
        c.poly([(x-w/2,y-h/2-(0.2 if sg>0 else -1.4)*ang),(x+w/2,y-h/2+(1.4 if sg>0 else -.2)*ang),(x+w/2,y+h/2),(x-w/2,y+h/2)],col)
        c.box(x-.6,y-.2,x+.8,y+1.2,YE)
def tread(c,x0,y0,x1,y1,f,n=4):
    c.box(x0,y0,x1,y1,K,(y1-y0)/2); c.box(x0+1,y0+1,x1-1,y1-1,DS,(y1-y0)/2-1)
    L=x1-x0; k=int(L/4)
    for i in range(k+1):
        x=x0+1+((i+f*.5)%k)*(L-2)/k; c.box(x,y0+.3,x+1.6,y0+1.8,LS); c.box(x,y1-1.8,x+1.6,y1-.3,LS)
    r=(y1-y0)/2-2
    for i in range(n):
        cx=x0+2+r+i*(L-4-2*r)/(n-1); c.el(cx,(y0+y1)/2,r,r,MS); c.el(cx,(y0+y1)/2,r*.6,r*.6,HS); a=f*.8+i
        c.line([(cx,(y0+y1)/2),(cx+math.cos(a)*r*.8,(y0+y1)/2+math.sin(a)*r*.8)],K,.8)
def teeth(c,x0,x1,y,h,n,up,col=W):
    w=(x1-x0)/n
    for i in range(n): c.poly([(x0+i*w,y),(x0+(i+1)*w,y),(x0+(i+.5)*w,y+(-h if up else h))],col)
# ---------- enemigos (miran a la izquierda) ----------
def tritubot(f):
    c=C(40,40); op=[0,2.5,0,1.2][f]
    # cassette entrando por arriba
    cy=[2,4,6,4][f]
    c.box(12,cy,29,cy+12,K,1.5); c.box(13,cy+1,28,cy+11,OR,1); c.box(15,cy+2.5,26,cy+7,W,.5); c.el(18,cy+5,1.6,1.6,K); c.el(23.5,cy+5,1.6,1.6,K)
    c.metal(4,11,36,21,3); c.box(9,12.5,31,14.5,K,1)               # ranura
    c.box(6,15.5,34,20.5,K,1.5); eyes(c,(13,26),18,7,3)             # visor
    c.box(5,20,35,32,K,1.5); c.box(6,21,34,31,RD,1); c.box(8,23,32,29,(20,0,10),1)
    teeth(c,7,33,21.2-op*.3,4.6,7,False); teeth(c,7,33,31+op*.2,4.6-op*.7,7,True,HS)
    c.metal(1.5,20,7,31,2); c.metal(33,20,38.5,31,2); c.el(4.3,24,1,1,YE); c.el(35.8,24,1,1,YE)
    tread(c,2,30,38,39,f); return c.out()
def nubot(f):
    c=C(44,36); pc=((196,150,232),(160,96,200),(116,60,160))
    j=[4,6.5][f%2]
    for x in (14,30): c.poly([(x-3,25),(x+3,25),(x,25+j+3)],OR); c.poly([(x-1.6,25),(x+1.6,25),(x,25+j)],YE)
    for x in (14,30): c.metal(x-4,22,x+4,27,1)
    for cx,cy,r in ((10,18,8.5),(34,18,8.5),(17,11,9),(28,12,8.5),(22,17,10)): c.el(cx,cy,r,r,K)
    c.box(6,17,38,26,K,4)
    for cx,cy,r in ((10,18,7.5),(34,18,7.5),(17,11,8),(28,12,7.5),(22,17,9)): c.el(cx,cy,r,r,PU)
    c.box(7,18,37,25,PU,3)
    for cx,cy,r in ((9.5,16.5,5.5),(33,16.5,5.5),(16,9.5,6),(27,10.5,5.5)): c.el(cx,cy,r,r,HS)
    for cx,cy,r in ((8.5,15,2.4),(15,7.5,2.8),(26,8.5,2.2)): c.el(cx,cy,r,r,W)
    c.box(9,14,35,22.5,K,4); c.box(10,15,34,21.5,DS,3); eyes(c,(16,28),18,8,4)
    c.line([(22,3),(22,0.8)],K,1.6); c.el(22,1.8,1.8,1.8,(R_,YE)[f%2],K,.6)
    c.box(10,23,34,25,LS,.5); return c.out()
def imanbot(f):
    c=C(36,44); dy=[5,0][f]
    # iman en herradura
    cx,cy=18,14+dy
    for r,col,lw in ((13,K,9.5),(12,R_,7.5)): c.arc(cx,cy+1,r,0,180,col,lw)
    c.arc(cx,cy+1,11,20,120,(255,110,90),1.6)
    for x in (5,23.2):
        c.box(x,cy-9,x+8.4,cy+2,K,.5); c.box(x+1,cy-4,x+7.4,cy+2.5,R_); c.box(x+1,cy-8,x+7.4,cy-3.6,HS); c.box(x+1.6,cy-7.6,x+3.4,cy-4,W)
    if f: 
        c.line([(6,cy-12),(9,cy-10),(8,cy-13),(12,cy-11)],YE,1); c.line([(25,cy-12),(28,cy-10),(27,cy-13),(31,cy-11)],YE,1)
    c.ball(18,cy+12,9.5); c.box(10.5,cy+9,25.5,cy+14.5,K,2); eyes(c,(14.5,21.5),cy+11.8,5,3)
    y0=cy+20; y1=40; n=3
    for i in range(n): 
        a=y0+(y1-y0)*i/n; b=y0+(y1-y0)*(i+1)/n; c.line([(13,a),(23,(a+b)/2),(13,b)],K,2.6); c.line([(13,a),(23,(a+b)/2),(13,b)],YE,1.2)
    c.metal(8,38.5,28,43.5,2); return c.out()
def boss(f):
    c=C(112,96)
    op=[0,7,3][f]
    # brazos-garra
    for sx,m in ((14,1),(98,-1)):
        yy=44+[0,-8,4][f]
        c.line([(sx+m*14,40),(sx,yy),(sx-m*2,yy+16)],K,8); c.line([(sx+m*14,40),(sx,yy),(sx-m*2,yy+16)],MS,5.5); c.line([(sx+m*13,39),(sx-.5,yy-1)],HS,1.6)
        c.ball(sx,yy,6); 
        X,Y=sx-m*2,yy+20
        for q in (-1,1): c.poly([(X+q*2,Y-4),(X+q*10,Y+1),(X+q*8,Y+13),(X+q*2,Y+15),(X+q*4.5,Y+8),(X+q*3,Y+3)],R_,K,1.2); c.line([(X+q*4,Y-1),(X+q*8.5,Y+3)],(255,120,100),1.2)
        c.ball(X,Y-1,5)
    # torre / prensa
    c.metal(24,34,88,78,5); 
    for x in (28,82): 
        for y in (38,72): c.el(x+1,y,1.6,1.6,K); c.el(x+.6,y-.4,.9,.9,W)
    # chimeneas
    for x in (30,74): c.metal(x,12,x+9,36,2); c.box(x+1,16,x+8,19,R_); c.box(x+1,22,x+8,23.5,K)
    # cabeza monitor
    c.metal(34,3,78,37,5,(LS,MS,DS,DS)); c.box(38,7,74,32,K,4); c.box(39.5,8.5,72.5,30.5,(60,0,16),3)
    for y in range(10,30,3): c.box(40,y,72,y+1,(96,0,20))
    e=R_ if f!=2 else W
    c.poly([(43,12),(53,17),(53,22),(45,21)],e); c.poly([(69,12),(59,17),(59,22),(67,21)],e); c.box(48,17.5,51,21,YE); c.box(61,17.5,64,21,YE)
    if f==1: c.box(46,24,66,29.5,e,1); teeth(c,46,66,24,3,5,False,(60,0,16)); teeth(c,46,66,29.5,2.6,5,True,(60,0,16))
    else: c.line([(45,28),(48,25),(51,28),(54,25),(57,28),(60,25),(63,28),(66,25)],e,1.5)
    c.line([(40,4),(36,-2)],K,2); c.line([(72,4),(76,-2)],K,2)
    # boca trituradora
    c.box(30,42,82,72,K,3); c.box(32,44,80,70,RD,2); c.box(34,48-op*.3,78,66+op*.4,(16,0,10),1)
    teeth(c,32,80,44-op*.4,10,8,False); teeth(c,32,80,70+op*.4,10,8,True,HS)
    # cinta de peligro
    c.box(26,73,86,77.5,YE)
    for i in range(9): c.poly([(27+i*7,73),(30.5+i*7,73),(28+i*7,77.5),(24.5+i*7,77.5)],K)
    tread(c,14,76,98,95,f*1.3,6); return c.out()
# ---------- objetos retro ----------
def cassette():
    c=C(28,28); c.box(2,5,26,23,K,2); c.box(3,6,25,22,DS,1.5); c.box(4,6.8,24,8,LS,.4); c.box(5,8.5,23,17.5,W,1); c.box(5,8.5,23,11,R_,.6)
    c.box(8,12,20,16.5,K,2); c.el(10.5,14.2,1.7,1.7,W); c.el(17.5,14.2,1.7,1.7,W); c.box(12.6,13,15.4,15.4,OR); c.poly([(8,22),(9.5,18.6),(18.5,18.6),(20,22)],LS); return c
def floppy():
    c=C(28,28); c.poly([(4,4),(21.5,4),(24,6.5),(24,24),(4,24)],BL,K,1.4); c.box(9,4.4,20,11,HS); c.box(15.5,5.4,18.3,10,K); c.box(7,13.5,21,23.3,W); c.box(7,13.5,21,15.6,R_)
    for y in (17.2,19.4,21.4): c.box(9,y,19,y+.9,LS)
    c.line([(5.3,5.5),(5.3,22)],CY,.9); return c
def cdisc():
    c=C(28,28); c.el(14,14,11.5,11.5,K); c.el(14,14,10.5,10.5,HS)
    for a,col in ((-60,CY),(-35,W),(-10,(200,150,230)),(120,CY),(145,W),(170,(200,150,230)),(40,(255,230,120)),(220,(255,230,120))): c.d.pieslice([3.8*S,3.8*S,24.2*S,24.2*S],a,a+20,fill=col)
    c.el(14,14,4.4,4.4,LS); c.el(14,14,3.4,3.4,W); c.el(14,14,1.8,1.8,K); return c
def vhs():
    c=C(32,28); c.box(1,5,31,23,K,1.5); c.box(2,6,30,22,DS,1); c.box(3,6.7,29,7.7,LS); c.box(10,9,22,19,W,.5); c.box(10,9,22,12,PU); c.box(10,12,22,13.5,OR); c.el(6.3,14,2.7,2.7,HS); c.el(25.7,14,2.7,2.7,HS); c.el(6.3,14,1.2,1.2,K); c.el(25.7,14,1.2,1.2,K); c.box(4,20,28,21,MS); return c
def pad():
    c=C(32,28); 
    for x in (8,24): c.el(x,15,7.5,7.5,K)
    c.box(7,7.5,25,19.5,K,2)
    for x in (8,24): c.el(x,15,6.4,6.4,LS)
    c.box(7,8.6,25,18.4,LS,1.5); c.box(8,9,24,10.4,HS,.5); c.box(5.6,11.6,7.6,17.6,K); c.box(3.6,13.6,9.6,15.6,K)
    c.el(22,16,1.6,1.6,R_);c.el(26,13.6,1.6,1.6,GR);c.el(22.2,12,1.5,1.5,YE);c.el(26.5,17.4,1.4,1.4,BL); c.box(13,14,15.4,15.4,K,.4); c.box(16.6,14,19,15.4,K,.4)
    c.line([(16,7.5),(16,4.5),(19,2.5),(22,3.5)],K,1.4); return c
def gamecart():
    c=C(28,28); c.box(4,3,24,25,K,1.5); c.box(5,4,23,24,LS,1); c.box(6,4.6,9,20,HS); c.box(19,4.6,22,20,HS); c.box(8.5,7,19.5,18,K); c.box(9,7.5,19,17.5,BL); c.box(9,13.5,19,17.5,GR); c.el(15.5,10.5,2,2,YE); c.poly([(9.5,15),(12.5,10),(15.5,15)],W); c.box(8,20.5,20,23.5,DS); 
    for i in range(5): c.box(8.8+i*2.2,21.5,10+i*2.2,23.5,YE)
    return c
def rots(fn): c=fn(); return [c.out(0,sq=True),c.out(45)]
# ---------- items y efectos ----------
def gift(f):
    c=C(18,18); w=[7,5.2,2.6,5.2][f]; x0,x1=9-w,9+w
    c.box(x0,6,x1,17,K,1); c.box(x0+1,7,x1-1,16,R_); c.box(x0+1,7,x1-1,8.6,(255,110,90)); r=max(.8,w*.22); c.box(9-r,7,9+r,16,YE); c.box(x0,5.5,x1,8.6,K,.6); c.box(x0+.8,6.2,x1-.8,7.9,(240,80,70)); c.box(9-r,6.2,9+r,7.9,YE)
    for s in (-1,1): c.el(9+s*w*.38,3.7,w*.36+.3,2.2,YE,K,.8)
    return c.out()
def chori():
    c=C(32,20); c.box(4,9,28,19,K,5); c.box(5,12,27,18,OR,4); c.box(6,15.5,26,17.6,(200,90,20),2); c.box(0.5,5.5,31.5,13,K,3.7); c.box(1.5,6.5,30.5,12,RD,3); c.box(2.5,7,29.5,9.6,R_,1.4); c.box(4,7.2,9,8.2,(255,130,110),.4)
    for x in (5,11,17,23): c.box(x,10.2,x+3.6,12,GR,.6)
    c.box(5,1,27,7.6,K,3); c.box(6,2,26,6.8,OR,2.4); c.box(8,2.3,21,3.8,YE,.7); return c.out()
def expl(f):
    c=C(40,40); r=[8,14,18,18][f]; n=10
    if f<3:
        for rr,col in ((r+1,K),(r,R_),(r*.78,OR),(r*.55,YE),(r*.3,W)):
            p=[]
            for i in range(n*2):
                a=math.pi*i/n+f*.3; q=rr*(1 if i%2==0 else .62); p.append((20+math.cos(a)*q,20+math.sin(a)*q))
            c.poly(p,col)
        if f==2: c.el(20,20,6,6,(0,0,0,0))
    else:
        for i in range(7):
            a=i*.9; c.el(20+math.cos(a)*14,20+math.sin(a)*14,4-(i%3),4-(i%3),(LS,HS)[i%2])
    return c.out(rim=f==3)
def spark(f):
    c=C(16,16); r=[7,5,3][f]; a=[0,.5,0][f]; p=[]
    for i in range(8): q=r*(1 if i%2==0 else .28); p.append((8+math.cos(a+i*math.pi/4)*q,8+math.sin(a+i*math.pi/4)*q))
    c.poly(p,YE); c.el(8,8,r*.35,r*.35,W); return c.out(rim=False)
def shot(f):
    c=C(12,12); c.el(6,6,5.5,5.5,K); c.el(6,6,4.4,4.4,(R_,OR)[f]); c.el(5.4,5.4,2.2,2.2,YE); c.el(4.8,4.8,1,1,W); return c.out(rim=False)
def brick():
    c=C(8,8); c.box(0,1,8,7,K,1); c.box(1,2,7,6,OR); c.box(1,4,7,6,R_); return c.out(rim=False)
def spring(f):
    c=C(34,24); t=[10,2][f]
    for i in range(4):
        a=t+4+(19-t-4)*i/4; b=t+4+(19-t-4)*(i+1)/4; c.line([(9,a),(25,(a+b)/2),(9,b)],K,3); c.line([(9,a),(25,(a+b)/2),(9,b)],HS,1.4)
    c.metal(4,18,30,24,1.5); c.box(2,t,32,t+6,K,2); c.box(3,t+1,31,t+5,R_,1.5); c.box(4,t+1.2,30,t+2.4,(255,130,110),.5); c.box(13,t+1,21,t+5,YE); return c.out()
def tree(on):
    c=C(34,50); g=(GD,(10,150,86),(0,80,60))
    c.box(14,40,20,48,K); c.box(15,40,19,47,RD); c.box(9,45,25,49.5,K,1); c.box(10,46,24,48.8,R_,1)
    for y,w in ((42,15),(32,12),(22,8.5)):
        c.poly([(17,y-18),(17+w,y),(17-w,y)],K); c.poly([(17,y-15.5),(17+w-2,y-1),(17-w+2,y-1)],g[0]); c.poly([(17,y-15),(17+w*.2,y-1.5),(17-w+3,y-1.5)],g[1])
    p=[]
    for i in range(10): q=(5 if i%2==0 else 2.1); p.append((17+math.sin(i*math.pi/5)*q,6-math.cos(i*math.pi/5)*q))
    c.poly(p,YE if on else MS)
    L=[(12,20),(20,18),(10,30),(17,28),(24,31),(7,40),(14,38),(21,39),(27,40)]
    for i,(x,y) in enumerate(L): c.el(x,y,1.9,1.9,((R_,YE,CY)[(i+on)%3]) if on else DS)
    return c.out()
def heart(full):
    c=C(14,14); 
    def h(s,col): 
        c.el(7-2.9*s,5-.4*s+.4,3.4*s,3.4*s,col); c.el(7+2.9*s,5-.4*s+.4,3.4*s,3.4*s,col); c.poly([(7-6.1*s,6),(7+6.1*s,6),(7,13*s if s==1 else 12)],col)
    h(1,K); h(.78,R_ if full else DS)
    if full: c.el(4.6,4.3,1.1,1.1,W)
    return c.out(rim=False)
def arrow():
    c=C(16,16); c.poly([(1,3),(15,3),(8,13)],YE,K,1.2); return c.out(rim=False)
def zorro(f):
    """Zorrito gris original con gorro navideno y filmadora, sentado en su nube; mira a la derecha"""
    c=C(48,44); G1=(196,120,72); G2=(236,168,104); DK=(96,56,60); by=[0,.8,0][f]; tw=[-2,0,2.4][f]
    c.poly([(13,28),(5,25+tw),(2,17+tw),(6,11+tw),(10,17+tw),(16,23)],K); c.poly([(13,26.5),(6.4,24+tw),(3.6,17.5+tw),(6.2,13.4+tw),(9.2,18+tw),(15,23.4)],G1); c.poly([(3.7,17.5+tw),(6.2,13.4+tw),(8,16.2+tw),(5.4,18.6+tw)],W)   # cola
    c.el(19,25,7,7.5,K); c.el(19,25,6,6.5,G1); c.el(21,26.5,3.6,4.6,W)                          # cuerpo
    for x,q in ((14,0),(22.6,1)): c.poly([(x-3,12),(x+(-1 if not q else 2),3.4),(x+3.6,11)],K); c.poly([(x-1.6,11),(x+(-.6 if not q else 1.6),5.6),(x+2.2,10.6)],G2 if q else G1)  # orejas
    c.el(19,15,8.4,7,K); c.el(19,15,7.4,6,G1); c.el(17.6,13,5,3,G2); c.poly([(19,16),(30,17.4),(28,20.6),(19,21.4)],K); c.poly([(19,17),(28.6,18),(27,19.8),(19,20.4)],W); c.el(29.2,18,1.5,1.3,K)   # cara y hocico
    c.el(21.4,14.2,1.7,2.1,W); c.el(21.9,14.4,1,1.5,K)
    c.poly([(11.5,11),(13.5,4.5),(8,2),(5,5.5),(19,4.4),(23,9.4)],K); c.poly([(12.8,9.8),(13.8,5),(9,3.4),(19,5),(21.6,8.8)],R_); c.box(11.4,8.6,24,11.6,K,1.4); c.box(12.2,9.2,23.2,11,W,.8); c.ball(6.6,5,2.6,(W,W,HS))   # gorro
    for x in (32,39.4): c.el(x,15.6,4.2,4.2,K); c.el(x,15.6,3.2,3.2,HS); c.el(x,15.6,1.2,1.2,K); a=f*.9; c.line([(x-2.4*math.cos(a),15.6-2.4*math.sin(a)),(x+2.4*math.cos(a),15.6+2.4*math.sin(a))],MS,1)   # carretes de pelicula
    c.box(28,19,42,30.5,K,1.5); c.box(29,20,41,29.5,LS,1); c.box(29.6,20.6,40,22.4,HS,.6); c.poly([(41.4,23),(47,20.4),(47,29.6),(41.4,27.4)],K); c.poly([(42,24),(45.8,22.2),(45.8,28),(42,26.4)],CY); c.el(32.6,26,1.8,1.8,(R_,YE,R_)[f]); c.box(36,24.4,39.4,28,DS,.4)  # filmadora
    c.poly([(12,20),(25,20),(31,34),(5,34)],K); c.poly([(12.8,21.2),(24.2,21.2),(29.4,33.4),(6.6,33.4)],CY)
    for yy in (23.4,27.6): c.poly([(12.8-(yy-21.2)*.5,yy),(24.2+(yy-21.2)*.42,yy),(25+(yy-21.2)*.42,yy+2),(11.9-(yy-21.2)*.5,yy+2)],W)
    c.el(28.4,26.4,2.3,2.1,K); c.el(28.4,26.4,1.5,1.3,G2)                           # bracito
    for rr,col,dx,dy in ((1.1,K,0,0),(0,(150,180,226),0,0),(-1,W,-.8,-1.2)):
        for x,y,r in ((8,36.4,5),(15,36+by,6),(23,36,6),(31,36+by,6),(37,37,4.6),(14,38,4.6),(24,38.6,5),(32,38,4.6)): c.el(x+dx,y+dy,r+rr,(r+rr)*.9,col)
    return c.out(rim=False)
def chip32(f):
    """chip 32: patitas que caminan"""
    c=C(28,28); st=[0,1.4][f]
    for x,u in ((9,st),(19,1.4-st)): c.box(x-3.6,22-u,x+3.8,27-u,K,2); c.box(x-2.6,22.8-u,x+3,26-u,W,1.4)
    for x in (5,10,15,20): c.box(x,0,x+3,4,K); c.box(x+.7,.7,x+2.3,4,YE)
    c.box(1,3,27,23,K,3.5); c.box(2,4,26,22,RD,2.6); c.box(2.6,4.4,25.4,19.6,R_,2.4); c.box(4,5,20,6.4,(255,150,130),.6)
    D={'3':["XXX","..X",".XX","..X","XXX"],'2':["XXX","..X","XXX","X..","XXX"]}
    for k,ch in enumerate('32'):
        for col,o in ((K,.9),(YE,0)):
            for j,r in enumerate(D[ch]):
                for i,z in enumerate(r):
                    if z=='X': c.box(4.6+k*10+i*2.9+o,7.6+j*2.4+o,4.6+k*10+i*2.9+2.95+o,7.6+j*2.4+2.45+o,col)
    return c.out(rim=False)
def boostd(f):
    """flechas sobre pendiente de 45 grados (suben a la derecha)"""
    c=C(44,44); u=math.sqrt(.5)
    P=lambda a,d:(22+(a*u)-(d*u),22-(a*u)-(d*u))     # a: a lo largo, d: hacia afuera
    q=lambda a0,a1,d0,d1,f_: c.poly([P(a0,d0),P(a1,d0),P(a1,d1),P(a0,d1)],f_)
    q(-21,21,-3,6.5,K); q(-20,20,-2,5.5,DS); q(-19,19,-1.6,-.6,LS)
    for i in range(4): x=-17+i*9; c.poly([P(x,5.2),P(x+4,5.2),P(x+8,2.6),P(x+4,0),P(x,0),P(x+3.5,2.6)],(YE,OR)[(i+f)%2])
    return c.out(rim=False)
# ---------- jefe original: DIRECTRON, robot director de cine (mira a la derecha) ----------
DW,DH,DAX,DAY,DSC=160,160,62,156,.8
def lerp(a,b,t): return {k:(a[k]+(b[k]-a[k])*t) for k in a}
def ease(t): return t*t*(3-2*t)
def ik(x0,y0,x1,y1,L,s):
    dx,dy=x1-x0,y1-y0; d=min(math.hypot(dx,dy),2*L-.1) or .1; a=math.atan2(dy,dx); h=math.sqrt(max(0,L*L-d*d/4)); return x0+math.cos(a)*d/2-math.sin(a)*h*s,y0+math.sin(a)*d/2+math.cos(a)*h*s,x0+math.cos(a)*d,y0+math.sin(a)*d
def limb(c,x0,y0,x1,y1,w,f,hl):
    c.line([(x0,y0),(x1,y1)],K,w+2); c.el(x0,y0,w/2+1,w/2+1,K); c.el(x1,y1,w/2+1,w/2+1,K); c.line([(x0,y0),(x1,y1)],f,w); c.el(x0,y0,w/2,w/2,f); c.el(x1,y1,w/2,w/2,f)
    L=math.hypot(x1-x0,y1-y0) or 1; nx,ny=(y1-y0)/L,-(x1-x0)/L
    if ny>0: nx,ny=-nx,-ny
    c.line([(x0+nx*w*.24,y0+ny*w*.24),(x1+nx*w*.24,y1+ny*w*.24)],hl,w*.26)
def reel(c,x,y,r,a):
    c.el(x,y,r,r,K); c.el(x,y,r-1,r-1,LS); c.el(x-r*.12,y-r*.14,r*.78,r*.78,HS); 
    for i in range(5): q=a+i*math.tau/5; c.el(x+math.cos(q)*r*.52,y+math.sin(q)*r*.52,r*.2,r*.2,DS)
    c.el(x,y,r*.2,r*.2,K)
def clapper(c,x,y,a,op,sc=1.,txt=None):
    """claqueta: (x,y) mango, a angulo, op apertura"""
    ca,sa=math.cos(a),math.sin(a); T=lambda u,v:(x+(u*ca-v*sa)*sc,y+(u*sa+v*ca)*sc); Q=lambda pts,f:c.poly([T(*q) for q in pts],f)
    Q([(-1,-13),(37,-13),(37,14),(-1,14)],K); Q([(0,-5.4),(36,-5.4),(36,13),(0,13)],DS); Q([(1.2,-4.2),(34.8,-4.2),(34.8,-3),(1.2,-3)],LS)
    for v in (2.4,7.4): Q([(2,v),(34,v),(34,v+.9),(2,v+.9)],HS)
    Q([(14,2.4),(14.9,2.4),(14.9,13),(14,13)],HS); Q([(24,7.4),(24.9,7.4),(24.9,13),(24,13)],HS); Q([(3,-1.6),(16,-1.6),(16,.4),(3,.4)],W); Q([(18,-1.6),(27,-1.6),(27,.4),(18,.4)],YE)
    def bar(v0,ang):
        cb,sb=math.cos(ang),math.sin(ang); B=lambda u,v:(u*cb-v*sb,v0+u*sb+v*cb); Q([B(-1,-4),B(37,-4),B(37,4),B(-1,4)],K); Q([B(0,-3),B(36,-3),B(36,3),B(0,3)],W)
        for i in range(4): Q([B(2+i*9.4,-3),B(7+i*9.4,-3),B(4+i*9.4,3),B(-.6+i*9.4 if i else 0,3)],K)
        c.el(*T(*B(1.6,0)),1.6*sc,1.6*sc,YE)
    bar(-9,0); bar(-15.4 if op<.05 else -15,-op)
def director(p,fx=0):
    c=C(DW,DH); G=DAY-1; b=p['bob']; ln=p['lean']; tx=62+ln*10; ty=DAY-52+b; hx=tx+ln*13+3; hy=ty-38
    shF=(tx+19,ty-12); shB=(tx-19,ty-12)
    # brazo trasero con megafono
    ex,ey,wx,wy=ik(*shB,tx-34+p['mx'],ty+14+p['my'],17,1); limb(c,*shB,ex,ey,8,MS,LS); limb(c,ex,ey,wx,wy,7,LS,HS)
    a=p['ma']; ca,sa=math.cos(a),math.sin(a); M=lambda u,v:(wx+u*ca-v*sa,wy+u*sa+v*ca)
    c.poly([M(-5,-4),M(8,-5.5),M(20,-12),M(20,12),M(8,5.5),M(-5,4)],K); c.poly([M(-4,-3),M(8,-4.3),M(16,-8.5),M(16,8.5),M(8,4.3),M(-4,3)],W); c.poly([M(15,-8.4),M(19,-10.6),M(19,10.6),M(15,8.4)],R_); c.poly([M(-4,-3),M(8,-4.3),M(15,-8),M(15,-5),M(8,-2),M(-4,-1)],HS); c.el(wx,wy,4.6,4.6,K); c.el(wx,wy,3.6,3.6,LS)
    # piernas
    for i,(fxx,fy) in enumerate(((p['f2x'],p['f2y']),(p['f1x'],p['f1y']))):
        hp=(tx-10+i*20,ty+20); X,Y=62+fxx,G-7-fy; kx,ky,_,_=ik(*hp,X,Y,17,-1); limb(c,*hp,kx,ky,9.5,MS if i else DS,LS if i else MS); limb(c,kx,ky,X,Y,8.5,LS if i else MS,HS if i else LS); c.el(kx,ky,5.4,5.4,K); c.el(kx,ky,4.3,4.3,YE if i else OR); c.el(kx-.8,ky-.9,1.7,1.6,W)
        c.box(X-11,Y-3,X+15,G-fy+1,K,4.5); c.box(X-10,Y-2,X+14,G-fy-1.6,DS,3.6); c.box(X-9,Y-2,X+5,Y+1.2,LS,1.5); c.box(X-10,G-fy-2.6,X+14,G-fy,OR,1)
    # torso: telon de cine
    L=lambda u,v:(tx+u+ln*(-v)*.16,ty+v)
    c.poly([L(-22,-21),L(-15,-26),L(16,-26),L(24,-20),L(25,14),L(17,25),L(-16,25),L(-24,14)],K); c.poly([L(-20.5,-20),L(-14,-24.6),L(15,-24.6),L(22.4,-19),L(23.4,13.4),L(16,23.4),L(-15,23.4),L(-22.4,13.4)],RD)
    for i in range(6): u=-19+i*7; c.poly([L(u,-21.5),L(u+3.8,-22),L(u+4.6,14),L(u+.4,14)],R_); c.line([L(u+.9,-20.5),L(u+1.5,13)],(255,120,100),.9)
    c.poly([L(-21,-23),L(22,-23),L(23,-17.6),L(-22,-17.6)],K); c.poly([L(-20,-22),L(21,-22),L(22,-18.6),L(-21,-18.6)],YE)
    for i in range(6): q=L(-16+i*7,-17.6); c.el(q[0],q[1],2.6,2.3,K); c.el(q[0],q[1]-.5,1.7,1.5,YE)
    # cinturon de pelicula
    c.poly([L(-24.5,11),L(25,11),L(24,21),L(-22,21)],K); c.poly([L(-22.6,14),L(23.2,14),L(22.6,18),L(-21.6,18)],HS)
    for i in range(9): 
        u=-21+i*5.2; c.poly([L(u,11.8),L(u+2.4,11.8),L(u+2.4,13.2),L(u,13.2)],W); c.poly([L(u,18.9),L(u+2.4,18.9),L(u+2.4,20.3),L(u,20.3)],W); c.poly([L(u+3.6,14),L(u+4.4,14),L(u+4.4,18),L(u+3.6,18)],K)
    q=L(1,-3); c.el(*q,8.6,8.6,K); c.el(*q,7.4,7.4,YE); pts=[]
    for i in range(10): r=(6.4 if i%2==0 else 2.7); pts.append((q[0]+math.sin(i*math.pi/5+ln)*r,q[1]-math.cos(i*math.pi/5+ln)*r))
    c.poly(pts,R_)
    # cabeza camara
    H=lambda u,v:(hx+u*math.cos(ln*.5)-v*math.sin(ln*.5),hy+u*math.sin(ln*.5)+v*math.cos(ln*.5)); Z=lambda pts,f:c.poly([H(*q) for q in pts],f)
    limb(c,tx+ln*3,ty-24,hx,hy+8,9,DS,MS)
    reel(c,*H(-11,-18),10.5,p['rr']); reel(c,*H(9,-20),9,-p['rr']*1.15)
    Z([(-21,-11),(17,-11),(19,-9),(19,10),(16,13),(-19,13),(-22,10)],K); Z([(-19.6,-9.6),(16.4,-9.6),(17.6,-8),(17.6,9.4),(15.4,11.6),(-18.4,11.6),(-20.6,9.4)],MS); Z([(-19.6,-9.6),(16.4,-9.6),(17,1),(-20,1)],LS); Z([(-17,-8.4),(6,-8.4),(6,-5.6),(-17,-5.6)],HS)
    Z([(17,-9),(29,-12.4),(32,-12.4),(32,11),(29,11),(17,7.6)],K); Z([(18,-7.8),(28,-10.8),(28,9.6),(18,6.4)],DS); Z([(18,-7.8),(28,-10.8),(28,-6),(18,-4)],LS); Z([(28.6,-11.4),(31,-11.4),(31,10),(28.6,10)],YE)
    e=H(2.5,-1.4); gl=p['eye']
    c.el(*e,7.8,7.4,K); c.el(*e,6.6,6.2,RD); c.el(*e,4.8,4.5,R_ if gl<.5 else W); c.el(*e,2.4,2.3,YE if gl<.5 else R_); c.el(e[0]-2,e[1]-2,1.3,1.1,W)
    w=p['brow']; Z([(-8,-10-w),(13,-5.4+w),(12.6,-1.8+w),(-8.4,-6.2-w)],K)     # ceja enojada
    j=p['jaw']; Z([(-16,5),(15,5),(14.6,10+j),(-15.4,10+j)],K); Z([(-14.8,6),(13.8,6),(13.4,9+j),(-14.2,9+j)],RD)
    for i in range(6): u=-14+i*4.6; Z([(u,6),(u+4.2,6),(u+2.1,8.2+j*.35)],W); Z([(u,9+j),(u+4.2,9+j),(u+2.1,6.9+j*.65)],HS)
    # boina
    c_=H(-12,-10); Z([(-24,-11),(-21,-16.6),(-9,-18.4),(3,-15),(4,-10.6)],K); Z([(-22.6,-11.8),(-20,-15.6),(-9,-17),(1.6,-14),(2.6,-11.6)],PU); Z([(-19,-15),(-9,-16.4),(-4,-15),(-18,-13.2)],(196,130,226))
    # brazo delantero con claqueta
    ex,ey,wx,wy=ik(*shF,tx+30+p['hx'],ty+4+p['hy'],19,p['el']); limb(c,*shF,ex,ey,9.5,LS,HS); 
    if p['cl']>.5: clapper(c,wx-3*math.cos(p['ba']),wy-3*math.sin(p['ba']),p['ba'],p['op'])
    limb(c,ex,ey,wx,wy,8.5,HS,W); c.ball(ex,ey,5.6); c.el(shF[0],shF[1],8.4,8.4,K); c.el(shF[0],shF[1],7.3,7.3,R_); c.el(shF[0]-1.6,shF[1]-2,4,3.2,(255,120,100)); c.el(shF[0]+.6,shF[1]+1,2,2,YE)
    c.el(wx,wy,5.8,5.8,K); c.el(wx,wy,4.7,4.7,W); c.el(wx+.8,wy+1,3.4,3.2,HS)
    for q in (-1.8,1,): c.line([(wx+1.4,wy+q),(wx+4.6,wy+q)],K,.8)
    if fx:   # impacto
        X=wx+34*math.cos(p['ba']); 
        for rr,col in ((17,K),(15.6,R_),(12,OR),(8,YE),(4,W)):
            c.poly([(X+math.cos(i*math.pi/9+fx)*rr*(1.2 if i%2==0 else .55),G-3+math.sin(i*math.pi/9+fx)*rr*(.8 if i%2==0 else .4)) for i in range(18)],col)
        for i in range(5): c.el(X-26+i*13,G-2-(i%2)*3,4.5,3.4,K); c.el(X-26+i*13,G-2.4-(i%2)*3,3.4,2.4,HS)
    return c
BASE=dict(bob=0,lean=0,mx=0,my=0,ma=.25,f1x=16,f1y=0,f2x=-16,f2y=0,hx=0,hy=4,el=1,ba=-.12,op=.35,rr=0,eye=0,brow=0,jaw=0,cl=1)
def P_(**k): d=dict(BASE); d.update(k); return d
def directorframes():
    class F_(list):
        pass
    F=[]; tau=math.tau
    for i in range(6): q=tau*i/6; F.append(director(P_(bob=1.6*math.sin(q),hy=4+2*math.sin(q-.7),my=1.6*math.sin(q-.5),op=.3+.16*math.sin(q),rr=i*tau/30,ma=.25+.06*math.sin(q))).out2())
    for i in range(8):
        q=tau*i/8; st=lambda z:(15*math.cos(z),max(0,9*math.sin(-z)) if 1 else 0); a=st(q); b=st(q+math.pi)
        F.append(director(P_(bob=-1.8*abs(math.sin(q)),lean=.22+.05*math.sin(2*q),f1x=5+a[0],f1y=a[1],f2x=-5+b[0],f2y=b[1],hx=3*math.cos(q),hy=4+2*math.sin(2*q),mx=-4*math.cos(q),op=.3+.2*abs(math.sin(q)),rr=i*tau/40)).out2())
    up=P_(bob=-3,lean=-.35,hx=-18,hy=-58,ba=-1.0,op=.85,jaw=5,brow=-1.4,mx=-6,my=-8,ma=-.3,el=-1); low=P_(bob=8,lean=.75,hx=20,hy=34,ba=.06,op=.02,jaw=2,brow=1.4,mx=-8,my=-14,ma=-.5,f1x=22,f2x=-20)
    for t in (.3,.65,.92,1): F.append(director(dict(lerp(P_(),up,ease(t)),rr=t)).out2())
    for t in (.45,): m=lerp(up,low,t); m['el']=-1; m['hx']+=16; F.append(director(m).out2())
    F.append(director(low,.2).out2()); F.append(director(dict(low,op=.12),.5).out2()); F.append(director(lerp(low,P_(),.55)).out2())
    back=P_(bob=1,lean=-.4,hx=-26,hy=-10,ba=-.9,op=.5,jaw=1,eye=0,brow=1.4,my=-4); out_=P_(bob=0,lean=.55,hx=16,hy=-12,ba=-.25,op=.9,jaw=6,eye=1,brow=1,mx=-8)
    for t in (.4,.85,1): F.append(director(dict(lerp(P_(),back,ease(t)),rr=t*1.4)).out2())
    F.append(director(dict(lerp(back,out_,.7),rr=2.2)).out2()); F.append(director(dict(out_,rr=3)).out2()); F.append(director(dict(lerp(out_,P_(),.6),rr=3.5)).out2())
    h=P_(bob=2,lean=-.7,hx=-2,hy=-22,ba=-.7,op=1.0,jaw=6,eye=1,brow=-3,mx=-10,my=-20,ma=-.9,f1x=20,f1y=5,f2x=-14)
    for t in (.6,1,.5): F.append(director(lerp(P_(),h,t)).out2())
    def burst(c,x,y,r,s):
        for rr,col in ((r+1.2,K),(r,R_),(r*.78,OR),(r*.52,YE),(r*.26,W)): c.poly([(x+math.cos(i*math.pi/9+s)*rr*(1 if i%2==0 else .6),y+math.sin(i*math.pi/9+s)*rr*(1 if i%2==0 else .6)) for i in range(18)],col)
    c=director(dict(h,bob=4)); burst(c,44,106,13,.1); burst(c,82,84,11,.4); F.append(c.out2())
    c=director(dict(h,bob=12,lean=-.8,jaw=8)); burst(c,62,108,20,.2); burst(c,34,84,12,.5); burst(c,92,120,13,.3); F.append(c.out2())
    c=C(DW,DH)
    for i,(x,y,r) in enumerate(((62,86,28),(36,96,18),(90,94,20),(50,66,17),(78,64,16))): c.el(x,y,r+1.2,r+1.2,K); c.el(x,y,r,r,MS); c.el(x-r*.2,y-r*.25,r*.72,r*.66,LS)
    c.im=c.im.transform(c.im.size,Image.AFFINE,(1,0,0,0,1,-36*S)); c.d=ImageDraw.Draw(c.im); burst(c,62,130,24,.2); burst(c,38,138,12,.4); burst(c,90,136,13,.1); F.append(c.out2())
    c=C(DW,DH)   # restos
    for x,h_ in ((40,26),(64,34),(88,24)): c.line([(x,104-h_+q) if 0 else (x+3*math.sin(q*.35),100-q) for q in range(0,h_)],MS,2.6)
    for x,y,r in ((34,110,9),(94,110,9)): reel(c,x,y,r,.5)
    c.poly([(26,119),(34,104),(52,100),(78,98),(96,106),(108,119)],K); c.poly([(29,118),(36,106),(52,102),(77,100),(94,107),(104,118)],DS); c.poly([(38,108),(52,102),(64,102),(50,112)],MS); c.box(70,104,92,116,K,2); c.box(71,105,91,115,R_,1.5); c.box(71,105,91,108,(255,120,100),1)
    clapper(c,44,106,-.16,.5); c.im=c.im.transform(c.im.size,Image.AFFINE,(1,0,0,0,1,-36*S)); F.append(c.out2()); return F
def reelp(f):
    c=C(26,26); reel(c,13,13,12,f*math.tau/20); c.arc(13,13,11,20,70,R_,1.6); return c.out(rim=False)
def signletter(k):
    """letra de cartel que cae"""
    G={'O':["XXXX","X..X","X..X","X..X","XXXX"],'L':["X...","X...","X...","X...","XXXX"],'W':["X..X","X..X","XXXX","XXXX","X..X"],'Y':["X..X","X..X","XXXX",".XX.",".XX."]}['OLWY'[k]]
    c=C(16,16)
    for col,d,e in ((K,0,1.1),(LS,.9,0),(W,0,0)):
        for j,r in enumerate(G):
            for i,z in enumerate(r):
                if z=='X': c.box(2+i*3+d-e,.9+j*2.8+d-e,2+i*3+3.05+d+e,.9+j*2.8+2.85+d+e,col)
    return c.out(rim=False)
def beamball(f):
    c=C(24,24)
    for r,col in ((11.5-f,OR),(9.6-f*.6,YE),(7.2,W)): c.el(12,12,r,r,col)
    return c.out(rim=False)
def keycard(f):
    c=C(30,30); c.box(3,7.5,27,22.5,K,2.6); c.box(4,8.5,26,21.5,OR,2); c.box(4,8.5,25,20.4,YE,2); c.box(5.4,9.6,18,10.8,W,.6); c.el(10,15.4,3.6,3.6,K); c.el(10,15.4,1.5,1.5,YE); c.box(12.8,14.4,22.6,16.4,K); c.box(17.6,16,19.2,18.8,K); c.box(20.8,16,22.4,18.4,K)
    return c.out(ang=f*45-20,rim=False)
def shard(f):
    c=C(26,26); sh=[(13,2),(22,9),(20,16),(12,24),(8,15),(4,10)]; c.poly(sh,K); c.poly([(13,4),(20.4,9.6),(18.6,15.4),(12,21.6),(9.4,14.6),(6,10.2)],CY); c.poly([(13,4),(20.4,9.6),(12.4,12)],W); c.poly([(12.4,12),(18.6,15.4),(12,21.6)],HS); c.line([(8,10),(14,14)],PU,1.6)
    return c.out(ang=f*90+12,rim=False)
def boost(f):
    c=C(40,12); c.box(0,4,40,12,K,2); c.box(1,5,39,11,DS,1.5); c.box(2,9.6,38,11,LS,.5)
    for i in range(4): x=4+i*9; c.poly([(x,5.3),(x+4,5.3),(x+8,7.6),(x+4,10),(x,10),(x+3.5,7.6)],(YE,OR)[(i+f)%2])
    return c.out(rim=False)
def twinkle(f):
    c=C(16,16); r=[7.5,5,2.5][f]; p=[]
    for i in range(8): q=r*(1 if i%2==0 else .2); p.append((8+math.cos(i*math.pi/4)*q,8+math.sin(i*math.pi/4)*q))
    c.poly(p,W); return c.out(rim=False)
def allsprites():
    """nombre -> (frames RGBA, (ax,ay))"""
    D={}
    D['TRITU']=([tritubot(i) for i in (0,1)],(20,40)); D['NUBOT']=([nubot(i) for i in range(2)],(22,18)); D['IMAN']=([imanbot(i) for i in range(2)],(18,44))
    for n,f in (('OB0',cassette),('OB1',floppy),('OB2',cdisc),('OB3',vhs),('OB4',pad),('OB5',gamecart)):
        fr=rots(f) if n!='OB2' else rots(f)[:2]; D[n]=(fr,(fr[0].shape[1]//2,fr[0].shape[0]//2))
    D['GIFT']=([gift(i) for i in range(3)],(9,17)); D['CHORI']=([chori()],(16,19)); D['EXPL']=([expl(i) for i in range(4)],(20,20))
    D['SPARK']=([spark(i) for i in range(3)],(8,8)); D['SHOT']=([shot(0),shot(1)],(6,6)); D['BRICK']=([brick()],(4,4)); D['SPRING']=([spring(0),spring(1)],(17,24))
    D['ZORRO']=([zorro(i) for i in range(3)],(22,22)); D['CHIP']=([chip32(i) for i in range(2)],(14,27)); D['BOOSTD']=([boostd(i) for i in range(2)],(22,22))
    D['PRA']=([signletter(i) for i in range(4)],(8,8)); D['PRX']=([beamball(0)],(12,12)); D['PRB']=([keycard(i) for i in range(4)],(15,15)); D['PRC']=([shard(i) for i in range(4)],(13,13))
    D['BOOST']=([boost(0),boost(1)],(20,12)); D['TW']=([twinkle(i) for i in range(3)],(8,8))
    D['TREE']=([tree(0),tree(1)],(17,50)); D['HEART']=([heart(1),heart(0)],(0,0)); D['ARROW']=([arrow()],(8,14)); D['BOSS']=([boss(i) for i in range(3)],(56,96))
    return D
def to_idx(rgba,pal=PAL3): 
    i=nearest(rgba[...,:3],pal[1:]).reshape(rgba.shape[:2])+1; return np.where(rgba[...,3]>0,i,0).astype(np.uint8)
if __name__=='__main__':
    L=directorframes(); DW2,DH2=int(DW*DSC),int(DH*DSC); can=np.full((5*(DH2+4),7*(DW2+4),3),(100,160,220),np.uint8)
    for n,f in enumerate(L):
        i=to_idx(f); y,x=n//7*(DH2+4),n%7*(DW2+4); r=can[y:y+i.shape[0],x:x+i.shape[1]]; r[:]=np.where(i[...,None]>0,PAL3[i],r)
    cv2.imwrite('out/dir.png',cv2.resize(can[...,::-1],None,fx=2,fy=2,interpolation=0))
    D=allsprites(); can=np.full((330,560,3),(100,160,220),np.uint8); x=y=2;rh=0
    for n,(fr,a) in D.items():
        for f in fr:
            i=to_idx(f); h,w=i.shape
            if x+w>556: x=2;y+=rh+2;rh=0
            r=can[y:y+h,x:x+w]; r[:]=np.where(i[...,None]>0,PAL3[i],r); x+=w+3; rh=max(rh,h)
    cv2.imwrite('out/art.png',cv2.resize(can[...,::-1],None,fx=3,fy=3,interpolation=0))

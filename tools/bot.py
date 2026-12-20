import sys; sys.path.insert(0,'tools'); from emu import *
W={0:236*16}
PIT=0x7fff
class Bot:
    def __init__(s,e,lv): s.e=e; s.lv=lv; r=open('build/hm%s.bin'%'ABC'[lv],'rb').read(); s.H=np.frombuffer(r,'>i2').astype(int); s.t=0; s.j=0; s.a=0; s.stuck=0; s.lx=0; s.back=0
    def h(s,x): return s.H[max(0,min(len(s.H)-1,x))]
    def objs(s):
        r=[]; e=s.e; a=e.sy['ob']&0xffff; raw=bytes(e.ram[(a+i)^1] for i in range(44*20))
        for i in range(44):
            o=raw[i*20:i*20+20]
            if o[0]: r.append((o[0],int.from_bytes(o[4:8],'big',signed=True)>>8,int.from_bytes(o[8:12],'big',signed=True)>>8,int.from_bytes(o[12:14],'big',signed=True)))
        return r
    def step(s):
        e=s.e; x=e.r('px',4)>>8; y=e.r('py',4)>>8; vx=e.r('pvx'); g=e.r('pground',1); ba=e.r('bossact',1); sp=e.r('spin',1); k='R'; s.t+=1; look=24+abs(vx)//12; jump=att=False
        if ba==1 and s.lv==0:
            st=e.r('bossst'); bt=e.r('bosst'); gx=e.r('gx'); cx=gx+112; k=''
            if st==5 and e.r('gdown',1):
                t=gx+68 if x<cx else gx+156
                if abs(x-t)>8: k='R' if t>x else 'L'
                if s.t%8==0: k+='b'
            elif st==2:
                k='L' if x<cx else 'R'
                if bt>=(26 if e.r('bosshp',1)<=4 else 34) and g and s.j<=0: s.j=26
            elif st==3 and bt>36 and abs(e.r('gtg')-x)<50 and g and s.j<=0: s.j=24
            for o in s.objs():
                if o[0]==11 and abs(o[1]-x)<46 and abs(o[2]-y)<40 and g and s.j<=0: s.j=22
                if o[0]==17 and abs(o[1]-x)<22 and o[2]<y: k='L' if o[1]>x else 'R'
            if s.j>0: s.j-=1; k+='c'
            e.run(1,k); return x,y,ba
        if ba==1:
            bx=e.r('bx',4)>>8; d=bx-x; k='R' if d>0 else 'L'
            if e.r('bossinv',1)>8: k='L' if d>0 else 'R'
            elif abs(d)<150: att=True
            if abs(d)<60 and not sp: k='L' if d>0 else 'R'
            if s.lv==1 and abs(d)<70 and s.t%50==0: jump=True
        else:
            ah=[s.h(x+i) for i in range(8,look,4)]
            if PIT in ah[:max(3,len(ah)//2)] or any(ah[i]-ah[i+1]>14 and ah[i]<PIT for i in range(min(8,len(ah)-1))): jump=True
        for t,ox,oy,ov in s.objs():
            if t in(6,7,8,10,11,17):
                d=ox-x
                if abs(d)<74 and y-60<oy<y+16: att=True
        if abs(x-s.lx)<1: s.stuck+=1
        else: s.stuck=0
        s.lx=x
        if s.stuck>50: jump=True
        if s.stuck>160: s.back=40; s.stuck=0
        if s.back: s.back-=1; k='L'
        if s.j>0: s.j-=1; k+='c'
        elif jump and g: s.j=24; k+='c'
        if s.a>0: s.a-=1
        if att and s.a==0 and not sp: k+='b'; s.a=8
        e.run(1,k); return x,y,ba
def poke(e,n,v): e.ram[(e.sy[n]&0xffff)^1]=v
def boot(e,ch,en=0,S=None):
    sn=(lambda:S.append(e.img())) if S is not None else (lambda:0)
    e.run(75); sn(); e.run(85); sn(); e.run(60); sn(); e.run(150); sn()
    if en: e.run(4,'D'); e.run(8); sn()
    e.run(4,'s'); e.run(110); sn(); e.run(260); sn(); e.run(5,'s'); e.run(120)
    if ch==0: e.run(5,'R')
    if ch==2: e.run(5,'R'); e.run(10); e.run(5,'R')
    e.run(30); sn(); e.run(4,'s'); e.run(34); sn(); e.run(150)
def start(e,ch,en=0):
    boot(e,ch,en); e.run(50); e.run(4,'s'); e.run(120); e.run(4,'s'); e.run(60)
if __name__=='__main__':
    ch=int(sys.argv[1]); N=int(sys.argv[2]); ev=int(sys.argv[3]); e=Emu('consolame.bin'); start(e,ch); lv=e.r('lv',1); print('nivel',lv); b=Bot(e,lv); S=[]; tk=0; pt=0; last=None; deaths=0; lost=0; pf=e.r('tick',2,0,False)
    for i in range(N):
        x,y,ba=b.step(); q=e.r('tick',2,0,False); tk+=(q-pt) if 0<=q-pt<5 else 0; pt=q; st=e.r('pst',1)
        if st==3 and last!=3: deaths+=1; print('muerte',i,x,y,'jefe' if ba else '')
        last=st
        if i%ev==0: S.append(e.img())
        if e.r('lives',1)==1 and st==3 and s_dead(e): break
        if st==4: print('META en',i,'muertes',deaths,'puntaje',e.r('score',4)); break
    t=e.r('tick',2,0,False); print('cuadros juego',tk,'de',i+1,'pos',x,'jefe hp',e.r('bosshp',1)); sheet(S[-40:],5,'out/r2.png')

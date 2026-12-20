import sys,re; sys.path.insert(0,'tools'); from bot import *
mode=sys.argv[1]; e=Emu('consolame.bin'); start(e,0); bx0=int(re.search(r'LVA \{\d+,\d+,(\d+)',open('build/data.h').read()).group(1))
def p16(n,v):
    a=e.sy[n]&0xffff
    for i in range(2): e.ram[(a+i)^1]=((v&0xffff)>>(8*(1-i)))&255
p16('ckx',bx0-30); poke(e,'lives',3); poke(e,'hp',0); poke(e,'pst',3); p16('ptime',100); e.run(60)
S=[]; seen=set(); hits=0; lh=4; n=0; tk=e.r('tick',2,0,False); lag=0; wins=[]; hp0=8; j=0
for i in range(6000):
    x=e.r('px',4)>>8; y=e.r('py',4)>>8; ba=e.r('bossact',1); st=e.r('bossst'); bt=e.r('bosst'); gx=e.r('gx'); gd=e.r('gdown',1); k=''
    if ba!=1: k='R'
    elif mode=='ver': k=''; poke(e,'hp',4); 
    else:
        cx=gx+112; sh=[o for o in Bot(e,0).objs() if o[0] in(11,17)]
        if st==5 and gd:
            t=cx-52 if mode=='cabeza' else (gx+68 if x<cx else gx+156)
            if abs(x-t)>8: k='R' if t>x else 'L'
            elif mode=='cabeza' and y<170: k='R' if cx>x else 'L'
            if mode=='cabeza' and y>170 and e.r('pground',1): j=24
            if i%8==0 and (mode!='cabeza' or y<172): k+='b'
        elif st in(2,): k='L' if x<cx else 'R'
        elif st==3 and bt>36: 
            if abs(e.r('gtg')-x)<46: j=24 if e.r('pground',1) else j
        for o in sh:
            if abs(o[1]-x)<44 and abs(o[2]-y)<60 and e.r('pground',1): j=22 if o[0]==11 else 0; k=k if o[0]==11 else ('L' if o[1]>x else 'R')
        if j>0: j-=1; k+='c'
    if len(sys.argv)>2 and e.r('hp',1)<3 and e.r('hp',1)>0: poke(e,'hp',4)
    e.run(1,k); h=e.r('hp',1); hits+=h<lh; lh=h
    if ba==1:
        n+=1; t=e.r('tick',2,0,False); lag+=t==tk; tk=t; key=(st,bt//(14 if st in(2,3,4,5,7) else 26 if st==9 else 60))
        if (key not in seen) and len(S)<54: seen.add(key); S.append(e.img())
        b=e.r('bosshp',1)
        if b!=hp0: wins.append((i,hp0,b,'cabeza' if e.r('ghurtk',1) else 'puno')); hp0=b; S.append(e.img())
    if ba==2 or e.r('lives',1)<2: break
    if mode=='ver' and n>1900: break
e.run(50); S.append(e.img()); print(mode,'fin: jefe',ba,'hp',e.r('bosshp',1),'cuadros',n,'lag',lag,'golpes recibidos',hits,wins); sheet(S,6,f'out/gt_{mode}.png')

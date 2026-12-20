import sys; sys.path.insert(0,'tools'); from bot import *
lv=int(sys.argv[1]); e=Emu('consolame.bin'); start(e,lv); import re
bx=int(re.search(r'LV%s \{\d+,\d+,(\d+)'%'ABC'[lv],open('build/data.h').read()).group(1)); H=np.frombuffer(open('build/hm%s.bin'%'ABC'[lv],'rb').read(),'>i2').astype(int)
def p32(n,v):
    a=e.sy[n]&0xffff; v&=0xffffffff
    for i in range(4): e.ram[(a+i)^1]=(v>>(8*(3-i)))&255
def p16(n,v):
    a=e.sy[n]&0xffff
    for i in range(2): e.ram[(a+i)^1]=((v&0xffff)>>(8*(1-i)))&255
p16('ckx',bx-30); poke(e,'lives',3); poke(e,'hp',1)
# morir para reaparecer junto al jefe
poke(e,'hp',0); poke(e,'pst',3); p16('ptime',100); e.run(60)
b=Bot(e,lv); S=[]; seen={}; t0=None; lag=0; tk=e.r('tick'); n=0; hits=0; lh=4; fight=int(sys.argv[2])
for i in range(4000):
    if fight or i<150: b.step()
    else: e.run(1,('' if i%200<100 else 'L' if i%200<110 else ''))
    if not fight: poke(e,'hp',4)
    if e.r('bossact',1)==1:
        n+=1; f=e.r('bossfr'); t=e.r('tick'); lag+=(t==tk); tk=t
        if f not in seen and f<60: seen[f]=1; e.run(1); S.append(e.img())
    h=e.r('hp',1); hits+=h<lh; lh=h
    if e.r('bossact',1)==2 or (fight==0 and i>2500): break
e.run(40); S.append(e.img()); print('jefe',lv,'hp',e.r('bosshp',1),'cuadros',n,'lag',lag,'golpes',hits,'frames vistos',sorted(seen)); sheet(S[:36],6,f'out/j{lv}.png')

# juego al azar: busca atascos, cuelgues y salidas del mapa
import sys,random; sys.path.insert(0,'tools'); from bot import *
ch=int(sys.argv[1]); e=Emu('consolame.bin'); start(e,ch); R=random.Random(ch); k=''; mx=0; hist=[]; stuck=0
for i in range(9000):
    if i%12==0: k=''.join(c for c,p in (('R',.72),('L',.16),('b',.3),('c',.4),('D',.06)) if R.random()<p); k=k.replace('L','') if 'R' in k else k
    e.run(1,k)
    if i%50==0 and e.r('hp',1)<3: poke(e,'hp',4)
    x=e.r('px',4)>>8; mx=max(mx,x); hist.append(x)
    if len(hist)>900 and max(hist[-900:])-min(hist[-900:])<6 and e.r('pst',1)==0:
        stuck+=1
        if stuck==1: print('atasco x',x,'y',e.r('py',4)>>8,'jefe',e.r('bossact',1)); S=e.img(); cv2.imwrite('out/stk.png',S)
    if e.r('pst',1)==4: break
print('azar',ch,'max x',mx,'fin',e.r('pst',1),'cuadros',i,'atascos',stuck,'tick',e.r('tick'))

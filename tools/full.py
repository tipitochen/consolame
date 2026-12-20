import sys; sys.path.insert(0,'tools'); from bot import *
ch=int(sys.argv[1]); en=int(sys.argv[2]); ev=int(sys.argv[3]); e=Emu('consolame.bin'); S=[]; boot(e,ch,en,S)
for i in range(7): e.run(130); S.append(e.img())
e.run(4,'s'); e.run(110); S.append(e.img()); e.run(4,'s'); e.run(50); lv=e.r('lv',1); b=Bot(e,lv); last=0; hs=0; st=0; G=[]
tk=0;pt=e.r('tick',2,0,False); mh=4; hits=0; lh=4
for i in range(9000):
    x,y,ba=b.step(); st=e.r('pst',1); q=e.r('tick',2,0,False); tk+=(q-pt) if 0<=q-pt<5 else 0; pt=q; h=e.r('hp',1)
    if h<lh: hits+=1
    lh=h
    if st==3 and last!=3: hs+=1; print('muerte',i,x,y,ba)
    last=st
    if i%ev==0: G.append(e.img())
    if st==4 or (st==3 and e.r('lives',1)==1 and e.r('ptime')>80): break
print('pj',ch,'en',en,'nivel',lv,'res',st,'cuadros',i,'ticks',tk,'muertes',hs,'golpes',hits,'x',x)
for i in range(9): e.run(90); S.append(e.img())
for i in range(3): e.run(150); S.append(e.img())
e.run(5,'s'); e.run(200); S.append(e.img())
sheet(S,6,f'out/f{ch}.png'); sheet(G[:48],6,f'out/g{ch}.png')

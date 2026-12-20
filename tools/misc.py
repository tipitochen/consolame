import sys; sys.path.insert(0,'tools'); from bot import *
S=[]; e=Emu('consolame.bin'); start(e,0,1); b=Bot(e,0)
for i in range(700): b.step()
poke(e,'lives',1); poke(e,'hp',1); poke(e,'inv',0); n=0
while e.r('lives',1)>0 and n<9000: e.run(1,'R'); n+=1
e.run(60); S.append(e.img()); e.run(170); S.append(e.img()); e.run(4,'s'); e.run(150); S.append(e.img()); print('continua',e.r('lives',1),e.r('px',4)>>8); e.run(3,'s'); e.run(10); S.append(e.img()); e.run(3,'s')
e=Emu('consolame.bin',opts={'genesis_plus_gx_region_detect':'pal'}); start(e,2); b=Bot(e,2); r=0
for i in range(3500):
    b.step()
    if e.r('pst',1)==4: r=1; break
print('PAL',e.r('ispal',1),'llega',r,i)
sheet(S,4,'out/misc.png')

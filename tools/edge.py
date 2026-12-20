import sys; sys.path.insert(0,'tools'); from bot import *
e=Emu('consolame.bin'); start(e,0); b=Bot(e,0); idx=np.load('build/levA.npz')['idx']; bad=0; n=0; ex=[]
prev=None
for i in range(1500):
    b.step(); c=e.r('cam'); st=e.r('tick'); im=e.img().astype(int)
    if st<30 or prev is None: prev=c; continue
    # la imagen corresponde a la camara del cuadro anterior
    g=im[210]  # fila del piso
    for cc in (prev,):
        for x in (2,318,319):
            m=idx[210,cc+x]>0; dark=(g[x]==g[x]).all() and abs(g[x]-np.array([73,0,36])).sum()<60
            n+=1
            if m and dark: bad+=1; ex.append((i,cc,x))
    prev=c
print(n,bad,ex[:12])

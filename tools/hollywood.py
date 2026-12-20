# Quita el paisaje a la hoja del gigante (archivo del usuario): PNG transparente
import cv2,numpy as np
X=[(170,393),(404,627),(637,860),(871,1094),(1105,1328)]; Y=[(13,170),(184,367),(380,531),(545,640),(654,745)]; N=[4,5,5,4,5]
HOR=[134,164,127,70,60]      # altura del horizonte en cada fila
K3=np.ones((3,3),np.uint8); EL=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
def reach(c,seed):
    n,l=cv2.connectedComponents(c.astype(np.uint8),connectivity=4); ids=np.unique(l[seed&(l>0)]); return np.isin(l,ids[ids>0])
def cut(im,r,k):
    (x0,x1),(y0,y1)=X[k],Y[r]; c=im[y0:y1,x0:x1]; f=c.astype(np.int32); H,W=f.shape[:2]; B,G,R=f[...,0],f[...,1],f[...,2]; L=(R*3+G*6+B)//10; yy=np.arange(H)[:,None]
    g=cv2.GaussianBlur(c,(3,3),0).astype(np.int32); tex=np.abs(f-g).max(-1)
    sky=(B-R>=6)&(B-G>=8)&(L>=30)&(L<=112)&(tex<9)
    gnd=(yy>HOR[r])&(R-B>=8)&(R-B<=52)&(L>=50)&(L<=124)&(tex<12)
    mid=(yy>HOR[r]-16)&(np.abs(R-B)<=26)&(L>=32)&(L<=84)&(tex<4)&(f.max(-1)-f.min(-1)<=28)&(yy<HOR[r]+(40 if r>2 else 6)); sky|=mid&(r>2)
    ed=np.zeros((H,W),bool); ed[0]=ed[:,0]=ed[:,-1]=True; ed[-1]=True
    s=reach(cv2.erode(sky.astype(np.uint8),EL)>0,ed); n,l,st,_=cv2.connectedComponentsWithStats((sky&~s).astype(np.uint8),connectivity=4)
    for j in range(1,n):                       # huecos cerrados de cielo (entre piernas, brazos)
        if st[j,4]>=34 and (tex[l==j].mean()<4.2) and (B-R)[l==j].mean()>14: s|=l==j
    s=(cv2.dilate(s.astype(np.uint8),K3,iterations=2)>0)&sky|s
    q=gnd&~s; e=cv2.erode(q.astype(np.uint8),EL)>0; t=reach(e,ed); t=(cv2.dilate(t.astype(np.uint8),K3,iterations=1)>0)&q|t
    fg=~(s|t)
    # linea del horizonte: trazos finos y horizontales en esa franja
    band=np.abs(yy-HOR[r])<=(13 if r<3 else 20); op=cv2.morphologyEx(np.pad(fg.astype(np.uint8),6),cv2.MORPH_OPEN,np.ones((6,1),np.uint8))[6:-6,6:-6]>0
    thin=fg&~op&band&(L<118); fg&=~thin
    # borde violeta: pixeles azulados del contorno que tocan el fondo
    vio=(B-G>=19)&(R-G>=5)&(B-R>=3)&(L<=118); vio=cv2.morphologyEx(vio.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))>0
    fg&=~(cv2.dilate(vio.astype(np.uint8),np.ones((2,2),np.uint8))>0)|(L>120)
    navy=(B-R>=13)&(B-G>=10)&(L>=34)&(L<=92)&(tex<5); n,l,st,_=cv2.connectedComponentsWithStats((fg&navy).astype(np.uint8),connectivity=4)
    for j in range(1,n):
        if st[j,4]>=26 and tex[l==j].mean()<3: fg[l==j]=False
    edge=fg&(cv2.dilate((~fg).astype(np.uint8),K3)>0); fg&=~(edge&(B-R>=15)&(B-G>=10)&(L>=34)&(L<=110))
    w=cv2.filter2D(fg.astype(np.float32),-1,np.ones((3,3),np.float32),borderType=cv2.BORDER_REPLICATE); fg=(fg&(w>=4))|(~fg&(w>=7)&(L<70))      # alisa el contorno
    n,l,st,_=cv2.connectedComponentsWithStats(fg.astype(np.uint8),connectivity=8); b=1+np.argmax(st[1:,4]); sat=f.max(-1)-f.min(-1)
    for j in range(1,n):                       # piedritas y rayas sueltas del paisaje
        if j==b: continue
        m=l==j; y=st[j,1]+st[j,3]
        fx=(L[m].max()>150) or (sat[m].max()>95 and L[m].max()>110) or (r in(1,4) and y<HOR[r] and st[j,4]>=10)
        if not fx or st[j,4]<4: fg[m]=False
    return c,fg
def run(im): return [[cut(im,r,k) for k in range(N[r])] for r in range(5)]
def full(im):
    """cuadros RGBA; a los de danio y a los dos primeros de derrota les completa las piernas con las del parado"""
    S=run(im); F=[[np.dstack([c,m*np.uint8(255)]) for c,m in r] for r in S]; base=F[0][0]; H=base.shape[0]; jy=96   # corte a la altura de la cintura
    for r,ks in ((3,range(4)),):
        for k in ks:
            q=F[r][k]; h=q.shape[0]; o=np.zeros_like(base); o=np.zeros((H,q.shape[1],4),np.uint8); leg=base.copy(); leg[:jy-4]=0; leg[:136,:54]=0; leg[:136,168:]=0; leg[136:,:40]=0; leg[136:,182:]=0
            arm=base.copy(); arm[:h-6]=0; arm[:,54:168]=0      # manos que faltan
            if k<2:                                      # mano derecha: solo desde la muneca, subida para encajar
                arm[:,168:]=0; sh=14; arm[h-5:H-sh,168:]=base[h-5+sh:H,168:]; arm[h-5:h+1,168:][:,:0]=0
            for src in (arm,leg): m=src[...,3]>0; o[m]=src[m]
            m=q[...,3]>0; o[:h][m]=q[m]; F[r][k]=o
    return F
if __name__=='__main__':
    im=cv2.imread('art/hollywood_original.png'); A=np.zeros(im.shape[:2]+(4,),np.uint8)
    for r,row in enumerate(run(im)):
        for k,(c,m) in enumerate(row):
            y,x=Y[r][0],X[k][0]; A[y:y+c.shape[0],x:x+c.shape[1]]=np.dstack([c,m*np.uint8(255)])
    cv2.imwrite('out/hollywood_sin_fondo.png',A); g=np.full(im.shape,(90,200,90),np.uint8); m=A[...,3]>0; g[m]=A[...,:3][m]; cv2.imwrite('out/hw.png',cv2.resize(g[:,165:1335],None,fx=1.6,fy=1.6,interpolation=0))

    F=full(im); cw,chh=234,196; B_=np.zeros((chh*5,cw*5,4),np.uint8)
    for r,row in enumerate(F):
        for k,q in enumerate(row): h,w=q.shape[:2]; y=chh*(r+1)-6-h; x=cw*k+(cw-w)//2; B_[y:y+h,x:x+w]=q
    cv2.imwrite('out/hollywood_completo.png',B_); g=np.full(B_.shape[:2]+(3,),(90,200,90),np.uint8); m=B_[...,3]>0; g[m]=B_[...,:3][m]; cv2.imwrite('out/hw2.png',cv2.resize(g,None,fx=1.6,fy=1.6,interpolation=0))

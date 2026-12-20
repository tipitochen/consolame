# Coloso: cuadros para el plano A, recortados contra la azotea (y=192)
import sys; sys.path.insert(0,'tools')
import cv2,numpy as np
from mdgfx import *
import hollywood as hw
SC=1.0; CW=28
#        (fila,col,base) base = y de la planta del cuadro en pantalla
LST=[(0,0,232),(0,1,233),(0,2,234),(0,3,233),(1,0,232),(1,1,228),(1,2,198),(1,3,198),(1,4,232),(2,0,232),(2,1,232),(2,4,232),(3,0,232),(3,1,233),(3,2,235),(3,3,234),(4,0,196),(4,1,197),(4,2,194),(4,3,194),(4,4,194)]
def frames():
    F=hw.full(cv2.imread('art/hollywood_original.png')); o=[]
    for r,k,b in LST:
        q=shrink(F[r][k],SC,sharp=.35); h,w=q.shape[:2]; 
        v=q[...,:3].astype(float); m=v.mean(-1,keepdims=True); ch=v[...,0]-v[...,2]; br=(ch>11)[...,None]      # devolver el marron que se perdia
        v=np.where(br,np.clip((m+(v-m)*1.75)*1.22+np.array([10,0,0]),0,255),v); q=np.dstack([v.astype(np.uint8),q[...,3]])
        c=np.zeros((192,CW*8,4),np.uint8); y=b-h; x=(CW*8-w)//2
        y0=max(0,y); y1=min(192,b); c[y0:y1,max(0,x):max(0,x)+min(w,CW*8)]=q[y0-y:y1-y,max(0,-x):max(0,-x)+CW*8]
        if r==4 and k>=2:      # copete de humo redondeado donde la hoja venia cortada
            top=int(np.nonzero(c[...,3].any(1))[0].min()); xs=np.nonzero(c[top+1,:,3])[0]
            if len(xs)>12:
                xa,xb=xs.min(),xs.max(); X_=np.arange(CW*8); t_=np.clip((X_-xa)/(xb-xa),0,1); cut_=13*(1-np.sqrt(np.clip(1-(2*t_-1)**2,0,1)))+2.5*(1+np.cos(t_*19))
                for x_ in range(max(0,xa-2),min(CW*8,xb+3)): c[top:top+int(cut_[x_]),x_]=0
        n,l,s,_=cv2.connectedComponentsWithStats((c[...,3]>0).astype(np.uint8),connectivity=8)
        for j in range(1,n):
            if s[j,4]<14: c[l==j]=0
        o.append(c)
    return o
if __name__=='__main__':
    fr=frames()
    for i,f in enumerate(fr): print(i,sum(t.any() for t in tiles_of(f[...,3])),end=' | ')

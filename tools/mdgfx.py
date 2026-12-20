import numpy as np, cv2
LV=np.array([0,36,73,109,146,182,219,255],float)
GRID=np.array([[LV[r],LV[g],LV[b]] for r in range(8) for g in range(8) for b in range(8)])
WT=np.array([.9,1.2,.75])  # peso perceptual RGB
def snap(c):
    c=np.asarray(c,float); return LV[np.abs(c[...,None]-LV).argmin(-1)]
def mdcol(c):
    i=np.abs(np.asarray(c,float)[...,None]-LV).argmin(-1); return int(i[2])<<9|int(i[1])<<5|int(i[0])<<1
def d2(a,b):
    a=a*WT;b=b*WT
    return (a**2).sum(-1)[:,None]+(b**2).sum(-1)[None]-2*a@b.T
def palette(px,n,fixed=(),seed=1,it=14,init=None,w=None):
    """kmeans ponderado -> n colores en la grilla de 9 bits (fixed incluidos)"""
    px=np.asarray(px,float).reshape(-1,3)
    q=(px/6).astype(int); key=q[:,0]*2809+q[:,1]*53+q[:,2]
    u,inv,cnt=np.unique(key,return_inverse=True,return_counts=True)
    if w is None: W=cnt.astype(float)
    else: W=np.bincount(inv,w)
    P=np.stack([np.bincount(inv,px[:,k])/cnt for k in range(3)],1)
    W=W**.75
    fx=np.array(fixed,float).reshape(-1,3); k=n-len(fx)
    C=list(fx)
    if init is not None and len(init)==k: C=np.vstack([fx,init])
    else:
        if not C: C=[(P*W[:,None]).sum(0)/W.sum()]
        while len(C)<n:
            d=d2(P,np.array(C)).min(1); C.append(P[(d*W).argmax()])
        C=np.array(C)
    for _ in range(it):
        a=d2(P,C).argmin(1)
        for j in range(len(fx),n):
            m=a==j
            if m.any(): C[j]=(P[m]*W[m,None]).sum(0)/W[m].sum()
    S=snap(C)
    # evitar duplicados tras el redondeo
    for j in range(len(fx),n):
        if any((S[j]==S[i]).all() for i in range(j)):
            d=d2(P,np.delete(S,j,0)).min(1); t=P[(d*W).argmax()]
            S[j]=snap(t)
    return S
def nearest(px,pal): return d2(np.asarray(px,float).reshape(-1,3),np.asarray(pal,float)).argmin(1)
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16-.5
def dither(img,amt):
    h,w=img.shape[:2]; return np.clip(img.astype(float)+np.tile(BAY,(h//4+1,w//4+1))[:h,:w,None]*amt,0,255)
def tiles_of(idx):
    h,w=idx.shape; return idx.reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,8,8).astype(np.uint8)
def pack(t):
    t=np.asarray(t,np.uint8).reshape(-1,8,4,2); return (t[...,0]<<4|t[...,1]).tobytes()
def scene(img,npal,fixed=None,amt=10,it=10,free=None,seed=3):
    """img RGB (mult. de 8) -> idx por pixel, paleta por tile, paletas[npal][16]; fixed={pal:{idx:color}}"""
    fixed=fixed or {}
    h,w=img.shape[:2]; D=dither(img,amt)
    T=img.astype(float).reshape(h//8,8,w//8,8,3).transpose(0,2,1,3,4).reshape(-1,64,3)
    TD=D.reshape(h//8,8,w//8,8,3).transpose(0,2,1,3,4).reshape(-1,64,3)
    n=len(T); rng=np.random.default_rng(seed)
    feat=np.concatenate([T.mean(1),T.min(1)*.5,T.max(1)*.5],1).astype(np.float32)
    _,lab,_=cv2.kmeans(feat,npal,None,(3,40,.1),5,cv2.KMEANS_PP_CENTERS); lab=lab.ravel()
    pals=[None]*npal
    best=(1e30,None,None)
    for k in range(it):
        for p in range(npal):
            fx=[fixed[p][i] for i in sorted(fixed.get(p,{}))]
            px=T[lab==p].reshape(-1,3)
            if len(px)==0: px=T[rng.integers(0,n,20)].reshape(-1,3)
            pals[p]=palette(px,15,fx,it=8)
        E=np.stack([d2(T.reshape(-1,3),pals[p]).min(1).reshape(n,64).sum(1) for p in range(npal)],1)
        lab2=E.argmin(1); e=E.min(1).sum()
        if e<best[0]: best=(e,[q.copy() for q in pals],lab2.copy())
        if (lab2==lab).all(): break
        lab=lab2
    e,pals,lab=best
    out=np.zeros((n,64),np.uint8); full=[]
    for p in range(npal):
        fk=sorted(fixed.get(p,{})); rest=[i for i in range(1,16) if i not in fk]; order=fk+rest
        m=lab==p
        if m.any(): out[m]=np.array(order,np.uint8)[nearest(TD[m],pals[p])].reshape(-1,64)
        f=np.zeros((16,3)); 
        for c,i in zip(pals[p],order): f[i]=c
        full.append(f)
    return out.reshape(-1,8,8),lab,np.array(full),(e/(n*64))**.5
def dedupe(tiles,base=None):
    """-> lista unica, refs (indice|hflip<<11|vflip<<12)"""
    d=base if base is not None else {}; L=[None]*len(set(v&0x7ff for v in d.values())); refs=[]
    new=[]
    for t in tiles:
        k=t.tobytes()
        if k not in d:
            i=len(L); L.append(t); new.append(t)
            for hv,tt in ((0x1800,t[::-1,::-1]),(0x1000,t[::-1]),(0x800,t[:,::-1]),(0,t)): d[tt.tobytes()]=i|hv
        refs.append(d[k])
    return L,np.array(refs)
def render(tiles,lab,pals,wt):
    n=len(tiles); o=np.zeros((n,8,8,3),np.uint8)
    for i in range(n): o[i]=pals[lab[i]][tiles[i]]
    return o.reshape(-1,wt,8,8,3).transpose(0,2,1,3,4).reshape(n//wt*8,wt*8,3)
def shrink(rgba,s,ang=0,sharp=.45):
    """BGRA uint8 -> RGBA reducido con alfa binario"""
    a=rgba[...,3:].astype(np.float32)/255; c=rgba[...,:3].astype(np.float32)*a
    f=np.dstack([c,a]); h,w=f.shape[:2]
    H,W=int(np.ceil(h*s)),int(np.ceil(w*s))
    big=cv2.warpAffine(f,np.float32([[s*4,0,0],[0,s*4,0]]),(W*4,H*4),flags=cv2.INTER_LINEAR)
    f=cv2.resize(big,(W,H),interpolation=cv2.INTER_AREA)
    al=f[...,3]; rgb=f[...,:3]/np.maximum(al[...,None],1e-3)
    if sharp:
        bl=cv2.GaussianBlur(f,(0,0),1.0); bl=bl[...,:3]/np.maximum(bl[...,3:],1e-3)
        rgb=np.clip(rgb+(rgb-bl)*sharp,0,255)
    return np.dstack([rgb[...,::-1],(al>=.5)*255]).astype(np.uint8)

# Recorta los sprites del usuario desde las hojas originales
import cv2, numpy as np
U='art/'
FILES=dict(sega='62387849-image.png',nint='0f70f55a-image.png',play='b2d3f341-image.png')
R={}
R['play']=[
 ('walk',48,131,[(268,382),(405,522),(553,652),(685,802),(826,942),(965,1074)]),
 ('atk',165,264,[(268,382),(405,520),(543,668),(683,817),(822,952),(963,1078)]),
 ('jump',288,384,[(268,382),(403,522),(543,662),(685,802)]),
 ('fall',413,503,[(268,382),(403,526),(543,664),(680,807)]),
 ('dmg',526,620,[(268,382),(410,522),(545,664),(681,805)]),
 ('over',645,742,[(268,380),(400,524),(541,668),(681,810),(818,944),(953,1082)])]
R['nint']=[
 ('walk',33,131,[(244,371),(386,518),(536,662),(678,804),(823,952),(975,1096)]),
 ('atk',141,274,[(256,360),(396,494),(528,664),(681,824),(840,990),(998,1094)]),
 ('jump',284,405,[(244,371),(403,500),(525,654),(669,799)]),
 ('fall',415,521,[(241,368),(386,512),(524,652),(669,803)]),
 ('dmg',526,636,[(245,371),(390,514),(533,662),(671,802)]),
 ('over',646,746,[(245,371),(388,512),(528,667),(674,804),(818,947),(965,1098)])]
R['sega']=[
 ('walk',37,133,[(226,356),(392,502),(529,663),(698,796),(848,967),(988,1120)]),
 ('atk',159,279,[(243,338),(396,492),(510,672),(688,828),(836,992),(1013,1106)]),
 ('jump',292,401,[(228,352),(372,510),(528,662),(678,810)]),
 ('fall',420,513,[(220,354),(371,508),(524,665),(678,817)]),
 ('dmg',529,632,[(226,358),(378,498),(527,654),(678,820)]),
 ('over',648,747,[(226,358),(370,504),(525,658),(681,822),(831,972),(982,1124)])]
DBG=0
N={'nint':('0c019589-image.png',[('idle',33,131,[(244,366),(388,508),(536,652),(680,796),(826,946),(972,1092)]),('walk',145,243,[(244,371),(386,518),(536,662),(678,804),(823,952),(975,1096)]),('spin',256,346,[(262,356),(394,504),(544,642),(670,790),(816,942),(962,1098)])]),
 'sega':('ce7a919a-image.png',[('idle',37,133,[(228,352),(382,503),(536,657),(690,809),(840,963)])]),
 'play':('c3cf280f-image.png',[('idle',48,131,[(268,382),(406,522),(550,660),(686,802),(826,944)])])}
X32=[('idle',34,163,[(262,412),(430,578),(598,746),(766,914),(934,1080),(1102,1248)]),('walk',178,306,[(260,412),(430,578),(598,748),(766,914),(930,1080),(1102,1246)]),
 ('atk',315,462,[(270,398),(438,556),(612,762),(774,952),(944,1106),(1110,1236)]),('jump',462,605,[(260,412),(426,580),(592,752),(764,918)]),('dmg',612,742,[(256,416),(426,586),(598,752),(770,916)])]
TJ=[('j1',40,237,[(218,397),(408,566),(568,752),(756,930),(930,1102),(1112,1276)]),('j2',274,479,[(218,390),(394,566),(570,753),(753,928),(934,1100),(1112,1278)]),('j3',518,723,[(218,382),(384,520),(522,682),(680,824),(820,994),(980,1162),(1144,1314)])]
def extractTJ():
    o=_extract('play','c3baf688-image.png',TJ)
    for k in o:
        for i,(f,ax,ay) in enumerate(o[k]):
            if k=='j3' and i==5:   # conservar solo el cuerpo y el polvo del piso
                n,l,st,_=cv2.connectedComponentsWithStats((f[...,3]>0).astype(np.uint8),connectivity=8); b=1+np.argmax(st[1:,4])
                for j in range(1,n):
                    if j!=b and (st[j,1]<f.shape[0]*.68 or st[j,4]<30): f[...,3][l==j]=0
                continue
            keepbig(f); ys=np.nonzero(f[...,3].any(1))[0]; o[k][i]=(f,ax,int(ys.max())+1)
    return o
def keepbig(f):
    n,l,s,_=cv2.connectedComponentsWithStats((f[...,3]>0).astype(np.uint8),connectivity=8)
    b=1+np.argmax(s[1:,4]); f[...,3]=(l==b)*255
def extract32():
    o=_extract('sega','0cfd4a91-image.png',X32)
    for k in o:
        for i,(f,ax,ay) in enumerate(o[k]):
            m=(f[...,3]>0).astype(np.uint8); q=cv2.morphologyEx(np.pad(m,6),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))[6:-6,6:-6]
            if k!='atk': f[...,3]=q*255; keepbig(f)
            else:
                n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8); b=1+np.argmax(s[1:,4]); x0,y0,w0,h0=s[b][:4]
                for j in range(1,n):
                    if j!=b and (s[j,4]<90 or s[j,0]<x0 or s[j,0]+s[j,2]<6): f[...,3][l==j]=0
    return o
# ---- jefes ----
SW=[('idle',22,151,146,[(150,372,257),(385,606,492),(618,838,727),(856,1076,967)]),('thr',160,311,305,[(150,356,257),(385,616,492),(628,852,727),(862,1097,958),(1100,1326,1203)]),
 ('bar',321,483,477,[(150,375,257),(385,606,492),(618,852,707),(858,1098,943),(1100,1326,1208)]),('dmg',493,616,612,[(150,376,257),(385,608,492),(620,846,727),(862,1084,962)]),('die',625,752,748,[(150,376,257),(385,610,492),(622,840,722),(858,1082,967),(1100,1320,1205)])]
P5=[('idle',9,154,150,[(262,426,340),(482,644,560),(700,862,778),(918,1080,996)]),('brk',161,304,300,[(276,404,340),(490,627,560),(700,852,778),(922,1062,998),(1146,1284,1216)]),
 ('thr',311,455,451,[(250,427,340),(480,672,552),(700,876,788),(912,1107,985),(1138,1300,1216)]),('dmg',461,604,601,[(250,424,340),(476,644,558),(695,860,778),(915,1080,996)]),('die',611,752,747,[(260,427,340),(472,647,558),(685,884,770),(896,1094,995),(1116,1314,1215)])]
def extractboss(file,rows,th=13):
    im=cv2.imread(U+file); o={}
    for name,y0,y1,ay,xs in rows:
        L=[]
        for x0,x1,ax in xs:
            c=im[y0:y1,x0:x1].astype(np.int32); H,W=c.shape[:2]
            br=np.concatenate([c[0],c[-1],c[:,0],c[:,-1]]); ref=np.median(br,0); d=np.abs(c-ref).max(-1); sat=c.max(-1)-c.min(-1)
            bg=(d<th); p=np.pad(bg.astype(np.uint8),1,constant_values=1); n,l=cv2.connectedComponents(p,connectivity=4); fl=l==l[0,0]
            for j in range(1,n):
                m=l==j; A=m.sum()
                if j==l[0,0] or A<(40 if 'ef89' in file else 400): continue
                v=np.pad(d,1)[m]
                if v.mean()<th*.38: fl|=m
            m=(~fl)[1:-1,1:-1].astype(np.uint8); m=cv2.morphologyEx(np.pad(m,4),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))[4:-4,4:-4]
            n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8); b=1+np.argmax(s[1:,4])
            for j in range(1,n):
                if j!=b and s[j,4]<(26 if name in('die','thr','brk','bar') else 60): m[l==j]=0
            L.append((np.dstack([c.astype(np.uint8),m*255]),ax-x0,ay-y0))
        o[name]=L
    return o
def _extract32(): return _extract('sega','0cfd4a91-image.png',X32)
def extract(ch):
    o=_extract(ch,FILES[ch],R[ch]); o.update(_extract(ch,*N[ch])); return o
def _extract(ch,file,rows):
    im=cv2.imread(U+file).astype(np.int32)  # BGR
    base=np.median(im[:,1180:1330].reshape(-1,3),axis=0).astype(np.int32)
    LBL={'sega':[(215,270,285,303),(215,294,518,536),(215,394,638,657)],'play':[(265,325,272,292),(265,352,510,531),(265,460,630,650)],'nint':[]}[ch]
    for x0,x1,y0,y1 in (LBL if file==FILES[ch] else []): im[y0:y1,x0:x1]=base
    H,W=im.shape[:2]
    bg=cv2.medianBlur(im.astype(np.uint8),5)
    ref=np.median(im[:, 1180:1330].reshape(-1,3),axis=0)
    # modelo: color = bg*(k) con k entre .5 y 1.12 -> fondo o sombra
    d=im-ref
    k=(im@ref)/(ref@ref)
    res=np.sqrt(((im-k[...,None]*ref)**2).sum(-1))
    lo={'play':.60,'nint':.60,'sega':.58}[ch]
    cand=((k>lo)&(k<1.14)&(res<{'play':7,'nint':7,'sega':7}[ch])).astype(np.uint8)
    n,lab=cv2.connectedComponents(cand,connectivity=4)
    st=np.bincount(lab.ravel())
    out={}
    border=lab[2,2]
    for name,y0,y1,xs in rows:
        fr=[]
        for i,(x0,x1) in enumerate(xs):
            c=cand[y0:y1,x0:x1].copy()
            c=np.pad(c,1,constant_values=1)
            n,l=cv2.connectedComponents(c,connectivity=4)
            fl=(l==l[0,0])
            # huecos interiores de fondo puro (entre brazo y cuerpo)
            kk=np.pad(k[y0:y1,x0:x1],1,constant_values=1)
            holes=np.zeros_like(fl)
            for j in range(1,n):
                m=l==j
                if j==l[0,0]: continue
                v=kk[m]; yy,xx=np.nonzero(m); A=m.sum()
                big_={'play':30,'nint':30,'sega':60}[ch]
                if A>big_ and v.mean()>.955 and v.std()<.035:
                    if DBG: print(ch,name,i,'hole',A,int(xx.mean()),int(yy.mean()),round(v.mean(),3),round(v.std(),3))
                    if ch!='sega' or yy.mean()>(y1-y0)*.66 or (xx.max()-xx.min())<14: holes|=m
            m=(~fl)[1:-1,1:-1].astype(np.uint8)
            K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)) if ch=='sega' else np.ones((2,2),np.uint8)
            if ch=='sega' and name=='fall' and i==2: m[:441-y0]=0
            m=cv2.morphologyEx(np.pad(m,6),cv2.MORPH_CLOSE,K)[6:-6,6:-6]
            # rellenar huecos internos, menos los de fondo real
            inv=np.pad(1-m,1,constant_values=1); n2,l2=cv2.connectedComponents(inv,connectivity=4)
            m=(l2!=l2[0,0])[1:-1,1:-1].astype(np.uint8)
            m[holes[1:-1,1:-1]]=0
            yb=np.nonzero(m)[0].max(); op=cv2.morphologyEx(np.pad(m,4),cv2.MORPH_OPEN,np.ones((4,4),np.uint8))[4:-4,4:-4]
            m[yb-12:]=op[yb-12:]
            if name=='over' and ((ch=='play' and i==3)): m[:674-y0,700-x0:785-x0]=0
            if name=='over' and ch!='play' and i==5: m[:(692 if ch=='nint' else 688)-y0+2,(1048 if ch=='nint' else 1072)-x0:]=0
            n,l,s,ce=cv2.connectedComponentsWithStats(m,connectivity=8)
            big=1+np.argmax(s[1:,4])
            for j in range(1,n):
                a=s[j,4]
                if j==big: continue
                if a<12 or (name in('fall',) ) or (name=='dmg' and a<60): m[l==j]=0
            rgb=im[y0:y1,x0:x1].astype(np.uint8)
            # ancla: centro de la sombra
            kk=k[y0:y1,x0:x1]; sh=(kk>lo)&(kk<.86)&(res[y0:y1,x0:x1]<7)&(m==0)
            ys,xx=np.nonzero(m)
            lowy=ys.max()
            sh[:int(lowy*0.8)]=False
            if sh.sum()>60:
                sx=np.nonzero(sh)[1]; ax=(np.percentile(sx,2)+np.percentile(sx,98))/2
            else: ax=(xx.min()+xx.max())/2
            fr.append((np.dstack([rgb,m*255]),ax,int(lowy)+1))
        out[name]=fr
    return out
if __name__=='__main__':
    for ch in R:
        o=extract(ch)
        W=1000;can=np.full((820,W,3),(120,200,120),np.uint8);y=0
        for name,fr in o.items():
            x=0;h=max(f[0].shape[0] for f in fr)
            for f,ax,ay in fr:
                a=f[...,3:]>0
                r=can[y:y+f.shape[0],x:x+f.shape[1]]; r[:]=np.where(a,f[...,:3],r)
                cv2.line(can,(x+int(ax),y+ay),(x+int(ax),y+ay+4),(0,255,255),1)
                x+=f.shape[1]+12
            y+=h+8
        cv2.imwrite(f'out/ex_{ch}.png',can[:y])

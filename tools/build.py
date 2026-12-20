import sys,os,re; sys.path.insert(0,'tools')
from mdgfx import *
import sheets, art, level, music
U=sheets.U; B='build/'
out=['.section .rodata','.align 2']; hdr=['// generado','#pragma once']
def blob(name,b):
    if len(b)&1: b+=b'\0'
    open(B+name+'.bin','wb').write(b); out.append(f'.align 2\n.globl {name}\n{name}: .incbin "build/{name}.bin"')
def words(a): return np.asarray(a,dtype='>u2').tobytes()
def palw(P): return words([mdcol(c) for c in P])
def load(f): return cv2.imread(U+f)[...,::-1]
def crop(src,x0,y0,x1,y1,w,h,sh=.5):
    im=load(src) if isinstance(src,str) else src
    im=cv2.resize(im[y0:y1,x0:x1].astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
    bl=cv2.GaussianBlur(im,(0,0),1); return np.clip(im+(im-bl)*sh,0,255)
BW={14:(0,0,0),15:(255,255,255)}
# ---------------- fuente ----------------
F='''00000000005F000000070007001 47F147F14'''
G5={' ':'0000000000','!':'00005F0000','"':'0007000700','#':'147F147F14','%':'2313086462','&':'3649562050',"'":'0008070300','(':'001C224100',')':'0041221C00','*':'2A1C7F1C2A','+':'08083E0808',',':'0080703000','-':'0808080808','.':'0000606000','/':'2010080402','0':'3E5149453E','1':'00427F4000','2':'7249494946','3':'2141494D33','4':'1814127F10','5':'2745454539','6':'3C4A494931','7':'4121110907','8':'3649494936','9':'464949291E',':':'0000140000','<':'0814224100','=':'1414141414','>':'0041221408','?':'0201590906','@':'3E415D594E','A':'7C1211127C','B':'7F49494936','C':'3E41414122','D':'7F4141413E','E':'7F49494941','F':'7F09090901','G':'3E41415173','H':'7F0808087F','I':'00417F4100','J':'2040413F01','K':'7F08142241','L':'7F40404040','M':'7F020C027F','N':'7F0408107F','O':'3E4141413E','P':'7F09090906','Q':'3E4151215E','R':'7F09192946','S':'2649494932','T':'03017F0103','U':'3F4040403F','V':'1F2040201F','W':'3F4038403F','X':'6314081463','Y':'0304780403','Z':'6159494D43'}
def glyph(ch):
    b=bytes.fromhex(G5[ch]); return np.array([[b[x]>>y&1 for x in range(5)] for y in range(8)],bool)
def tile(g):
    t=np.zeros((8,8),np.uint8); m=np.zeros((8,9),bool); m[:,1:6]|=g; m[:,0:5]|=g
    if g[:,0].any() and g[:,4].any() and g[:,2].sum()<=3 and (g[:,0].sum()>=6 and g[:,4].sum()>=6 and (g[1:4,1].any() or g[1:5,2].any()) and g[:,1].sum()==1): m[:]=False; m[:,0:5]=g; m[:,0]|=g[:,0]; m[:,5]|=g[:,4]
    M=np.zeros((8,9),bool); M[:,1:]=m[:,:-1]; m=M; s=cv2.dilate(np.pad(m,1).astype(np.uint8),np.ones((3,3),np.uint8))[1:-1,1:-1]>0
    t[(s&~m)[:,:8]]=14; t[m[:,:8]]=15; return t
def acc(base,rows):
    g=glyph(base); h=np.zeros((8,5),bool); keep=[0,1,3,4,5,6] if base in 'AN' else [0,1,2,3,5,6]
    for i,k in enumerate(keep): h[2+i]=g[k]
    for y,s in enumerate(rows): h[y]|=np.array([c=='X' for c in s])
    return h
font=[]
for c in range(32,96):
    ch=chr(c); font.append(tile(glyph(ch)) if ch in G5 else np.zeros((8,8),np.uint8))
A_=['...X.','.....']
for b in 'AEIOU': font.append(tile(acc(b,['...X.'])))            # 96..100
font.append(tile(acc('N',['.XXX.'])))                             # 101 N~
inv=lambda c:np.vstack([glyph(c)[:7][::-1],np.zeros((1,5),bool)])
font.append(tile(inv('!'))); font.append(tile(inv('?')[:,::-1]))  # 102,103
heart=np.array([[c=='X' for c in r] for r in ('.....','.X.X.','XXXXX','XXXXX','.XXX.','..X..','.....','.....')]); font.append(tile(heart))  #104
font.append(tile(np.array([[c=='X' for c in r] for r in ('.....','XXXXX','XXXXX','.XXX.','.XXX.','..X..','..X..','.....')])))
blob('font',pack(np.array(font))); hdr.append(f'#define NFONT {len(font)}')
# ---------------- escenas ----------------
def emit_scene(name,t,lab,pals,w,base_d=None):
    L,refs=dedupe(t); m=refs|(lab.astype(int)<<13)
    blob(name+'_t',pack(np.array(L))); blob(name+'_m',words(m)); blob(name+'_p',b''.join(palw(p) for p in pals))
    print(name,'tiles',len(L)); hdr.append(f'#define {name}_N {len(L)}'); return len(L)
title=crop('4e2e1b30-image.png',132,0,1212,756,320,224)
def cleanbg(im,c0,c1):
    """fondo liso del titulo: degradado limpio de azules puros"""
    f=im.astype(float); L=f.mean(-1); blu=f[...,2]-f[...,0]
    m=((L<56)&(blu>9)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); n,l=cv2.connectedComponents(m,connectivity=4)
    sz=np.bincount(l.ravel()); ok=(sz>160)&(np.arange(n)>0); mm=ok[l]
    o=f.copy(); y=np.arange(224)/223; g=np.stack([np.interp(y,[0,1],[c0[k],c1[k]]) for k in range(3)],1)[:,None].repeat(320,1)
    o[mm]=g[mm]; return o
_g=title.mean(-1,keepdims=True); _m=((title.max(-1)-title.min(-1)<34)&(_g[...,0]<105)&(np.arange(320)[None]<128)&(np.arange(224)[:,None]>94)); title=np.where(_m[...,None]&(title[...,2:]-title[...,:1]<9),_g,title)
title=cleanbg(title,(0,0,10),(6,6,92))
final=crop('4ef90399-image.png',132,0,1212,756,320,224); final[final.max(-1)<26]=0
final2=crop('46bf63e4-image.png',132,0,1212,756,320,224); final2[final2.max(-1)<26]=0
for nm,im in (('title',title),('final',final),('finalen',final2)):
    t,l,p,e=scene(im,4,{3:BW},amt=7,it=14); emit_scene(nm,t,l,p,40); cv2.imwrite(f'out/q_{nm}.png',cv2.resize(render(t,l,p,40)[...,::-1],None,fx=2,fy=2,interpolation=0))
ST={'sega':('644b6ada-image.png',40,238,658,663,686),'nint':('170c5f6b-image.png',21,255,663,696,682),'play':('440c87c3-image.png',26,262,662,699,682)}
for ch,(f,x0,y0,x1,y1,x2) in ST.items():
    dy={'sega':0,'nint':0,'play':0}[ch]
    im=np.vstack([crop(f,x0,y0,x1,y1,256,176),crop(f,x2,y0-({'sega':0,'nint':0,'play':0}[ch]),x2+x1-x0,y1-({'sega':0,'nint':0,'play':0}[ch]),256,176)])
    t,l,p,e=scene(im,4,{3:BW},amt=8); emit_scene('story_'+ch,t,l,p,32)
    cv2.imwrite(f'out/q_st_{ch}.png',render(t,l,p,32)[...,::-1])
# ---------------- sprites ----------------
def cut(idx,ax,ay,maxh=None):
    """recorta y parte en sprites de hasta 32x32 -> tiles (orden MD) y partes"""
    ys,xs=np.nonzero(idx); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    w=-(-(x1-x0)//8)*8; h=-(-(y1-y0)//8)*8; c=np.zeros((h,w),np.uint8); c[:y1-y0,:x1-x0]=idx[y0:y1,x0:x1]
    T=[];parts=[]
    for by in range(0,h,32):
        for bx in range(0,w,32):
            q=c[by:by+32,bx:bx+32]
            if not q.any(): continue
            yy,xx=np.nonzero(q); tx0,tx1=xx.min()//8,xx.max()//8+1; ty0,ty1=yy.min()//8,yy.max()//8+1
            W,H=tx1-tx0,ty1-ty0; dx=x0+bx+tx0*8-ax; dy=y0+by+ty0*8-ay
            parts.append((int(dx),int(dy),int(-dx-W*8),(W-1)<<2|(H-1),len(T)))
            for tx in range(tx0,tx1):
                for ty in range(ty0,ty1): T.append(q[ty*8:ty*8+8,tx*8:tx*8+8])
    return T,parts
def emit_frames(name,frames,stream=True):
    """frames: [(idx,ax,ay)] -> tabla Frame[]"""
    T=[];fr=[];mx=0
    for k,(i,ax,ay) in enumerate(frames):
        t,p=cut(i,ax,ay); mx=max(mx,len(t)); off=len(T); T+=t
        for q in p: assert -128<=q[0]<128 and -128<=q[1]<128 and -128<=q[2]<128,(name,k,q)
        fr.append((len(t),p,off))
    blob(name+'_t',pack(np.array(T)))
    for k,(n,p,off) in enumerate(fr):
        out.append(f'.align 2\n{name}_p{k}:'); 
        for dx,dy,fx,sz,tl in p: out.append(f' .byte {dx},{dy},{fx},{sz}\n .word {tl if stream else tl+off}')
    out.append(f'.align 2\n.globl {name}\n{name}:')
    for k,(n,p,off) in enumerate(fr): out.append(f' .word {n},{len(p)}\n .long {name}_t+{off*32},{name}_p{k}')
    print(name,'frames',len(fr),'tiles',len(T),'max',mx); hdr.append(f'#define {name}_MAX {mx}\n#define {name}_N {len(T)}'); return mx
def idxof(r,P): return np.where(r[...,3]>0,nearest(r[...,:3],P).reshape(r.shape[:2])+1,0).astype(np.uint8)
def rotf(f,ang,s):
    bg,ax,ay=f; h,w=bg.shape[:2]; n=200; c=np.zeros((n,n,4),np.uint8); cy=ay-44; ox,oy=int(round(100-ax)),int(100-cy); 
    c[max(0,oy):oy+h,ox:ox+w]=bg[max(0,-oy):]
    a=c.astype(np.float32); a[...,:3]*=a[...,3:]/255; M=cv2.getRotationMatrix2D((100,100),ang,1); a=cv2.warpAffine(a,M,(n,n),flags=cv2.INTER_CUBIC)
    a[...,:3]/=np.maximum(a[...,3:]/255,1e-3); return np.clip(a,0,255).astype(np.uint8)
def comp(img,ax,ay): return (img,ax,ay)
def blank(): return np.zeros((110,150,4),np.uint8)
def pasteb(dst,src,x,y,k=1.):
    h,w=src.shape[:2]; x0,y0=max(0,x),max(0,y); x1,y1=min(dst.shape[1],x+w),min(dst.shape[0],y+h)
    a=src[y0-y:y1-y,x0-x:x1-x]; m=a[...,3]>127; dst[y0:y1,x0:x1][m]=a[m]
def ballmask(n): yy,xx=np.mgrid[0:n,0:n]+.5; return np.hypot(xx-n/2,yy-n/2)
def spinset(ch,o,src):
    """8 cuadros: enrollarse, 4 rotaciones, polvo, chispas, velocidad"""
    S=src['spin'] if 'spin' in src else None; D=74
    ref=SPREF
    if ch=='nint':
        f=S[1][0]; ys,xs=np.nonzero(f[...,3]); cx,cy=int(S[1][1]),0
        a=f; R=ballmask(D); bx,by=412,267   # bola en la hoja
        im=cv2.imread(U+'0c019589-image.png'); ball=im[by:by+D,bx:bx+D].copy(); wim=im
        wheel=im[265:265+D,844:844+D].copy()
        tuck=S[0]
    else:
        # bola hecha con la propia consola: se enrolla la tapa sobre una esfera
        f=o['idle'][0][0]; X0,Y0,W_=({'sega':(26,5,84),'play':(20,4,84)})[ch]
        crop_=cv2.resize(f[Y0:Y0+66,X0:X0+W_],(D,D),interpolation=cv2.INTER_AREA)
        base=np.median(f[f[...,3]>0][:,:3],axis=0); yy,xx=(np.mgrid[0:D,0:D]+.5-D/2)/(D/2); r=np.hypot(xx,yy); k=np.where(r<1,.62+.38*r**1.5,1)
        mp=lambda v:((v*k)*D/2*.94+D/2-.5).astype(np.float32)
        ball=cv2.remap(crop_,mp(xx),mp(yy),cv2.INTER_LINEAR); al=ball[...,3:]/255.; ball=ball[...,:3]*al+base*(1-al)
        sh=np.clip(1.22-.62*np.hypot(xx+.35,yy+.4),.42,1.15)[...,None]; ball=np.clip(ball*sh+(14 if ch=='sega' else 0),0,255)
        for rr,cc in ((.70,.62),(.36,.7)): ball[np.abs(r-rr)<.028]*=cc
        ball=ball.astype(np.uint8); wheel=ball; tuck=None
    r=ballmask(D)
    def fin(c,ang,blur=0):
        M=lambda q:cv2.getRotationMatrix2D((D/2-.5,D/2-.5),q,1)
        t=[cv2.warpAffine(c,M(ang+q),(D,D),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(float) for q in (range(0,blur+1,6) if blur else (0,))]
        c=np.mean(t,0); c[(r>D/2-2.6)&(r<=D/2-.4)]=(22,16,16); return np.dstack([np.clip(c,0,255).astype(np.uint8),(r<=D/2-.4)*255]).astype(np.uint8)
    F=[]
    c=blank()
    if tuck is not None: F.append(tuck)
    else: q=fin(ball,0); q=cv2.resize(q,(D+6,D-12),interpolation=cv2.INTER_AREA); pasteb(c,q,75-(D+6)//2,108-(D-12)); F.append((c,75,108))
    for a in (0,-90,-180,-270): c=blank(); pasteb(c,fin(ball,a,30),75-D//2,108-D); F.append((c,75,108))
    for j,(fx,(ox,oy)) in enumerate(zip(ref,((-52,-40),(-58,-24),(-64,-62)))):
        c=blank(); 
        if j==2: pasteb(c,fx,75+ox,108+oy)
        pasteb(c,fin(wheel,-40*j,42),75-D//2,108-D)
        if j<2: pasteb(c,fx,75+ox,108+oy)
        else: pasteb(c,ref[1],75-58,108-24)
        F.append((c,75,108))
    return F
_s=sheets.extract('nint')['spin']; SPREF=[]
for k,(x0,x1,y0,y1) in ((3,(0,48,44,90)),(4,(0,44,56,90)),(5,(0,44,8,60))):
    q=_s[k][0][y0:y1,x0:x1].copy(); SPREF.append(q)
def neu(L,th):
    """grises limpios: quita el tinte de los pixeles casi grises"""
    o=[]
    for a,ax,ay in L:
        c=a[...,:3].astype(int); m=(c.max(-1)-c.min(-1)<th)[...,None]; o.append((np.dstack([np.where(m,c.mean(-1,keepdims=True),c),a[...,3:]]).astype(np.uint8),ax,ay))
    return o
SM,BG=.55,.8; big_src={}
for ch in ('sega','nint','play'):
    o=sheets.extract(ch); sm=[];bg=[]
    base=max(f[2] for f in o['walk'])
    def add(L,f,s,ay=None): L.append((shrink(f[0],s),int(round(f[1]*s)),int(round((ay if ay is not None else f[2])*s))))
    for f in o['walk']: add(sm,f,SM); add(bg,f,BG)
    for f in o['atk']: add(sm,f,SM); add(bg,f,BG)
    for f in o['jump']: add(sm,f,SM); add(bg,f,BG)
    for f in o['fall']: add(sm,f,SM)
    for f in o['dmg'][1:3]: add(sm,f,SM)
    for k in (0,3):
        for a in range(32): r=rotf(o['walk'][k],a*11.25,SM); sm.append((shrink(r,SM),55,55))
    for f in o['over']: add(bg,f,BG)
    ic=o['walk'][0]; sm.append((shrink(ic[0],.22),0,0))
    idl=(o['idle']+[o['idle'][0]])[:6]
    for f in idl: add(sm,f,SM); add(bg,f,BG)
    for f in spinset(ch,o,o): add(sm,f,SM); add(bg,f,BG)
    if ch=='play':     # triple salto: hoja nueva + voltereta interpolada cada 30 grados
        tj=sheets.extractTJ(); TS=.385
        def legfix(g,k=.45):
            """acorta las piernas (la hoja del salto las tiene casi el doble de largas)"""
            al=g[...,3]>0; ys=np.nonzero(al.any(1))[0]; y0,y1=ys.min(),ys.max(); W=al.sum(1); bw=np.median(W[y0:y0+int((y1-y0)*.45)]); b=None
            for y in range(y0+int((y1-y0)*.42),y1+1):
                if W[y]<bw*.62: b=y; break
            if b is None or y1-b<8: return g
            top=g[:b]; leg=g[b:y1+1]; nh=max(2,int(round(leg.shape[0]*k))); leg=cv2.resize(leg,(g.shape[1],nh),interpolation=cv2.INTER_AREA); leg[...,3]=np.where(leg[...,3]>127,255,0)
            o=np.zeros_like(g); o[y1+1-nh-b:y1+1-nh]=top; o[y1+1-nh:y1+1]=leg; return o
        def addt(f,ang=None):
            if ang is None: g=legfix(f[0]); sm.append((shrink(g,TS),int(round(f[1]*TS)),int(round(f[2]*TS)))); return
            g=f[0]; ys,xs=np.nonzero(g[...,3]); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; n=220; c=np.zeros((n,n,4),np.float32); ox,oy=int(round(n/2-cx)),int(round(n/2-cy))
            h,w=g.shape[:2]; y0,x0=max(0,oy),max(0,ox); y1,x1=min(n,oy+h),min(n,ox+w); c[y0:y1,x0:x1]=g[y0-oy:y1-oy,x0-ox:x1-ox]; c[...,:3]*=c[...,3:]/255
            c=cv2.warpAffine(c,cv2.getRotationMatrix2D((n/2,n/2),-ang,.95),(n,n),flags=cv2.INTER_CUBIC); c[...,:3]/=np.maximum(c[...,3:]/255,1e-3); sm.append((shrink(np.clip(c,0,255).astype(np.uint8),TS),int(n/2*TS),int(n/2*TS)))
        for i in (2,3,4,5): addt(tj['j1'][i])
        for i in (1,2,3,5): addt(tj['j2'][i])
        addt(tj['j3'][0])
        KEY=[(35,1),(155,2),(200,3)]
        for q in range(12):
            a=q*30; ka,ki=min(KEY,key=lambda z:min(abs(a-z[0]),360-abs(a-z[0]))); addt(tj['j3'][ki],(a-ka))
        for i in (4,5,6): addt(tj['j3'][i])
    if ch=='sega':
        o3=sheets.extract32(); x3=[]; q3=[]
        for kk,ii in (('walk',range(6)),('atk',range(6)),('jump',range(4)),('jump',(2,3,2,3)),('dmg',(0,1)),('idle',range(6))):
            for i3 in ii: add(x3,o3[kk][i3],SM)
        x3=neu(x3,24); sm3=x3
    sm=neu(sm,24); bg=neu(bg,24)
    px=np.vstack([f[0][f[0][...,3]>0][:,:3] for f in bg]+[f[0][f[0][...,3]>0][:,:3] for f in sm[:22]+sm[87:]+(sm3 if ch=='sega' else [])]).astype(float)
    sat=(px.max(1)-px.min(1)); w=1+np.clip(sat-40,0,120)/9
    VI=[(109,73,182),(73,36,109)] if ch=='nint' else []
    P=palette(px,15,[(255,255,255),(0,0,0)]+VI,w=w,it=25); P=np.vstack([P[2:],P[1:2],P[0:1]])   # 14 negro, 15 blanco
    out.append(''); blob(f'pal_{ch}',palw(np.vstack([[0,0,0],P])))
    if ch=='play': print('tj',len(sm))
    if ch=='sega': emit_frames('x32',[(idxof(f,P),ax,ay) for f,ax,ay in sm3])
    emit_frames(f'sm_{ch}',[(idxof(f,P),ax,ay) for f,ax,ay in sm]); emit_frames(f'bg_{ch}',[(idxof(f,P),ax,ay) for f,ax,ay in bg])
    big_src[ch]=bg
# ---------------- asado ----------------
GF={'L':["X....","X....","X....","X....","X....","X....","XXXXX"],'E':["XXXXX","X....","X....","XXXX.","X....","X....","XXXXX"],'G':[".XXXX","X....","X....","X.XXX","X...X","X...X",".XXXX"],'A':[".XXX.","X...X","X...X","XXXXX","X...X","X...X","X...X"],'S':[".XXXX","X....","X....",".XXX.","....X","....X","XXXX."],'T':["XXXXX","..X..","..X..","..X..","..X..","..X..","..X.."],'Y':["X...X","X...X",".X.X.","..X..","..X..","..X..","..X.."],'O':[".XXX.","X...X","X...X","X...X","X...X","X...X",".XXX."],'U':["X...X","X...X","X...X","X...X","X...X","X...X",".XXX."],'M':["X...X","XX.XX","X.X.X","X.X.X","X...X","X...X","X...X"],'D':["XXXX.","X...X","X...X","X...X","X...X","X...X","XXXX."],'I':["XXX",".X.",".X.",".X.",".X.",".X.","XXX"],'!':["X","X","X","X","X",".","X"],'~':["X",".","X","X","X","X","X"],' ':["."]*7}
def gold(txt,w=272,h=40):
    """letras doradas con relieve rojo"""
    q=4; cw=3.9; ch=4.5; th=1.35; tot=sum((len(GF[c][0])*cw+3.4 if c!=' ' else 7) for c in txt)-3.4; m=np.zeros((h*q,w*q),np.uint8); x=(w-tot)/2-1
    for c in txt:
        if c==' ': x+=7; continue
        g=GF[c]
        for j,row in enumerate(g):
            for i,z in enumerate(row):
                if z!='X': continue
                y=2.6+j*ch; e=.45
                cv2.rectangle(m,(int((x+i*cw-e*.2)*q),int((y-e*.2)*q)),(int((x+(i+1)*cw+e)*q),int((y+ch+e)*q)),255,-1)
        x+=len(g[0])*cw+3.4
    sm=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)>120; im=np.zeros((h,w,3)); s_=np.zeros_like(sm)
    for d in range(1,4): s_[d:,d//2:]|=sm[:h-d,:w-d//2] if d//2 else sm[:h-d]
    rim=cv2.dilate((sm|s_).astype(np.uint8),np.ones((3,3)))>0; im[rim]=(73,0,0); im[s_]=(182,36,36)
    G=[(255,255,182),(255,219,73),(255,219,73),(255,182,36),(182,73,0),(219,109,0),(255,146,0)]
    for y in range(h): im[y][sm[y]]=G[min(6,max(0,int((y-2)/5.2)))]
    return im
def mkboard(t):
    B=np.zeros((56,288,3)); B[:]=(109,0,0); B[2:54,2:286]=(219,36,36); B[6:50,6:282]=(0,0,0); B[8:48,8:280]=gold(t); return B
board=mkboard('~LLEGASTE!!!'); board2=mkboard('YOU MADE IT!!!'); BUL=[(255,219,36),(255,255,255)]
bulb=np.zeros((56,288),np.uint8)
for i in range(36):
    for y in (2,52):
        bulb[y:y+3,i*8+2:i*8+5]=1+i%2
for j in range(1,6):
    for x in (2,284): bulb[j*8+3:j*8+6,x-(0 if x<9 else 1):x+(3 if x<9 else 2)]=1+j%2
BQ={'sega':('8cd60e52-image.png',140),'nint':('883ed189-image.png',122),'play':('cdaae4d3-image.png',120)}
for ch,(f,x0) in BQ.items():
    t,l,p,e=scene(crop(f,x0,0,x0+1080,756,320,224),3,amt=8); N=emit_scene('bbq_'+ch,t,l,p,40); cv2.imwrite(f'out/q_bbq_{ch}.png',render(t,l,p,40)[...,::-1])
    fr=big_src[ch][:6]+big_src[ch][12:16]+big_src[ch][22:28]
    px=np.vstack([x[0][x[0][...,3]>0][:,:3] for x in fr]).astype(float); sat=px.max(1)-px.min(1)
    SG=[(255,219,73),(255,146,0),(182,73,0),(219,36,36),(109,0,0)]
    P=palette(px,13,[(255,255,255),(0,0,0)]+SG+([(109,73,182)] if ch=='nint' else []),w=1+np.clip(sat-38,0,90)/9,it=25); P=np.vstack([P[2:],BUL,P[1:2],P[0:1]])  # 12,13 bulbos
    Q=np.vstack([P[:11],[[999]*3]*2,P[13:]])
    emit_frames(f'bq_{ch}',[(idxof(a,Q),ax,ay) for a,ax,ay in fr])
    blob(f'sign_{ch}_p',palw(np.vstack([[0,0,0],P]))); mx=0
    for lg,bd in (('es',board),('en',board2)):
        bi=(nearest(bd,Q)+1).reshape(56,288).astype(np.uint8); bi[bulb==1]=12; bi[bulb==2]=13
        L,refs=dedupe(tiles_of(bi)); blob(f'sign{lg}_{ch}_t',pack(np.array(L))); blob(f'sign{lg}_{ch}_m',words(refs)); hdr.append(f'#define sign{lg}_{ch}_N {len(L)}'); mx=max(mx,len(L))
    print('sign',mx,'total',N+mx)
# ---------------- logo NIKITA ----------------
from PIL import Image
from scipy import ndimage
im=np.array(Image.open('art/nikita.jpg').convert('L')); lab,n=ndimage.label(im<128); ob=ndimage.find_objects(lab); cs=[i for i in range(1,n+1) if (lab==i).sum()>60]; cs.sort(key=lambda i:ob[i-1][1].start)
H_=int(im.shape[0]*272/im.shape[1]); can=np.zeros(((H_+15)//8*8,272),np.uint8)
for k,c in enumerate([cs[0],cs[-1]]+cs[1:-1]):
    m=cv2.resize((lab==c).astype(np.float32),(272,H_),interpolation=cv2.INTER_AREA)>.45; can[4:4+H_][m]=1 if k<2 else k
L,refs=dedupe(tiles_of(can)); blob('nikita_t',pack(np.array(L))); blob('nikita_m',words(refs)); hdr.append(f'#define nikita_N {len(L)}\n#define nikita_H {can.shape[0]//8}\n#define nikita_L {len(cs)-2}'); print('nikita',len(L),can.shape,len(cs))
# ---------------- objetos ----------------
D=art.allsprites(); fr=[];k=0
for n,(L,(ax,ay)) in D.items():
    if n in('BOSS','TW','ZORRO','CHIP','BOOSTD','PRA','PRB','PRC','PRX'): continue
    hdr.append(f'#define F_{n} {len(fr)}')
    for f in L: fr.append((art.to_idx(f),ax,ay))
emit_frames('objs',fr,stream=False); blob('pal_obj',palw(art.PAL3))
for nm,kk in (('exA','CHIP'),('exB','BOOSTD'),('exC','ZORRO')): emit_frames(nm,[(art.to_idx(f),*D[kk][1]) for f in D[kk][0]],stream=False)
GT=sum(len(cut(*fr[i])[0]) for i in range([j for j,h in enumerate(fr)][0],int([h.split()[2] for h in hdr if h.startswith('#define F_GIFT ')][0]))); hdr.append(f'#define OBJ_GIFT {GT}')
mxs=[]
def calm(f):
    g=f.copy(); c=cv2.bilateralFilter(f[...,:3],7,26,4); hi=c.astype(int); m=(hi.min(-1)>172)&(hi.max(-1)-hi.min(-1)<42); g[...,:3]=c; g[...,:3][m]=np.where((hi[m].mean(-1)>206)[:,None],255,np.array([219,182,182]))
    return g
def sb(L,s_,q=0):
    o=[]
    for f,ax,ay in L:
        if q: f=calm(f)
        o.append((art.to_idx(shrink(f,s_,sharp=.35 if q else .6)),int(round(ax*s_)),int(round(ay*s_))))
    for k in (len(o)-2,len(o)-1): i=o[k][0]; o[k]=(i,o[k][1],int(np.nonzero((i>0).sum(1)>5)[0].max())+1)
    return o
w=sheets.extractboss('ef89dc25-image.png',sheets.SW); i0=w['idle'][0]; f2=i0[0].copy(); H0=93      # llamas que respiran
fl=f2[H0:H0+26].copy(); f2[H0:]=0; fl2=cv2.resize(fl,(fl.shape[1],20),interpolation=cv2.INTER_AREA); sel=fl2[...,3]>127; 
keep=i0[0].copy(); mid=np.zeros(f2.shape[1],bool); mid[70:160]=True
f2=keep; f2[H0:,70:160]=0; q=f2[H0:H0+20,70:160]; q[sel[:,70:160]]=fl2[:,70:160][sel[:,70:160]]
mxs.append(emit_frames('bossB',sb([i0,(f2,i0[1],i0[2])]+w['thr']+w['bar']+w['dmg']+w['die'],.56)))
w=sheets.extractboss('97358972-image.png',sheets.P5); mxs.append(emit_frames('bossC',sb(w['idle'][:3]+w['brk']+[w['thr'][i] for i in (0,1,3,4)]+w['dmg']+w['die'],.66,1)))
for n in 'ABC': emit_frames('prj'+n,[(art.to_idx(f),*D['PR'+n][1]) for f in D['PR'+n][0]]+([(art.to_idx(f),12,12) for f in D['PRX'][0]] if n=='A' else []),stream=False)
hs='\n'.join(hdr); fi=lambda q:int(re.search(r'#define F_%s (\d+)'%q,hs)[1]); tn=lambda a_,b_:sum(len(cut(*fr[i])[0]) for i in range(a_,b_)); SP0=tn(0,fi('SPRING')); SPN=tn(fi('SPRING'),fi('TREE')); hdr.append(f'#define OBJ_SPR {SP0}'); pa=int(re.search(r'#define prjA_N (\d+)',hs)[1]); print('resorte',SPN,'proyA',pa); assert pa<=SPN
PN=max(int(h.split()[2]) for h in '\n'.join(hdr).split('\n') if re.match(r'#define prj._N ',h)); hdr.append(f'#define BSLOT {max(mxs)}'); print('jefe',mxs,'proy',PN,'lugar',GT); assert max(mxs)+PN<=GT
emit_frames('twf',[(np.where(f[...,3]>0,15,0).astype(np.uint8),8,8) for f in D['TW'][0]],stream=False)
# ---------------- niveles ----------------
ET=['GIFT','CHORI','TREE','SPRING','BOOST','TRITU','NUBOT','IMAN','FLY','CHIPBOX']
for i,n in enumerate(ET): hdr.append(f'#define E_{n} {i+1}')
import giant; GF_=giant.frames()
for n,fb,fl,lim in (('A',level.bgA,level.levelA,320),('B',level.bgB,level.levelB,0),('C',level.bgC,level.levelC,360)):
    img,bands=fb(); i,P=level.bg_index(img,n=='A'); L,refs=dedupe(tiles_of(i))
    blob(f'bg{n}_t',pack(np.array(L))); blob(f'bg{n}_m',words(refs)); blob(f'bg{n}_p',palw(P))
    hdr.append(f'#define bg{n}_N {len(L)}'); nb=len(L)
    DH={a_.split()[1]:a_.split()[2] for a_ in '\n'.join(hdr).split('\n') if a_.startswith('#define') and len(a_.split())==3}
    if n=='B':   # fusionar tiles casi iguales del mar para dejar lugar a las pendientes
        import types; fk=types.SimpleNamespace(tiles=L,map=refs.reshape(28,-1),pal=P,gate=(-8,0),grid=np.zeros((1,14)),rows=28); level.reduce_tiles(fk,410); blob('bgB_t2',pack(np.array(fk.tiles))); blob('bgB_m2',words(fk.map.ravel())); nb=len(fk.tiles); hdr.append(f'#define bgB_N2 {nb}')
    pm=max(int(DH['x32_MAX']),int(DH['sm_sega_MAX'])) if n=='A' else int(DH['sm_nint_MAX' if n=='B' else 'sm_play_MAX']); room=1536-nb-int(DH['objs_N'])-pm-int(DH['ex'+n+'_N']); hdr.append(f'#define PLM{n} {pm}')
    L0=fl()
    if n=='A': L0.fix=[(182,109,73),(146,73,36),(109,73,36),(73,36,36),(255,219,109)]; L0.extra_px=np.vstack([f[f[...,3]>0][:,:3] for f in GF_[:17:2]])
    L=level.reduce_tiles(level.finish(L0),min(lim or 999,room+64)); mn=min(room,len(L.tiles)); Lx=L; XT=L.tiles[mn:]; hdr.append(f'#define fg{n}_N {mn}\n#define fg{n}_X {len(XT)}'); print('lugar',room); print('nivel',n,'bg',nb,'fg',len(L.tiles),'ancho',L.W)
    blob(f'fg{n}_t',pack(np.array(L.tiles[:mn]))); blob(f'fg{n}_xt',pack(np.array(XT or [L.tiles[0]]))); mm=L.map.copy(); ii=mm&0x7ff; mm=np.where(ii>=mn,(mm&~0x7ff)|(1984+ii-mn),mm)
    for x0,x1,y0,y1 in L.prio: mm[y0//8:y1//8,x0//8:x1//8]|=np.where(mm[y0//8:y1//8,x0//8:x1//8]>0,0x8000,0)
    blob(f'fg{n}_m',words(mm.T.ravel())); blob(f'fg{n}_p',palw(L.pal)); 
    if n=='A': GA_PAL=L.pal; nbA=nb; fgAn=mn; PMA=pm
    np.savez(B+f'lev{n}.npz',idx=L.idx); 
    blob(f'hm{n}',words(L.H)); blob(f'gr{n}',L.grid.astype(np.uint8).tobytes())
    ev=sorted(L.ents,key=lambda e:e[0]); e=b''
    for x,y,t,p in ev: e+=words([x,y&0xffff,ET.index(t)+1,p])
    e+=words([0xffff,0,0,0]); blob(f'en{n}',e); blob(f'lp{n}',words([v for a in L.loops for v in a]+[0xffff,0]))
    hdr.append(f'#define LV{n} {{{L.W},{L.start},{L.boss},{L.goal},{len(ev)},{L.rows},{L.cany[0]},{L.cany[1]},{L.maxcam},{L.gate[0]//8}}}')
# ---------------- coloso en el plano A ----------------
import types
LA=GA_PAL; capa=min(310,1536-nbA-fgAn-int(re.search(r'#define objs_N (\d+)','\n'.join(hdr))[1])-PMA-32); mxg=0; tbl=[]
for gi,f in enumerate(GF_):
    ix=np.where(f[...,3]>0,nearest(f[...,:3],LA[1:]).reshape(f.shape[:2])+1,0).astype(np.uint8); z=np.zeros((8,8),np.uint8); d={z.tobytes():0}; U_=[z]; rf=[]
    for t in tiles_of(ix):
        k=t.tobytes()
        if k not in d:
            U_.append(t); i_=len(U_)-1
            for hv,tt in ((0x1800,t[::-1,::-1]),(0x1000,t[::-1]),(0x800,t[:,::-1]),(0,t)): d[tt.tobytes()]=i_|hv
        rf.append(d[k])
    fk=types.SimpleNamespace(tiles=U_,map=np.array(rf).reshape(24,28),pal=LA,gate=(-8,0),grid=np.zeros((1,14)),rows=28)
    if len(U_)>capa: level.reduce_tiles(fk,capa)
    mxg=max(mxg,len(fk.tiles)); rr=np.nonzero(fk.map.any(1))[0]; r0=int(rr.min()); blob(f'gt{gi}_t',pack(np.array(fk.tiles[1:]))); blob(f'gt{gi}_m',words(fk.map[r0:].ravel())); tbl.append((len(fk.tiles)-1,r0,gi))
out.append('.align 2\n.globl giantf\ngiantf:'); out+= [f' .word {a_},{b_}\n .long gt{c_}_t,gt{c_}_m' for a_,b_,c_ in tbl]
hdr.append(f'#define GCAP {capa}\ntypedef struct{{u16 n,r0;const u8*t;const u16*m;}}GFrame;'); print('coloso: max',mxg,'cap',capa)
names,sf=music.emit(out)
for i,n in enumerate(names): hdr.append(f'#define M_{n} {i}')
for i,n in enumerate(sf): hdr.append(f'#define X_{n} {i}')
syms=[l.split()[1] for l in '\n'.join(out).split('\n') if l.startswith('.globl')]
for s in syms:
    if s=='giantf': hdr.append('extern const GFrame giantf[];'); continue
    if s in('songs','sfxs','ins_data'): continue
    if s+'_p0:' in '\n'.join(out): hdr.append(f'extern const Frame {s}[];')
    elif s.endswith('_t') or s.endswith('_xt') or s.endswith('_t2') or s in('font',) or s[:2]=='gr': hdr.append(f'extern const u8 {s}[];')
    else: hdr.append(f'extern const u16 {s}[];')
open(B+'data.s','w').write('\n'.join(out)+'\n'); open(B+'data.h','w').write('\n'.join(hdr)+'\n')

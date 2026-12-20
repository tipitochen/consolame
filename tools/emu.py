# arnes de prueba: nucleo Genesis Plus GX (paquete de la distribucion) via ctypes
import ctypes as C, numpy as np, cv2, subprocess
P=C.c_void_p
class Info(C.Structure): _fields_=[('path',C.c_char_p),('data',P),('size',C.c_size_t),('meta',C.c_char_p)]
class Var(C.Structure): _fields_=[('k',C.c_char_p),('v',C.c_char_p)]
ENV=C.CFUNCTYPE(C.c_bool,C.c_uint,P); VID=C.CFUNCTYPE(None,P,C.c_uint,C.c_uint,C.c_size_t); AS=C.CFUNCTYPE(None,C.c_int16,C.c_int16); AB=C.CFUNCTYPE(C.c_size_t,P,C.c_size_t); IP=C.CFUNCTYPE(None); IS=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
B=dict(U=4,D=5,L=6,R=7,b=0,c=8,a=1,s=3)  # libretro: B->B, Y->A, A->C
class Emu:
    def __init__(s,rom,lib='/usr/lib/x86_64-linux-gnu/libretro/genesis_plus_gx_libretro.so',opts={}):
        s.l=C.CDLL(lib); s.keys=set(); s.fr=None; s.au=[]; s.fmt=0; s.rec=False; s.d=C.create_string_buffer(b'/tmp'); s.o={k.encode():C.create_string_buffer(v.encode()) for k,v in opts.items()}
        def env(c,p):
            c&=0xffff
            if c==10: s.fmt=C.cast(p,C.POINTER(C.c_int))[0]; return True
            if c in(9,31): C.cast(p,C.POINTER(P))[0]=C.cast(s.d,P).value; return True
            if c==15:
                v=C.cast(p,C.POINTER(Var))[0]
                if v.k in s.o: C.cast(p,C.POINTER(Var))[0].v=C.cast(s.o[v.k],C.c_char_p); return True
                return False
            return False
        def vid(p,w,h,pi):
            if p: a=np.frombuffer(C.string_at(p,pi*h),np.uint16 if s.fmt!=1 else np.uint32).reshape(h,-1)[:,:w]; s.fr=a.copy()
        def ab(p,n):
            if s.rec: s.au.append(np.frombuffer(C.string_at(p,n*4),np.int16).copy())
            return n
        s.cb=[ENV(env),VID(vid),AS(lambda l,r:None),AB(ab),IP(lambda:None),IS(lambda port,dev,i,id:(1 if port==0 and id in s.keys else 0))]
        for n,f in zip(('environment','video_refresh','audio_sample','audio_sample_batch','input_poll','input_state'),s.cb): getattr(s.l,'retro_set_'+n)(f)
        s.l.retro_init(); d=open(rom,'rb').read(); s.buf=C.create_string_buffer(d,len(d)); i=Info(rom.encode(),C.cast(s.buf,P),len(d),None)
        s.l.retro_load_game.argtypes=[P]; s.l.retro_load_game.restype=C.c_bool; assert s.l.retro_load_game(C.byref(i))
        s.l.retro_get_memory_data.restype=P; s.ram=C.cast(s.l.retro_get_memory_data(2),C.POINTER(C.c_uint8)); s.n=0
        s.sy={}
        for L in subprocess.run(['m68k-linux-gnu-nm','build/c.elf'],capture_output=True,text=True).stdout.split('\n'):
            q=L.split()
            if len(q)==3: s.sy.setdefault(q[2].split('.')[0],int(q[0],16))
    def run(s,n=1,k=''):
        s.keys={B[c] for c in k}
        for _ in range(n): s.l.retro_run(); s.n+=1
    def r(s,name,sz=2,off=0,signed=True):
        a=(s.sy[name]+off)&0xffff; b=bytes(s.ram[(a+i)^1] for i in range(sz)); return int.from_bytes(b,'big',signed=signed)
    def img(s):
        a=s.fr
        if s.fmt==1: return np.dstack([a&255,a>>8&255,a>>16&255]).astype(np.uint8)
        return np.dstack([(a&31)<<3,(a>>5&63)<<2,(a>>11)<<3]).astype(np.uint8)
def sheet(ims,cols,f,sc=1):
    h=max(i.shape[0] for i in ims);w=max(i.shape[1] for i in ims); ims=[np.pad(i,((0,h-i.shape[0]+3),(0,w-i.shape[1]+3),(0,0))) for i in ims]
    while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
    o=np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]); cv2.imwrite(f,cv2.resize(o,None,fx=sc,fy=sc,interpolation=0) if sc!=1 else o)

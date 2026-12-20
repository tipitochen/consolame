import sys; sys.path.insert(0,'tools'); from bot import *
e=Emu('consolame.bin'); start(e,1); b=Bot(e,1); import re
h=open('build/data.h').read(); W,R=[int(x) for x in re.search(r'LVB \{(\d+),\d+,\d+,\d+,\d+,(\d+)',h).groups()]
M=np.frombuffer(open('build/fgB_m.bin','rb').read(),'>u2').reshape(-1,R)
e.l.retro_serialize_size.restype=C.c_size_t; n=e.l.retro_serialize_size(); buf=C.create_string_buffer(n)
f=np.frombuffer(open('build/font.bin','rb').read(),'>u2').astype('<u2').tobytes()
e.l.retro_serialize(buf,C.c_size_t(n)); base=buf.raw.find(f)-0xD000; bad=0; prev=None
for i in range(1900):
    if e.r('pst',1)==4: break
    c0,r0,rt,cl,cr=e.r('cam'),e.r('camy'),e.r('rT'),e.r('cL'),e.r('cR'); b.step(); 
    e.l.retro_serialize(buf,C.c_size_t(n)); P=np.frombuffer(buf.raw[base+0xC000:base+0xD000],'<u2').reshape(32,64)
    err=[]
    for c in range(c0>>3,(c0>>3)+41):
        for r in range(r0>>3,(r0>>3)+28):
            v=M[c,r] if r<R and c<W//8 else 0; v=(int(v)+0x2000)&0xffff if v else 0
            if P[r&31,c&63]!=v: err.append((c,r))
    if err:
        bad+=1
        if bad<6: print(i,'cam',c0,r0,'rT',rt,'cLR',cl,cr,len(err),err[:4],err[-2:])
print('cuadros con error',bad,'de',i)

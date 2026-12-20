import sys; sys.path.insert(0,'tools'); from bot import *; import music
def chk(name,e,n=1100):
    base=[e.r('ch',4,i*10+4,False) for i in range(6)]; S=music.SONGS[name]['ch']
    k=(e.r('ch',4,0,False)-base[0])//2; p0=sum(d for _,d in S[0][:k])-e.r('ch',2,8); e.au=[]; e.rec=True; e.run(n); e.rec=False
    m=np.concatenate(e.au).reshape(-1,2).astype(float).mean(1); F0=len(m)/n; tot=sum(d for _,d in S[0])
    for c in (0,1,2,3):
        t=0; r=[]
        for _ in range(2):
            for nt,d in S[c]:
                a=t-p0; t+=d
                if a<0 or a+d>n or nt<2 or d<8: continue
                s=m[int((a+2)*F0):int((a+d-1)*F0)]; s=s*np.hanning(len(s)); G=abs(np.fft.rfft(s,65536)); f=440*2**((nt-69)/12); z=65536/44100
                lo,hi=int(f*.975*z),int(f*1.025*z)+2; pk=(lo+G[lo:hi].argmax())/z; r.append((1200*np.log2(pk/f),G[lo:hi].max()/G.max()))
        r=np.array(r); good=(abs(r[:,0])<22).mean(); print(name,'canal',c,'notas',len(r),'afinadas %.0f%%'%(good*100),'nivel rel %.2f'%np.median(r[:,1]))
    print('  pico',abs(m).max(),'rms %.0f'%m.std())
if __name__=='__main__':
    e=Emu('consolame.bin'); e.run(420); chk('JOY',e); e.run(5,'s'); e.run(200); chk('BELLS',e,700); e.run(4,'s'); e.run(230); chk('SILENT',e,60+200) 
    for c,n in ((0,'JINGLE'),(1,'DECK')): e=Emu('consolame.bin'); start(e,c); e.run(60); chk(n,e,500)

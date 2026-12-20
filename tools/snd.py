import sys; sys.path.insert(0,'tools'); from bot import *; import music, wave
e=Emu('consolame.bin'); start(e,int(sys.argv[1]))
n='DECK' if sys.argv[1]=='1' else 'JINGLE'
while e.r('tick')!=2: e.run(1)
e.rec=True; e.run(1200); a=np.concatenate(e.au).reshape(-1,2); sr=len(a)/1200*59.92; print('sr',sr,'pico',abs(a.astype(int)).max(),'rms',a.astype(float).std())
w=wave.open(f'out/snd{sys.argv[1]}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(int(round(sr))); w.writeframes(a.tobytes())
m=a.astype(float).mean(1); t=0; ok=0; tot=0
for k in (0,2):
    t=0; r=[]
    for nt,d in music.SONGS[n]['ch'][k]:
        if t+d>1150: break
        if nt>1 and d>=10:
            s0=int((t+3)*sr/59.92); s1=int((t+d-2)*sr/59.92); seg=m[s0:s1]*np.hanning(s1-s0); F=abs(np.fft.rfft(seg,65536)); f=440*2**((nt-69)/12); b=lambda f:F[int(f*.97/sr*65536):int(f*1.03/sr*65536)+2]
            pk=(int(f*.97/sr*65536)+b(f).argmax())*sr/65536; r.append((round(1200*np.log2(pk/f)),round(b(f).max()/F.max(),2)))
        t+=d
    print('canal',k,r[:24])

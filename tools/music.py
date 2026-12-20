# Villancicos tradicionales (dominio publico) arreglados para YM2612 + PSG
import math,re
N=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def note(s):
    if s=='R': return 0
    m=re.match(r'([A-G])(#|b)?(\d)',s); return 12*(int(m[3])+1)+N[m[1]]+{'#':1,'b':-1,None:0}[m[2]]
def mel(t): return [(note(a.split(':')[0]),float(a.split(':')[1])) for a in t.replace('|',' ').split()]
CH={'C':(0,4,7),'F':(5,9,12),'G':(7,11,14),'D':(2,6,9),'Am':(9,12,16),'E':(4,8,11),'Dm':(2,5,9),'Em':(4,7,11),'A':(9,13,16)}
SONGS={}
def song(name,unit,bar,melody,chords,style,tr=0,loop=True,lead=0,har=1,vol=0,clen=None):
    """unit=ticks por unidad, bar=unidades por compas; chords: un acorde por clen unidades"""
    m=mel(melody); tot=sum(d for _,d in m); clen=clen or bar
    ch=chords.split(); assert abs(tot-len(ch)*clen)<1e-6,(name,tot,len(ch)*clen)
    T=lambda seq:[(n+tr if n else 0,int(round(d*unit))) for n,d in seq]
    lead_=T(m); bass=[];arp=[];pad1=[];pad2=[];dr=[]
    h=[]   # segunda voz: nota del acorde por debajo de la melodia
    pos=0
    for n,d in m:
        c=CH[ch[min(int(pos//clen),len(ch)-1)]]; b=0
        if n:
            for k in range(3,12):
                if (n-k)%12 in [x%12 for x in c]: b=n-k;break
        h.append((b,d)); pos+=d
    for c in ch:
        r,t,f=CH[c]; R=36+r if r<9 else 24+r; u=1
        if style in('march','fast','boss'):
            k=int(clen/2)
            for i in range(k): bass+=[(R if i%2==0 else R+7 if (i%4)!=3 or style!='fast' else R+12,1),(0 if style=='march' else R+12 if i%2 else R,1)]
            a=[60+r,60+t,60+f,60+t]
            arp+=[(a[i%4] if style!='boss' else a[(i*3)%4],1) for i in range(int(clen))]
            pad1+=[(0,1),(48+t,1)]*k; pad2+=[(0,1),(48+f,1)]*k
            for i in range(int(clen)): dr.append(([1,3,2,3] if style!='boss' else [1,3,2,1])[i%4])
        elif style=='waltz':
            bass+=[(R,2),(R+7,2),(R+7,2)]; a=[60+r,60+t,60+f,72+r,60+f,60+t]; arp+=[(x,1) for x in a]; pad1+=[(0,2),(48+t,2),(48+t,2)]; pad2+=[(0,2),(48+f,2),(48+f,2)]; dr+=[1,0,3,0,3,3]
        elif style=='soft':
            bass+=[(R+12,6)]; a=[60+r,60+t,60+f,72+r,60+f,60+t]; arp+=[(x,1) for x in a]; pad1+=[(48+t,6)]; pad2+=[(48+f,6)]; dr+=[0]*6
        elif style=='bells':
            bass+=[(R,3),(R+12,3)]; a=[72+r,60+f,60+t]; arp+=[(a[i%3],1) for i in range(6)]; pad1+=[(48+t,6)]; pad2+=[(48+f,6)]; dr+=[1,0,3,0,3,0]
    SONGS[name]=dict(ch=[lead_,T(h),T(bass),T(arp),T(pad1),T(pad2)],drums=[(d,unit) for d in dr],loop=loop,ins=(lead,har,2,3,4,4),style=style)
JV="G3:2 E4:2 D4:2 C4:2 | G3:6 G3:1 G3:1 | G3:2 E4:2 D4:2 C4:2 | A3:8 | A3:2 F4:2 E4:2 D4:2 | B3:8 | G4:2 G4:2 F4:2 D4:2 | E4:8 | G3:2 E4:2 D4:2 C4:2 | G3:8 | G3:2 E4:2 D4:2 C4:2 | A3:6 A3:2 | A3:2 F4:2 E4:2 D4:2 | G4:2 G4:2 G4:2 G4:2 | A4:2 G4:2 F4:2 D4:2 | C4:4 G4:4"
JC="E4:2 E4:2 E4:4 | E4:2 E4:2 E4:4 | E4:2 G4:2 C4:3 D4:1 | E4:8 | F4:2 F4:2 F4:3 F4:1 | F4:2 E4:2 E4:2 E4:1 E4:1 | E4:2 D4:2 D4:2 E4:2 | D4:4 G4:4 | E4:2 E4:2 E4:4 | E4:2 E4:2 E4:4 | E4:2 G4:2 C4:3 D4:1 | E4:8 | F4:2 F4:2 F4:3 F4:1 | F4:2 E4:2 E4:2 E4:1 E4:1 | G4:2 G4:2 F4:2 D4:2 | C4:8"
song('JINGLE',11,8,JC+' '+JV+' '+JC,' '.join(['C C C C F C D G C C C C F C G C','C C C F F G G C C C C F F G G C','C C C C F C D G C C C C F C G C']),'march',tr=7)
DH="G4:3 F4:1 E4:2 D4:2 | C4:2 D4:2 E4:2 C4:2 | D4:1 E4:1 F4:1 D4:1 E4:3 D4:1 | C4:2 B3:2 C4:4"
DB="D4:3 E4:1 F4:2 D4:2 | E4:3 F4:1 G4:2 D4:2 | E4:1 F#4:1 G4:2 A4:1 B4:1 C5:2 | B4:2 A4:2 G4:4 | G4:3 F4:1 E4:2 D4:2 | C4:2 D4:2 E4:2 C4:2 | A4:1 A4:1 A4:1 A4:1 G4:3 F4:1 | E4:2 D4:2 C4:4"
up=lambda s:re.sub(r'([A-G]#?)(\d)',lambda m:m[1]+str(int(m[2])+1),s)
dc='C C C C G C G C'; db='G G C C C D D G C C C C F C G C'
song('DECK',9,8,' '.join([DH,DH,DB,up(DH),up(DH),DB]),' '.join([dc,dc,db,dc,dc,db]),'fast',tr=5,clen=4)
SN="G4:3 A4:1 G4:2 | E4:6 | G4:3 A4:1 G4:2 | E4:6 | D5:4 D5:2 | B4:6 | C5:4 C5:2 | G4:6 | A4:4 A4:2 | C5:3 B4:1 A4:2 | G4:3 A4:1 G4:2 | E4:6 | A4:4 A4:2 | C5:3 B4:1 A4:2 | G4:3 A4:1 G4:2 | E4:6 | D5:4 D5:2 | F5:3 D5:1 B4:2 | C5:6 | E5:6 | C5:2 G4:2 E4:2 | G4:3 F4:1 D4:2 | C4:6 | C4:6"
song('SILENT',17,6,SN,'C C C C G G C C F F C C F F C C G G C C C G C C','soft',lead=3,har=1)
WW="C5:2 C5:1 D5:1 C5:1 B4:1 | A4:2 A4:2 A4:2 | D5:2 D5:1 E5:1 D5:1 C5:1 | B4:2 G4:2 G4:2 | E5:2 E5:1 F5:1 E5:1 D5:1 | C5:2 A4:2 G4:1 G4:1 | A4:2 D5:2 B4:2 | C5:4 G4:2 | C5:2 C5:2 C5:2 | B4:4 B4:2 | C5:2 B4:2 A4:2 | G4:4 D5:2 | E5:2 D5:2 C5:2 | G5:2 G4:2 G4:1 G4:1 | A4:2 D5:2 B4:2 | C5:4 G4:2"
song('WISH',11,6,WW,'C F D G E Am G C C G D G C C G C','waltz',lead=0)
GK="C4:2 C4:2 C4:2 D4:2 | C4:2 C4:2 G3:4 | A3:2 G3:2 A3:2 B3:2 | C4:4 C4:4 | "*2+"G4:2 F4:2 E4:2 D4:2 | E4:2 D4:2 C4:4 | A3:2 G3:2 A3:2 B3:2 | C4:4 C4:4 | G3:2 G3:2 A3:2 B3:2 | C4:2 C4:2 D4:4 | G4:2 F4:2 E4:2 D4:2 | C4:4 F4:4 | C4:8 | R:8"
song('KING',9,8,GK+' | '+up(GK).replace('R:8','R:8'),'C C F C C C F C C C F C G G C F C G '*2,'fast',tr=5)
JW="C5:4 B4:3 A4:1 | G4:6 F4:2 | E4:4 D4:4 | C4:6 G4:2 | A4:6 A4:2 | B4:6 B4:2 | C5:6 C5:2 | C5:2 B4:2 A4:2 G4:2 | G4:3 F4:1 E4:2 C5:2 | C5:2 B4:2 A4:2 G4:2 | G4:3 F4:1 E4:2 E4:2 | E4:2 E4:2 E4:2 E4:1 F4:1 | G4:6 F4:1 E4:1 | D4:2 D4:2 D4:2 D4:1 E4:1 | F4:6 E4:1 D4:1 | C4:2 C5:4 A4:2 | G4:3 F4:1 E4:2 F4:2 | E4:4 D4:4 | C4:8 | C4:8"
song('JOY',12,8,JW,'C C G C F G C C C C C C C G G C C G C C','march',tr=2)
b1="C5:2 B4:1 C5:1 A4:2 "; b2="E5:2 D5:1 E5:1 C5:2 "; b3="A5:1 A5:1 G5:1 F5:1 E5:2 "; b4="D5:1 D5:1 E5:1 D5:1 C5:2 "
b5="E4:1 F#4:1 G#4:1 A4:1 B4:1 C5:1 "; b6="D5:1 C5:1 B4:2 R:2 "
bells=b1*8+b2*4+b3*2+b4*2+b1*4+b5+b6+b1*2
bc='Am G F E Am G F E Am Am Dm Am F C G Am Am G F E E E Am Am'
song('BELLS',11,6,bells,bc,'bells',lead=3,har=1)
bells2=re.sub(':2',':2',bells); song('BOSS',8,6,bells2,bc,'bells',tr=-2,lead=0,har=0)
# bateria mas dura para el jefe
SONGS['BOSS']['drums']=[([1,3,2,1,3,2][i%6],8) for i in range(24*6)]
song('SAD',14,6,"C5:2 G4:2 E4:2 | G4:3 F4:1 D4:2 | C4:6 | C4:6",'C G C C','soft',loop=False,lead=3)
song('WIN',7,8,"G4:1 C5:1 E5:1 G5:1 E5:2 G5:2 | A5:1 A5:1 F5:2 G5:4 | C5:8",'C F C','march',loop=False)
# ---- efectos PSG: lista de (periodo, atenuacion, ruido ctl, ruido aten) por cuadro
def P(f): return max(4,min(1023,int(3579545/32/f)))
SFX={}
SFX['JUMP']=[(P(260+i*52),2+i//2,0,15) for i in range(12)]
SFX['HIT']=[(P(900-i*110),i,6 if i<3 else 5,1+i*2) for i in range(7)]
SFX['SWING']=[(0,15,4,12-abs(5-i)*2 if False else 5+abs(3-i)*2) for i in range(7)]
SFX['GIFT']=[(P(1319),3,0,15)]*3+[(P(1976),2+i,0,15) for i in range(9)]
SFX['HURT']=[(P(520-i*26 if i%4<2 else 300),1+i//3,0,15) for i in range(18)]
SFX['BOOM']=[(P(180-i*6),3+i//2,6,i//2) for i in range(26)]
SFX['SPRING']=[(P(300+260*abs(math.sin(i*.7))+i*40),2+i//3,0,15) for i in range(20)]
SFX['CHECK']=[(P(f),2+(i%5),0,15) for f in (784,988,1175,1568) for i in range(5)]
SFX['HEAL']=[(P(f),2+(i%4),0,15) for f in (523,659,784,1047,1319) for i in range(4)]
SFX['MOVE']=[(P(880),3+i*2,0,15) for i in range(5)]
SFX['OK']=[(P(f),2+i%6,0,15) for f in (659,988,1319) for i in range(6)]
SFX['RING']=[(P(1480 if i%4<2 else 1180),3,0,15) for i in range(44)]+[(P(500),15,0,15)]
SFX['BREAK']=[(0,15,5 if i<4 else 4,1+i) for i in range(12)]
SFX['TALK']=[(P(420),7,0,15),(P(460),9,0,15)]
SFX['BOOST']=[(P(200+i*45),3+i//4,4,6+i//3) for i in range(24)]
SFX['STOMP']=[(P(120+i*8),1+i,5,2+i*2) for i in range(6)]
SFX['POWER']=[(P(392*2**(k/12)),2,0,15) for k in (0,4,7,12,5,9,12,17,7,11,14,19) for i in range(4)]
SFX['SHRINK']=[(P(784*2**(-k/12)),2+(i>2),0,15) for k in (0,5,3,8,6,11,9,14) for i in range(4)]
for q in range(4): SFX[f'REV{q}']=[(P(160*(1.28**q)+i*(26+q*10)),3+i//4,5,9+i//3) for i in range(12)]
SFX['JUMP2']=[(P(330+i*62),2+i//2,0,15) for i in range(13)]
SFX['JUMP3']=[(P(420+i*60+90*math.sin(i*1.3)),1+i//4,0,15) for i in range(24)]
SFX['DIE']=[(P(700*2**(-i/12)+40*math.sin(i)),2+i//6,0,15) for i in range(44)]
# ---- instrumentos FM: alg,fb, 4 ops (DT/MUL,TL,RS/AR,D1R,D2R,SL/RR) orden S1 S3 S2 S4
INS=[
 # 0 lead brillante tipo bronce
 (0x3A,[(0x01,0x1E,0x12,0x0A,0x00,0x25),(0x02,0x24,0x12,0x08,0x00,0x25),(0x01,0x22,0x14,0x08,0x00,0x25),(0x01,0x00,0x15,0x05,0x00,0x17)],0x10),
 # 1 flauta / organo suave
 (0x3C,[(0x02,0x28,0x14,0x08,0x00,0x26),(0x01,0x2C,0x14,0x08,0x00,0x26),(0x01,0x06,0x12,0x06,0x00,0x18),(0x02,0x0A,0x12,0x06,0x00,0x18)],0x16),
 # 2 bajo
 (0x24,[(0x01,0x1A,0x1F,0x0C,0x04,0x36),(0x02,0x26,0x1F,0x0E,0x04,0x46),(0x01,0x02,0x1F,0x08,0x04,0x28),(0x01,0x06,0x1F,0x08,0x04,0x28)],0x07),
 # 3 campana / celesta
 (0x04,[(0x0E,0x26,0x1F,0x0E,0x06,0x45),(0x04,0x2A,0x1F,0x0E,0x06,0x45),(0x02,0x04,0x1F,0x0A,0x06,0x35),(0x01,0x02,0x1F,0x0B,0x06,0x35)],0x13),
 # 4 acompanamiento punteado
 (0x3C,[(0x01,0x22,0x1F,0x10,0x08,0x47),(0x02,0x28,0x1F,0x10,0x08,0x47),(0x01,0x08,0x1F,0x0E,0x08,0x47),(0x01,0x08,0x1F,0x0E,0x08,0x47)],0x1A),
 # 5 bombo
 (0x3C,[(0x00,0x10,0x1F,0x14,0x00,0xFA),(0x00,0x10,0x1F,0x14,0x00,0xFA),(0x00,0x00,0x1F,0x12,0x0A,0xFA),(0x01,0x04,0x1F,0x14,0x0A,0xFA)],0x00)]
CARR={0:[3],4:[2,3],2:[3],5:[1,2,3],6:[1,2,3],7:[0,1,2,3]}
def emit(o):
    """escribe ensamblador; devuelve nombres"""
    names=list(SONGS); o.append('.globl ins_data\nins_data:')
    for alg,ops,att in INS:
        alg&=0x3f; b=[alg]
        car=CARR[alg&7]
        for k in range(6):
            for j,op in enumerate(ops):
                v=op[k]
                if k==1 and j in car: v=min(127,v+att)
                b.append(v)
        b+=[0]; assert len(b)==26; o.append(' .byte '+','.join(map(str,b)))
    o.append(' .even')
    for n in names:
        s=SONGS[n]; lens=[]
        for k,c in enumerate(s['ch']):
            ev=[]; 
            for nt,d in c:
                while d>250: ev+=[nt,250]; d-=250; nt=1
                ev+=[nt,d]
            lens.append(sum(d for _,d in c)); ev+=[255 if s['loop'] else 254,0]
            o.append(f's_{n}_{k}: .byte '+','.join(map(str,ev)))
        dr=s['drums']; lens.append(sum(d for _,d in dr))
        ev=[]; 
        for t,d in dr: ev+=[t,d]
        ev+=[255 if s['loop'] else 254,0]; o.append(f's_{n}_6: .byte '+','.join(map(str,ev)))
        assert len(set(lens))==1,(n,lens)
    o.append(' .even\n.globl songs\nsongs:')
    for n in names: o.append(' .long '+','.join(f's_{n}_{k}' for k in range(7))+'\n .byte '+','.join(map(str,SONGS[n]['ins']))+',0,0')
    for n,s in SFX.items(): o.append(f'x_{n}: '+'\n '.join(f'.word {p}\n .byte {min(15,a)},{(c<<4)|min(15,na)}' for p,a,c,na in s)+'\n .word 0xffff,0')
    o.append('.globl sfxs\nsfxs: .long '+','.join('x_'+n for n in SFX))
    return names,list(SFX)
if __name__=='__main__': 
    o=[];print(emit(o)); print(sum(len(x) for x in o))

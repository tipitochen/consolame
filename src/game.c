#include "md.h"
#include "../build/data.h"
#include "game.h"
/* evita lecturas desalineadas de GCC al desplazar 8 bits */
static inline s16 FX(s32 v){ asm("asr.l #8,%0":"+d"(v)); return (s16)v; }
/* cuadros del jugador */
enum{W0=0,A0=6,J0=12,FA0=16,D0=20,R0=22,ICON=86,I0=87,S0=93,TJ=101};
enum{T_OBJ=10,T_SHOT,T_EXPL,T_SPARK,T_DEB,T_POP,T_CHIP,T_BPR};
typedef struct{u16 w,start,boss,goal,nent,rows,cx0,cx1,maxcam,gate;}LvInfo;
static const LvInfo info[3]={LVA,LVB,LVC};
#define FAST (lv==1)
#define SLOPE (lv!=0)
typedef struct{u8 t,st,hp,fl;s32 x,y;s16 vx,vy;u16 c;s16 a;}O;
#define NO 44
static O ob[NO]; static u8 grid[5600],done[200]; static const u16*hm; static u16 rows; static s16 camy; static u8 spin,chg,atk,power,morph,shr,jn,jt,bchori; static u16 airt,ext; static u8 tspin,landt,landf; static const Frame*BF; typedef struct{u8 f,d,e;}Step; static const Step*bs; static u8 bi,btm,banim,bflip; static s16 btx; static s16 sv; static s8 sk;  static u16 spt; static s16 tx,ty; static u16 rT; static const u16*map,*ents,*loops; static u16 lw,fgn,bgn,obt,plt; static u8 lv,nightm,chr_;
static s32 px,py; static s16 pvx,pvy; static u8 pface,pground,pst,inv,coyote,jbuf; static u16 ptime,ang; static s16 lcx,lcy; static u8 hp,combo; static s16 cam; static u16 evi,cL,cR; static s16 ckx,safex; static u16 cbuf[8][32]; static u8 cbn; static u8 boosted,loopcd;
static u16 bossst,bosst,bossfr,bossup; static s32 bx,by; static s16 bvx,bvy; static u8 bosshp,bossinv,bossact; static u16 lockl,lockr; static u16 flyt; static s16 lookx;
u32 score; u8 lives; u16 ngift; static const Frame*pf; static u16 lastf; static u16 tick;
static const Frame*const smf[3]={sm_sega,sm_nint,sm_play}; static const u16*const cpal[3]={pal_sega,pal_nint,pal_play};
enum{P_N,P_LOOP,P_HURT,P_DEAD,P_WIN};
#define HM(x) (hm[(u16)(x)])
static s16 hmc(s16 x){ if(x<0)x=0; if(x>=(s16)lw)x=lw-1; return hm[x]; }
static u8 cell(s16 x,s16 y){ if(lv==1||y<0||y>=224||x<0||x>=(s16)lw)return 0; return grid[(u16)(x>>4)*14+(y>>4)]&15; }
static u8 solid(s16 x,s16 y){ u8 g=cell(x,y); return g>=1&&g<=4; }
static s16 iabs(s16 a){return a<0?-a:a;}
static O*add(u8 t,s16 x,s16 y){ for(u16 i=0;i<NO;i++)if(!ob[i].t){O*o=&ob[i];o->t=t;o->st=0;o->hp=1;o->fl=0;o->x=(s32)x<<8;o->y=(s32)y<<8;o->vx=o->vy=0;o->c=0;o->a=0;return o;} return 0; }
/* ---------- mapa ---------- */
static u16 celltile(u8 v,u16 sx,u16 sy){ return 1+(((v&15)-2)<<4)+((((v>>5)<<1)+sx)<<2)+(((v>>4)&1)<<1)+sy+ATTR(1,0); }
static const u16*colptr(u16 c){ u16 g=info[lv].gate; if(lang&&c>=g&&c<g+14)c=(lw>>3)+c-g; return map+(u32)c*rows; }
static void colbuild(u16 col,u16*b){ const u16*m=colptr(col)+rT; u16 r=rT; for(u16 i=0;i<32;i++,r++){ u16 v=r<rows?*m++:0; b[r&31]=v?v+ATTR(1,0):0; }
 if(lv!=1){ const u8*g=grid+(col>>1)*14; for(u16 y=0;y<14;y++){u8 t=g[y]; if((t&15)>=2&&(t&15)<=4){b[y*2]=celltile(t,col&1,0);b[y*2+1]=celltile(t,col&1,1);}} } }
static void colput(u16 col){ if(cbn>=8)return; u16*b=cbuf[cbn++]; colbuild(col,b); dmaq(b,PLA+((col&63)<<1),32,128); }
static u16 rbuf[3][64]; static u16 rbn;
static void rowput(u16 r){ if(rbn>=3)return; u16*b=rbuf[rbn++]; u16 c=cam>>3; u16 g=info[lv].gate; const u16*m=map+(u32)c*rows+r; for(u16 i=0;i<46;i++,c++,m+=rows){ u16 v=0; if(r<rows&&c<lw>>3)v=(lang&&c>=g&&c<g+14)?colptr(c)[r]:*m; b[c&63]=v?v+ATTR(1,0):0; } for(u16 i=46;i<64;i++,c++)b[c&63]=0; dmaq(b,PLA+((r&31)<<7),64,2); }
static void mapfull(void){ u16 c0=cam>>3; rT=camy>>3; if(rT)rT--; for(u16 c=c0;c<c0+46&&c<lw>>3;c++){ static u16 b[32]; colbuild(c,b); for(u16 r=0;r<32;r++)putmap(PLA,c&63,r,&b[r],1,1,1,0); } cL=c0;cR=c0+45; }
static void mapstream(void){ u16 l=cam>>3,r=l+45; u16 n=0; cbn=0; rbn=0;
 { u16 t=camy>>3; if(rows>32){ while(t+30>rT+31&&rbn<2){rT++;rowput(rT+31);} while(t<rT+1&&rT&&rbn<2){rT--;rowput(rT);} } }
 while(cR<r&&n<4){cR++;n++; if(cR<lw>>3)colput(cR);} while(cL>l&&n<4){cL--;n++;colput(cL);} if(cL<l)cL=l; if(cR>r)cR=r; }
static void setblk(s16 cx,s16 cy,u8 t){ u8 q=grid[cx*14+cy]>>4; cx-=q>>1; cy-=q&1; for(u16 i=0;i<2;i++)for(u16 j=0;j<2;j++){ u8 v=t?t|((i*2+j)<<4):0; grid[(cx+i)*14+cy+j]=v; for(u16 a=0;a<2;a++)for(u16 b=0;b<2;b++)poke(PLA+((((cy+j)*2+b)&31)<<7)+((((cx+i)*2+a)&63)<<1),v?celltile(v,a,b):0); } }
/* ---------- efectos ---------- */
static void boom(s16 x,s16 y){ add(T_EXPL,x,y); sfx(X_BOOM); }
static void sparks(s16 x,s16 y){ for(u16 i=0;i<3;i++){O*o=add(T_SPARK,x+(i<<3)-8,y-(i&1)*8); if(o){o->vx=(i-1)*0x90;o->vy=-0x100;}} }
static void hitblock(s16 cx,s16 cy){ if(cx<0||cy<0)return; u8 v=grid[cx*14+cy],t=v&15; s16 x=(cx-(v>>5))*16+16,y=(cy-((v>>4)&1))*16;
 if(t==2){ setblk(cx,cy,0); sfx(X_BREAK); score+=10; for(u16 i=0;i<8;i++){O*o=add(T_DEB,x+((i&1)<<4)-8,y+(i>>1)*10+6); if(o){o->vx=(i&1)?0x150:-0x150;o->vy=(i>>1)?-0x300:-0x4A0;}} }
 else if(t==3){ s16 ox=(cx-(v>>5))*16; u8 chip=0; for(const u16*e=ents;e[0]!=0xFFFF;e+=4)if(e[2]==E_CHIPBOX&&(s16)e[0]==ox)chip=1; setblk(cx,cy,4); combo++; if(chip&&!power){ add(T_CHIP,x,y+14); sfx(X_CHECK); return; } if(chip)combo=0; if((combo%4)==0){O*o=add(E_CHORI,x,y-2); if(o)o->st=1;} else { O*o=add(T_POP,x,y); if(o)o->vy=-0x400; ngift+=3; score+=150; sfx(X_GIFT);} } }
/* ---------- objetos que vuelan ---------- */
static O*fly(s16 x,s16 y,s16 vx,s16 vy,u8 bal){ O*o=add(T_OBJ,x,y); if(o){u16 r=rnd()&7; if(r>5)r-=4; o->hp=r;o->vx=vx;o->vy=vy;o->st=bal;o->a=y;o->c=rnd()&63;} return o; }
static void flypat(u8 p){ s16 R=cam+350,y=FX(py); if(lv!=1&&y>176)y=176; s16 e=FAST?-0x40:0x40,Y=camy;
 switch(p){ case 0: fly(R,y-70,-0x180+e,0,0);break; case 1: fly(R,y-90,-0x160+e,0,0);fly(R+60,y-24,-0x160+e,0,0);break;
 case 2: fly(cam+290,Y-20,-0x180,-0x40,1);fly(cam+350,Y-20,-0x1C0,0,1);break; case 3: for(u16 i=0;i<3;i++)fly(R+i*52,y-96+i*14,-0x1A0+e,0,0);break;
 case 4: fly(R,y-20,-0x2A0+e,0,0);break; default: for(u16 i=0;i<3;i++)fly(cam+90+i*95,Y-20-i*56,0,0x60,1);break; } }
/* ---------- jugador ---------- */
static void hurt(s16 fromx){ if(inv||morph||pst!=P_N)return; sfx(X_HURT); atk=0; if(power)shr=1; else if(--hp==0||hp>4){hp=0;pst=P_DEAD;ptime=0;pvy=-0x580;pvx=0;music_stop();sfx(X_DIE);return;} pst=P_HURT;ptime=0;inv=90;spin=0;pground=0;pvy=-0x260;pvx=fromx>FX(px)?-0x140:0x140; }
static void launch(s16 ox,s16 of){ s16 d=pvx>0?8:-8; s16 a=hmc(ox),b=hmc(ox-d); pvy=0; if(a!=PIT&&b!=PIT&&iabs(a-b)<=9&&a<b){ s32 v=(s32)(a-b)*iabs(pvx); pvy=v>>3; if(pvy<-0x6C0)pvy=-0x6C0; } (void)of; }
/* apoyo: celda solida cuyo techo esta libre (no pararse en el costado de un bloque) */
static u8 sup(s16 x,s16 y){ return cell(x,y)&&!solid(x,(y&~15)-1); }
static void pmove(void){
 s16 ox=FX(px),of=FX(py); s32 nx=px+pvx; s16 ix=FX(nx); s16 lo=bossact==1?lockl+16:16,hi=bossact==1?lockr-16:lw-20; if(ix<lo){nx=(s32)lo<<8;if(pvx<0)pvx=0;} if(ix>hi){nx=(s32)hi<<8;if(pvx>0)pvx=0;} ix=FX(nx);
 if(pvx){ s16 sd=ix+(pvx>0?11:-11); s16 h=hmc(sd); s16 hb=hmc(ix); if((h!=PIT&&h<of-14&&(hb==PIT||hb-h>14))||solid(sd,of-6)||solid(sd,of-20)||solid(sd,of-34)||(power&&solid(sd,of-50))){ if(spin==2&&pst==P_N){ for(s16 k=6;k<35;k+=14)if(cell(sd,of-k)==2||cell(sd,of-k)==3){hitblock(sd>>4,(of-k)>>4);break;} } pvx=0;nx=px;ix=ox; } }
 px=nx;
 if(pground){ s16 t=hmc(ix); if(t==PIT){s16 a=hmc(ix-7),b=hmc(ix+7);t=a<b?a:b;}
  u8 blk=((of&15)==0)&&(sup(ix-8,of)||sup(ix+8,of));
  s16 m=9+(iabs(pvx)>>8);
  if(t!=PIT&&t>=of-14&&t<=of+(blk?0:m)){ if(FAST&&pvx>0x480&&t-of>6&&hmc(ox)<hmc(ox-8)){goto air;} py=(s32)t<<8; }
  else if(!blk){ air: pground=0;coyote=6;launch(ox,of); }
 } else { if(coyote)coyote--; pvy+=0x38; if(pvy<0&&!(pad&(BC|BA))&&pst==P_N&&!boosted)pvy+=0x40; if(pvy>0x7A0)pvy=0x7A0; if(pvy>=0)boosted=0;
  s32 ny=py+pvy; s16 nf=FX(ny);
  if(rows<=28&&pvy<0&&nf<40){ pvy=0; ny=py; nf=of; } /* que no se vaya de la pantalla */
  if(pvy<0){ s16 hd=nf-(power?55:37); s16 k=-1; if(solid(ix,hd))k=ix; else if(solid(ix-7,hd))k=ix-7; else if(solid(ix+7,hd))k=ix+7;
   if(k>=0){ if(pst==P_N)hitblock(k>>4,hd>>4); pvy=0x60; ny=py; sfx(X_STOMP);} }
  else { s16 t=hmc(ix); if(t==PIT){s16 a=hmc(ix-7),b=hmc(ix+7);t=a<b?a:b;}
   s16 land=999; if(t!=PIT&&nf>=t&&of<=t+14)land=t;
   s16 r=nf&~15; if((sup(ix-8,nf)||sup(ix+8,nf))&&of<=r+3&&r<land)land=r;
   if(land!=999){ ny=(s32)land<<8; pvy=0;pground=1;boosted=0;jt=16; if(pst==P_HURT)pst=P_N; if(chr_==2&&pst==P_N){ if(jn==2){landf=20;landt=22;} else {landf=jn?7:3;landt=7;} } if(spin==2&&!tspin){ if(spt==999){ if(FAST&&iabs(pvx)>0x380)spt=50; else spin=0; } } } }
  py=ny; }
}
static void pctl(void){ s16 ac=FAST?0x19:0x20,top=FAST?0x580:0x2A0,fr=FAST?0x12:0x28; u8 p=pad; if(pst!=P_N)p=0; s16 ap=iabs(pvx);
 if(spin==1)p&=~(LEFT|RIGHT);
 if(spin==2&&pground&&!tspin){ fr=5; if((p&RIGHT)&&pvx>0)p&=~RIGHT; if((p&LEFT)&&pvx<0)p&=~LEFT; }
 if(p&RIGHT){ if(pvx<0)pvx+=0x50; if(pvx<top)pvx+=ac; pface=0; } else if(p&LEFT){ if(pvx>0)pvx-=0x50; if(pvx>-top)pvx-=ac; pface=1; }
 else if(pground||pst!=P_N){ if(pvx>fr)pvx-=fr; else if(pvx<-fr)pvx+=fr; else pvx=0; }
 if(ap>top&&pground&&!FAST){ if(pvx>0)pvx-=10; else pvx+=10; } else if(ap>top&&pground&&spin!=2){ if(pvx>0)pvx-=6; else pvx+=6; }
 if(SLOPE&&pground){ s16 x=FX(px); s16 a=hmc(x+6),b=hmc(x-6); if(a!=PIT&&b!=PIT){ s16 q=a-b; if(iabs(q)<=14){ u8 up=(q<0)==(pvx>0); if(FAST)pvx+=up?q:q*2; else pvx+=q; } } }
 if(pvx>0x880)pvx=0x880; if(pvx<-0x880)pvx=-0x880;
 if(pst!=P_N)return;
 if(press&(BC|BA))jbuf=7; else if(jbuf)jbuf--;
 if(pground){if(jt)jt--; else jn=0;} else airt++;
 if(jbuf&&(pground||coyote)){ pvy=FAST?-0x620:-0x690; if(iabs(pvx)>0x400)pvy-=0x40; u8 js=X_JUMP; if(chr_==2){ /* triple salto */ if(jt)jn=jn==2?0:jn+1; else jn=0; if(jn==0)pvy=-0x5C0; if(jn==1){pvy=-0x720;js=X_JUMP2;} if(jn==2){pvy=-0x7E0;js=X_JUMP3;} airt=0; } pground=0;coyote=0;jbuf=0;boosted=jn==2;jt=0;if(spin&&!tspin){spin=2;spt=999;}sfx(js); landt=0; }
 /* SEGA martillazo con el cartucho, PLAYSTATION sable de CD, NINTENDO giro */
 if(chr_!=1){ if((press&BB)&&!atk){atk=1;sfx(X_SWING);} if(atk){ if(atk==7){ s16 fx=FX(px),fy=FX(py); if(chr_==0)sfx(X_HIT); for(s16 d=14;d<48;d+=16)for(s16 k=8;k<(power?70:52);k+=14){ s16 hx=fx+(pface?-d:d); u8 g=cell(hx,fy-k); if(g==2||g==3){hitblock(hx>>4,(fy-k)>>4);d=99;break;} } } if(++atk>20)atk=0; } }
 else { /* B: giro corto y temporal. ABAJO + B: se carga en el lugar; al soltar ABAJO sale disparado */
  if(press&BB){ if(spin==1){ if(chg<50)chg+=10; sfx(X_REV0+(chg>>4)); } else if(pground&&(pad&DOWN)){spin=1;chg=8;tspin=0;sfx(X_REV0);} else if(!spin||tspin){spin=2;spt=30;tspin=1;sfx(X_SWING);} }
  if(spin==1){ pvx=0; if(pad&LEFT)pface=1; if(pad&RIGHT)pface=0; if(!pground){spin=2;spt=30;tspin=1;} else if(pad&DOWN){ if((pad&BB)&&chg<60){chg++; if((tick%12)==0)sfx(X_REV0+(chg>>4));} } else { s16 v=0x500+chg*16; if(v>0x880)v=0x880; pvx=pface?-v:v; spin=2;spt=64;tspin=0;sfx(X_BOOST); add(T_SPARK,FX(px)+(pface?18:-18),FX(py)-6); } }
 }
 if(spin==2&&tspin){ if(!--spt){spin=0;tspin=0;} }
 else if(spin==2&&pground&&spt!=999){ if(!--spt||iabs(pvx)<0x70)spin=0; }
 if(loopcd)loopcd--; else if(FAST&&pground&&pvx>=0x340){ s16 x=FX(px); for(const u16*l=loops;*l!=0xFFFF;l+=2){ s16 d=x-(s16)l[0]; if(d>=0&&d<((pvx>>8)+1)&&iabs(FX(py)-(s16)l[1])<10){ pst=P_LOOP;lcx=l[0];lcy=l[1]-80;ang=0;pvx=pvx<0x480?0x480:pvx;sfx(X_BOOST);} } }
}
static void ploop(void){ ang+=(u16)pvx+((u16)pvx>>2)+((u16)pvx>>3); /* 65536 = vuelta completa */
 static u16 full; if(ang<(u16)(pvx+(pvx>>1)+1)){ if(ptime>10){pst=P_N;pground=1;loopcd=40;px=((s32)lcx+6)<<8;py=((s32)lcy+80)<<8;ptime=0;if(pvx<0x500)pvx=0x500;return;} } (void)full; ptime++;
 u8 a=ang>>8; px=((s32)lcx<<8)+(s32)SIN(a)*58; py=((s32)lcy<<8)+(s32)COS(a)*58; }
static u8 hitbox(s16 x,s16 y,s16 hw,s16 top,s16 bot){ /* girando = golpe por todos lados */
 (void)y; if(chr_!=1){ if(atk<6||atk>17||pst!=P_N)return 0; s16 fx=FX(px),fy=FX(py),r=power?64:50; s16 a=pface?fx-r:fx-6,b=pface?fx+6:fx+r; return x+hw>a&&x-hw<b&&bot>fy-(power?74:56)&&top<fy+4; }
 if(!spin||(pst!=P_N&&pst!=P_LOOP))return 0; s16 fx=FX(px),fy=FX(py); if(pst==P_LOOP)fy+=20; return iabs(x-fx)<hw+25&&bot>fy-48&&top<fy+6; }
static u8 touch(s16 x,s16 hw,s16 top,s16 bot){ s16 fx=FX(px),fy=FX(py); if(pst==P_LOOP)fy+=18; return iabs(x-fx)<hw+11&&bot>fy-(power?52:34)&&top<fy; }
/* ---------- objetos ---------- */
static void kill(O*o,s16 x,s16 y,u16 pts){ if(pst==P_N&&!pground&&pvy>0){pvy=-0x480;boosted=1;} boom(x,y); score+=pts; o->t=0; }
static void objs_run(void){
 for(u16 i=0;i<NO;i++){ O*o=&ob[i]; if(!o->t)continue; s16 x=FX(o->x),y=FX(o->y); s16 sx=x-cam,sy=y-camy; o->c++;
  if(sx<-90||sx>460||sy>300){ if(o->t!=E_GIFT||sx<-90){o->t=0;continue;} }
  u16 A=obt+ATTR(3,0); u16 c=o->c;
  switch(o->t){
  case E_GIFT: if(touch(x,7,y-16,y)&&pst!=P_DEAD){o->t=0;ngift++;score+=50;sfx(X_GIFT);add(T_SPARK,x,y-8); if(ngift>=100){ngift-=100;if(lives<9)lives++;sfx(X_CHECK);} break;}
   if(sx>-12&&sx<332){static const u8 s[4]={0,1,2,1}; spr(&objs[F_GIFT+s[(tick>>3)&3]],sx,sy,A,0);} break;
  case E_CHORI: if(o->st){o->vy+=0x20; if(o->c<16)o->vy=-0x100; s16 h=hmc(x); o->y+=o->vy; if(cell(x,FX(o->y))&&o->vy>0){o->y=(s32)(((FX(o->y))>>4)<<4)<<8;o->vy=0;} if(h!=PIT&&(FX(o->y))>h){o->y=(s32)h<<8;o->vy=0;} }
   if(touch(x,13,y-18,y)&&pst!=P_DEAD){o->t=0;if(hp<4)hp++;else score+=500;sfx(X_HEAL);sparks(x,y-10);break;} spr(&objs[F_CHORI],sx,sy-((c>>4)&1),A,0); break;
  case E_TREE: if(!o->st&&FX(px)>=x-12&&pst!=P_DEAD){o->st=1;ckx=x;sfx(X_CHECK);sparks(x,y-40);if(hp<4)hp++;} spr(&objs[F_TREE+(o->st?1:0)],sx,sy,A,0); if(o->st&&!(c&31))add(T_SPARK,x+((c>>2)&15)-8,y-40+((c>>3)&15)); break;
  case E_SPRING: if(o->fl)o->fl--; if(pvy>=0&&touch(x,14,y-18,y)&&pst==P_N&&!o->fl&&(pground||pvy>0)){pvy=-0x8C0;pground=0;boosted=1;o->fl=16;spin=0;sfx(X_SPRING);} spr(&objs[F_SPRING+(o->fl?0:1)],sx,sy,A,0); break;
  case E_BOOST: if(pground&&pst==P_N&&iabs(x-FX(px))<18&&pvx<0x800){pvx=0x860;pface=0;sfx(X_BOOST);} if(o->hp==2){spr(&exB[(tick>>2)&1],sx,sy,ext+ATTR(3,0),0);break;} spr(&objs[F_BOOST+((tick>>2)&1)],sx,sy+3,A,0); break;
  case E_TRITU: { if(!o->vx)o->vx=-0x90; s16 nx=x+(o->vx>0?18:-18); s16 h=hmc(nx); if(h==PIT||iabs(h-y)>20||solid(nx,y-8)||(hmc(x)!=PIT&&iabs(h-hmc(x))>19))o->vx=-o->vx; o->x+=o->vx; h=hmc(FX(o->x)); if(h!=PIT)o->y=(s32)h<<8;
   if(hitbox(x,y,18,y-38,y)){kill(o,x,y-20,200);break;} if(touch(x,14,y-34,y)){ if(pvy>0x80&&!pground&&FX(py)<y-18&&pst==P_N){kill(o,x,y-20,200);pvy=-0x480;boosted=1;sfx(X_STOMP);break;} hurt(x);} spr(&objs[F_TRITU+((c>>3)&1)],sx,sy,A,o->vx>0); break; }
  case E_NUBOT: { if(!o->st){o->st=1;o->a=y;} o->y=((s32)o->a<<8)+SIN(c*2)*14; s16 d=FX(px)-x; if(c&1){ if(d>30)o->x+=0x100; else if(d<-30)o->x-=0x100; }
   if((c%130)==100&&iabs(d)<170&&sx>0&&sx<320){O*s=add(T_SHOT,x,y+14); if(s){s->vy=0x140;s->vx=d>60?0x140:d<-60?-0x140:d*4;}}
   if(hitbox(x,y,20,y-16,y+16)){kill(o,x,y,300);break;} if(touch(x,15,y-14,y+13)){ if(pvy>0x80&&!pground&&FX(py)<y+4&&pst==P_N){kill(o,x,y,300);pvy=-0x500;boosted=1;sfx(X_STOMP);break;} hurt(x);} spr(&objs[F_NUBOT+((c>>2)&1)],sx,sy,A,d>0); break; }
  case E_IMAN: { s16 d=FX(px)-x; if(!o->st){ if(c>50&&iabs(d)<210){ s16 v=d>0?0x130:-0x130; s16 tx=x+(d>0?48:-48); if(hmc(tx)!=PIT&&hmc(x+(v>>3))!=PIT){o->st=1;o->vy=-0x460;o->vx=v;} o->c=0; } }
    else { o->vy+=0x30; s16 h=hmc((o->x+o->vx)>>8); if(h!=PIT&&h>=y-26)o->x+=o->vx; o->y+=o->vy; h=hmc(FX(o->x)); if(o->vy>0&&h!=PIT&&(FX(o->y))>=h){o->y=(s32)h<<8;o->st=0;o->c=0;} }
   if(hitbox(x,y,15,y-42,y)){kill(o,x,y-20,300);break;} if(touch(x,11,y-38,y)){ if(pvy>0x80&&!pground&&FX(py)<y-20&&pst==P_N){kill(o,x,y-20,300);pvy=-0x480;boosted=1;sfx(X_STOMP);break;} hurt(x);} spr(&objs[F_IMAN+(o->st?1:0)],sx,sy,A,0); break; }
  case T_BPR: if(o->st){o->vy+=0x18;} o->x+=o->vx;o->y+=o->vy; { s16 h=hmc(x); if(h!=PIT&&y>h-6&&o->vy>=0){ if(o->st==2){o->st=3;o->vy=-0x300;} else {o->t=T_SPARK;o->c=0;o->vx=o->vy=0;break;} } }
   if(hitbox(x,y,12,y-11,y+11)){o->t=0;score+=150;sfx(X_HIT);sparks(x,y);break;} if(touch(x,7,y-8,y+8)){hurt(x);o->t=T_SPARK;o->c=0;o->vx=o->vy=0;break;} if(lv==0)spr(&prjA[o->fl&3],sx,sy,obt+OBJ_SPR+ATTR(3,0),0); else spr((lv==1?prjB:prjC)+((c>>2)&3),sx,sy,obt+BSLOT+ATTR(3,0),o->vx<0); break;
  case T_CHIP: if(c<18)o->y-=0x100; else { if(!o->vx)o->vx=0x110; s16 nx=x+(o->vx>0?13:-13),h=hmc(nx); if((h!=PIT&&h<y-10)||solid(nx,y-8))o->vx=-o->vx; o->x+=o->vx; o->vy+=0x30; if(o->vy>0x600)o->vy=0x600; o->y+=o->vy; s16 y2=FX(o->y); h=hmc(x); if(h!=PIT&&y2>=h&&y<=h+12){o->y=(s32)h<<8;o->vy=0;} else if(cell(x,y2)&&(y2&15)<8&&!solid(x,(y2&~15)-1)){o->y=(s32)(y2&~15)<<8;o->vy=0;} }
   if(c>10&&touch(x,13,y-26,y)&&pst==P_N){ o->t=0; power=1;morph=56;inv=0;score+=1000;sfx(X_POWER);sparks(x,y-20); break; } spr(&exA[(c>>3)&1],sx,sy,ext+ATTR(3,0),0); break;
  case T_OBJ: if(o->st){o->vy+=o->st==2?0x18:0x0A;o->y+=o->vy;} else o->y=((s32)o->a<<8)+SIN(c*3)*12; o->x+=o->vx;
   if(hitbox(x,y,13,y-13,y+13)){o->t=0;score+=100;sfx(X_HIT);sparks(x,y);if(++combo%8==0){ngift++;}break;} if(touch(x,9,y-9,y+9)){ /* no es un monstruo: solo nos frena */ if(pst==P_N&&spin!=2){pvx=0;if(pvy<0)pvy=0;sfx(X_STOMP);} o->t=T_SPARK;o->vx=o->vy=0;o->c=0;break;}
   {u8 f=(c>>3)&3; spr(&objs[F_OB0+o->hp*2+(f&1)],sx,sy,A,f>>1);} break;
  case T_SHOT: o->x+=o->vx;o->y+=o->vy; { s16 h=hmc(x); if(h!=PIT&&y>h-4){o->t=T_SPARK;o->c=0;o->vx=o->vy=0;break;} } if(hitbox(x,y,6,y-6,y+6)){o->t=T_SPARK;o->c=0;sfx(X_HIT);break;} if(touch(x,4,y-4,y+4)){hurt(x);o->t=0;break;} spr(&objs[F_SHOT+((c>>2)&1)],sx,sy,A,0); break;
  case T_EXPL: if(c>=20){o->t=0;break;} spr(&objs[F_EXPL+c/5],sx,sy,A,0); break;
  case T_SPARK: if(c>=18){o->t=0;break;} o->x+=o->vx;o->y+=o->vy; spr(&objs[F_SPARK+c/6],sx,sy,A,0); break;
  case T_DEB: o->vy+=0x40;o->x+=o->vx;o->y+=o->vy; spr(&objs[F_BRICK],sx,sy,A,0); break;
  case T_POP: o->vy+=0x30;o->y+=o->vy; if(c>26){o->t=T_SPARK;o->c=0;o->vy=0;break;} spr(&objs[F_GIFT],sx,sy,A,0); break;
  } } }
static void spawn(void){ for(;evi<info[lv].nent;evi++){ const u16*e=ents+evi*4; if((s16)e[0]>cam+345)break; if(done[evi>>3]&(1<<(evi&7)))continue; done[evi>>3]|=1<<(evi&7);
  if(e[2]==E_FLY){ if(!bossact)flypat(e[3]); continue; } if(e[2]==E_CHIPBOX)continue; O*o=add(e[2],e[0],e[1]); if(o&&e[3])o->hp=2; if(o&&e[2]==E_TREE&&(s16)e[0]<=ckx)o->st=1; } }
/* ---------- jefe ---------- */
static u8 song(void){ return lv==0?M_JINGLE:lv==1?M_DECK:M_KING; }
static s16 dvs(s32 a,s16 b){ asm("divs.w %1,%0":"+d"(a):"d"(b)); return (s16)a; }
/* ===== COLOSO: gigante dibujado en el plano A, detras de la azotea. Doble buffer de tiles; el piso no se mueve porque el scroll es por linea ===== */
#define GROOF 192
static u16 gmap[24*64]; static u8 gon,gback,gload,gmapd,gdown,gstep,gnatk,gwob,ghurtk; static u16 gcur,gwant,gldf,gup; static s16 gx,gtg; static s32 gxf; static s16 gplat;
static u16 gbase(u8 b){ return b?ext+exA_N:obt; }
static void gset(u16 f){ gwant=f; }
static void gstream(void){ /* sube el cuadro por partes y recien ahi lo muestra completo */
 if(!gload){ if(gwant==gcur)return; gldf=gwant; gload=1; gup=0; gback^=1; }
 const GFrame*f=&giantf[gldf];
 if(gload==1){ u16 n=f->n-gup; if(n>84)n=84; dmaq(f->t+((u32)gup<<5),(gbase(gback)+gup)*32,n*16,2); gup+=n; if(gup>=f->n)gload=2; return; }
 if(gload==2){ u16 bs=gbase(gback)-1+ATTR(1,0); u16*d=gmap; const u16*m=f->m; for(u16 r=0;r<24;r++,d+=64){ if(r<f->r0){ for(u16 i=0;i<28;i++)d[i]=0; } else for(u16 i=0;i<28;i++){ u16 v=*m++; d[i]=v?v+bs:0; } } gload=3; return; }
 dmaq(gmap,PLA,24*64,2); gcur=gldf; gload=0; }
static void gplatform(u8 on){ /* los punos apoyados sirven de escalon */ if(on){ gplat=gx>>4; for(u16 i=2;i<12;i++)if(i!=6&&i!=7)grid[(gplat+i)*14+10]=5; gdown=1; } else if(gdown){ for(u16 i=2;i<12;i++)grid[(gplat+i)*14+10]=0; gdown=0; } }
static void gscroll(void){ if(!gon)return; s16*h=hbuf; s16 x=gx-cam; u8 w=gwob; if(!w){ for(u16 i=0;i<GROOF;i++,h+=2)*h=x; } else for(u16 i=0;i<GROOF;i++,h+=2)*h=x+(s16)(((s32)SIN((i<<2)+(tick<<4))*w)>>10); }
static void gend(void){ gplatform(0); gon=0; for(u16 i=0;i<24*64;i++)gmap[i]=0; dmaq(gmap,PLA,24*64,2); cL=cam>>3; cR=cL-1; }
static void garrow(s16 x,s16 y){ spr(&objs[F_ARROW],x-cam,y+((tick>>2)&3),obt+ATTR(3,1),0); }
static void giantrun(void){ u16 pr=obt+OBJ_SPR+ATTR(3,0);
 if(!bossact){ if(FX(px)>(s16)info[0].boss+110&&pst==P_N){ bossact=1; lockl=cam; if(lockl>info[0].goal-480)lockl=info[0].goal-480; lockr=lockl+320; for(u16 i=0;i<NO;i++){u8 t=ob[i].t; if(t&&t!=T_EXPL&&t!=T_SPARK&&t!=E_TREE){if(t!=E_GIFT&&t!=E_CHORI)add(T_EXPL,FX(ob[i].x),FX(ob[i].y)-10);ob[i].t=0;}}
   gon=1;gback=0;gload=0;gcur=99;gwant=0;gdown=0;gnatk=0;gwob=0;gxf=(s32)(lockl+330)<<8;gx=FX(gxf);bossst=0;bosst=0;bosshp=8;bossinv=0;bchori=0; for(u16 i=0;i<24*64;i++)gmap[i]=0; dmaq(gmap,PLA,24*64,2); dmaq(prjA_t,(obt+OBJ_SPR)*32,prjA_N*16,2); music(M_BOSS); ckx=info[0].boss-30; } return; }
 if(!gon)return;
 s16 P=FX(px),fy=FX(py),cx=gx+112; bx=(s32)cx<<8; by=(s32)GROOF<<8; bosst++; if(bossinv)bossinv--; if(gwob)gwob--;
 static const u8 idl[4]={0,1,2,1}; u8 mad=bosshp<=4;
 switch(bossst){
 case 0: /* entra caminando por detras del edificio */ gxf-=0x1C0; gset(idl[(bosst>>4)&3]); if((u16)(bosst%(u16)26)==8){sfx(X_BOOM);add(T_EXPL,lockr-30-(bosst>>1),GROOF-4);} if(FX(gxf)<=(s16)lockl+70){bossst=1;bosst=0;} break;
 case 1: /* sigue al jugador con pasos pesados */ { s16 w=P-112; if(w<(s16)lockl+2)w=lockl+2; if(w>(s16)lockr-226)w=lockr-226; s16 d=w-gx; if(d>6)gxf+=mad?0xD0:0x90; else if(d<-6)gxf-=mad?0xD0:0x90; gset(idl[(bosst>>4)&3]); if((bosst&31)==20&&iabs(d)>6)sfx(X_STOMP);
   if(bosst>(mad?52:84)){ bosst=0; gnatk++; u8 k=gnatk&3; bossst=(k==1||k==3)?2:k==2?3:4; if(mad&&k==0)bossst=3; } } break;
 case 2: /* golpe de punos */ if(bosst==1){gset(4);sfx(X_REV1);} if(bosst<26){ s16 w=P-112-gx; if(w>3)gxf+=0x180; else if(w<-3)gxf-=0x180; } if(gxf<(s32)((s16)lockl+2)<<8)gxf=(s32)((s16)lockl+2)<<8; if(gxf>(s32)((s16)lockr-226)<<8)gxf=(s32)((s16)lockr-226)<<8;
   if(bosst==(mad?38:46)){gset(5);sfx(X_SWING);} if(bosst==(mad?43:51))gset(6);
   if(bosst==(mad?49:57)){ bossst=5;bosst=0; sfx(X_BOOM); gx=FX(gxf); gplatform(1); for(u16 i=0;i<4;i++)add(T_EXPL,gx+28+i*56,GROOF-6); O*o=add(T_SHOT,gx+14,GROOF-8); if(o)o->vx=-0x220; o=add(T_SHOT,gx+210,GROOF-8); if(o)o->vx=0x220;
     if(fy>GROOF-34&&P>gx+24&&P<gx+200)hurt(cx); } break;
 case 5: /* punos apoyados: punto debil */ if(bosst==4)gset(7); if(bosst==14)gset(6); if(bosst>12&&bosst<(mad?104:132)&&!bossinv&&(tick&16)){ garrow(gx+68,140);garrow(gx+156,140);garrow(cx,74); }
   if(bosst>(mad?104:132)){ gplatform(0); gset(8); bossst=6;bosst=0; } break;
 case 6: if(bosst>22){bossst=1;bosst=0;} break;
 case 3: /* rayo: barre la azotea */ if(bosst==1){gset(9);sfx(X_REV0);} if(bosst==22){gset(10);sfx(X_REV2);} if(bosst==34)gtg=P<cx?cx+104:cx-104; { s16 dir=gtg>cx?-1:1; static s8 gd; if(bosst==35)gd=dir;
   if(bosst==40)sfx(X_BOOST); if(bosst>=40&&bosst<148){ gtg+=gd*2; if((bosst&15)==0)sfx(X_REV3); s16 y0=138; for(u16 i=0;i<7;i++){ s16 bxx=cx+dvs((s32)(gtg-cx)*i,6),byy=y0+i*9; spr(&prjA[4],bxx-cam,byy,pr,(tick+i)&1); } if((bosst&3)==0)add(T_SPARK,gtg+(s16)(rnd()&15)-8,GROOF-6);
     s16 h=fy-18; if(h>y0){ s16 xb=cx+dvs((s32)(gtg-cx)*(h-y0),54); if(iabs(P-xb)<17)hurt(xb); } }
   if(bosst==148)gset(11); if(bosst>176){bossst=1;bosst=20;} } break;
 case 4: /* ruge y llueven letras del cartel */ if(bosst==1){gset(4);sfx(X_REV1);} if(bosst==20)sfx(X_BOOM); if(bosst>20&&bosst<130&&(mad?(u16)(bosst%(u16)13):(u16)(bosst%(u16)18))==0){ O*o=add(T_BPR,lockl+20+(rnd()&255)+(rnd()&15),-14); if(o){o->st=1;o->fl=rnd()&3;o->vy=0x80;} sfx(X_SWING);} if(bosst==136)gset(0); if(bosst>150){bossst=1;bosst=0;} break;
 case 7: /* herido */ if(bosst==1)gset(ghurtk?13:12); if(bosst==9)gset(14); if(bosst==18)gset(15); if(bosst==30)gset(12); if(bosst>40){bossst=1;bosst=0;} break;
 case 9: /* se derrumba */ if(bosst==1)gset(16); if(bosst==34)gset(13); if(bosst==46)gset(16); if(bosst==70)gset(17); if(bosst==96)gset(18); if(bosst==120)gset(19); if(bosst==146)gset(20); if(bosst<130&&(u16)(bosst%(u16)9)==4){add(T_EXPL,cx+(s16)(rnd()&127)-64,GROOF-16-(s16)(rnd()&(bosst<96?95:31)));sfx(X_BOOM);}
   if(bosst==236){ for(u16 i=0;i<5;i++)add(T_EXPL,gx+24+i*44,GROOF-14); } if(bosst==240){ gend(); bossact=2; score+=5000; for(u16 i=0;i<8;i++){O*o=add(T_POP,cx+i*10-40,150); if(o)o->vy=-0x300-(i&3)*0x80;} ngift+=8; music(song()); sfx(X_CHECK); return; } break; }
 gx=FX(gxf);
 if(bossst==5&&!bossinv&&bosst>6){ /* solo aca se lo puede lastimar */ u8 dm=0; if(fy<=GROOF-12&&hitbox(cx,100,30,66,134))dm=2; else if(fy>GROOF-30&&(hitbox(gx+68,176,34,158,GROOF)||hitbox(gx+156,176,34,158,GROOF)))dm=1; if(!dm&&pvy>0x80&&!pground&&touch(cx,26,78,112)){dm=2;pvy=-0x580;boosted=1;}
   if(dm){ ghurtk=dm==2; if(power)dm++; sfx(X_HIT); sparks(dm>=2&&ghurtk?cx:P,dm>=2&&ghurtk?96:168); score+=250*dm; gwob=30; bossinv=40; if(bosshp<=(bchori?3:6)&&bchori<2){bchori++;O*o=add(E_CHORI,lockl+160,20); if(o){o->st=1;o->c=20;}} bosshp=bosshp>dm?bosshp-dm:0;
     if(!bosshp){ music_stop(); gplatform(0); for(u16 i=0;i<NO;i++)if(ob[i].t==T_BPR||ob[i].t==T_SHOT){ob[i].t=T_EXPL;ob[i].c=0;} if(pst==P_HURT)pst=P_N; inv=240; bossst=9;bosst=0; }
     else if(ghurtk){ gplatform(0); bossst=7;bosst=0; } } }
 gstream();
 sprtext(84,204,T2("EL COLOSO"," COLOSSUS"),ATTR(3,1)); for(u16 i=0;i<8;i++)if(i<bosshp)spr(&objs[F_BRICK],180+i*8,208,obt+ATTR(3,1),0);
}
#define E_ {255,0,0}
/* cuadros B: 0-1 parado, 2-6 tarjeta, 7-11 rafaga, 12-15 herido, 16-20 derrota */
static const Step B_thr[]={{2,14,0},{3,12,0},{4,7,5},{6,12,1},{0,8,0},{3,9,0},{4,7,5},{6,12,1},E_},B_bar[]={{7,10,0},{0,5,0},{7,10,0},{8,16,3},{9,10,2},{6,8,0},{9,10,2},{11,26,0},E_},B_hurt[]={{12,6,0},{13,7,0},{14,8,0},{15,6,0},E_},B_die[]={{16,26,8},{13,8,0},{16,18,8},{17,28,8},{18,26,8},{19,24,8},{20,60,0},E_};
/* cuadros C: 0-2 parado, 3-7 rompe el CD, 8-11 lanza, 12-15 herido, 16-20 derrota */
static const Step C_thr[]={{3,12,0},{4,10,0},{5,6,9},{6,7,0},{7,7,0},{8,14,0},{9,6,2},{10,12,0},{11,10,0},E_},C_rain[]={{3,9,0},{4,7,0},{5,5,9},{6,5,0},{8,12,0},{9,9,3},{10,10,0},{11,8,0},E_},C_hurt[]={{12,6,0},{13,8,0},{14,8,0},{11,5,0},E_},C_die[]={{16,26,8},{13,8,0},{16,18,8},{17,28,8},{18,32,8},{19,26,8},{20,60,0},E_};
static void bossload(u16 f){ if(f!=bossfr){bossfr=f; bossup=0;} }
static O*bpr(s16 x,s16 y,s16 vx,s16 vy,u8 g){ O*o=add(T_BPR,x,y); if(o){o->vx=vx;o->vy=vy;o->st=g;o->c=rnd()&15;} return o; }
static void bev(u8 e){ s16 X=FX(bx),Y=FX(by),d=bflip?-1:1,P=FX(px),fy=FX(py); switch(e){
 case 1: { s16 ds=iabs(P-X); s16 vy=((fy-22)-(Y-44)); if(ds<48)ds=48; vy=dvs((s32)vy*0x2E0,ds); if(vy>0x200)vy=0x200; if(vy<-0x200)vy=-0x200; bpr(X+d*46,Y-44,d*0x2E0,vy,0); sfx(X_SWING);} break;
 case 2: bpr(X+d*46,Y-46,d*0x2C0,-0x90,0); bpr(X+d*46,Y-42,d*0x2A0,0x50,0); bpr(X+d*44,Y-38,d*0x230,0x130,0); sfx(X_SWING); break;
 case 3: for(u16 i=0;i<4;i++)bpr(lockl+34+i*72+(rnd()&31),camy-14-(rnd()&63),0,0x80,1); sfx(X_REV3); break;
 case 4: { sfx(X_BOOM); O*o=add(T_SHOT,X+d*62,hmc(X)-8); if(o)o->vx=d*0x240; o=add(T_SHOT,X+d*26,hmc(X)-8); if(o)o->vx=-d*0x1A0; add(T_EXPL,X+d*52,hmc(X)-8); if(iabs(P-(X+d*50))<34&&fy>hmc(X)-30)hurt(X); } break;
 case 5: sfx(X_SWING); break;
 case 7: bpr(X+d*40,Y-60,d*0x1C0,-0x420,2); bpr(X+d*40,Y-60,d*0x2C0,-0x340,2); sfx(X_SWING); break;
 case 8: add(T_EXPL,X+(s16)(rnd()&63)-32,Y-14-(s16)(rnd()&63)); sfx(X_BOOM); break;
 case 9: sfx(X_BREAK); sparks(X+d*18,Y-40); break; } }
static void bplay(const Step*q,u16 st){ bs=q;bi=0;btm=0;bossst=st;bosst=0;bossload(q[0].f);bev(q[0].e); }
static u8 bstep(void){ u8 d=bs[bi].d; if(bosshp<=3&&bossst==2&&d>6)d-=d>>2; if(++btm>=d){ btm=0; bi++; if(bs[bi].f==255){bi--;return 1;} bossload(bs[bi].f); bev(bs[bi].e); } return 0; }
static void bossidle(void){ banim++; if(lv==0)bossload(bossst==1&&iabs(btx-FX(bx))>6?6+((banim>>2)&7):(banim/7)%6); else if(lv==1)bossload((banim>>2)&1); else { static const u8 q[4]={0,1,2,1}; bossload(q[(banim>>3)&3]); } }
static void bossrun(void){ if(lv==0){giantrun();return;} u16 bossx=info[lv].boss;
 if(!bossact){ if(FX(px)>bossx+110&&pst==P_N){ bossact=1; lockl=cam; if(lockl>info[lv].goal-480)lockl=info[lv].goal-480; lockr=lockl+320; for(u16 i=0;i<NO;i++){u8 t=ob[i].t; if(t&&t!=T_EXPL&&t!=T_SPARK){if(t!=E_GIFT&&t!=E_CHORI&&t!=E_TREE)add(T_EXPL,FX(ob[i].x),(FX(ob[i].y))-10);if(t!=E_TREE)ob[i].t=0;}}
   BF=lv==1?bossB:bossC; bossst=0;bosst=0;bosshp=lv?6:8;bchori=0;bossinv=0;bflip=1;banim=0;bx=((s32)lockr-90)<<8;by=((s32)camy-10)<<8;btx=lockr-90;bvx=bvy=0;bossfr=99;bossload(0);dmaq(lv==0?prjA_t:lv==1?prjB_t:prjC_t,(obt+BSLOT)*32,(lv==0?prjA_N:lv==1?prjB_N:prjC_N)*16,2);music(M_BOSS);ckx=bossx-30;} return; }
 s16 X=FX(bx),g=hmc(X),P=FX(px);
 if(bossact==1){ bosst++; if(bossinv)bossinv--;
  s16 hov=g-12+(SIN(tick*3)>>5);   /* altura de vuelo de la consola voladora */
  switch(bossst){
  case 0: bossidle(); if(lv==1){ by+=(((s32)hov<<8)-by)>>5; if(bosst>90)bossst=1,bosst=0; } else { bvy+=0x28; by+=bvy; if(FX(by)>=g){by=(s32)g<<8;bvy=0;sfx(X_BOOM);add(T_EXPL,X-34,g-8);add(T_EXPL,X+34,g-8);bossst=1;bosst=0;btx=X;} } break;
  case 1: /* se acomoda frente al jugador */ bflip=P<X; bossidle();
   if(lv==1){ if(bosst==1)btx=lockl+80+(rnd()&127)+(rnd()&31); s32 dx=((s32)btx<<8)-bx; s16 want=dx>0x2000?0x200:dx<-0x2000?-0x200:(s16)(dx>>4); if(bvx<want)bvx+=0x10; if(bvx>want)bvx-=0x10; bx+=bvx; by+=(((s32)(hov-(bosst<50?14:0))<<8)-by)>>4; if(bosst>(bosshp<=3?58:86)){bvx=0; bplay((rnd()&1)?B_thr:B_bar,2);} }
   else if(bosst>(bosshp<=3?22:38)){ if(rnd()&1){ bossst=4;bosst=0; btx=P+(P<X?92:-92); if(btx<(s16)lockl+70)btx=lockl+70; if(btx>(s16)lockr-70)btx=lockr-70; bvy=-0x540; bvx=dvs((s32)(btx-X)<<8,56); sfx(X_REV1);} else bplay((rnd()&3)?C_thr:C_rain,2); } break;
  case 2: if(lv==1)by+=(((s32)hov<<8)-by)>>4; if(bstep()){bossst=1;bosst=0;} break;
  case 4: /* salto en arco */ bvy+=0x30; bx+=bvx; by+=bvy; bossload(bvy<0?1:11); if(FX(by)>=g){by=(s32)g<<8;sfx(X_BOOM);add(T_EXPL,X-26,g-6);add(T_EXPL,X+26,g-6);bplay((rnd()&3)?C_thr:C_rain,2);} break;
  case 5: if(bosst<14)bx+=bflip?0x120:-0x120; if(lv!=1&&FX(by)<g){bvy+=0x30;by+=bvy;if(FX(by)>g)by=(s32)g<<8;} else if(lv==1)by+=(((s32)hov<<8)-by)>>4; if(bstep()){bossst=1;bosst=20;} break;
  case 9: if(FX(by)<g){bvy+=0x14;by+=bvy; if(FX(by)>=g){by=(s32)g<<8;sfx(X_BOOM);}} if((bosst&15)==7&&bosst<100)bev(8);
   if(bstep()){ bossact=2; score+=5000; for(u16 i=0;i<8;i++){O*o=add(T_POP,X+i*10-40,FX(by)-40); if(o)o->vy=-0x300-(i&3)*0x80;} ngift+=8; music(song()); sfx(X_CHECK); } break; }
  s16 mg=lv==0?56:66; if(FX(bx)<(s16)lockl+mg)bx=((s32)lockl+mg)<<8; if(FX(bx)>(s16)lockr-mg)bx=((s32)lockr-mg)<<8; X=FX(bx); s16 Y=FX(by),hw=lv==1?40:24,tp=lv==1?64:88;
  if(bossst!=9){ u8 st=pvy>0x80&&!pground&&FX(py)<Y-tp+30&&pst==P_N&&touch(X,hw-6,Y-tp-6,Y);
   if(!bossinv&&bossst&&(st||hitbox(X,Y,hw,Y-tp,Y))){ bossinv=54; if(inv<30)inv=30; sfx(X_HIT); pvx=P<X?-0x300:0x300; pvy=-0x380; pground=0; boosted=1; jn=0; if(chr_==1){spin=2;spt=999;tspin=0;} score+=250; sparks(P<X?X-24:X+24,Y-46); bflip=P<X; bvy=0;
     if(bosshp<=4&&!bchori){bchori=1;O*o=add(E_CHORI,lockl+160,camy+20); if(o){o->st=1;o->c=20;}} if(power&&bosshp>1)bosshp--;
     if(--bosshp==0){ music_stop(); for(u16 i=0;i<NO;i++)if(ob[i].t==T_BPR||ob[i].t==T_SHOT){ob[i].t=T_EXPL;ob[i].c=0;} if(pst==P_HURT)pst=P_N; inv=240; bplay(lv==1?B_die:C_die,9); } else bplay(lv==1?B_hurt:C_hurt,5); }
   else if(!bossinv&&touch(X,hw-8,Y-tp+8,Y))hurt(X); }
  sprtext(84,204,lv==1?"SWITCHTRON":T2(" CINCOTRON"," FIVETRON"),ATTR(3,1)); for(u16 i=0;i<8;i++)if(i<bosshp)spr(&objs[F_BRICK],180+i*8,208,obt+ATTR(3,1),0);
 }
 if(bossup<BF[bossfr].nt){ u16 n=BF[bossfr].nt-bossup; dmaq(BF[bossfr].data+bossup*32,(obt+bossup)*32,n*16,2); bossup+=n; }
 if(X-cam>-90&&X-cam<410)spr(&BF[bossfr],X-cam,FX(by)-camy+1,obt+ATTR(3,0),bflip); }
/* ---------- HUD ---------- */
static void hud(void){ u16 A=obt+ATTR(3,1); static char b[8]; for(u16 i=0;i<4;i++)spr(&objs[F_HEART+(i<hp?0:1)],8+i*15,7,A,0);
 spr(&objs[F_GIFT],100,23,A,0); num(b,ngift,2); sprtext(112,10,b,ATTR(3,1)); num(b,score,6); sprtext(264,10,b,ATTR(3,1));
 spr(&smf[chr_][ICON],150,5,TW0+6+ATTR(2,1),0); b[0]='X';b[1]='0'+lives;b[2]=0; b[0]=b[0]; sprtext(180,10,b,ATTR(3,1)); }
/* ---------- fondo con desplazamiento por linea ---------- */
static const s16 bandA[][4]={{0,14,6,0},{14,40,6,0},{54,34,6,0},{88,52,40,0},{140,40,88,0},{180,44,150,0}};
static const s16 bandB[][4]={{0,40,10,26},{40,26,18,16},{66,16,26,8},{82,30,36,0},{112,112,-1,0}};
static const s16 bandC[][4]={{0,38,8,20},{38,110,16,0},{148,14,80,0},{162,14,80,0},{176,48,-2,0}};
static void scroll(void){ s16*h=hbuf; s16 a=-cam; vsA=vsB=0; vsA+=camy; u16 sk=FAST?camy>>4:0; vsB+=sk; s16 left=224; const s16(*b)[4]=lv==0?bandA:lv==1?bandB:bandC; u16 n=lv?5:6;
 for(u16 i=0;i<n;i++){ s16 f=b[i][2]; u16 c=b[i][1],k0=0; if(f==-1)c+=32; if(sk>=c){sk-=c;continue;} k0=sk; c-=sk; sk=0; if((s16)c>left)c=left; if(!c)break; left-=c; if(f>=0){ s16 v=-(s16)(((s32)cam*f)>>8)-(s16)(((u32)tick*b[i][3])>>8); while(c--){*h++=a;*h++=v;} }
  else { /* mar en perspectiva con oleaje */ s32 p=(s32)cam*(f==-1?40:96)+(s32)cam*k0,st=(s32)cam; c+=k0; u16 t=tick; for(u16 k=k0;k<c;k++){ s16 v=-(s16)(p>>8); v+=SIN(k*9+t*3)>>7; *h++=a;*h++=v-(s16)((t*(k+8))>>8); p+=st; } } } }
static s16 maxcy(void){ s16 x=FX(px); const LvInfo*f=&info[lv]; return (f->cx1&&x>(s16)f->cx0&&x<(s16)f->cx1)?(s16)(rows*8-224):(s16)f->maxcam; }
static void camera(u8 snap){ s16 x=FX(px),y=FX(py); s16 lk=pst==P_N?pvx>>5:lookx; if(tick&1){ if(lookx<lk)lookx++; else if(lookx>lk)lookx--; } s16 t=x-136+lookx; if(pst==P_LOOP)t=lcx-150; s16 mx=lw-320; s16 lo=0; if(bossact==1){lo=lockl;mx=lockl;} else if(bossact==2)lo=lockl; s16 d=t-cam; if(d>14)d=14; if(d<-14)d=-14; if(pst==P_LOOP&&iabs(d)>5)d=d>0?5:-5; if(snap)d=t-cam; cam+=d; if(cam>mx)cam=mx; if(cam<lo)cam=lo;
 if(rows<=28){camy=0;return;} t=pst==P_LOOP?lcy-130:y-150; mx=maxcy(); if(t>mx)t=mx; if(t<0)t=0; d=t-camy; if(!snap){ s16 q=iabs(d)>60?14:iabs(d)>24?9:4; if(d>q)d=q; if(d<-q)d=-q; } camy+=d; }
static void slopek(void){ sk=0; if(!SLOPE||!pground)return; s16 x=FX(px),a=hmc(x-8),b=hmc(x+8); if(a==PIT||b==PIT)return; s16 q=a-b,m=iabs(q); if(m>18)return; s8 k=m<2?0:m<5?1:m<9?2:m<13?3:4; sk=q<0?-k:k; } /* >0 sube a la derecha */
static u16 pframe(void){ u16 t=tick; s16 v=iabs(pvx); static u16 wa; wa+=v>>1; slopek();
 if(spin&&(pst==P_N||pst==P_LOOP)){ u16 r=S0+1+((t>>1)&3); if(pst==P_LOOP||!pground||tspin)return r; if(spin==1)return chg<5?S0:(t&2)?((t&4)?S0+5:S0+6):r; return (t&2)?S0+7:(t&4)?S0+6:r; }
 if(pst==P_LOOP){ return R0+((t>>2)&1)*32+(((ang+0x400)>>11)&31); }
 if(pst==P_HURT)return D0+((ptime>>3)&1); if(pst==P_DEAD)return ptime<20?D0:FA0+((ptime>>3)&3);
 if(pst==P_WIN){ return pground?I0+((t>>3)%6):J0+2; }
 if(atk)return A0+(atk<3?1:atk<6?2:atk<10?3:4);
 if(!pground){ if(chr_==2){ /* hoja del triple salto: TJ+0..3 suave, +4..7 doble, +8 despegue, +9..20 voltereta, +21 caida, +22 polvo, +23 festejo */
   if(jn==2){ if(airt<7)return TJ+8; if(airt<58)return TJ+9+(u16)((u16)((airt-7)*15)>>5)%(u16)12; return TJ+21; }
   if(jn==1)return pvy<-0x180?TJ+4:pvy<0x140?TJ+5:TJ+6; return pvy<-0x180?TJ:pvy<0x180?TJ+1:TJ+2; } return pvy<-0x200?J0+1:pvy<0x80?J0+2:pvy<0x400?J0+3:FA0+((t>>3)&1); }
 if(chr_==2&&landt){ if(v>0x100&&landf!=20)landt=0; else { landt--; if(landf==20)return v>0x180?(landt=0,W0):TJ+(landt>13?22:23); return TJ+landf; } }
 if(sk){ s8 k=pface?-sk:sk; return R0+(v>0x30?((wa>>11)&1)*32:0)+(k&31); }
 if(v>0x30)return W0+(wa>>10)%6;
 return I0+((t>>3)%6); }
static void pdraw(void){ if(morph)morph--; if(pst==P_N&&(inv&4))return; u16 f=pframe(); u8 big=power^((morph>>2)&1); u16 id=f|(big<<8); if(bossact==1&&lv&&bossst!=9&&bossup<BF[bossfr].nt&&lastf!=999){id=lastf;f=id&255;big=id>>8;}
 s16 x=FX(px)-cam,y=FX(py)-camy; u16 q=f; if(big)q=f>=I0?22+f-I0:f>=R0?0:f; pf=big?&x32[q]:&smf[chr_][f];
 static const u8 nx[5]={0,5,9,13,17},ny[5]={24,23,22,20,17},bx_[5]={0,4,8,11,14},by_[5]={0,0,2,3,6}; u8 a=sk<0?-sk:sk;
 if(pst==P_LOOP){ if(spin)y+=20; } else if(!big&&f>=R0&&f<ICON){ if(pground){ x+=sk>0?-nx[a]:nx[a]; y-=ny[a]; } else y-=24; } else if(chr_==2&&f>=TJ+9&&f<=TJ+20)y-=28; else if(spin&&pground&&a){ x+=sk>0?-bx_[a]:bx_[a]; y+=by_[a]; }
 if(id!=lastf){lastf=id; dmaq(pf->data,plt*32,pf->nt*16,2);} spr(pf,x,y+1,plt+ATTR(2,0),pface); }
static void zorrorun(void){ if(lv!=2||pst==P_DEAD)return; s16 gx=FX(px)-(pface?-46:46),gy=FX(py)-84+(SIN(tick*2)>>5); if(gy<30)gy=30; tx+=(gx-tx)>>4; ty+=(gy-ty)>>3; static const u8 w[4]={0,1,2,1}; spr(&exC[w[(tick>>2)&3]],tx-cam,ty-camy,ext+ATTR(3,0),tx>FX(px)); }
static void lvlgfx(void){ screen(0); clear_all(); static const u8*const FT[3]={fgA_t,fgB_t,fgC_t},*const BT[3]={bgA_t,bgB_t2,bgC_t}; static const u16*const BM[3]={bgA_m,bgB_m2,bgC_m},*const FP[3]={fgA_p,fgB_p,fgC_p},*const BP[3]={bgA_p,bgB_p,bgC_p}; static const u16 FN[3]={fgA_N,fgB_N,fgC_N},BN[3]={bgA_N,bgB_N2,bgC_N};
 u16 b=BN[lv],f=FN[lv]; fgn=f;bgn=b; obt=f+b; plt=obt+objs_N; dma(FT[lv],0,f*16); dma(BT[lv],f*32,b*16); dma(objs_t,obt*32,objs_N*16); ext=plt+(lv==0?PLMA:lv==1?PLMB:PLMC); dma(lv==0?exA_t:lv==1?exB_t:exC_t,ext*32,(lv==0?exA_N:lv==1?exB_N:exC_N)*16); dma(lv==0?fgA_xt:lv==1?fgB_xt:fgC_xt,0xF800,(lv==0?fgA_X:lv==1?fgB_X:fgC_X)*16);
 putmap(PLB,0,0,BM[lv],64,28,64,f); putmap(PLB,0,28,BM[lv]+64*23,64,4,64,f);
 pal_load(0,BP[lv],16); pal_load(1,FP[lv],16); pal_load(2,cpal[chr_],16); pal_load(3,pal_obj,16);
 }
static u16 icot;
static void restart(void){ for(u16 i=0;i<NO;i++)ob[i].t=0; for(u16 i=0;i<200;i++)done[i]=0; px=(s32)ckx<<8; safex=ckx; py=(s32)hmc(ckx)<<8; pvx=pvy=0;pground=1;pst=P_N;spin=atk=tspin=landt=0;power=morph=shr=jn=jt=0;inv=90;hp=4;pface=0;evi=0;bossact=0;gon=0;gdown=0;coyote=0;jbuf=0;boosted=0;lastf=999;flyt=300; cam=camy=0; camera(1); tx=ckx-60;ty=FX(py)-90;
 /* saltear lo que quedo atras */ for(u16 i=0;i<info[lv].nent;i++)if((s16)ents[i*4]<cam-20&&i<1600)done[i>>3]|=1<<(i&7); }
u8 run_level(u8 c,u8 l,u8 cont){ lv=l;chr_=c; lw=info[l].w;rows=info[l].rows; static const u16*const HMS[3]={hmA,hmB,hmC},*const MP[3]={fgA_m,fgB_m,fgC_m},*const EN[3]={enA,enB,enC},*const LP[3]={lpA,lpB,lpC}; hm=HMS[l];map=MP[l];ents=EN[l];loops=LP[l]; const u8*gr=l==2?grC:grA; 
 if(!cont){ckx=info[l].start;ngift=0;score=0;combo=0;} lives=3;
 for(;;){
  if(l!=1)for(u16 i=0;i<(lw>>4)*14;i++)grid[i]=gr[i];
  lvlgfx(); restart(); tick=0; mapfull();
  { const Frame*ic=&smf[c][ICON]; icot=0x1FFF; dma(ic->data,(TW0+6)*32,ic->nt*16); }
  scroll(); screen(1); music(song()); u16 fi=0,endt=0;
  for(;;){
   vsync(); tick++; if(fi<=16){ for(u16 p=0;p<4;p++)pal_scale(p,fi>>1); fi++; }
   else { if(!lv&&!(tick&15)){u16 a=pal[13];pal[13]=pal[14];pal[14]=pal[15];pal[15]=a;} }
   if((press&START)&&pst==P_N&&!endt){ music_pause(1); sfx(X_OK); spr_begin(); sprtext(140,96,T2("PAUSA","PAUSE"),ATTR(3,1)); hud(); pdraw(); spr_end(); vsync(); for(;;){vsync(); if(press&START)break;} music_pause(0); vsync(); }
   if(inv)inv--; if(shr&&(pst==P_N||pst==P_DEAD)){shr=0;power=0;morph=40;sfx(X_SHRINK);}
   if(chr_==2&&jn==2&&!pground&&airt<60&&(tick&7)==0)add(T_SPARK,FX(px),FX(py)-14); 
   if(pst==P_LOOP)ploop(); else if(pst==P_DEAD){ ptime++; if(ptime>14){pvy+=0x30;py+=pvy;} if(ptime>110){ break; } }
   else { if(pst!=P_WIN){pctl();} else {pvx=0; if(pground&&endt<130&&(endt&31)==1){pvy=-0x420;pground=0;boosted=1;}} pmove(); if(pst==P_HURT&&++ptime>60)pst=P_N; if(pst==P_N)ptime=0;
     if(FX(py)>maxcy()+250&&pst!=P_DEAD){ if(hp>1&&pst!=P_WIN){ hp--; power=shr=0; jn=0; px=(s32)safex<<8; py=(s32)(hmc(safex)-70)<<8; pvx=pvy=0; pst=P_N; pground=0; spin=0; inv=130; boosted=1; sfx(X_HURT); } else { pst=P_DEAD;ptime=30;hp=0;pvy=0;music_stop();sfx(X_DIE); } }
     if(pground&&pst==P_N){ s16 x=FX(px); if(hmc(x)!=PIT&&hmc(x-28)!=PIT&&hmc(x+28)!=PIT)safex=x; } }
   camera(0); mapstream(); spawn();
   if(!bossact&&pst==P_N&&FX(px)<info[l].boss&&FX(px)>700){ if(!--flyt){flyt=(lv?330:200)+(rnd()&255); static const u8 fp[4]={0,2,0,1}; flypat(fp[rnd()&3]);} }
   spr_begin(); hud(); pdraw(); zorrorun(); bossrun(); objs_run();
   if(bossact==2&&pst==P_N){ s16 gx=info[l].goal-cam; if(gx>330){ if(tick&16)sprtext(284,90,"->",ATTR(3,1)); } else spr(&objs[F_ARROW],gx,hmc(info[l].goal)-camy-112+((tick>>2)&3),obt+ATTR(3,0),0);
     if(FX(px)>=(s16)info[l].goal-4&&pground){pst=P_WIN;spin=0;endt=1;music(M_WIN);score+=(u32)ngift*10;} }
   if(endt){ endt++; if(endt>50){ const char*m=T2("¡NIVEL SUPERADO!","LEVEL CLEAR!"); sprtext(160-(tlen(m)<<2),50,m,ATTR(3,1)); } if(endt>190){ spr_end(); fade_out(3); screen(0); music_stop(); return 1; } }
   spr_end(); scroll(); gscroll();
  }
  fade_out(2); if(--lives==0||lives>9){ lives=0; return 0; }
 } }

#include "md.h"
#include "../build/data.h"
volatile u16 frames; static volatile u8 ready; u16 pad,press; u16 pal[64],palT[64]; s16 hbuf[448]; u16 vsA,vsB,hmode; u8 ispal; static u8 pdirty=1; static u16 seed=0x3A7D;
typedef struct{const void*s;u16 d,n,i;}Q; static Q q[20]; static u16 nq; static struct{u16 a,v;}pk[48]; static u16 npk;
typedef struct{s16 y;u8 sz,link;u16 attr;s16 x;}S; static S sat[80]; static u16 ns,nsl;
static u32 waddr(u16 a){return 0x40000000u|((u32)(a&0x3FFF)<<16)|(a>>14);}
static void reg(u16 r,u16 v){VCTRL=0x8000|(r<<8)|v;}
static void dma1(u32 s,u16 d,u16 w){ u32 a=s>>1;
 reg(19,w&255);reg(20,w>>8);reg(21,a&255);reg(22,(a>>8)&255);reg(23,(a>>16)&127);
 volatile u16 c[2]; c[0]=0x4000|(d&0x3FFF); c[1]=0x80|(d>>14); VCTRL=c[0]; VCTRL=c[1]; }
static void dmai(const void*src,u16 d,u16 w){ u32 s=(u32)src&0xFFFFFF; /* no cruzar 128 KB */
 while(w){ u32 left=(0x20000-(s&0x1FFFF))>>1; u16 n=w; if(left<n)n=left; dma1(s,d,n); s+=(u32)n<<1; d+=n<<1; w-=n; } }
static void palup(void){ VCTRL32=0xC0000000; for(u16 i=0;i<64;i++)VDATA=pal[i]; }
void dmaq(const void*s,u16 d,u16 w,u16 inc){ if(nq<20){q[nq].s=s;q[nq].d=d;q[nq].n=w;q[nq].i=inc;nq++;} }
void poke(u16 a,u16 v){ if(npk<48){pk[npk].a=a;pk[npk].v=v;npk++;} }
void vint(void){ frames++;
 if(ready){
  palup(); VCTRL32=0x40000010; VDATA=vsA; VDATA=vsB;
  dmai(sat,VSAT,nsl*4);
  if(hmode)dmai(hbuf,VHS,448);
  for(u16 i=0;i<nq;i++){ if(q[i].i!=2)reg(15,q[i].i); dmai(q[i].s,q[i].d,q[i].n); if(q[i].i!=2)reg(15,2); }
  nq=0; for(u16 i=0;i<npk;i++){VCTRL32=waddr(pk[i].a);VDATA=pk[i].v;} npk=0; ready=0; }
 snd_tick(); if(ispal){static u8 c; if(++c==5){c=0;snd_tick();}} }
static u16 readpad(void){ volatile u8*d=(u8*)0xA10003; u16 a,b; *d=0x40; asm volatile("nop;nop;nop;nop"); a=*d; *d=0; asm volatile("nop;nop;nop;nop;nop;nop"); b=*d; *d=0x40;
 u16 r=(a&0x3F)|((b&0x30)<<2); return (~r)&0xFF; }
/* bits: 0 arriba 1 abajo 2 izq 3 der 4 B 5 C 6 A 7 START */
void vsync(void){ ready=1; while(ready); u16 p=readpad(); press=p&~pad; pad=p; seed=(seed>>1)^(-(seed&1)&0xB400); seed+=p; if(!seed)seed=0x1234; }
u16 rnd(void){ seed=(seed>>1)^(-(seed&1)&0xB400); return seed^(frames<<3); }
void screen(u8 on){ reg(1,on?0x74:0x34); }
void dma(const void*s,u16 d,u16 w){ asm volatile("move.w #0x2700,%sr"); dmai(s,d,w); asm volatile("move.w #0x2000,%sr"); }
void vfill(u16 a,u16 v,u16 n){ asm volatile("move.w #0x2700,%sr"); VCTRL32=waddr(a); while(n--)VDATA=v; asm volatile("move.w #0x2000,%sr"); }
void clear_all(void){ vfill(0,0,16); vfill(PLA,0,2048); vfill(PLB,0,2048); vfill(VSAT,0,320); vfill(VHS,0,448); for(u16 i=0;i<448;i++)hbuf[i]=0; vsA=vsB=0; hmode=1; nq=npk=0; spr_begin(); spr_end(); }
void video_init(void){ static const u8 r[]={0x04,0x34,PLA>>10,0x34,PLB>>13,VSAT>>9,0,0,0,0,0xFF,0x03,0x81,VHS>>10,0,2,0x01,0,0};
 ispal=(VCTRL&1); for(u16 i=0;i<sizeof r;i++)reg(i,r[i]); *(volatile u8*)0xA10009=0x40; *(volatile u8*)0xC00011=0x9F;*(volatile u8*)0xC00011=0xBF;*(volatile u8*)0xC00011=0xDF;*(volatile u8*)0xC00011=0xFF;
 VCTRL32=0x40000000; for(u16 i=0;i<0x8000;i++)VDATA=0; asm volatile("move.w #0x2000,%sr"); clear_all(); dma(font,TFONT*32,NFONT*16); dma(twf_t,TW0*32,twf_N*16); }
void putmap(u16 pl,u16 x,u16 y,const u16*m,u16 w,u16 h,u16 st,u16 add){ asm volatile("move.w #0x2700,%sr");
 for(u16 j=0;j<h;j++){ VCTRL32=waddr(pl+((y+j)<<7)+(x<<1)); const u16*p=m; for(u16 i=0;i<w;i++)VDATA=*p+++add; m+=st; } asm volatile("move.w #0x2000,%sr"); }
/* UTF-8 -> glifo */
u8 fch(const char**s){ u8 c=*(*s)++; if(c==0xC3){ c=*(*s)++; switch(c){case 0x81:return 96;case 0x89:return 97;case 0x8D:return 98;case 0x93:return 99;case 0x9A:return 100;case 0x91:return 101;} return 0; }
 if(c==0xC2){ c=*(*s)++; return c==0xA1?102:c==0xBF?103:0; } if(c=='~')return 104; if(c=='|')return 105; return c>=32?(c==104?0:c):0; }
static u16 gidx(u8 g){ return g>=96?64+g-96:g-32; }
u16 tlen(const char*s){ u16 n=0; while(*s){fch(&s);n++;} return n; }
void text(u16 x,u16 y,const char*s,u16 at){ u16 a=PLA+(y<<7)+(x<<1); while(*s){ u8 g=fch(&s); asm volatile("move.w #0x2700,%sr"); VCTRL32=waddr(a); VDATA=at+TFONT+gidx(g); asm volatile("move.w #0x2000,%sr"); a+=2; } }
void textc(u16 y,const char*s,u16 at){ text((40-tlen(s))>>1,y,s,at); }
void sprtext(s16 x,s16 y,const char*s,u16 at){ while(*s){ u8 g=fch(&s); if(g!=32)spr_raw(x,y,0,at+TFONT+gidx(g)); x+=8; } }
void spr_begin(void){ns=0;}
void spr_raw(s16 x,s16 y,u8 sz,u16 at){ if(ns>=80||x<=-32||x>=320||y<=-32||y>=224)return; S*s=&sat[ns]; s->y=y+128;s->sz=sz;s->link=ns+1;s->attr=at;s->x=x+128;ns++; }
void spr(const Frame*f,s16 x,s16 y,u16 at,u8 fl){ const Part*p=f->parts; u16 n=f->np; if(fl)at|=0x800; while(n--){ spr_raw(x+(fl?p->fx:p->dx),y+p->dy,p->sz,at+p->tile); p++; } }
void spr_end(void){ if(!ns){sat[0].y=0;sat[0].x=0;sat[0].sz=0;sat[0].attr=0;ns=1;} sat[ns-1].link=0; nsl=ns; }
void pal_load(u16 p,const u16*s,u16 n){ for(u16 i=0;i<n;i++)palT[p*16+i]=s[i]; }
static u16 sc(u16 c,u16 k){ /* k 0..8 */ u16 b=(c>>9)&7,g=(c>>5)&7,r=(c>>1)&7; b=(b*k)>>3;g=(g*k)>>3;r=(r*k)>>3; return b<<9|g<<5|r<<1; }
void pal_scale(u16 p,u16 k){ for(u16 i=p*16;i<p*16+16;i++)pal[i]=sc(palT[i],k); }
void fade_in(u16 sp){ for(u16 k=0;k<=8;k++){ for(u16 p=0;p<4;p++)pal_scale(p,k); for(u16 i=0;i<sp;i++)vsync(); } }
void fade_out(u16 sp){ for(s16 k=8;k>=0;k--){ for(u16 p=0;p<4;p++)pal_scale(p,k); for(u16 i=0;i<sp;i++)vsync(); } }
static u32 dv(u32 v){ asm("divu.w #10,%0":"+d"(v)); return v; } /* resto:cociente */
void num(char*b,u32 v,u16 n){ b[n]=0; while(n--){ u32 h=dv(v>>16); u32 l=dv((h&0xFFFF0000u)|(v&0xFFFF)); v=(h<<16)|(l&0xFFFF); b[n]='0'+(l>>16); } }
/* ================= SONIDO ================= */
#define YA0 (*(volatile u8*)0xA04000)
#define YD0 (*(volatile u8*)0xA04001)
#define YA1 (*(volatile u8*)0xA04002)
#define YD1 (*(volatile u8*)0xA04003)
#define PSG (*(volatile u8*)0xC00011)
extern const u8 ins_data[]; extern const Song songs[]; extern const u16*const sfxs[];
static void yw(u8 part,u8 r,u8 v){ u16 t=400; while((YA0&0x80)&&--t); if(part){YA1=r; asm volatile("nop;nop;nop"); YD1=v;}else{YA0=r; asm volatile("nop;nop;nop"); YD0=v;} }
static const u8 kon[6]={0,1,2,4,5,6};
static const u16 fn[12]={644,682,723,766,811,860,911,965,1022,1083,1148,1216};
typedef struct{const u8*p,*st;u16 t;}Ch; static Ch ch[7]; static u8 playing,paused; u8 song_done; static const u16*fx; static u8 hat; static u8 drumt;
static void setins(u8 c,u8 n){ const u8*d=ins_data+26*n; u8 p=c>2,k=c%3; yw(p,0xB0+k,*d++); static const u8 base[6]={0x30,0x40,0x50,0x60,0x70,0x80};
 for(u16 i=0;i<6;i++)for(u16 o=0;o<4;o++)yw(p,base[i]+o*4+k,*d++); yw(p,0xB4+k,c==1?0xE2:c==3?0xD2:c==4?0xE0:c==5?0xD0:0xC1); }
static void koff(u8 c){yw(0,0x28,kon[c]);}
static void konote(u8 c,u8 n){ u8 p=c>2,k=c%3; koff(c); u8 o=n/12-1,s=n%12; u16 f=fn[s]; yw(p,0xA4+k,(o<<3)|(f>>8)); yw(p,0xA0+k,f); yw(0,0x28,0xF0|kon[c]); }
void snd_init(void){ yw(0,0x22,0x0B); yw(0,0x27,0); yw(0,0x2B,0); for(u16 c=0;c<6;c++)koff(c); playing=0; }
static void hush(void){ for(u16 c=0;c<6;c++){koff(c); } PSG=0xFF; }
void music_stop(void){ playing=0; hush(); }
void music_pause(u8 p){ paused=p; if(p)hush(); }
void music(u8 n){ const Song*s=&songs[n]; playing=0; hush(); for(u16 i=0;i<6;i++)setins(i,s->ins[i]); for(u16 i=0;i<7;i++){ch[i].p=ch[i].st=s->ch[i];ch[i].t=1;} song_done=0; paused=0; hat=0; drumt=0; playing=1; }
void sfx(u8 n){ fx=sfxs[n]; }
u8 lang; void tone(u8 c,u16 p,u8 a){ PSG=0x80|(c<<5)|(p&15);PSG=p>>4;PSG=0x90|(c<<5)|(a&15);} void noise(u8 c,u8 a){PSG=0xE0|(c&7);PSG=0xF0|(a&15);}
static u8 dr,drt; 
void snd_tick(void){ u8 fxn=0;
 if(fx){ if(*fx==0xFFFF){fx=0;PSG=0x9F;PSG=0xFF;} else { u16 p=fx[0],v=fx[1]; fx+=2; if(p){PSG=0x80|(p&15);PSG=p>>4;} PSG=0x90|((v>>8)&15); if((v&15)!=15){fxn=1; static u8 ln; u8 c=0xE0|((v>>4)&7); (void)ln; PSG=c; PSG=0xF0|(v&15);} } }
 if(!playing||paused)return;
 for(u16 c=0;c<6;c++){ Ch*h=&ch[c]; if(!h->t)continue; if(--h->t){ if(h->t==1&&c!=5&&h->p[0]!=1)koff(c); continue; }
  u8 n=h->p[0]; if(n==255){h->p=h->st;n=h->p[0];} if(n==254){h->t=0;koff(c);if(!c)song_done=1;continue;}
  h->t=h->p[1]; h->p+=2; if(!n)koff(c); else if(n!=1)konote(c,n); }
 { Ch*h=&ch[6]; if(h->t&&!--h->t){ u8 n=h->p[0]; if(n==255){h->p=h->st;n=h->p[0];} if(n==254)h->t=0; else{ h->t=h->p[1]; h->p+=2; dr=n;drt=0; } } }
 if(dr&&!fxn){ static const u8 sn[]={1,2,4,6,8,11,15}; static const u8 hh[]={6,10,15}; static const u8 kk[]={3,7,15};
  u8 v; if(dr==2){v=sn[drt];if(!drt)PSG=0xE5;} else if(dr==3){v=hh[drt];if(!drt)PSG=0xE4;} else {v=kk[drt];if(!drt)PSG=0xE6;}
  PSG=0xF0|v; drt++; if(v==15)dr=0; } }
const s16 sintab[256]={
#include "../build/sin.inc"
};

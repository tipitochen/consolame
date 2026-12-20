#pragma once
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
typedef struct{s8 dx,dy,fx;u8 sz;u16 tile;}Part;
typedef struct{u16 nt,np;const u8*data;const Part*parts;}Frame;
typedef struct{const u8*ch[7];u8 ins[6];u8 pad[2];}Song;
#define VDATA (*(volatile u16*)0xC00000)
#define VCTRL (*(volatile u16*)0xC00004)
#define VCTRL32 (*(volatile u32*)0xC00004)
#define VDATA32 (*(volatile u32*)0xC00000)
#define PLA 0xC000
#define PLB 0xE000
#define VSAT 0xF000
#define VHS 0xF400
#define TFONT 1664      /* 0xD000 */
#define TW0   (TFONT+106)
#define ATTR(p,pr) (((p)<<13)|((pr)<<15))
enum{UP=1,DOWN=2,LEFT=4,RIGHT=8,BB=16,BC=32,BA=64,START=128};
extern volatile u16 frames; extern u16 pad,press; extern u16 pal[64],palT[64]; extern s16 hsA[224],hsB[224]; extern s16 hbuf[448]; extern u16 vsA,vsB,hmode; extern u8 ispal;
void video_init(void); void vsync(void); void dma(const void*src,u16 dst,u16 words); void dmaq(const void*src,u16 dst,u16 words,u16 inc);
void screen(u8 on); void vfill(u16 a,u16 v,u16 n); void clear_all(void);
void putmap(u16 plane,u16 x,u16 y,const u16*m,u16 w,u16 h,u16 stride,u16 add);
void text(u16 x,u16 y,const char*s,u16 attr); void textc(u16 y,const char*s,u16 attr); u8 fch(const char**s); u16 tlen(const char*s);
void poke(u16 addr,u16 v);
void spr_begin(void); void spr_raw(s16 x,s16 y,u8 sz,u16 attr); void spr(const Frame*f,s16 x,s16 y,u16 attr,u8 flip); void spr_end(void);
void sprtext(s16 x,s16 y,const char*s,u16 attr);
void fade_in(u16 spd); void fade_out(u16 spd); void pal_load(u16 p,const u16*src,u16 n); void pal_scale(u16 p,u16 k);
u16 rnd(void); void num(char*b,u32 v,u16 n);
void music(u8 n); void music_stop(void); void sfx(u8 n); void snd_init(void); void snd_tick(void); void music_pause(u8 p); extern u8 song_done;
extern const s16 sintab[256]; extern u8 lang;
#define T2(es,en) (lang?(en):(es))
#define PIT 0x7FFF
void tone(u8 ch,u16 per,u8 att); void noise(u8 ctl,u8 att); 
#define SIN(a) (sintab[(a)&255])
#define COS(a) (sintab[((a)+64)&255])

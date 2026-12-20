#include "md.h"
#include "../build/data.h"
#include "game.h"
static const char*const NM[3]={"SEGA","NINTENDO","PLAYSTATION"};
static const u16*const cp[3]={pal_sega,pal_nint,pal_play}; static const Frame*const bigf[3]={bg_sega,bg_nint,bg_play};
#define W15 ATTR(3,1)
typedef struct{s16 x,y;u8 t;}Tw; static Tw tw[7];
static void twinkles(s16 y0,u16 hm){ for(u16 i=0;i<7;i++){ if(!tw[i].t){ if((rnd()&15)==0){tw[i].x=8+(rnd()&255)+(rnd()&47);tw[i].y=y0+(rnd()%hm);tw[i].t=30;} } else { u8 t=--tw[i].t; u8 f=t>24?2:t>18?1:t>12?0:t>6?1:2; spr(&twf[f],tw[i].x,tw[i].y,TW0+W15,0); } } }
static void load(const u8*t,u16 n,const u16*m,const u16*p,u16 np,u16 w,u16 h,u16 x,u16 y){ screen(0); clear_all(); dma(t,32,n*16); putmap(PLB,x,y,m,w,h,w,1); for(u16 i=0;i<64;i++)palT[i]=pal[i]=0; pal_load(0,p,np*16); }
static u16 waitf(u16 n){ while(n--){ vsync(); if(press&(START|BB|BC|BA))return 1; } return 0; }
static void cut(void){ for(u16 i=0;i<64;i++)palT[i]=pal[i]=0; }
/* logo NIKITA: letra por letra con campanitas, rayos y destello (como en JETEA 6) */
static void nikita(void){ static const u16 f[7]={85,71,57,48,42,36,32}; screen(0); clear_all(); cut(); dma(nikita_t,32,nikita_N*16); putmap(PLB,3,14-nikita_H/2,nikita_m,34,nikita_H,34,1); screen(1);
 u16 t=0,k=0,age=0; const u16 N=nikita_L; for(t=0;t<40;t++){vsync(); if(press)goto out;}
 for(k=0;k<N;k++){ pal[2+k]=0xEEE; u16 p=f[k<7?k:6]; for(age=0;age<11;age++){ tone(1,p,2+age); if(age<3)pal[2+k]=age==1?0x8EE:0xEEE; vsync(); if(press)goto out; } }
 for(t=0;t<150;t++){ if(t==0){ pal[0]=0xEEE; for(u16 i=2;i<2+N;i++)pal[i]=0; } if(t==2)pal[0]=0x888; if(t==4){ pal[0]=0; for(u16 i=2;i<2+N;i++)pal[i]=0xEEE; }
  pal[1]=(t&4)?0x8EE:0x0AC; if(t<22){ noise(4+(t>12),t>>1); tone(0,60+t*12,3+(t>>1)); } else if(t==22)noise(4,15),tone(0,60,15);
  if(t>=26&&t<58)tone(1,(t<34?1:0)?36:27,3+((t-(t<34?26:34))>>1)); if(t==58)tone(1,36,15); vsync(); if(press)break; }
 out: noise(4,15);tone(0,60,15);tone(1,60,15); for(u16 i=0;i<64;i++)palT[i]=pal[i]; fade_out(5); }
static void pickbg(void);
static void langsel(void){ screen(0); clear_all(); cut(); pickbg(); pal_load(3,pal_obj,16); palT[14]=0;palT[15]=0xEEE; u16 a=ATTR(0,1); lang=0; textc(8,"IDIOMA / LANGUAGE",a); textc(13,"ESPAÑOL",a); textc(16,"ENGLISH",a); screen(1);
 for(u16 t=0;;t++){ vsync(); if(t<=16)for(u16 p=0;p<4;p++)pal_scale(p,t>>1); if(press&(UP|DOWN|LEFT|RIGHT)){lang^=1;sfx(X_MOVE);} spr_begin(); sprtext(112-((t>>3)&1),lang?128:104,">",a); sprtext(200+((t>>3)&1),lang?128:104,"<",a); spr_end(); for(u16 i=0;i<224;i++)hbuf[i*2+1]=t>>1; vsB=t>>1; if(t>10&&(press&(START|BA|BB|BC)))break; } sfx(X_OK); fade_out(3); }
static void logo(void){ screen(0); clear_all(); cut(); palT[62]=0x400; palT[63]=0xEEE; textc(12,"TIPITOCHEN",W15); textc(14,T2("PRESENTA","PRESENTS"),W15); textc(23,T2("UN JUEGO HECHO POR FANS, SIN FINES","A NON-PROFIT FAN GAME. TRADEMARKS"),W15); textc(25,T2("DE LUCRO. MARCAS DE SUS DUEÑOS.","BELONG TO THEIR OWNERS."),W15); screen(1); fade_in(3); waitf(110); fade_out(2); }
static void title(void){ load(title_t,title_N,title_m,title_p,4,40,28,0,0); screen(1); music(M_JOY); fade_in(4); u16 t=0; for(;;){ vsync(); t++; if((t&31)==1)textc(26,T2("PULSA START","PRESS START"),W15); if((t&31)==22)textc(26,"           ",0); spr_begin(); twinkles(20,60); spr_end(); if(press&START)break; } sfx(X_OK); for(u16 i=0;i<24;i++){vsync(); textc(26,(i&4)?T2("PULSA START","PRESS START"):"           ",(i&4)?W15:0);} fade_out(3); music_stop(); }
/* fondo del menu: copos en diagonal */
static void menubg(void){ static const u16 c[]={0,0x400,0x622,0x844}; static u16 tl[16*16]; static const u16 fl[16]={0x0000,0x0100,0x0540,0x1390,0x0D60,0x0540,0x1390,0x7FFC,0x1390,0x0540,0x0D60,0x1390,0x0540,0x0100,0x0000,0x0000};
 for(u16 k=0;k<4;k++)for(u16 y=0;y<8;y++){ u16 r=fl[y+(k&1)*8]; u32 v=0; for(u16 x=0;x<8;x++){ u16 b=(k&2)?7-x:15-x; v=(v<<4)|((r>>b)&1?2:1);} tl[k*16+y*2]=v>>16;tl[k*16+y*2+1]=v; }
 for(u16 i=64;i<80;i++)tl[i]=0x1111; dma(tl,1500*32,80); for(u16 i=0;i<4;i++)palT[i]=c[i];
 static u16 row[64]; for(u16 y=0;y<32;y++){ for(u16 x=0;x<64;x++){ u16 cx=x&7,cy=y&7; u8 in=(cx<2&&cy<2)||(cx>=4&&cx<6&&cy>=4&&cy<6); row[x]=1500+(in?((cx&1)<<1)+(cy&1):4);} putmap(PLB,0,y,row,64,1,64,0);} }
static void pickbg(void){menubg();}
static u8 pick(void){ static const s16 X[3]={160,58,262}; static const u8 SL[3]={1,0,2},PO[3]={1,0,2}; static const u16 base[3]={1,161,321}; screen(0); clear_all(); menubg(); for(u16 i=0;i<3;i++)pal_load(i+1,cp[i],16); for(u16 i=4;i<16;i++)palT[i]=0; palT[15]=0xEEE;palT[14]=0;
 for(u16 i=0;i<3;i++)dma(bigf[i][22].data,base[i]*32,bigf[i][22].nt*16);
 textc(2,T2("ELIGE TU CONSOLA","CHOOSE YOUR CONSOLE"),ATTR(0,1)); textc(26,T2("<- ->  ELEGIR     START  JUGAR","<- ->  CHOOSE     START  PLAY"),ATTR(0,1)); for(u16 i=0;i<3;i++)text((X[i]>>3)-(tlen(NM[i])>>1),18,NM[i],ATTR(0,1));
 static const char*const D1[6]={"NIVEL: BARRIO DE LADRILLO","NIVEL: RAMBLA TURBO","NIVEL: CASTILLO 3D","STAGE: BRICK TOWN","STAGE: TURBO BOARDWALK","STAGE: 3D CASTLE"}; static const char*const D2[6]={"GOLPE: MARTILLAZO CON CARTUCHO","GOLPE: GIRO TURBO","GOLPE: SABLE DE CD","ATTACK: CARTRIDGE HAMMER","ATTACK: TURBO SPIN","ATTACK: CD SABER"}; u16 la=lang?3:0;
 u16 cur=1,t=0,cf[3]={22,22,22},gs=0; u8 first=1; screen(1); music(M_BELLS);
 for(u16 f=0;;){ vsync(); t++; if(f<=16)f++; u16 k=f>>1; if(k>8)k=8; pal_scale(0,k); for(u16 i=0;i<3;i++)pal_scale(i+1,i==cur?k:(k*5)>>3);
  u16 o=cur; if(!gs){ if((press&LEFT)&&PO[cur])cur=SL[PO[cur]-1]; if((press&RIGHT)&&PO[cur]<2)cur=SL[PO[cur]+1]; if(press&(START|BA|BB|BC)){gs=1;sfx(X_SWING);} } if(o!=cur)sfx(X_MOVE);
  if(o!=cur||first){ first=0; text(0,20,"                                        ",0); text(0,22,"                                        ",0); textc(20,D1[cur+la],ATTR(0,1)); textc(22,D2[cur+la],ATTR(0,1)); }
  spr_begin(); for(u16 i=0;i<3;i++){ u16 fr=22; if(i==cur){ if(gs&&i!=1){ static const u8 s[]={7,7,8,8,9,9,10,10,10,10,11}; fr=s[(gs>>2)>10?10:gs>>2]; } else if(gs){ fr=gs<10?28:(gs&2)?33+((gs>>2)%3):29+((gs>>1)&3); } else fr=22+(t/9)%6; } if(fr!=cf[i]){cf[i]=fr; const Frame*F=&bigf[i][fr]; dmaq(F->data,base[i]*32,F->nt*16,2);} 
   spr(&bigf[i][fr],X[i]+(i==cur&&i==1&&gs>44?((gs-44)*(gs-44))>>2:0),142,base[i]+ATTR(i+1,0),0); }
  if((t&16)||gs)sprtext(X[cur]-3,42+((t>>3)&1),"|",ATTR(cur+1,1));
  spr_end(); for(u16 i=0;i<224;i++)hbuf[i*2+1]=t>>1; vsB=t>>1;
  if(gs){ gs++; if(cur==1){if(gs==12)sfx(X_REV0);if(gs==28)sfx(X_REV2); if(gs==44)sfx(X_BOOST);} else {if(gs==12)sfx(X_SWING);if(gs==24)sfx(X_HIT);if(gs==40)sfx(X_OK);} if(gs>90)break; } }
 fade_out(3); music_stop(); return cur; }
static u8 skip;
static void type(u16 y,const char*s){ u16 x=(40-tlen(s))>>1; const char*p=s; char b[4]; while(*p){ const char*q=p; fch(&p); u16 n=p-q; for(u16 i=0;i<n;i++)b[i]=q[i]; b[n]=0; text(x++,y,b,W15); if(!skip){ if(*q!=' ')sfx(X_TALK); for(u16 i=0;i<2;i++){vsync(); if(press&START){skip=2;return;} if(press&(BA|BB|BC))skip=1;} } } }
static void cls(void){ for(u16 y=22;y<28;y++)text(0,y,"                                        ",0); skip=0; }
static u8 rest(u16 n){ if(skip==2)return 1; skip=0; while(n--){ vsync(); if(press&START){skip=2;return 1;} if(press&(BA|BB|BC))break; } return 0; }
static void cat(char*d,const char*a){ while(*d)d++; while((*d++=*a++)); }
static void story(u8 c){ static const u8*const T[3]={story_sega_t,story_nint_t,story_play_t}; static const u16*const M[3]={story_sega_m,story_nint_m,story_play_m}; static const u16*const P[3]={story_sega_p,story_nint_p,story_play_p}; static const u16 N[3]={story_sega_N,story_nint_N,story_play_N};
 static const u8 A[3]={2,2,0},B[3]={1,0,1}; static char l[48]; load(T[c],N[c],M[c],P[c],4,32,22,4,0); screen(1); skip=0; music(M_SILENT); fade_in(5);
 l[0]=0;cat(l,T2("ES NAVIDAD Y ","IT'S CHRISTMAS. "));cat(l,NM[c]);cat(l,T2(" ESTÁ SOLO..."," IS ALONE...")); type(23,l); if(rest(70))goto fin; type(25,T2("NADIE LO PRENDE. ¡QUÉ TRISTEZA!","NOBODY TURNS IT ON. SO SAD!")); if(rest(130))goto fin; cls();
 music_stop(); for(u16 r=0;r<2;r++){ sfx(X_RING); textc(25,T2("¡¡RIIING!!   ¡¡RIIING!!","RIIING!!   RIIING!!"),W15); for(u16 i=0;i<44;i++){ vsync(); s16 d=(i&2)?2:-2; for(u16 k=0;k<224;k++)hbuf[k*2+1]=d; if(press&START){skip=2;goto fin;} } for(u16 k=0;k<224;k++)hbuf[k*2+1]=0; for(u16 i=0;i<34;i++){vsync(); if(press&START){skip=2;goto fin;}} }
 cls(); vsync(); putmap(PLB,4,0,M[c]+32*22,32,22,32,1); music(M_WISH);
 l[0]=0;cat(l,NM[A[c]]);cat(l,T2(" Y "," AND "));cat(l,NM[B[c]]);cat(l,":"); type(23,l); if(skip==2)goto fin; type(25,T2("¡VENITE QUE HACEMOS UN ASADO!","COME OVER! WE'RE HAVING A BBQ!")); if(rest(70))goto fin; type(27,T2("-¡VOY PARA AHÍ! ¡GUARDEN UN CHORI!","-ON MY WAY! SAVE ME A SAUSAGE!")); if(rest(150))goto fin; cls();
 type(23,T2("PERO LOS ROBOTS QUIEREN DESTRUIR","BUT THE ROBOTS WANT TO DESTROY")); if(skip==2)goto fin; type(25,T2("EL FORMATO FÍSICO...","PHYSICAL MEDIA...")); if(rest(60))goto fin; type(27,T2("¡ABRITE PASO A LOS GOLPES!","FIGHT YOUR WAY THROUGH!")); rest(140);
 fin: skip=0; for(u16 k=0;k<224;k++)hbuf[k*2+1]=0; fade_out(3); music_stop(); }
static void card(u8 c,u8 l){ static const char*const N[6]={"BARRIO DE LADRILLO","RAMBLA TURBO","CASTILLO 3D","BRICK TOWN","TURBO BOARDWALK","3D CASTLE"}; screen(0); clear_all(); menubg(); pal_load(2,cp[c],16); pal_load(3,pal_obj,16); dma(bigf[c][22].data,32,bigf[c][22].nt*16); textc(3,N[l+(lang?3:0)],W15);
 text(6,17,T2("FLECHAS   MOVERSE","ARROWS    MOVE"),W15); text(6,19,T2("A / C     SALTAR","A / C     JUMP"),W15); static const char*const B1[6]={"B         MARTILLAZO","B         GIRO CORTO","B         SABLE DE CD","B         HAMMER","B         QUICK SPIN","B         CD SABER"};
 static const char*const B2[6]={"¡AGARRÁ EL CHIP 32 PARA CRECER!","ABAJO + B: CARGÁ. SOLTÁ Y ¡A VOLAR!","SALTÁ 3 VECES SEGUIDAS: ¡VOLTERETA!","GRAB THE 32 CHIP TO POWER UP!","DOWN + B: CHARGE. LET GO TO DASH!","JUMP 3 TIMES IN A ROW: SOMERSAULT!"}; u16 q=c+(lang?3:0);
 text(6,21,B1[q],W15); textc(24,B2[q],W15); textc(26,T2("¡DERROTÁ A LOS ROBOTS Y LLEGÁ!","BEAT THE ROBOTS AND REACH THE GOAL!"),W15); screen(1); u16 cf=22;
 for(u16 t=0;t<300;t++){ vsync(); if(t<=16)for(u16 p=0;p<4;p++)pal_scale(p,t>>1); u16 f=22+(t/9)%6; if(f!=cf){cf=f;dmaq(bigf[c][f].data,32,bigf[c][f].nt*16,2);} spr_begin(); spr(&bigf[c][f],160,126,1+ATTR(2,0),0); spr_end(); for(u16 i=0;i<224;i++)hbuf[i*2+1]=-(t<<1); if(t>30&&(press&(START|BA|BB|BC)))break; } fade_out(2); }
static u8 gameover(u8 c){ screen(0); clear_all(); for(u16 i=0;i<64;i++)palT[i]=pal[i]=0; pal_load(2,cp[c],16); pal_load(3,pal_obj,16); dma(bigf[c][16].data,32,bigf[c][16].nt*16); textc(5,T2("FIN DEL JUEGO","GAME OVER"),W15); screen(1); music(M_SAD); u16 cf=0,cur=0; static const char*const m[6]={"SE SALIÓ EL CARTUCHO...","¡HAY QUE SOPLAR EL CARTUCHO!","ERROR DE MEMORY CARD","THE CARTRIDGE POPPED OUT...","TIME TO BLOW THE CARTRIDGE!","MEMORY CARD ERROR"};
 for(u16 t=0;;t++){ vsync(); if(t<=16)for(u16 p=0;p<4;p++)pal_scale(p,t>>1); u16 f=t/26; if(f>5)f=5; if(f!=cf){cf=f;dmaq(bigf[c][16+f].data,32,bigf[c][16+f].nt*16,2);} if(t==130){textc(18,m[c+(lang?3:0)],W15);textc(21,T2("¿SEGUIR?","CONTINUE?"),W15);}
  if(t>130){ if(press&(LEFT|RIGHT)){cur^=1;sfx(X_MOVE);} text(14,23,cur?T2("  SÍ    >NO ","  YES   >NO "):T2(" >SÍ     NO "," >YES    NO "),W15); if(press&(START|BA|BB|BC)){sfx(X_OK);break;} if(t>1600){cur=1;break;} }
  spr_begin(); spr(&bigf[c][16+cf],160,126,1+ATTR(2,0),0); spr_end(); } fade_out(3); music_stop(); return !cur; }
static void signdraw(const u16*m,s16 k,u16 base){ u16 ro=k>>3; static const u16 z[40]; for(u16 r=0;r<8;r++){ if(r+ro<7)putmap(PLA,2,r,m+(r+ro)*36,36,1,36,base+W15); else putmap(PLA,2,r,z,36,1,36,0);} vsA=k&7; }
static void bbq(u8 c){ static const u8*const T[3]={bbq_sega_t,bbq_nint_t,bbq_play_t}; static const u16*const M[3]={bbq_sega_m,bbq_nint_m,bbq_play_m}; static const u16*const P[3]={bbq_sega_p,bbq_nint_p,bbq_play_p}; static const u16 N[3]={bbq_sega_N,bbq_nint_N,bbq_play_N};
 static const Frame*const F[3]={bq_sega,bq_nint,bq_play}; static const u8*const ST[6]={signes_sega_t,signes_nint_t,signes_play_t,signen_sega_t,signen_nint_t,signen_play_t}; static const u16*const SM[6]={signes_sega_m,signes_nint_m,signes_play_m,signen_sega_m,signen_nint_m,signen_play_m}; static const u16*const SP[3]={sign_sega_p,sign_nint_p,sign_play_p}; static const u16 SN[6]={signes_sega_N,signes_nint_N,signes_play_N,signen_sega_N,signen_nint_N,signen_play_N}; u16 q=c+(lang?3:0);
 load(T[c],N[c],M[c],P[c],3,40,28,0,0); dma(ST[q],N[c]*32+32,SN[q]*16); u16 ct=N[c]+SN[q]+1; pal_load(3,SP[c],16); screen(1); music(M_WISH);
 s16 x=380,k=56,kv=0; s16 y=221; s16 vy=0; u16 cf=99; u8 bounce=0;
 for(u16 t=0;;t++){ vsync(); if(t<=32)for(u16 p=0;p<4;p++)pal_scale(p,t>>2);
  u16 f; if(x>206){ if(t>50)x-=2; f=(t>>3)%6; } else { if(y>=221&&vy>=0){y=221;vy=(t&63)<30?-5:0;} if(vy||y<221){y+=vy; if(t&1)vy++; } f=y<221?8:6; }
  if(f!=cf){cf=f;dmaq(F[c][f].data,ct*32,F[c][f].nt*16,2);}
  if(t>190&&k>=0&&bounce<3){ if(!(t&1))kv++; k-=kv; if(k<=0){k=0; if(bounce==0)sfx(X_BOOM); bounce++; kv=bounce==1?-4:bounce==2?-2:0;} signdraw(SM[q],k,N[c]+1); }
  if(t>200&&!(t&7)){u16 a=pal[60];pal[60]=pal[61];pal[61]=a;}
  spr_begin(); if(t>240)twinkles(8,44); spr(&F[c][f],x,y,ct+ATTR(3,1),x>206); spr_end();
  if(t>300&&(press&(START|BA|BB|BC)))break; if(t>840)break; }
 fade_out(4); }
static void ending(void){ static const char*const W[2][10]={{"QUE NUNCA FALTEN LOS AMIGOS","NI UN CARTUCHO PARA SOPLAR","NI UN DISCO PARA COMPARTIR","PAZ, SALUD Y BUENOS JUEGOS","CUIDÁ TU COLECCIÓN: ES MEMORIA","¡FELIZ NAVIDAD Y BUEN AÑO NUEVO!","UN JUEGO DE TIPITOCHEN","YOUTUBE: @TIPITOCHEN","MÚSICA: VILLANCICOS TRADICIONALES","¡GRACIAS POR JUGAR CONSOLAME!"},{"MAY YOU ALWAYS HAVE GOOD FRIENDS","A CARTRIDGE TO BLOW ON","AND A DISC TO SHARE","PEACE, HEALTH AND GOOD GAMES","KEEP YOUR COLLECTION ALIVE","MERRY CHRISTMAS & HAPPY NEW YEAR!","A GAME BY TIPITOCHEN","YOUTUBE: @TIPITOCHEN","MUSIC: TRADITIONAL CAROLS","THANKS FOR PLAYING CONSOLAME!"}};
 static char b[24]; if(lang)load(finalen_t,finalen_N,finalen_m,finalen_p,4,40,28,0,0); else load(final_t,final_N,final_m,final_p,4,40,28,0,0); screen(1); music(M_JOY); fade_in(5); b[0]=0; cat(b,T2("PUNTOS ","SCORE  ")); num(b+7,score,6); textc(1,b,W15); u16 i=0;
 for(u16 t=0;;t++){ vsync(); if((t%190)==20){ textc(27,W[lang][i],W15); if(++i==10)i=0; } if((t%190)==180)text(0,27,"                                        ",0); spr_begin(); twinkles(14,70); spr_end(); if(t>120&&(press&START))break; } fade_out(4); music_stop(); }
int main(void){ video_init(); snd_init(); nikita(); langsel(); logo();
 for(;;){ title(); u8 c=pick(); story(c); card(c,c); u8 cont=0,w=0; for(;;){ w=run_level(c,c,cont); if(w)break; if(!gameover(c))break; cont=1; } if(w){bbq(c);ending();} } }

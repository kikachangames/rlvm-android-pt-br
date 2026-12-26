#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <assert.h>
typedef unsigned int u32; typedef unsigned char u8; typedef short s16;
extern u32 STATE; extern u8 SND[512]; extern int saves, refreshed;
extern char fwd[64]; extern int live;
#define str_new(s,c) (live++, *(void**)(s)=strdup(c))
#define str_del(s) (live--, free(*(void**)(s)))
#define op_new(n) malloc(n)
#define push_blocker(p,m) ((void)0)
void build_menu(void*,void*,const void*,void*); void menu_ctor(void*,void*,void*,void*);
#define push_window(p,w) free(w)
#define orig_receive(p,w,s) strcpy(fwd,*(char**)(s))
#define save_global(m) (saves++)
#define set_bgm(s,v) (*(u32*)((s)+216)=(v))
#define set_koe(s,v) (*(u32*)((s)+244)=(v))
#define set_pcm(s,v) (*(u32*)((s)+224)=(v))
#define set_se(s,v)  (*(u32*)((s)+232)=(v))
#define refresh_ch(s,c) (refreshed++)
#define SOUND(m) SND
extern int writable;
#define global_name(o,m) (live++, *(void**)(o)=strdup("x"))
#define c_fopen(p,m) (writable?(void*)1:(void*)0)
#define c_fclose(f) ((void)(f))

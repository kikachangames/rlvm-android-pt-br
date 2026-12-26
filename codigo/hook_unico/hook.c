/* Menu de volume para o rlvm Android (libapplication.so). Sem relocacoes: tudo relativo ao PC. */
#ifdef HOST_TEST
#include "host.h"
#else
typedef unsigned int u32; typedef unsigned char u8; typedef short s16;
#define BASE_VA 0x3be000u
extern const u8 anchor[] __attribute__((visibility("hidden")));
__asm__(".section .text.0anchor,\"ax\",%progbits\n.balign 4\n.globl anchor\n.hidden anchor\nanchor:\n.word 0x564c4f56\n.text\n");
#define AT(va) ((u32)anchor - BASE_VA + (va))
#define T(va) (AT(va) | 1u)   /* funcao Thumb */
#define A(va) (AT(va))        /* funcao ARM   */
#define STATE (*(volatile u32 *)AT(0x3bd400u))
#define str_new(s,c)      { u32 al_; ((void(*)(void*,const char*,void*))A(0x2f18c0))((s),(c),&al_); }
#define str_del(s)        ((void(*)(void*))A(0x2f01ec))(s)
#define op_new(n)         ((void*(*)(u32))A(0x306424))(n)
#define push_blocker(p,m) ((void(*)(void*,void*))T(0x29e714))((p),(m))
#define build_menu(p,t,s,m) ((void(*)(void*,void*,const void*,void*))T(0x29f6bc))((p),(t),(s),(m))
#define menu_ctor(o,t,v,p) ((void(*)(void*,void*,void*,void*))T(0x2a5474))((o),(t),(v),(p))
#define push_window(p,w)  ((void(*)(void*,void*))T(0x29e300))((p),(w))
#define orig_receive(p,w,s) ((void(*)(void*,void*,void*))T(0x29f0e8))((p),(w),(s))
#define save_global(m)    ((void(*)(void*))T(0x22ce54))(m)
#define global_name(o,m)  ((void(*)(void*,void*))T(0x229d24))((o),(m))
#define c_fopen(p,m)      ((void*(*)(const char*,const char*))A(0x1a011c))((p),(m))
#define c_fclose(f)       ((int(*)(void*))A(0x1a0068))(f)
#define set_bgm(s,v)      ((void(*)(void*,int))T(0x20d640))((s),(v))
#define set_koe(s,v)      ((void(*)(void*,int))T(0x1ee800))((s),(v))
#define set_pcm(s,v)      ((void(*)(void*,int))T(0x1edee4))((s),(v))
#define set_se(s,v)       ((void(*)(void*,int))T(0x1ee81c))((s),(v))
#define refresh_ch(s,c)   ((void(*)(void*,int))T(0x20de18))((s),(c))
#define SOUND(m) (*(u8**)(*(u8**)((u8*)(m)+72)+192))
#endif

typedef struct { s16 id; const char *label; const char *event; } MenuSpec;
typedef struct { void *label, *action; u8 enabled, separator, pad[2]; } Button;
typedef struct { Button *b, *e, *cap; } Vec;

#define NCH 4
#define NLV 7
#define EV_VOL "SYSCOM_VOLUME_SETTINGS"
static const char CH[NCH][20] = { "M\303\272sica", "Vozes", "Efeitos sonoros", "Sons do sistema" };
static const u8 OFF[NCH] = { 216, 244, 224, 232 };
static const u8 LV[NLV]  = { 255, 191, 128, 64, 26, 13, 0 };

/* STATE: 0 = menu principal de volume; 0x10+c = niveis do canal c; 0x100|c<<4|l = aplicar */

static char *put(char *d, const char *s) { while ((*d = *s)) { d++; s++; } return d; }
static const char NM[NLV][14] = { "M\303\241ximo", "Alto", "M\303\251dio", "Baixo", "Muito baixo", "M\303\255nimo", "Mudo" };
static char *put_level(char *d, u32 v) {   /* nome do nivel mais proximo */
    u32 l = 0;
    while (l < NLV - 1 && v < ((u32)LV[l] + LV[l + 1] + 1) / 2) l++;
    return put(d, NM[l]);
}

static void add(Vec *v, const char *label, const char *action, int sep) {
    Button *b = v->e++;
    str_new(&b->label, label); str_new(&b->action, action);
    b->enabled = 1; b->separator = sep; b->pad[0] = b->pad[1] = 0;
}

static void show(void *plat, const char *title, Vec *v) {
    void *t; str_new(&t, title);
    v->cap = v->e;
    void *w = op_new(204);
    menu_ctor(w, &t, v, plat);
    push_window(plat, w);
    for (Button *b = v->b; b != v->e; b++) { str_del(&b->label); str_del(&b->action); }
    str_del(&t);
}

/* saveGlobalMemory lanca excecao (e derruba o app) se o arquivo nao abrir: testa antes. */
static int can_save(void *machine) {
    void *name; global_name(&name, machine);
    void *f = c_fopen((const char *)name, "ab");
    if (f) c_fclose(f);
    str_del(&name);
    return f != 0;
}

static void apply(void *machine, u32 c, u32 l) {
    u8 *snd = SOUND(machine);
    int v = LV[l];
    if (c == 0) set_bgm(snd, v);
    else if (c == 1) { set_koe(snd, v); refresh_ch(snd, 24); }
    else if (c == 2) { set_pcm(snd, v); for (int i = 0; i < 16; i++) refresh_ch(snd, i); }
    else set_se(snd, v);
    if (can_save(machine)) save_global(machine);
}

/* Chamado no lugar de pushBlocker em invokeSyscomStandardUI, com o id do syscom em r2. */
void std_ui_c(void *plat, void *machine, int id) {
    push_blocker(plat, machine);
    if (id != 4) return;
    u32 st = STATE; STATE = 0;
    if (st & 0x100) { u32 c = st >> 4 & 15, l = st & 15; if (c < NCH && l < NLV) apply(machine, c, l); st = 0; }
    u8 *snd = SOUND(machine);
    Button rows[NLV + 2]; Vec v = { rows, rows, rows };
    char lab[48], ev[8];
    ev[0] = 'V'; ev[1] = 'O'; ev[2] = 'L';
    if (st >= 0x10 && st < 0x10 + NCH) {
        u32 c = st - 0x10, cur = *(u32 *)(snd + OFF[c]);
        for (u32 l = 0; l < NLV; l++) {
            char *d = lab;
            if (cur == LV[l]) d = put(d, "> ");
            d = put_level(d, LV[l]);
            if (cur == LV[l]) put(d, " <");
            ev[3] = 'S'; ev[4] = '0' + c; ev[5] = '0' + l; ev[6] = 0;
            add(&v, lab, ev, 0);
        }
        add(&v, "", "", 1);
        add(&v, "Voltar", "VOLB", 0);
        show(plat, CH[c], &v);
    } else {
        for (u32 c = 0; c < NCH; c++) {
            char *d = put(put(lab, CH[c]), ": ");
            put_level(d, *(u32 *)(snd + OFF[c]));
            ev[3] = 'M'; ev[4] = '0' + c; ev[5] = 0;
            add(&v, lab, ev, 0);
        }
        add(&v, "", "", 1);
        add(&v, "Fechar", "VOLX", 0);
        show(plat, "Volume", &v);
    }
}

/* Chamado no lugar de receiveGCNMenuEvent em GCNMenu::action. */
void receive_c(void *plat, void *win, void **event) {
    const char *e = (const char *)*event;
    if (e[0] == 'V' && e[1] == 'O' && e[2] == 'L') {
        if (e[3] == 'X') { STATE = 0; orig_receive(plat, win, event); return; } /* evento desconhecido: so fecha */
        if (e[3] == 'M') STATE = 0x10 + (e[4] - '0');
        else if (e[3] == 'S') STATE = 0x100 | (e[4] - '0') << 4 | (e[5] - '0');
        else STATE = 0;
        void *s; str_new(&s, EV_VOL);
        orig_receive(plat, win, &s);
        str_del(&s);
        return;
    }
    STATE = 0;
    orig_receive(plat, win, event);
}

/* Chamado no lugar de buildSyscomMenuFor em showNativeSyscomMenu: insere "Configurar volume". */
void main_menu_c(void *plat, void *title, const MenuSpec *in, void *machine) {
    MenuSpec out[24]; int n = 0, done = 0;
    STATE = 0;
    for (int i = 0; n < 22; i++) {
        if (!done && (in[i].id == -2 || in[i].id == -1)) {
            out[n].id = -3; out[n].label = "004"; out[n].event = EV_VOL; n++; done = 1;
        }
        out[n].id = in[i].id; out[n].label = in[i].label; out[n].event = in[i].event; n++;
        if (in[i].id == -1) break;
    }
    build_menu(plat, title, out, machine);
}

#ifndef HOST_TEST
#define find_font(o,s)    ((void(*)(void*,void*))T(0x24e848))((o),(s))
#define gx_exists(g,k)    ((int(*)(void*,void*))T(0x247c38))((g),(k))
#define gx_get(o,g,k)     ((void(*)(void*,void*,const char*))T(0x1b7e40))((o),(g),(k))
#define gx_str(o,i)       ((void(*)(void*,void*))T(0x248c6c))((o),(i))
#define gx_del(i)         ((void(*)(void*))T(0x247dcc))(i)
static int same(const char *a, const char *b) { while (*a && *a == *b) { a++; b++; } return *a == *b; }
static int has_clannad(const char *s) {
    static const char W[8] = "CLANNAD";
    for (; *s; s++) { u32 i = 0; while (i < 7 && (s[i] & 0xdf) == W[i]) i++; if (i == 7) return 1; }
    return 0;
}
static int key_clannad(void *gx, const char *key) {
    void *k, *v; u32 obj[16]; int r;
    str_new(&k, key); r = gx_exists(gx, &k); str_del(&k);
    if (!r) return 0;
    gx_get(obj, gx, key); gx_str(&v, obj); gx_del(obj);
    r = has_clannad((const char *)v); str_del(&v);
    return r;
}
/* Chamado no lugar de findFontFile: usa a fonte do patch de CLANNAD quando o jogo for CLANNAD. */
__attribute__((used)) void font_c(void **out, void **sys) {
    find_font(out, sys);
    if (!same((const char *)*out, "DroidSansFallbackFull.ttf")) return;
    void *gx = ((void*(*)(void*))(((u32 *)*sys)[5]))(sys);
    if (!key_clannad(gx, "DISKMARK") && !key_clannad(gx, "CAPTION") && !key_clannad(gx, "REGNAME")) return;
    void *f = c_fopen("FonteClannad.ttf", "rb");
    if (!f) return;
    c_fclose(f); str_del(out); str_new(out, "FonteClannad.ttf");
}
__attribute__((naked, used)) void h_font(void) { __asm__("b.w font_c"); }
__attribute__((naked, used)) void h_std_ui(void)    { __asm__("mov r2, r7\n b.w std_ui_c"); }
__attribute__((naked, used)) void h_receive(void)   { __asm__("b.w receive_c"); }
__attribute__((naked, used)) void h_main_menu(void) { __asm__("b.w main_menu_c"); }
/* cor padrao do texto dos widgets: branco (r1 = -1), depois Color(int) original */
__attribute__((naked, used)) void h_white(void) { __asm__("mvn r1, #0\n movw r12, #:lower16:(0x2a8a6d - 0x3be000)\n movt r12, #:upper16:(0x2a8a6d - 0x3be000)\n push {r0, r1}\n ldr r1, 1f\n0: add r1, pc\n add r12, r1\n pop {r0, r1}\n bx r12\n .balign 4\n1: .word anchor - (0b + 4)"); }
#endif

#define HOST_TEST
#include "hook.c"
u32 STATE; u8 SND[512]; int saves, refreshed, live; char fwd[64]; static char last[1024], act[16][24]; static int nb;
void menu_ctor(void*o,void*t,void*v,void*p){ Vec*x=v; nb=0; sprintf(last,"[%s]",*(char**)t); for(Button*b=x->b;b!=x->e;b++){ strcat(last," | "); strcat(last,b->separator?"--":(char*)b->label); strcpy(act[nb++],(char*)b->action);} assert(nb<=9); }
void build_menu(void*p,void*t,const void*s,void*m){ const MenuSpec*x=s; printf("main:"); for(;x->id!=-1;x++) printf(" %d(%s,%s)",x->id,x->label?x->label:"",x->event?x->event:""); puts(""); }
static void tap(const char*e){ char b[32]; strcpy(b,e); void*s=b; fwd[0]=0; receive_c(0,0,&s); if(!strcmp(fwd,EV_VOL)) std_ui_c(0,0,4); else sprintf(last,"-> %s",fwd); }
int writable = 1;
int main(){ int off[]={216,244,224,232};
 for(int i=0;i<4;i++) *(u32*)(SND+off[i])=255;
 MenuSpec m[]={{25},{26},{31},{-2},{0},{1},{14},{-2},{-3,"028","MENU_RETURN_MENU_EVENT"},{-3,"029","EXIT_GAME_MENU_EVENT"},{-1}}; main_menu_c(0,0,m,0);
 tap(EV_VOL); puts(last); tap("VOLM0"); puts(last);
 for(int c=0;c<4;c++) for(int l=0;l<7;l++){ char e[8]; sprintf(e,"VOLM%d",c); tap(e); assert(!strcmp(act[l],(sprintf(e,"VOLS%d%d",c,l),e))); int s=saves; tap(e); assert(saves==s+1); for(int k=0;k<4;k++) assert(*(u32*)(SND+off[k])==(k==c?LV[l]:k<c?0:255)); assert(!strncmp(last,"[Volume]",8)); assert(STATE==0);}
 puts(last); tap("VOLM2"); puts(last); tap("VOLB"); puts(last); tap("VOLX"); puts(last); tap("SYSCOM_SAVE"); puts(last); int s=saves; std_ui_c(0,0,0); assert(s==saves); assert(live==0); puts("OK"); }

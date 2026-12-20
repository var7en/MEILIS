#include <jni.h>
#include <time.h>
#include <string.h>
#undef PAGE_SIZE
#include "ramfb.c"
uint64_t timer_ticks(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000000ull+t.tv_nsec/1000;}
uint32_t timer_frequency(void){return 1000000;}
uint32_t elapsed_seconds(uint64_t t,uint32_t f){return t/f;}
#define JNI(n) Java_org_meilis_preview_Main_##n
static bool initialized,dirty;
static uint32_t local_photo[24000];
static bool restore(unsigned char *d,unsigned w,unsigned h){
    unsigned count=w*h;
    unsigned seen=0;
    for(int i=0;i<count;i++){
        unsigned k=d[i];if(!k)continue;
        if(k>16||seen&(1<<k))return false;
        seen|=1<<k;
    }
    if((seen&132)!=132)return false;
    for(int i=0;i<2;i++){
        unsigned char *m=d+count+6*i;
        if(m[5]||(*m&&!(seen&(1<<(8+i)))))return false;
        for(int j=0;m[j];j++){
            if(!strchr("13456ABCDEFG",m[j])||seen&(1<<item(m[j])))return false;
            seen|=1<<item(m[j]);
        }
    }
    for(int i=0;i<4;i++)if(d[count+12+i]>100||!d[count+16+i]||!strchr("01234567ABCDEFG",d[count+16+i]))return false;
    columns=w;rows_count=h;moving=CELLS;
    memcpy(slots,d,CELLS);memcpy(members,d+CELLS,12);memcpy(effects,d+CELLS+12,4);memcpy(quick,d+CELLS+16,4);
    dark=d[CELLS+20]&1;automatic=d[CELLS+20]&2;outline=d[CELLS+20]&4;wall_on=d[CELLS+20]&8;
    notices[0]=d[CELLS+21]&127;notices[1]=d[CELLS+22]&127;nav=d[CELLS+23]%3;
    return true;
}
static bool restore_controls(const unsigned char *d){
    if(d[0]>2||d[1]>3||d[2]>100||d[9]!=1)return false;
    unsigned seen=0;
    for(unsigned i=3;i<9;i++){
        unsigned id=d[i];if(id>8||(id&&(seen&(1u<<id))))return false;
        seen|=1u<<id;
    }
    return true;
}
JNIEXPORT void JNICALL JNI(init)(JNIEnv *e,jclass c,jlong sec,jbyteArray state){
    dirty=true;
    if(initialized)return;
    width=480;height=800;portrait=pointer_active=true;mobile_time=sec;
    int size=state?(*e)->GetArrayLength(e,state):0;
    if(size>=380&&size<=1984){
        unsigned char d[1984];(*e)->GetByteArrayRegion(e,state,0,size,(jbyte*)d);
        unsigned w=d[size-2],h=d[size-1],count=w*h;
        bool extended=count+384==(unsigned)size;
        if(w&&h&&w<=40&&h<=40&&count>=16&&(count+364==(unsigned)size||count+374==(unsigned)size||extended)&&
           (!extended||restore_controls(d+count+372))&&restore(d,w,h)){
            if(valid_puzzle(d+count+24))memcpy(progress,d+count+24,336);
            if(count+374==(unsigned)size||extended)memcpy(progress+336,d+count+362,10);
            if(extended){
                ui_style=d[count+372];material=d[count+373];material_strength=d[count+374];
                memcpy(system_tiles,d+count+375,6);
            }
            for(int i=0;i<2;i++){
                unsigned v=d[count+360+i];
                if(v<64&&(v&3)<3&&(v&12)<12)game_mode[i]=v;
            }
        }
    }
    civil_init();initialized=true;
}
JNIEXPORT jbyteArray JNICALL JNI(snapshot)(JNIEnv *e,jclass c){
    unsigned char d[1984];d[CELLS+382]=COLS;d[CELLS+383]=ROWS;
    d[CELLS+372]=ui_style;d[CELLS+373]=material;d[CELLS+374]=material_strength;
    memcpy(d+CELLS+375,system_tiles,6);d[CELLS+381]=1;
    memcpy(d+CELLS+362,progress+336,10);
    memcpy(d+CELLS+24,progress,336);memcpy(d+CELLS+360,game_mode,2);
    memcpy(d,slots,CELLS);memcpy(d+CELLS,members,12);memcpy(d+CELLS+12,effects,4);memcpy(d+CELLS+16,quick,4);
    d[CELLS+20]=dark+2*automatic+4*outline+8*wall_on;d[CELLS+21]=notices[0];d[CELLS+22]=notices[1];d[CELLS+23]=nav;
    jbyteArray a=(*e)->NewByteArray(e,CELLS+384);(*e)->SetByteArrayRegion(e,a,0,CELLS+384,(jbyte*)d);return a;
}
JNIEXPORT void JNICALL JNI(photo)(JNIEnv *e,jclass c,jintArray art,jboolean on){
    if((*e)->GetArrayLength(e,art)!=24000)return;
    (*e)->GetIntArrayRegion(e,art,0,24000,(jint*)local_photo);
    wallpaper=local_photo;if(on)wall_on=true;dirty=true;
}
JNIEXPORT void JNICALL JNI(sun)(JNIEnv *e,jclass c,jint mode,jboolean activate){
    solar=mode;if(activate)automatic=true;if(automatic)dark=night();dirty=true;
}
JNIEXPORT jint JNICALL JNI(frame)(JNIEnv *e,jclass c,jlong sec,jintArray out){
    mobile_time=sec;
    bool changed=tick_clock();
    for(int i=0;i<3;i++)changed|=tick_game();
    entry_sync();
    if(dirty||changed){
        dirty=false;rectangle((struct box){0,0,480,800},BACKGROUND);
        nav_draw();
        if(view!=OVERVIEW){text(24,39,"<  На главный экран",1,INK);text(360,39,"Закрыть",1,INK);}
        if(view==OVERVIEW)phone_home();
        else if(view==DIAGNOSTICS)phone_settings(true,0,0);
        else if(view==STORE)draw_store();
        else if(view==CHESS||view==CHECKERS)game_ui(true,0,0);
        else if(view==SOKOBAN||view==SUDOKU)puzzle_ui(true,0,0);
        else if(view>=CALC)draw_tool();
        else{
            text(28,132,titles[view],3,INK);
            setting(180,view==FILES?"Файлы, фото и камера":"Возможности устройства");
            if(view==LAUNCHER)text(28,310,"Тесты ядра выполняются только в QEMU.",0,INK);
        }
        if(pane)panel_draw();
        if(ringing)draw_ring();
        for(int i=0;i<480*800;i++)pixels[i]|=0xff000000;
        (*e)->SetIntArrayRegion(e,out,0,480*800,(jint*)pixels);
        return 1;
    }return 0;
}
static int coord(int x,int limit){return (x*POINTER_RANGE+limit-1)/limit;}
JNIEXPORT void JNICALL JNI(tap)(JNIEnv *e,jclass c,jint a,jint b,jint x,jint y){
    struct pointer_tap t={coord(x,479),coord(y,799),coord(a,479),coord(b,799)};
    pointer_action(&t,0);entry_sync();dirty=true;
}
JNIEXPORT jint JNICALL JNI(mail)(JNIEnv *e,jclass c){
    int id=pixels[384000]&255;pixels[384000]=0;return id;
}
JNIEXPORT jstring JNICALL JNI(value)(JNIEnv *e,jclass c,jint id){
    return (*e)->NewStringUTF(e,id==0?dial:id==1?draft:note);
}
JNIEXPORT jlong JNICALL JNI(at)(JNIEnv *e,jclass c,jint id){
    return id==0?alarm_min[0]:day*1440ull+alarm_min[1];
}
JNIEXPORT jboolean JNICALL JNI(back)(JNIEnv *e,jclass c){
    dirty=true;
    if(ringing)ringing=0;
    else if(pane)panel_back();
    else if(section&&view==DIAGNOSTICS)section=0;
    else if(view!=OVERVIEW)phone_back();
    else if(editing)editing=false;
    else return JNI_FALSE;
    entry_sync();return JNI_TRUE;
}

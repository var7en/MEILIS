#include <stdbool.h>
#include <assert.h>
#include "rules.h"
static struct board pos;
static bool ck;
void start(int mode){ck=mode>0;setup_board(&pos,ck);pos.free=mode==2;}
int can(int a,int b){return legal(&pos,ck,a,b);}
void forward(int a,int b,int p){assert(can(a,b));play(&pos,ck,a,b,p);}
int done(void){if(pos.chain>=0){if(!pos.free)return 0;finish_turn(&pos,ck);}return 1;}
int get_piece(int i){return pos.sq[i];}

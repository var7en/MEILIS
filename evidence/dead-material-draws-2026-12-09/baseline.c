#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "rules.h"
int main(int argc,char **argv){
    assert(argc==2);int kind=atoi(argv[1]);struct board b;
    setup_board(&b,false);memset(b.sq,0,sizeof b.sq);
    b.sq[60]=KING;b.sq[4]=-KING;
    if(kind==1)b.sq[58]=BISHOP;
    if(kind==2)b.sq[57]=KNIGHT;
    if(kind==3){b.sq[58]=BISHOP;b.sq[5]=-BISHOP;}
    assert(legal_chess(&b,60,59));play(&b,false,60,59,QUEEN);
    fprintf(stderr,"class=%d actual_end=%d expected_dead_material=3\n",kind,b.end);
    assert(b.end==3);
    return 0;
}

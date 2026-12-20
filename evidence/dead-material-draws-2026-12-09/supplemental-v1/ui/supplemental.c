#define main original_main
#include "test_dead_material.c"
#undef main
int main(void){
    unsigned cases=0;
    for(int p=-128;p<=127;p++)for(int side=-1;side<=1;side+=2){
        struct board b=empty_board();b.side=side;b.sq[20]=(signed char)p;
        expect_material(&b,p==0||p==BISHOP||p==-BISHOP||p==KNIGHT||p==-KNIGHT);cases++;
    }
    struct board b=empty_board();b.sq[20]=BISHOP;b.sq[29]=BISHOP;b.sq[38]=-BISHOP;
    expect_material(&b,true);b.sq[38]=0;b.sq[39]=-BISHOP;expect_material(&b,false);
    b=empty_board();b.sq[58]=BISHOP;b.sq[57]=-BISHOP;
    assert(legal_chess(&b,60,59));play(&b,false,60,59,QUEEN);assert(!b.end);
    b=empty_board();b.sq[58]=BISHOP;b.sq[57]=KNIGHT;
    assert(legal_chess(&b,60,59));play(&b,false,60,59,QUEEN);assert(!b.end);
    printf("PASS supplemental signed-byte values: %u; extra bishops and negative terminal transitions\n",cases);
}

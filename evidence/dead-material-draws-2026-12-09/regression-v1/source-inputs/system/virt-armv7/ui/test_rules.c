#include <stdbool.h>
#include <assert.h>
#include <stdio.h>
#include "rules.h"
static int perft(struct board b,int depth)
{
    if(depth==0)return 1;
    int sum=0;
    for(int i=0;i<64;i++) for(int j=0;j<64;j++)if(legal_chess(&b,i,j)){
        struct board c=b;
        move_chess(&c,i,j,QUEEN);c.side=-c.side;
        sum+=perft(c,depth-1);
    }
    return sum;
}
int main(void){
    struct board b;
    setup_board(&b,false);
    assert(perft(b,4)==197281);
    int mate[][2]={{53,45},{12,28},{54,38},{3,39}};
    for(unsigned i=0;i<4;i++){
        assert(legal_chess(&b,mate[i][0],mate[i][1]));
        play(&b,false,mate[i][0],mate[i][1],QUEEN);
    }
    assert(b.end==-1);
    setup_board(&b,false);b.sq[61]=b.sq[62]=0;
    assert(legal_chess(&b,60,62));
    play(&b,false,60,62,QUEEN);
    assert(b.sq[61]==ROOK&&!b.sq[63]);
    setup_board(&b,false);
    int ep[][2]={{52,36},{8,16},{36,28},{11,27},{28,19}};
    for(unsigned i=0;i<5;i++){
        assert(legal_chess(&b,ep[i][0],ep[i][1]));
        play(&b,false,ep[i][0],ep[i][1],QUEEN);
    }
    assert(!b.sq[27]&&b.sq[19]==PAWN);
    setup_board(&b,true);
    for(int i=0;i<64;i++)b.sq[i]=0;
    b.sq[42]=1;b.sq[35]=b.sq[21]=-1;
    assert(!legal(&b,true,42,33)&&legal(&b,true,42,28));
    play(&b,true,42,28,0);assert(b.chain==28&&b.side==1&&legal(&b,true,28,14));
    play(&b,true,28,14,0);assert(b.end==1);
    puts("PASS 197281 depth-4 chess paths, mate, castle, en passant, compulsory chain in draughts");
}

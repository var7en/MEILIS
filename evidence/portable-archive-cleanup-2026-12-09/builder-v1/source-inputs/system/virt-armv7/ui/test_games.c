#include <stdbool.h>
#include <assert.h>
#include <stdio.h>
#include "rules.h"
#include "bot.h"
#define MEILIS_PUZZLE_TEST
#include "puzzles.h"
static struct action choose(struct board *b,bool ck,int d){
    start_search(b,ck,d,123);
    unsigned loops=0;while(!search_node())assert(++loops<300000);
    assert(nodes->count>0);
    struct action a=nodes->best;
    assert(a.f==64?(ck&&b->free&&b->chain>=0):legal(b,ck,a.f,a.t));
    return a;
}
int main(void){
    struct board b;
    for(int ck=0;ck<2;ck++)for(int hard=0;hard<2;hard++){
        setup_board(&b,ck);
        for(int i=0;i<8&&!b.end;i++){
            struct action a=choose(&b,ck,ck?(hard?6:3):(hard?3:2));
            apply_action(&b,ck,a);
        }
    }
    setup_board(&b,false);
    play(&b,false,53,45,QUEEN);play(&b,false,12,28,QUEEN);play(&b,false,54,38,QUEEN);
    struct action a=choose(&b,false,3);apply_action(&b,false,a);assert(b.end==-1);
    setup_board(&b,true);
    for(int i=0;i<64;i++)b.sq[i]=0;
    b.sq[42]=1;b.sq[35]=b.sq[21]=-1;b.give=true;
    assert(!legal(&b,true,42,33));
    b.free=true;assert(legal(&b,true,42,33));
    play(&b,true,42,28,0);assert(b.chain==28);
    struct board c=b;finish_turn(&c,true);assert(c.side==-1&&c.sq[21]==-1);
    play(&b,true,28,14,0);assert(b.end==-1);
    puts("PASS easy and strong bots, mate, free capture, chain stop and give-away winner");
    for(int i=0;i<12;i++){
        reset_puzzle(false,i);int p=PLAYER;
        for(const char *m=walks[i];*m;m++){assert(push(*m-'0'));assert(valid_puzzle(progress));}
        assert(won(false));while(steps)undo_push();assert(!won(false)&&PLAYER==p);
        for(int k=0;k<64;k++)assert(BOX[k]==(floor_map()[k]=='$'));
        reset_puzzle(true,i);
        int pos=0;while(clues[i][pos]!='0')pos++;
        active_cell=pos;pencil=true;digit(9);assert(notes_at(pos)==256);digit(9);assert(!notes_at(pos));pencil=false;
        for(int k=0;k<81;k++){active_cell=k;digit(10);assert(!conflict(k));}
        assert(won(true)&&valid_puzzle(progress));
        active_cell=pos;digit(GRID[pos%9?pos-1:pos+1]);assert(conflict(pos)&&!won(true));digit(0);
    }
    puts("PASS all 12 warehouse solutions and undo, 12 Sudoku boards, hints, notes and conflicts");
}

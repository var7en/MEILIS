#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>

enum { CHESS,CHECKERS };
static int view=CHESS;
static bool pane,ringing;
static unsigned game_mode[2],writes;
static const char *titles[]={"Chess","Checkers"};
static uint32_t framebuffer[480*800],*pixels=framebuffer;
static const unsigned width=480;
static const uint32_t INK=0;
struct box {unsigned x,y,w,h;};
static void text(unsigned x,unsigned y,const char *s,unsigned scale,uint32_t color){(void)x;(void)y;(void)s;(void)scale;(void)color;}
static void centered(unsigned x,unsigned y,const char *s,unsigned scale,uint32_t color){(void)x;(void)y;(void)s;(void)scale;(void)color;}
static void action_button(unsigned x,unsigned y,unsigned w,const char *s,bool selected){(void)x;(void)y;(void)w;(void)s;(void)selected;}
static void rectangle(struct box b,uint32_t color){(void)b;(void)color;}
static void surface(struct box b,unsigned radius,uint32_t color){(void)b;(void)radius;(void)color;}
static uint32_t mix(uint32_t a,uint32_t b,unsigned alpha){(void)b;(void)alpha;return a;}
static uint64_t timer_ticks(void){return 1;}
static uint64_t timer_frequency(void){return 350;}
static void save_screen_volume(void){writes++;}
#include "games.h"

static unsigned checks;
static struct board other_board,other_history[64];
static struct branch search_snapshot[34];
static int old_level,old_owner;
static unsigned old_visited,old_seed;
static void equal_board(const struct board *actual,struct board expected){
    expected.selected=expected.promote=-1;
    assert(!memcmp(actual,&expected,sizeof expected));checks++;
}
static void start(bool ck,bool rotate){
    end_game(false);end_game(true);view=ck?CHECKERS:CHESS;pane=ringing=false;
    memset(games,0,sizeof games);setup_board(&games[ck],ck);setup_board(&games[!ck],!ck);
    menu_open[ck]=false;player[ck]=0;inverted[ck]=rotate;draft_mode[ck]=2;
    game_mode[0]=2;game_mode[1]=18;writes=0;
    saved_moves[!ck]=7;draft_mode[!ck]=42;player[!ck]=-1;menu_open[!ck]=inverted[!ck]=true;
    memset(history[!ck],0x5a,sizeof history[!ck]);
    memcpy(&other_board,&games[!ck],sizeof other_board);memcpy(other_history,history[!ck],sizeof other_history);
}
static void other_unchanged(bool ck){
    assert(!memcmp(&games[!ck],&other_board,sizeof other_board));
    assert(!memcmp(history[!ck],other_history,sizeof other_history));
    assert(saved_moves[!ck]==7&&draft_mode[!ck]==42&&player[!ck]==-1&&menu_open[!ck]&&inverted[!ck]);
    assert(game_mode[0]==2&&game_mode[1]==18&&!writes);checks++;
}
static void square_click(bool ck,int i){
    if(inverted[ck])i=63-i;
    game_ui(false,24+i%8*54+27,190+i/8*54+27);
}
static void move_click(bool ck,int f,int t){
    assert(legal(&games[ck],ck,f,t));
    square_click(ck,f);assert(games[ck].selected==f);
    square_click(ck,t);other_unchanged(ck);
}
static void undo(void){game_ui(false,100,725);}
static void snapshot_search(void){
    memcpy(search_snapshot,nodes,sizeof nodes);old_level=level;old_owner=search_kind;old_visited=visited;old_seed=seed_state;
}
static void same_search(void){
    assert(search_kind==old_owner);assert(level==old_level&&visited==old_visited&&seed_state==old_seed);
    assert(!memcmp(nodes,search_snapshot,sizeof nodes));checks++;
}
static void paused_search(bool ck){
    start_search(&games[ck],ck,2,12345);
    for(unsigned i=0;i<4;i++)assert(!search_node());
    assert(search_kind==(int)ck&&visited&&level);snapshot_search();
}
static void ownership(bool ck,bool rotate,bool foreign){
    start(ck,rotate);struct board before=games[ck];
    move_click(ck,ck?42:52,ck?33:36);assert(saved_moves[ck]==1);
    paused_search(foreign?!ck:ck);undo();equal_board(&games[ck],before);
    assert(saved_moves[ck]==0);other_unchanged(ck);
    if(foreign)same_search();else assert(search_kind==-1);
    struct board empty=games[ck];snapshot_search();undo();equal_board(&games[ck],empty);same_search();other_unchanged(ck);
}
static const int chess_cycle[4][2]={{62,45},{6,21},{45,62},{21,6}};
static const int checkers_cycle[4][2]={{62,53},{1,10},{53,62},{10,1}};
static void cycle_start(bool ck,bool rotate){
    start(ck,rotate);
    if(ck){memset(games[ck].sq,0,sizeof games[ck].sq);games[ck].sq[62]=2;games[ck].sq[1]=-2;}
}
static void cycle_move(bool ck,unsigned i){
    const int (*moves)[2]=ck?checkers_cycle:chess_cycle;
    move_click(ck,moves[i%4][0],moves[i%4][1]);
    assert(!games[ck].end&&games[ck].turn==(int)i+1);
}
static void capacity(bool ck,bool rotate){
    struct board before[129];cycle_start(ck,rotate);
    for(unsigned i=0;i<129;i++){
        before[i]=games[ck];cycle_move(ck,i);
        assert(saved_moves[ck]==(i<64?i+1:64));
        unsigned first=i<64?0:i-63;
        for(unsigned j=0;j<saved_moves[ck];j++){
            struct board expected=before[first+j];
            expected.selected=(ck?checkers_cycle:chess_cycle)[(first+j)%4][0];
            assert(!memcmp(&history[ck][j],&expected,sizeof expected));checks++;
        }
    }
    for(unsigned i=129;i>65;i--){undo();equal_board(&games[ck],before[i-1]);assert(saved_moves[ck]==i-66);other_unchanged(ck);}
    struct board oldest=games[ck];undo();equal_board(&games[ck],oldest);assert(!saved_moves[ck]);other_unchanged(ck);
}
static void branching(bool ck,bool rotate){
    struct board before[80];cycle_start(ck,rotate);
    for(unsigned i=0;i<80;i++){before[i]=games[ck];cycle_move(ck,i);}
    for(unsigned i=80;i>73;i--){undo();equal_board(&games[ck],before[i-1]);}
    assert(saved_moves[ck]==57);struct board branch=games[ck];
    int from=-1,to=-1;const int *old=(ck?checkers_cycle:chess_cycle)[73%4];
    for(int f=0;f<64&&from<0;f++)for(int t=0;t<64;t++)if((f!=old[0]||t!=old[1])&&legal(&games[ck],ck,f,t)){from=f;to=t;break;}
    assert(from>=0);move_click(ck,from,to);assert(saved_moves[ck]==58);
    undo();equal_board(&games[ck],branch);assert(saved_moves[ck]==57);
    for(unsigned i=73;i>16;i--){undo();equal_board(&games[ck],before[i-1]);assert(saved_moves[ck]==i-17);}
    assert(!saved_moves[ck]);other_unchanged(ck);
}
static void chains(bool rotate,bool free,bool give){
    start(true,rotate);struct board *b=&games[1];memset(b->sq,0,sizeof b->sq);
    b->sq[42]=1;b->sq[35]=b->sq[21]=-1;b->free=free;b->give=give;
    struct board before=*b;move_click(true,42,28);
    assert(saved_moves[1]==1&&b->chain==28&&b->taken[35]&&b->side==1&&b->turn==0);
    if(free){game_ui(false,100,650);assert(b->side==-1&&b->turn==1&&b->sq[21]==-1);}
    else{
        struct board mid=*b;game_ui(false,100,650);assert(!memcmp(b,&mid,sizeof mid));
        square_click(true,14);assert(b->side==-1&&b->turn==1&&!b->sq[21]);
    }
    assert(saved_moves[1]==1&&b->chain==-1);for(int i=0;i<64;i++)assert(!b->taken[i]);
    undo();equal_board(b,before);assert(!saved_moves[1]);other_unchanged(true);
}
static void promotion_at_capacity(bool rotate){
    cycle_start(false,rotate);
    for(unsigned i=0;i<64;i++)cycle_move(false,i);
    struct board *b=&games[0];memset(b->sq,0,sizeof b->sq);b->sq[60]=KING;b->sq[7]=-KING;b->sq[8]=PAWN;b->side=1;
    struct board before=*b,retained=history[0][1];
    move_click(false,8,0);assert(saved_moves[0]==64&&b->promote==0);
    undo();equal_board(b,before);assert(saved_moves[0]==63);
    assert(!memcmp(&history[0][0],&retained,sizeof retained));other_unchanged(false);
}
static void bot_round(bool ck){
    start(ck,false);player[ck]=1;struct board before=games[ck];
    move_click(ck,ck?42:52,ck?33:36);assert(computers_turn(ck)&&saved_moves[ck]==1);
    unsigned ticks=0;while(!tick_game())assert(++ticks<300000);
    while(games[ck].side==-1&&!games[ck].end){ticks=0;while(!tick_game())assert(++ticks<300000);}
    assert(games[ck].turn==2&&saved_moves[ck]==1);undo();equal_board(&games[ck],before);
    assert(saved_moves[ck]==0&&!computers_turn(ck)&&search_kind==-1);other_unchanged(ck);
}
int main(int argc,char **argv){
    if(argc==2){
        assert(strlen(argv[1])==1&&argv[1][0]>='0'&&argv[1][0]<='3');
        int n=argv[1][0]-'0';ownership(n&1,n&2,true);
    }else{
        assert(argc==1);
        for(int ck=0;ck<2;ck++)for(int rotate=0;rotate<2;rotate++){
            ownership(ck,rotate,true);ownership(ck,rotate,false);
            capacity(ck,rotate);branching(ck,rotate);
        }
        for(int rotate=0;rotate<2;rotate++){
            for(int free=0;free<2;free++)for(int give=0;give<2;give++)chains(rotate,free,give);
            promotion_at_capacity(rotate);
        }
        bot_round(false);bot_round(true);
    }
    end_game(false);end_game(true);
    printf("PASS game history and search ownership: %u grouped checks\n",checks);
    return 0;
}

#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include "guest_support.h"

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

#ifndef CLEANUP_CASE
#define CLEANUP_CASE 0
#endif
static unsigned checks;
static void expect_zero(const void *p,unsigned size){
    const unsigned char *bytes=p;
    for(unsigned i=0;i<size;i++)assert(bytes[i]==0);
    checks++;
}
static void pattern(void *p,unsigned size,unsigned seed){
    unsigned char *bytes=p;
    for(unsigned i=0;i<size;i++)bytes[i]=(unsigned char)(1+(i+seed)%255);
}
static void populate(unsigned seed,int owner){
    pattern(games,sizeof games,seed);pattern(history,sizeof history,seed+11);
    pattern(nodes,sizeof nodes,seed+29);
    for(unsigned ck=0;ck<2;ck++){
        saved_moves[ck]=(seed+ck)%65;draft_mode[ck]=seed+ck+13;
        inverted[ck]=menu_open[ck]=true;player[ck]=ck?-1:1;
        game_mode[ck]=seed+ck+7;
    }
    search_kind=owner;level=17;visited=12345+seed;seed_state=891+seed;
    view=seed%2;pane=true;ringing=true;resetting=true;writes=0;
    framebuffer[0]=0x12345678;framebuffer[480*800-1]=0x76543210;
}
static struct board other_board,other_history[64];
static struct branch old_nodes[34];
static void close_case(unsigned which){
    for(unsigned ck=0;ck<2;ck++)for(int owner=-1;owner<=1;owner++){
        populate(19,owner);unsigned other=1-ck;
        memcpy(&other_board,&games[other],sizeof other_board);
        memcpy(other_history,history[other],sizeof other_history);
        memcpy(old_nodes,nodes,sizeof old_nodes);
        unsigned old_saved=saved_moves[other],old_draft=draft_mode[other];
        unsigned modes[2]={game_mode[0],game_mode[1]},old_seed=seed_state,old_visited=visited;
        int old_player=player[other],old_view=view;
        end_game(ck);
        if(which==1)expect_zero(&games[ck],sizeof games[ck]);
        if(which==2)expect_zero(history[ck],sizeof history[ck]);
        if(which==3){assert(!saved_moves[ck]&&!draft_mode[ck]&&!player[ck]&&!inverted[ck]&&!menu_open[ck]);checks++;}
        if(which==4&&(owner<0||owner==(int)ck)){
            expect_zero(nodes,sizeof nodes);assert(search_kind==-1&&!level&&!visited&&!seed_state);checks++;
        }
        if(which==5&&owner==(int)other){
            assert(search_kind==owner&&level==17&&visited==old_visited&&seed_state==old_seed);
            assert(!memcmp(nodes,old_nodes,sizeof nodes));checks++;
        }
        assert(!memcmp(&games[other],&other_board,sizeof other_board));
        assert(!memcmp(history[other],other_history,sizeof other_history));
        assert(saved_moves[other]==old_saved&&draft_mode[other]==old_draft);
        assert(player[other]==old_player&&inverted[other]&&menu_open[other]);
        assert(game_mode[0]==modes[0]&&game_mode[1]==modes[1]);
        assert(view==old_view&&pane&&ringing&&resetting&&!writes);
        assert(framebuffer[0]==0x12345678&&framebuffer[480*800-1]==0x76543210);checks++;
    }
}
static void repeated_close(void){
    for(unsigned ck=0;ck<2;ck++){
        populate(33,ck);end_game(ck);expect_zero(&games[ck],sizeof games[ck]);
        expect_zero(history[ck],sizeof history[ck]);expect_zero(nodes,sizeof nodes);
        end_game(ck);expect_zero(&games[ck],sizeof games[ck]);expect_zero(history[ck],sizeof history[ck]);expect_zero(nodes,sizeof nodes);
        assert(!saved_moves[ck]&&!draft_mode[ck]&&!player[ck]&&!inverted[ck]&&!menu_open[ck]);
        assert(search_kind==-1&&!level&&!visited&&!seed_state&&!writes);checks++;
    }
}
static void new_game(void){
    for(unsigned ck=0;ck<2;ck++){
        populate(41,ck);game_mode[ck]=2;end_game(ck);view=ck;pane=ringing=false;
        game_ui(true,0,0);assert(menu_open[ck]&&draft_mode[ck]==2&&game_mode[ck]==2);
        game_menu(ck,false,240,666);
        struct board expected;memset(&expected,0,sizeof expected);setup_board(&expected,ck);
        assert(!memcmp(&games[ck],&expected,sizeof expected));
        expect_zero(history[ck],sizeof history[ck]);expect_zero(nodes,sizeof nodes);
        assert(!saved_moves[ck]&&!player[ck]&&!menu_open[ck]&&!inverted[ck]);
        assert(game_mode[ck]==2&&writes==1&&search_kind==-1);checks++;
        if(ck){assert(legal(&games[ck],true,40,33));play(&games[ck],true,40,33,QUEEN);}
        else{assert(legal(&games[ck],false,52,36));play(&games[ck],false,52,36,QUEEN);}
        assert(games[ck].turn==1&&!games[ck].end);checks++;
    }
}
static void byte_matrix(void){
    for(unsigned seed=0;seed<256;seed++)for(unsigned ck=0;ck<2;ck++)for(int owner=-1;owner<=1;owner++){
        populate(seed,owner);memcpy(&other_board,&games[1-ck],sizeof other_board);
        memcpy(other_history,history[1-ck],sizeof other_history);memcpy(old_nodes,nodes,sizeof old_nodes);
        unsigned mode=game_mode[ck];end_game(ck);
        expect_zero(&games[ck],sizeof games[ck]);expect_zero(history[ck],sizeof history[ck]);
        assert(!saved_moves[ck]&&!draft_mode[ck]&&!player[ck]&&!menu_open[ck]&&!inverted[ck]);
        assert(game_mode[ck]==mode&&!writes);
        assert(!memcmp(&games[1-ck],&other_board,sizeof other_board)&&!memcmp(history[1-ck],other_history,sizeof other_history));
        if(owner<0||owner==(int)ck){expect_zero(nodes,sizeof nodes);assert(search_kind==-1&&!level&&!visited&&!seed_state);}
        else{assert(search_kind==owner&&level==17&&visited==12345+seed&&seed_state==891+seed);assert(!memcmp(nodes,old_nodes,sizeof nodes));}
        checks++;
    }
}
int run_test(void){
    for(unsigned i=1;i<=5;i++)if(!CLEANUP_CASE||CLEANUP_CASE==(int)i)close_case(i);
    if(!CLEANUP_CASE||CLEANUP_CASE==6)repeated_close();
    if(!CLEANUP_CASE||CLEANUP_CASE==7)new_game();
    if(!CLEANUP_CASE||CLEANUP_CASE==8)byte_matrix();
    assert(checks>5000);puts("GAME CLEANUP ARM full-byte/ownership/lifecycle PASS");
    return 0;
}

void guest_main(void){guest_exit((unsigned)run_test());}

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

#ifndef SPECIAL_CASE
#define SPECIAL_CASE 0
#endif
static unsigned checks;
static int square(int white,int side){return side>0?white:white^56;}
static struct board empty_board(void){
    struct board b;memset(&b,0,sizeof b);setup_board(&b,false);
    memset(b.sq,0,sizeof b.sq);return b;
}
static struct board mirrored(struct board b,int side){
    if(side>0)return b;
    struct board c=b;
    for(int i=0;i<64;i++){
        c.sq[i^56]=-b.sq[i];c.moved[i^56]=b.moved[i];c.taken[i^56]=b.taken[i];
    }
    c.side=-b.side;
    if(c.pass>=0)c.pass^=56;
    return c;
}
static void probe(struct board *b,int f,int t,bool allowed){
    struct board old;memcpy(&old,b,sizeof old);
    assert(legal_chess(b,f,t)==allowed);
    assert(!memcmp(&old,b,sizeof old));checks++;
}
static struct board castle_board(void){
    struct board b=empty_board();b.sq[60]=KING;b.sq[0]=-KING;
    b.sq[56]=b.sq[63]=ROOK;return b;
}
static void castles(void){
    for(int side=-1;side<=1;side+=2)for(int direction=-1;direction<=1;direction+=2){
        int target=60+2*direction,rook=direction>0?63:56;
        struct board b=mirrored(castle_board(),side);
        probe(&b,square(60,side),square(target,side),true);
        struct board before=b;play(&b,false,square(60,side),square(target,side),QUEEN);
        assert(b.sq[square(target,side)]==side*KING&&b.sq[square(60,side)]==0);
        assert(b.sq[square(target-direction,side)]==side*ROOK&&b.sq[square(rook,side)]==0);
        assert(b.moved[square(60,side)]&&b.moved[square(target,side)]);
        assert(b.moved[square(rook,side)]&&b.moved[square(target-direction,side)]);
        assert(b.side==-side&&b.turn==1&&b.pass==-1);checks++;
        for(int variant=0;variant<4;variant++){
            b=before;
            if(variant==0)b.moved[square(60,side)]=1;
            if(variant==1)b.moved[square(rook,side)]=1;
            if(variant==2)b.sq[square(rook,side)]=0;
            if(variant==3)b.sq[square(rook,side)]=-side*ROOK;
            probe(&b,square(60,side),square(target,side),false);
        }
        for(int block=60+direction;block!=rook;block+=direction){
            b=before;b.sq[square(block,side)]=side*KNIGHT;
            probe(&b,square(60,side),square(target,side),false);
        }
        for(int attacked=60;attacked!=target+direction;attacked+=direction){
            b=before;b.sq[square(attacked-56,side)]=-side*ROOK;
            probe(&b,square(60,side),square(target,side),false);
        }
        if(direction<0){
            b=before;b.sq[square(1,side)]=-side*ROOK;
            probe(&b,square(60,side),square(target,side),true);
        }
    }
}
static struct board ep_board(void){
    struct board b=empty_board();b.sq[60]=KING;b.sq[0]=-KING;
    b.sq[28]=PAWN;b.sq[27]=-PAWN;b.pass=19;return b;
}
static void en_passant(void){
    for(int side=-1;side<=1;side+=2){
        struct board b=mirrored(ep_board(),side);
        probe(&b,square(28,side),square(19,side),true);
        play(&b,false,square(28,side),square(19,side),QUEEN);
        assert(b.sq[square(19,side)]==side*PAWN&&!b.sq[square(28,side)]&&!b.sq[square(27,side)]);
        assert(b.side==-side&&b.turn==1&&b.pass==-1);checks++;
        b=mirrored(ep_board(),side);b.sq[square(4,side)]=-side*ROOK;
        probe(&b,square(28,side),square(19,side),false);
        struct board horizontal=empty_board();horizontal.sq[31]=KING;horizontal.sq[0]=-KING;
        horizontal.sq[30]=PAWN;horizontal.sq[29]=-PAWN;horizontal.sq[24]=-ROOK;horizontal.pass=21;
        b=mirrored(horizontal,side);probe(&b,square(30,side),square(21,side),false);
        struct board evasion=ep_board();evasion.sq[60]=0;evasion.sq[36]=KING;
        b=mirrored(evasion,side);assert(check(&b,side));
        probe(&b,square(28,side),square(19,side),true);
        play(&b,false,square(28,side),square(19,side),QUEEN);assert(!check(&b,side));checks++;
        b=mirrored(ep_board(),side);
        probe(&b,square(60,side),square(61,side),true);
        play(&b,false,square(60,side),square(61,side),QUEEN);assert(b.pass==-1);
        probe(&b,square(0,side),square(1,side),true);
        play(&b,false,square(0,side),square(1,side),QUEEN);
        probe(&b,square(28,side),square(19,side),false);
        struct board start=empty_board();start.sq[60]=KING;start.sq[0]=-KING;
        start.sq[52]=PAWN;start.sq[35]=-PAWN;
        b=mirrored(start,side);probe(&b,square(52,side),square(36,side),true);
        play(&b,false,square(52,side),square(36,side),QUEEN);
        assert(b.pass==square(44,side));probe(&b,square(35,side),square(44,side),true);
        play(&b,false,square(35,side),square(44,side),QUEEN);
        assert(!b.sq[square(36,side)]&&b.sq[square(44,side)]==-side*PAWN&&b.pass==-1);checks++;
    }
}
static struct board promotion_board(void){
    struct board b=empty_board();b.sq[60]=KING;b.sq[7]=-KING;
    b.sq[8]=PAWN;b.sq[1]=-ROOK;return b;
}
static void promotions_direct(void){
    for(int side=-1;side<=1;side+=2)for(int capture=0;capture<2;capture++)for(int p=KNIGHT;p<=QUEEN;p++){
        struct board b=mirrored(promotion_board(),side);
        probe(&b,square(8,side),square(capture,side),true);
        play(&b,false,square(8,side),square(capture,side),p);
        assert(b.sq[square(capture,side)]==side*p&&!b.sq[square(8,side)]);
        assert(b.moved[square(8,side)]&&b.moved[square(capture,side)]);
        assert(b.side==-side&&b.turn==1&&b.promote==-1&&b.selected==-1&&b.pass==-1);checks++;
    }
}
static struct board other_board,other_history[64];
static void controller_start(struct board b,bool rotate){
    end_game(false);end_game(true);view=CHESS;pane=ringing=false;
    memcpy(&games[0],&b,sizeof b);menu_open[0]=false;player[0]=0;inverted[0]=rotate;
    game_mode[0]=2;game_mode[1]=42;writes=0;
    memset(&games[1],0x5a,sizeof games[1]);memset(history[1],0xa5,sizeof history[1]);
    memcpy(&other_board,&games[1],sizeof other_board);memcpy(other_history,history[1],sizeof other_history);
    saved_moves[1]=7;player[1]=-1;menu_open[1]=inverted[1]=true;draft_mode[1]=13;
}
static void click_square(int i){
    if(inverted[0])i=63-i;
    game_ui(false,24+(i%8)*54+27,190+(i/8)*54+27);
}
static void other_unchanged(void){
    assert(!memcmp(&games[1],&other_board,sizeof other_board));
    assert(!memcmp(history[1],other_history,sizeof other_history));
    assert(saved_moves[1]==7&&player[1]==-1&&menu_open[1]&&inverted[1]&&draft_mode[1]==13);
    assert(game_mode[0]==2&&game_mode[1]==42&&!writes);checks++;
}
static void undo_to(struct board expected){
    game_ui(false,100,725);expected.selected=expected.promote=-1;
    assert(!memcmp(&games[0],&expected,sizeof expected));
    assert(saved_moves[0]==0&&search_kind==-1);other_unchanged();checks++;
}
static void controller(void){
    const int expected_promotions[]={QUEEN,ROOK,BISHOP,KNIGHT};
    for(int side=-1;side<=1;side+=2)for(int rotate=0;rotate<2;rotate++){
        for(int direction=-1;direction<=1;direction+=2){
            struct board original=mirrored(castle_board(),side),expected=original;
            controller_start(original,rotate);click_square(square(60,side));click_square(square(60+2*direction,side));
            play(&expected,false,square(60,side),square(60+2*direction,side),QUEEN);
            assert(!memcmp(&games[0],&expected,sizeof expected)&&saved_moves[0]==1);
            other_unchanged();undo_to(original);checks++;
        }
        struct board original=mirrored(ep_board(),side),expected=original;
        controller_start(original,rotate);click_square(square(28,side));click_square(square(19,side));
        play(&expected,false,square(28,side),square(19,side),QUEEN);
        assert(!memcmp(&games[0],&expected,sizeof expected)&&saved_moves[0]==1);
        other_unchanged();undo_to(original);checks++;
        for(int capture=0;capture<2;capture++)for(unsigned choice=0;choice<4;choice++){
            original=mirrored(promotion_board(),side);expected=original;
            controller_start(original,rotate);click_square(square(8,side));click_square(square(capture,side));
            expected.selected=square(8,side);expected.promote=square(capture,side);
            assert(!memcmp(&games[0],&expected,sizeof expected)&&saved_moves[0]==1);
            other_unchanged();
            game_ui(false,24+108*choice+52,650);
            play(&expected,false,square(8,side),square(capture,side),expected_promotions[choice]);
            assert(!memcmp(&games[0],&expected,sizeof expected)&&saved_moves[0]==1);
            other_unchanged();undo_to(original);checks++;
        }
        original=mirrored(promotion_board(),side);controller_start(original,rotate);
        click_square(square(8,side));click_square(square(0,side));
        assert(games[0].promote==square(0,side)&&saved_moves[0]==1);
        undo_to(original);checks++;
    }
    controller_start(promotion_board(),false);struct board original=games[0];
    game_ui(false,100,725);assert(!memcmp(&games[0],&original,sizeof original)&&!saved_moves[0]);
    other_unchanged();end_game(false);end_game(true);checks++;
}
int run_test(void){
    if(!SPECIAL_CASE||SPECIAL_CASE==1)castles();
    if(!SPECIAL_CASE||SPECIAL_CASE==2)en_passant();
    if(!SPECIAL_CASE||SPECIAL_CASE==3)promotions_direct();
    if(!SPECIAL_CASE||SPECIAL_CASE==4)controller();
    assert(checks==326);puts("CHESS SPECIAL ARM 326 fixture/probe/controller checks PASS");
    return 0;
}

void guest_main(void){guest_exit((unsigned)run_test());}

#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include "guest_support.h"
static size_t strlen(const char *s){size_t n=0;while(s[n])n++;return n;}
static char *strcpy(char *d,const char *s){char *p=d;while((*p++=*s++)){}return d;}
static int strcmp(const char *a,const char *b){while(*a&&*a==*b){a++;b++;}return (unsigned char)*a-(unsigned char)*b;}


enum { CHESS,CHECKERS };
static int view=CHESS;
static bool pane,ringing;
static unsigned game_mode[2],writes;
static const char *titles[]={"Chess","Checkers"};
static uint32_t framebuffer[480*800],*pixels=framebuffer;
static const unsigned width=480;
static const uint32_t INK=0;
struct box {unsigned x,y,w,h;};
static char status[128];
static void text(unsigned x,unsigned y,const char *s,unsigned scale,uint32_t color){
    (void)x;(void)scale;(void)color;
    if(y==160){assert(strlen(s)<sizeof status);strcpy(status,s);}
}
static void centered(unsigned x,unsigned y,const char *s,unsigned scale,uint32_t color){(void)x;(void)y;(void)s;(void)scale;(void)color;}
static void action_button(unsigned x,unsigned y,unsigned w,const char *s,bool selected){(void)x;(void)y;(void)w;(void)s;(void)selected;}
static void rectangle(struct box b,uint32_t color){(void)b;(void)color;}
static void surface(struct box b,unsigned radius,uint32_t color){(void)b;(void)radius;(void)color;}
static uint32_t mix(uint32_t a,uint32_t b,unsigned alpha){(void)b;(void)alpha;return a;}
static uint64_t timer_ticks(void){static uint64_t ticks;return ++ticks;}
static uint64_t timer_frequency(void){return 350;}
static void save_screen_volume(void){writes++;}
#include "games.h"

static unsigned checks;
static struct board empty_board(void){
    struct board b;memset(&b,0,sizeof b);setup_board(&b,false);
    memset(b.sq,0,sizeof b.sq);b.sq[60]=KING;b.sq[4]=-KING;return b;
}
static void expect_material(struct board *b,bool expected){
    struct board before;memcpy(&before,b,sizeof before);
    assert(dead_material(b)==expected);assert(!memcmp(&before,b,sizeof before));checks++;
}
static bool oracle(const struct board *b){
    unsigned white=0,black=0,minor=0,knight=0,colors=0;
    for(unsigned r=0;r<8;r++)for(unsigned c=0;c<8;c++){
        int p=b->sq[r*8+c];
        switch(p){
        case 0:break;
        case KING:white++;break;
        case -KING:black++;break;
        case KNIGHT:case -KNIGHT:minor++;knight++;break;
        case BISHOP:case -BISHOP:minor++;colors|=1u<<((r+c)&1);break;
        default:return false;
        }
    }
    if(white!=1||black!=1)return false;
    if(minor<2)return true;
    return knight==0&&(colors==1||colors==2);
}
static void material_matrix(void){
    struct board b=empty_board();expect_material(&b,true);
    for(int square=0;square<64;square++)if(square!=4&&square!=60){
        for(int p=-8;p<=8;p++)if(p){
            b=empty_board();b.sq[square]=p;
            expect_material(&b,p==BISHOP||p==-BISHOP||p==KNIGHT||p==-KNIGHT);
        }
    }
    for(int f=0;f<64;f++)if(f!=4&&f!=60)
        for(int t=0;t<64;t++)if(t!=4&&t!=60&&t!=f)
            for(int a=-1;a<=1;a+=2)for(int c=-1;c<=1;c+=2){
                b=empty_board();b.sq[f]=a*BISHOP;b.sq[t]=c*BISHOP;
                expect_material(&b,(f/8+f%8)%2==(t/8+t%8)%2);
                b.sq[t]=c*KNIGHT;expect_material(&b,false);
                b.sq[f]=a*KNIGHT;expect_material(&b,false);
            }
    for(int side=-1;side<=1;side+=2){
        b=empty_board();b.sq[4]=0;expect_material(&b,false);
        b=empty_board();b.sq[60]=0;expect_material(&b,false);
        b=empty_board();b.sq[20]=side*KING;expect_material(&b,false);
        b=empty_board();b.sq[60]=side*KING;b.sq[4]=side*KING;expect_material(&b,false);
    }
    for(int color=0;color<2;color++){
        b=empty_board();
        for(int i=0;i<64;i++)if(!b.sq[i]&&(i/8+i%8)%2==color)b.sq[i]=(i%3?-1:1)*BISHOP;
        expect_material(&b,true);
    }
    uint32_t rng=123456789;
    for(unsigned n=0;n<100000;n++){
        b=empty_board();
        for(unsigned j=0;j<n%12;j++){
            rng=rng*1664525u+1013904223u;unsigned square=(rng>>16)&63;
            rng=rng*1664525u+1013904223u;b.sq[square]=(int)((rng>>16)%17)-8;
        }
        expect_material(&b,oracle(&b));
    }
}
static void terminal_moves(void){
    for(int side=-1;side<=1;side+=2)for(int kind=0;kind<4;kind++){
        struct board b=empty_board();
        if(kind==1)b.sq[58]=BISHOP;
        if(kind==2)b.sq[57]=KNIGHT;
        if(kind==3){b.sq[58]=BISHOP;b.sq[5]=-BISHOP;}
        if(side<0){
            struct board c=b;
            for(int i=0;i<64;i++)b.sq[63-i]=-c.sq[i];
            b.side=-1;
        }
        int f=side>0?60:3,t=side>0?59:4;
        assert(legal_chess(&b,f,t));play(&b,false,f,t,QUEEN);
        assert(b.end==CHESS_DEAD_MATERIAL&&b.side==-side&&b.turn==1);
        assert(b.selected==-1&&b.promote==-1);checks++;
    }
    struct board b=empty_board();b.sq[51]=-ROOK;
    assert(legal_chess(&b,60,51));play(&b,false,60,51,QUEEN);
    assert(b.end==CHESS_DEAD_MATERIAL);
    b=empty_board();b.sq[58]=BISHOP;b.sq[37]=-KNIGHT;
    assert(legal_chess(&b,58,37));play(&b,false,58,37,QUEEN);
    assert(b.end==CHESS_DEAD_MATERIAL);
    for(int p=KNIGHT;p<=QUEEN;p++){
        b=empty_board();b.sq[4]=0;b.sq[7]=-KING;b.sq[8]=PAWN;
        assert(legal_chess(&b,8,0));play(&b,false,8,0,p);
        assert(b.end==(p==KNIGHT||p==BISHOP?CHESS_DEAD_MATERIAL:0));
    }
    b=empty_board();b.sq[57]=b.sq[62]=KNIGHT;
    assert(legal_chess(&b,60,59));play(&b,false,60,59,QUEEN);assert(!b.end);
    b=empty_board();memset(b.sq,0,sizeof b.sq);b.sq[18]=KING;b.sq[17]=QUEEN;b.sq[0]=-KING;
    assert(legal_chess(&b,18,10));play(&b,false,18,10,QUEEN);assert(b.end==CHESS_STALEMATE);
    setup_board(&b,false);int mate[][2]={{53,45},{12,28},{54,38},{3,39}};
    for(unsigned i=0;i<4;i++){assert(legal_chess(&b,mate[i][0],mate[i][1]));play(&b,false,mate[i][0],mate[i][1],QUEEN);}
    assert(b.end==-1);
    for(int give=0;give<2;give++){
        setup_board(&b,true);b.give=give;
        assert(legal(&b,true,40,33));play(&b,true,40,33,0);assert(!b.end);
        memset(b.sq,0,sizeof b.sq);b.sq[42]=1;b.sq[35]=b.sq[21]=-1;b.side=1;
        assert(legal(&b,true,42,28));play(&b,true,42,28,0);assert(b.chain==28&&!b.end);
        assert(legal(&b,true,28,14));play(&b,true,28,14,0);assert(b.end==(give?-1:1));
    }
}
static void bot_draws(void){
    for(int side=-1;side<=1;side+=2)for(int same=0;same<2;same++)
        for(int end=CHESS_STALEMATE;end<=CHESS_DEAD_MATERIAL;end++){
            memset(nodes,0,sizeof nodes);level=1;visited=0;search_kind=0;
            nodes[0].b.side=same?side:-side;nodes[0].score=nodes[0].alpha=-1000000;
            nodes[0].next=1;nodes[0].moves[0]=(struct action){60,59,QUEEN};
            nodes[1].b.side=side;nodes[1].b.end=end;nodes[1].depth=2;
            assert(!search_node());assert(nodes[0].score==0&&nodes[0].alpha==0);checks++;
        }
    struct board b=empty_board();start_search(&b,false,2,123);
    unsigned loops=0;while(!search_node())assert(++loops<10000);
    assert(nodes[0].count>0&&nodes[0].score==0);
    assert(legal_chess(&b,nodes[0].best.f,nodes[0].best.t));
    apply_action(&b,false,nodes[0].best);assert(b.end==CHESS_DEAD_MATERIAL);
}
static void controller(void){
    view=CHESS;games[0]=empty_board();games[0].sq[51]=-ROOK;
    struct board before=games[0];player[0]=0;menu_open[0]=false;saved_moves[0]=0;writes=0;
    game_ui(false,267,595);game_ui(false,213,541);
    assert(games[0].end==CHESS_DEAD_MATERIAL&&saved_moves[0]==1);
    game_ui(true,0,0);assert(!strcmp(status,"Ничья: нет материала"));
    struct board ended=games[0];
    game_ui(false,213,541);game_ui(false,159,487);assert(!memcmp(&ended,&games[0],sizeof ended));
    player[0]=1;assert(!tick_game());assert(!memcmp(&ended,&games[0],sizeof ended));
    game_ui(false,100,728);assert(saved_moves[0]==0&&!memcmp(&before,&games[0],sizeof before));
    games[0].end=CHESS_STALEMATE;game_ui(true,0,0);assert(!strcmp(status,"Пат. Ничья"));
    games[0].end=1;game_ui(true,0,0);assert(!strcmp(status,"Победа белых"));
    games[0].end=-1;game_ui(true,0,0);assert(!strcmp(status,"Победа чёрных"));
    assert(!writes);
}
int run_test(void){
    assert(CHESS_STALEMATE==2&&CHESS_DEAD_MATERIAL==3);
    material_matrix();terminal_moves();bot_draws();controller();
    puts("DEAD MATERIAL ARM predicate/bot/controller PASS");
    return 0;
}

void guest_main(void){guest_exit((unsigned)run_test());}

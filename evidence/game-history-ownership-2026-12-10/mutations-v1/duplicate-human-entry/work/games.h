#include "rules.h"
#include "bot.h"
#include "pieces.h"
static struct board games[2],history[2][64];
static unsigned saved_moves[2],draft_mode[2];
static bool inverted[2],menu_open[2],resetting;
static int player[2];
static const int promotions[]={QUEEN,ROOK,BISHOP,KNIGHT};
static void clear_game_bytes(void *data,unsigned size){
    volatile unsigned char *bytes=data;
    for(unsigned i=0;i<size;i++)bytes[i]=0;
}
static void end_game(bool ck){
    clear_game_bytes(&games[ck],sizeof games[ck]);
    clear_game_bytes(history[ck],sizeof history[ck]);
    saved_moves[ck]=draft_mode[ck]=0;
    player[ck]=0;inverted[ck]=menu_open[ck]=false;
    if(search_kind<0||search_kind==(int)ck){
        clear_game_bytes(nodes,sizeof nodes);
        level=0;visited=seed_state=0;search_kind=-1;
    }
}
static bool computers_turn(bool ck){
    return player[ck]&&games[ck].side&&player[ck]!=games[ck].side&&!games[ck].end;
}
static bool tick_game(void){
    if((view!=CHESS&&view!=CHECKERS)||pane||ringing)return false;
    bool ck=view==CHECKERS;
    struct board *b=&games[ck];
    if(menu_open[ck]||!computers_turn(ck))return false;
    if(search_kind!=(int)ck){
        bool strong=(game_mode[ck]&3)==1;
        int depth=ck?(strong?(b->free?4:6):3):(strong?3:2);
        start_search(b,ck,depth,(unsigned)timer_ticks());
    }
    uint64_t started_at=timer_ticks();
    do{
        if(search_node()){
            if(nodes->count)apply_action(b,ck,nodes->best);
            search_kind=-1;return true;
        }
    }while(timer_ticks()-started_at<timer_frequency()/350);
    return false;
}
static void game_menu(bool ck,bool render,unsigned x,unsigned y)
{
    unsigned opt=draft_mode[ck],opp=opt&3,color=(opt>>2)&3;
    if(render){
        text(24,105,titles[view],3,INK);
        text(24,174,"С кем играем?",2,INK);
        text(24,316,"Ваша сторона",2,INK);
        const char *names[]={"Лёгкий бот","Сильный бот","Вдвоём","Белые","Чёрные","Случайно"};
        for(unsigned i=0;i<3;i++){
            action_button(20+i*148,200,142,names[i],opp==i);
            action_button(20+i*148,342,142,names[3+i],color==i);
        }
        if(ck){
            action_button(20,421,213,"Обычные",!(opt&32));action_button(247,421,213,"Поддавки",opt&32);
        }
        action_button(20,496,440,opt&16?"Подсказки выключены":"Подсказки включены",false);
        centered(240,586,ck?(opt&16?"Можно не брать или прервать серию.":"Взятие и продолжение серии обязательны."):"Все правила ходов действуют и без подсказок.",0,INK);
        if(ck&&(opt&32))centered(240,616,"Цель — остаться без шашек или ходов.",0,INK);
        action_button(24,644,432,games[ck].side?"Начать заново":"Начать партию",true);
        if(games[ck].side)action_button(24,707,432,"Вернуться к партии",false);
        return;
    }
    unsigned choice=x<166?0:x<314?1:2;
    if(y>=200&&y<248)opt=(opt&~3u)|choice;
    if(y>=342&&y<390)opt=(opt&~12u)|(choice<<2);
    if(ck&&y>=421&&y<469)opt=x<240?(opt&~32u):(opt|32);
    if(y>=496&&y<544)opt^=16;
    draft_mode[ck]=opt;
    if(y>=644&&y<692){
        end_game(ck);setup_board(&games[ck],ck);game_mode[ck]=opt;
        int side=color==2?(timer_ticks()&128?1:-1):color?-1:1;
        player[ck]=opp==2?0:side;
        games[ck].give=ck&&(opt&32);games[ck].free=ck&&(opt&16);
        inverted[ck]=side<0;
        save_screen_volume();
    }
    if(y>=707&&games[ck].side)menu_open[ck]=false;
}
static void remember_move(bool ck,struct board *b){
    if(b->chain>=0)return;
    if(saved_moves[ck]==64){
        for(unsigned i=1;i<64;i++)copy_board(&history[ck][i-1],&history[ck][i]);
        saved_moves[ck]--;
    }
    copy_board(&history[ck][saved_moves[ck]++],b);
}
static void game_ui(bool render,unsigned x,unsigned y)
{
    bool draughts=view==CHECKERS;
    struct board *b=&games[draughts];
    if(!b->side&&!menu_open[draughts]){
        menu_open[draughts]=true;draft_mode[draughts]=game_mode[draughts];
    }
    if(menu_open[draughts]){game_menu(draughts,render,x,y);return;}
    bool ai=computers_turn(draughts),hints=!(game_mode[draughts]&16);
    bool rotate=inverted[draughts];
    if(render){
        text(24,108,titles[view],3,INK);
        centered(360,105,!player[draughts]?"Вдвоём":player[draughts]>0?"Вы белые":"Вы чёрные",1,INK);
        const char *msg=b->end==CHESS_DEAD_MATERIAL?"Ничья: нет материала":b->end==CHESS_STALEMATE?"Пат. Ничья":b->end>0?"Победа белых":b->end<0?"Победа чёрных":
            b->promote>=0?"Выберите фигуру снизу":ai?"Бот думает":b->side>0?"Ход белых":"Ход чёрных";
        text(24,160,msg,2,INK);
        if(!b->end&&b->promote<0){
            if(draughts&&hints&&must_capture(b))text(254,158,"Нужно взять шашку",1,INK);
            if(!draughts&&check(b,b->side))text(358,158,"Шах",1,INK);
        }
        for(int i=0;i<64;i++){
            int pos=rotate?63-i:i;
            unsigned cx=24+pos%8*54,cy=190+pos/8*54;
            uint32_t bg=(i/8+i%8)%2?0x929292:0xe8e8e8;
            rectangle((struct box){cx,cy,54,54},bg);
            if(b->last_f==i||b->last_t==i)
                rectangle((struct box){cx+12,cy+50,30,3},0x191919);
            bool move=hints&&!ai&&b->selected>=0&&legal(b,draughts,b->selected,i);
            if(i==b->selected||move){
                rectangle((struct box){cx+1,cy+1,52,52},0);
                rectangle((struct box){cx+4,cy+4,46,46},bg);
            }
            int p=b->sq[i];
            if(!p){if(move)surface((struct box){cx+21,cy+21,12,12},6,0);continue;}
            uint32_t fg=p>0?0xffffff:0, edge=fg^0xffffff;
            if(draughts){
                surface((struct box){cx+6,cy+6,42,42},21,edge);
                surface((struct box){cx+8,cy+8,38,38},19,fg);
                if(magnitude(p)==2)centered(cx+27,cy+34,"Д",1,edge);
            }else{
                for(unsigned j=0;j<48*48;j++){
                    unsigned mask=pieces[magnitude(p)-1][j],a=mask>>4,c=mask&15;
                    uint32_t *px=pixels+(cy+3+j/48)*width+cx+3+j%48;
                    *px=mix(mix(*px,edge,a+(a==15)),fg,c+(c==15));
                }
            }
        }
        if(b->promote>=0){
            const char *const opts[]={"Ферзь","Ладья","Слон","Конь"};
            for(unsigned j=0;j<4;j++)action_button(24+j*108,638,104,opts[j],true);
        }else if(draughts&&b->free&&b->chain>=0&&!ai)action_button(42,638,396,"Закончить серию",true);
        else centered(240,665,b->end?"Откройте меню для новой партии":draughts&&b->give?"Поддавки":ai?"Вы можете отменить ход":"Нажмите фигуру и клетку назначения.",0,INK);
        action_button(24,705,196,"Вернуть ход",false);
        action_button(230,705,226,"Меню партии",false);
        return;
    }
    if(y>=705&&y<753){
        if(x>=230){draft_mode[draughts]=game_mode[draughts];menu_open[draughts]=true;}
        else if(saved_moves[draughts]){
            copy_board(b,&history[draughts][--saved_moves[draughts]]);
            b->selected=b->promote=-1;
            if(search_kind==(int)draughts)search_kind=-1;
        }
        return;
    }
    if(b->end||ai||x<24||x>=456)return;
    if(b->promote>=0){
        if(y>=638&&y<686)play(b,false,b->selected,b->promote,promotions[(x-24)/108]);
        return;
    }
    if(draughts&&b->free&&b->chain>=0&&y>=638&&y<686){finish_turn(b,true);return;}
    if(y<190||y>=622)return;
    int i=(y-190)/54*8+(x-24)/54;
    if(rotate)i=63-i;
    if(b->selected>=0&&legal(b,draughts,b->selected,i)){
        remember_move(draughts,b);remember_move(draughts,b);
        if(!draughts&&magnitude(b->sq[b->selected])==PAWN&&(i/8==0||i/8==7))b->promote=i;
        else play(b,draughts,b->selected,i,QUEEN);
    }else if(b->chain<0)b->selected=b->sq[i]*b->side>0&&i!=b->selected?i:-1;
}

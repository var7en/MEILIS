static void puzzle_commit(bool s){
    if(won(s))completion(s,progress[s],true);
    save_screen_volume();
}
static void warehouse(bool render,unsigned x,unsigned y){
    if(render)for(int i=0;i<64;i++){
        unsigned cx=48+(i%8)*48,cy=170+(i/8)*48;
        char cell=floor_map()[i];bool goal=cell=='.';
        surface((struct box){cx,cy,47,47},6,cell=='#'?mix(BACKGROUND,INK,10):FOCUS);
        if(goal)surface((struct box){cx+17,cy+17,14,14},7,INK);
        if(BOX[i]){
            surface((struct box){cx+4,cy+4,39,39},5,INK);
            if(!goal)surface((struct box){cx+8,cy+8,31,31},4,BACKGROUND);
            centered(cx+23,cy+30,"x",1,goal?BACKGROUND:INK);
        }
        if(i==PLAYER){
            surface((struct box){cx+6,cy+6,35,35},17,INK);
            surface((struct box){cx+14,cy+15,5,5},2,BACKGROUND);
            surface((struct box){cx+27,cy+15,5,5},2,BACKGROUND);
        }
    }
    const char *labels[]={"Вверх","Вправо","Вниз","Влево"};
    for(unsigned i=0;i<4;i++){
        unsigned cx=i==1?304:i==3?48:176,cy=i==0?575:632;
        if(render)action_button(cx,cy,124,labels[i],false);
        else if(x>=cx&&x<cx+124&&y>=cy&&y<cy+48){push(i);return;}
    }
    if(!render&&x>=48&&x<432&&y>=170&&y<554){
        int to=(x-48)/48+(y-170)/48*8;
        for(unsigned i=0;i<4;i++)if(to==PLAYER+delta[i]){push(i);return;}
    }
}
static void sudoku_ui(bool render,unsigned x,unsigned y){
    if(!render&&x>=42&&x<438&&y>=169&&y<565){active_cell=(y-169)/44*9+(x-42)/44;return;}
    if(render){
        rectangle((struct box){40,167,400,400},INK);
        for(unsigned i=0;i<81;i++){
            unsigned cx=42+i%9*44,cy=169+i/9*44;
            bool selected=i==active_cell,fixed=clues[progress[1]][i]!='0';
            uint32_t bg=selected?INK:active_cell<81&&sudoku_group(i,active_cell)?FOCUS:BACKGROUND;
            uint32_t fg=selected?BACKGROUND:INK;
            rectangle((struct box){cx,cy,i%3==2?41:43,i/9%3==2?41:43},bg);
            if(GRID[i]){
                char v[]={(char)('0'+GRID[i]),0};centered(cx+21,cy+30,v,fixed?2:1,fg);
                if(conflict(i))rectangle((struct box){cx+7,cy+35,28,3},fg);
            }else for(unsigned j=0;j<9;j++)if(notes_at(i)&(1u<<j)){
                char v[]={(char)('1'+j),0};centered(cx+7+j%3*13,cy+12+j/3*13,v,0,fg);
            }
        }
    }
    for(unsigned i=0;i<9;i++){
        unsigned left=24+i*48;char label[]={(char)('1'+i),0};
        if(render)action_button(left,576,45,label,false);
        else if(y>=576&&y<624&&x>=left&&x<left+45){digit(i+1);return;}
    }
    if(render){
        action_button(24,633,140,"Заметки",pencil);action_button(170,633,140,"Стереть",false);
        action_button(316,633,140,"Подсказка",false);
    }else if(y>=633&&y<681){
        if(x<167)pencil=!pencil;else digit(x<313?0:10);
    }
}
static void puzzle_ui(bool render,unsigned x,unsigned y){
    bool s=view==SUDOKU;
    if(!progress[2+s])reset_puzzle(s,0);
    unsigned level=progress[s],total=s?SUDOKU_LEVELS:SOKOBAN_LEVELS;
    static unsigned sudoku_page;
    if(render){text(24,106,titles[view],3,INK);number(378,104,level+1,2,INK);text(415,104,s?"/88":"/12",1,INK);}
    if(select_level[s]){
        if(render){
            centered(240,162,"Выберите задачу. Решённые выделены.",1,INK);
            centered(240,649,"Смена уровня сбросит текущие ходы.",0,INK);
            action_button(24,692,432,"Вернуться",false);
        }else if(y>=692)select_level[s]=false;
        unsigned first=s?sudoku_page*12:0;
        if(s){
            if(render){
                action_button(24,177,100,"<",false);action_button(356,177,100,">",false);
                char page_label[8];put_uint(page_label,sudoku_page+1,1);
                centered(240,209,page_label,1,INK);
            }else if(y>=177&&y<225){
                if(x<124&&sudoku_page)sudoku_page--;
                if(x>=356&&(sudoku_page+1)*12<total)sudoku_page++;
                return;
            }
        }
        for(unsigned i=0;i<12&&first+i<total;i++){
            unsigned cx=26+i%4*108,cy=256+(i/4)*138;
            if(render){
                if(!s&&!(i%4))text(28,cy-19,i<4?"Для начала":i<8?"Средние":"Сложнее",1,INK);
                char n[6];put_uint(n,first+i+1,1);action_button(cx,cy,100,n,completion(s,first+i,false));
            }else if(x>=cx&&x<cx+100&&y>=cy&&y<cy+48){
                if(first+i!=level){reset_puzzle(s,first+i);puzzle_commit(s);}select_level[s]=false;return;
            }
        }return;
    }
    bool done=won(s);
    if(render){
        const char *help=done?"Решено!":s?(active_cell<81&&conflict(active_cell)?"Повторы подчёркнуты":"Без повторов в ряду, столбце и квадрате."):"Толкайте ящики на точки. Можно свайпом.";
        centered(240,147,help,done?2:0,INK);
        action_button(24,704,136,"Уровни",false);
        action_button(168,704,138,again?"Сбросить?":"Заново",false);
        if(done||!s)action_button(314,704,142,done?"Дальше":"Отменить",done);
    }else if(y>=704&&y<752){
        if(x<162){select_level[s]=true;if(s)sudoku_page=level/12;again=false;}
        else if(x<310){if(again){reset_puzzle(s,level);puzzle_commit(s);}else again=true;}
        else {if(done)reset_puzzle(s,(level+1)%total);else if(!s)undo_push();again=false;puzzle_commit(s);}
        return;
    }
    if(!render&&done)return;
    if(s)sudoku_ui(render,x,y);else warehouse(render,x,y);
    if(!render){again=false;puzzle_commit(s);}
}

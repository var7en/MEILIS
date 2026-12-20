#include "levels.h"
/* 0..1: levels, 2..3: initialized, 4: player, 5..68: boxes,
   69..149: digits, 150..311: candidate bits, 312..335: completion flags. */
enum { SOKOBAN_LEVELS=12, SUDOKU_LEVELS=88, LEGACY_PROGRESS=336 };
_Static_assert(sizeof clues/sizeof *clues==SUDOKU_LEVELS,"Sudoku level count");
static unsigned char progress[LEGACY_PROGRESS+10];
static unsigned completion(bool sudoku,unsigned level,bool mark){
    unsigned offset=312+(sudoku?12:0)+level,mask=1;
    if(sudoku&&level>=12){offset=LEGACY_PROGRESS+(level-12)/8;mask=1u<<((level-12)%8);}
    if(mark)progress[offset]|=mask;
    return progress[offset]&mask;
}
#define PLAYER progress[4]
#define BOX (progress+5)
#define GRID (progress+69)
static unsigned active_cell=81,steps;
static bool pencil,select_level[2],again;
static const int delta[]={-8,1,8,-1};
static unsigned char trail[256];
static const char *floor_map(void){return warehouses[progress[0]];}
static unsigned notes_at(int i){return progress[150+2*i]+progress[151+2*i]*256u;}
static void set_notes(int i,unsigned bits){progress[150+2*i]=bits;progress[151+2*i]=bits>>8;}
static bool sudoku_group(int a,int b){return a/9==b/9||a%9==b%9||(a/27==b/27&&a%9/3==b%9/3);}
static bool conflict(int a){
    if(GRID[a])for(int b=0;b<81;b++)if(a!=b&&GRID[b]==GRID[a]&&sudoku_group(a,b))return true;
    return false;
}
static bool won(bool sudoku){
    if(sudoku){
        for(int i=0;i<81;i++)if(GRID[i]!=answers[progress[1]][i]-'0')return false;
    }else for(int i=0;i<64;i++)if(BOX[i]&&floor_map()[i]!='.')return false;
    return true;
}
static inline __attribute__((unused)) bool valid_puzzle(const unsigned char *p){
    if(p[0]>=12||p[1]>=SUDOKU_LEVELS||p[2]>1||p[3]>1||p[4]>=64)return false;
    if(p[2]){
        const char *m=warehouses[p[0]];
        if(m[p[4]]=='#'||p[5+p[4]])return false;
        int count=0;
        for(int i=0;i<64;i++){
            if(p[5+i]>1||(p[5+i]&&m[i]=='#'))return false;
            count+=p[5+i]-(m[i]=='$');
        }
        if(count)return false;
    }
    if(p[3])for(int i=0;i<81;i++){
        unsigned n=clues[p[1]][i]-'0';
        if(p[69+i]>9||(n&&p[69+i]!=n)||p[151+2*i]>1)return false;
    }
    return true;
}
static void reset_puzzle(bool sudoku,unsigned index){
    progress[sudoku]=index;progress[2+sudoku]=1;
    again=select_level[sudoku]=false;
    if(sudoku){
        for(int i=0;i<81;i++){GRID[i]=clues[index][i]-'0';set_notes(i,0);}
        active_cell=81;pencil=false;
    }else{
        for(int i=0;i<64;i++){BOX[i]=floor_map()[i]=='$';if(floor_map()[i]=='@')PLAYER=i;}
        steps=0;
    }
}
static bool push(unsigned dir){
    int d=delta[dir],to=PLAYER+d;
    if(floor_map()[to]=='#')return false;
    bool box=BOX[to];
    if(box){
        if(floor_map()[to+d]=='#'||BOX[to+d])return false;
        BOX[to]=0;BOX[to+d]=1;
    }
    if(steps>=256){for(int j=1;j<256;j++)trail[j-1]=trail[j];steps=255;}
    trail[steps++]=dir+box*4;
    PLAYER=to;return true;
}
static void undo_push(void){
    if(!steps)return;
    int op=trail[--steps],d=delta[op&3];
    if(op&4){BOX[PLAYER+d]=0;BOX[PLAYER]=1;}
    PLAYER-=d;
}
static void digit(unsigned v){
    unsigned i=active_cell;
    if(i>=81||clues[progress[1]][i]!='0')return;
    if(pencil&&v&&v!=10){GRID[i]=0;set_notes(i,notes_at(i)^(1u<<(v-1)));return;}
    GRID[i]=v==10?(unsigned)(answers[progress[1]][i]-'0'):v;set_notes(i,0);
}

/* Two-player rules adapted to a fixed-size board from Real Dreams ChessRules.cs.
   Index 0 = a8. Positive pieces are white. */
enum { PAWN=1,KNIGHT,BISHOP,ROOK,QUEEN,KING };
struct board {
    signed char sq[64];
    unsigned char moved[64],taken[64];
    bool give,free;
    int last_f,last_t;
    int side,selected,chain,pass,turn,promote,end;
};
static int magnitude(int v){ return v<0?-v:v; }
static int step(int d){ return (d>0)-(d<0); }
static void setup_board(struct board *b,bool draughts)
{
    const int back[]={ROOK,KNIGHT,BISHOP,QUEEN,KING,BISHOP,KNIGHT,ROOK};
    for(int i=0;i<64;i++){
        int r=i/8,c=i%8;
        b->moved[i]=b->taken[i]=0;
        if(draughts)b->sq[i]=(r+c)%2?(r<3?-1:r>4?1:0):0;
        else b->sq[i]=r==0?-back[c]:r==1?-PAWN:r==6?PAWN:r==7?back[c]:0;
    }
    b->give=b->free=false;b->last_f=b->last_t=-1;b->side=1;b->selected=b->pass=b->chain=b->promote=-1;b->end=b->turn=0;
}
static bool attack(const struct board *b,int f,int t)
{
    if(f==t)return false;
    int piece=b->sq[f],k=magnitude(piece),dx=t%8-f%8,dy=t/8-f/8;
    int x=magnitude(dx),y=magnitude(dy);
    if(k==PAWN)return x==1&&dy==-step(piece);
    if(k==KNIGHT)return x*y==2;
    if(k==KING)return x<=1&&y<=1;
    if(!(x==y&&(k==BISHOP||k==QUEEN)) && !((!x||!y)&&(k==ROOK||k==QUEEN)))return false;
    int delta=step(dx)+8*step(dy);
    for(int i=f+delta;i!=t;i+=delta)if(b->sq[i])return false;
    return true;
}
static bool threatened(const struct board *b,int square,int side)
{
    for(int i=0;i<64;i++)if(b->sq[i]*side<0 && attack(b,i,square))return true;
    return false;
}
static bool check(const struct board *b,int side)
{
    for(int i=0;i<64;i++)if(b->sq[i]==side*KING)return threatened(b,i,side);
    return true;
}
static bool legal_chess(struct board *b,int f,int t)
{
    int a=b->sq[f],victim=b->sq[t],s=b->side,k=magnitude(a),ep=-1;
    if(a*s<=0||victim*s>0||magnitude(victim)==KING)return false;
    if(k==KING&&f==(s==1?60:4)&&magnitude(t-f)==2){
        int d=step(t-f),rook=f+(d>0?3:-4);
        if(b->moved[f]||b->moved[rook]||b->sq[rook]!=s*ROOK)return false;
        for(int i=f+d;i!=rook;i+=d)if(b->sq[i])return false;
        if(threatened(b,f,s)||threatened(b,f+d,s))return false;
    }else if(k==PAWN&&!victim){
        if(t==b->pass&&attack(b,f,t))ep=t+8*s;
        else if(t!=f-8*s && !(f/8==(s==1?6:1)&&t==f-16*s&&!b->sq[f-8*s]))return false;
    }else if(!attack(b,f,t))return false;
    if(ep>=0)b->sq[ep]=0;
    b->sq[t]=a;b->sq[f]=0;
    bool ok=!check(b,s);
    b->sq[f]=a;b->sq[t]=victim;
    if(ep>=0)b->sq[ep]=-s*PAWN;
    return ok;
}
static void move_chess(struct board *b,int f,int t,int promote)
{
    int piece=b->sq[f],k=magnitude(piece),s=b->side;
    if(k==KING&&magnitude(t-f)==2){
        int d=step(t-f),r=f+(d>0?3:-4);
        b->sq[r]=0;b->sq[t-d]=ROOK*s;b->moved[r]=b->moved[t-d]=1;
    }
    if(k==PAWN&&t==b->pass&&f%8!=t%8)b->sq[t+8*s]=0;
    b->pass=k==PAWN&&magnitude(t-f)==16?(t+f)/2:-1;
    b->moved[f]=b->moved[t]=1;
    b->sq[t]=k==PAWN&&(t/8==0||t/8==7)?(promote?QUEEN:QUEEN)*s:piece;b->sq[f]=0;
}

/* Captured pieces block a flying king's path until the chain is finished. */
static int draught_move(const struct board *b,int f,int t)
{
    if(b->sq[f]*b->side<=0||b->sq[t]||b->taken[t]|| (b->chain>=0&&b->chain!=f))return -2;
    int x=t%8-f%8,y=t/8-f/8,dist=magnitude(x),delta=step(x)+step(y)*8;
    if(!dist||dist!=magnitude(y))return -2;
    int victim=-1;
    for(int i=f+delta;i!=t;i+=delta){
        if(b->taken[i])return -2;
        if(!b->sq[i])continue;
        if(victim>=0||b->sq[i]*b->side>0)return -2;
        victim=i;
    }
    if(magnitude(b->sq[f])==1&&(victim<0?y!=-b->side:dist!=2))return -2;
    return victim;
}
static bool must_capture(const struct board *b)
{
    for(int f=0;f<64;f++)if(b->sq[f]*b->side>0)
        for(int t=0;t<64;t++)if(draught_move(b,f,t)>=0)return true;
    return false;
}
static bool legal(struct board *b,bool draughts,int f,int t)
{
    if(!draughts)return legal_chess(b,f,t);
    int v=draught_move(b,f,t);
    return v>=0||(v==-1&&b->chain<0&&(b->free||!must_capture(b)));
}
enum { CHESS_STALEMATE=2,CHESS_DEAD_MATERIAL=3 };
static bool dead_material(const struct board *b)
{
    int kings[2]={0},knights=0,bishops=0,color=-1;
    for(int i=0;i<64;i++){
        int p=b->sq[i],k=magnitude(p);
        if(!p)continue;
        if(k==KING)kings[p>0]++;
        else if(k==KNIGHT)knights++;
        else if(k==BISHOP){
            int square=(i/8+i%8)%2;
            if(color>=0&&square!=color)return false;
            color=square;bishops++;
        }else return false;
    }
    return kings[0]==1&&kings[1]==1&&(knights+bishops<=1||(!knights&&bishops>0));
}
static void finish_turn(struct board *b,bool draughts)
{
    if(draughts){
        for(int i=0;i<64;i++)b->taken[i]=0;
        b->chain=-1;
    }
    b->turn++;b->side=-b->side;b->selected=b->promote=-1;
    if(!draughts&&dead_material(b)){b->end=CHESS_DEAD_MATERIAL;return;}
    for(int i=0;i<64;i++)if(b->sq[i]*b->side>0)
        for(int j=0;j<64;j++)if(draughts?draught_move(b,i,j)>=-1:legal_chess(b,i,j))return;
    b->end=draughts?(b->give?b->side:-b->side):check(b,b->side)?-b->side:CHESS_STALEMATE;
}
static void play(struct board *b,bool draughts,int f,int t,int promotion)
{
    if(b->chain<0)b->last_f=f;
    b->last_t=t;
    if(draughts){
        int v=draught_move(b,f,t);
        b->sq[t]=t/8==(b->side==1?0:7)?2*b->side:b->sq[f];b->sq[f]=0;
        if(v>=0){
            b->sq[v]=0;b->taken[v]=1;b->chain=b->selected=t;
            if(must_capture(b))return;
        }
    }else move_chess(b,f,t,promotion);
    finish_turn(b,draughts);
}

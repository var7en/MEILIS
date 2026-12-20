/* Classic RealDreamV2 board evaluation and negamax, with an explicit stack.
   Return between nodes so the kernel can process input while searching. */
struct action {unsigned char f,t,p;};
static void copy_board(struct board *dst,const struct board *src)
{
    for(unsigned i=0;i<sizeof *src;i++)((unsigned char*)dst)[i]=((const unsigned char*)src)[i];
}
static int evaluate(const struct board *b,bool ck)
{
    const int price[]={0,100,320,330,500,900,0};
    int total=0;
    for(int i=0;i<64;i++){
        int p=b->sq[i],k=magnitude(p),r=i/8,c=i%8;
        if(!p)continue;
        int rank=p>0?7-r:r,center=14-magnitude(2*r-7)-magnitude(2*c-7);
        int v=ck?(k==2?300:100+rank*4):price[k]+
            (k==KNIGHT||k==BISHOP?3*center:k==PAWN?(rank-1)*8+center:k==QUEEN?center:k==KING&&!rank?20:0);
        total+=step(p)*v;
    }
    return total*b->side*(ck&&b->give?-1:1);
}
struct branch {
    struct board b;
    struct action moves[256],best;
    int alpha,beta,score,depth,count,next;
};
static struct branch nodes[34];
static int level;
static unsigned visited,seed_state;
static int search_kind=-1;
static void fill_moves(struct branch *n,bool ck)
{
    struct board *b=&n->b;
    n->count=n->next=0;n->score=-1000000;
    if(!n->depth||b->end)return;
    bool forced=ck&&(b->chain>=0||(!b->free&&must_capture(b)));
    if(ck&&b->free&&b->chain>=0)n->moves[n->count++]=(struct action){64,64,0};
    int good=0;
    for(int i=0;i<64;i++)if(b->sq[i]*b->side>0)
        for(int j=0;j<64;j++){
            int victim=ck?draught_move(b,i,j):-1;
            if(ck?(victim<(forced?0:-1)):!legal_chess(b,i,j))continue;
            bool promote=!ck&&magnitude(b->sq[i])==PAWN&&(j<8||j>=56);
            for(int piece=QUEEN;piece>=(promote?KNIGHT:QUEEN);piece--){
                if(n->count==256)return;
                int dest=n->count++;
                if(victim>=0||b->sq[j]||promote){
                    n->moves[dest]=n->moves[good];dest=good++;
                }
                n->moves[dest]=(struct action){i,j,piece};
            }
        }
}
static void start_search(struct board *b,bool ck,int depth,unsigned seed){
    search_kind=ck;level=0;visited=0;
    struct branch *n=nodes;
    copy_board(&n->b,b);n->alpha=-1000000;n->beta=1000000;n->depth=depth;
    fill_moves(n,ck);
    seed_state=seed|1;
    for(int i=n->count-1;i>0;i--){
        seed_state^=seed_state<<13;seed_state^=seed_state>>17;seed_state^=seed_state<<5;
        int j=seed_state%(i+1);
        struct action t=n->moves[i];n->moves[i]=n->moves[j];n->moves[j]=t;
    }
}
static void apply_action(struct board *b,bool ck,struct action m){
    if(m.f==64)finish_turn(b,true);
    else play(b,ck,m.f,m.t,m.p);
}
static bool search_node(void){
    struct branch *n=nodes+level;
    bool ck=search_kind!=0;
    // Bounded worst case on dense positions. Prefer the best fully explored root move.
    if(visited>=60000&&nodes->score>-1000000)return true;
    if(n->next<n->count&&n->alpha<n->beta&&level<33){
        struct branch *child=n+1;
        copy_board(&child->b,&n->b);
        apply_action(&child->b,ck,n->moves[n->next++]);
        bool switch_side=child->b.side!=n->b.side;
        child->depth=n->depth-switch_side;
        child->alpha=switch_side?-n->beta:n->alpha;
        child->beta=switch_side?-n->alpha:n->beta;
        fill_moves(child,ck);++level;++visited;return false;
    }
    if(!level)return true;
    int score=n->score;
    if(!n->count||level==33)
        score=(n->b.end==CHESS_STALEMATE||n->b.end==CHESS_DEAD_MATERIAL)?0:n->b.end?n->b.end*n->b.side*(100000+n->depth):evaluate(&n->b,ck);
    struct branch *parent=nodes+(--level);
    if(n->b.side!=parent->b.side)score=-score;
    if(score>parent->score){parent->score=score;parent->best=parent->moves[parent->next-1];}
    if(score>parent->alpha)parent->alpha=score;
    return false;
}

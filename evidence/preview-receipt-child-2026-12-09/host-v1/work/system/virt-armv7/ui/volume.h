/* Dedicated MEILUI01 scratch volume. Never mounted as MEILFS01.
   Header plus two banks. Each bank has four payload sectors and one commit.
   Layout, per-build settings and puzzle progress. CRC32 detects accidental damage, not hostile changes. */
#ifdef MEILIS_SCREEN_VOLUME
static unsigned char record[2048],commit[512],probe_sector[512];
static uint32_t seq;
static unsigned active_bank;
static int volume; /* 0 absent, 1 mounted, -1 failed */
static void write32(uint8_t *b,uint32_t n){
    for(unsigned i=0;i<4;i++)b[i]=n>>(8*i);
}
static uint32_t read32(const uint8_t *b){
    uint32_t v=0;for(unsigned i=0;i<4;i++)v|=(uint32_t)b[i]<<(8*i);return v;
}
static bool valid_record(void){
    unsigned cols=record[0],rows=record[1],seen=0,shortcuts=0;
    if(cols>40||rows>40||cols*rows<16||record[2]>15||record[3]>2||record[4]>127||record[5]>127||record[6]>3)return false;
    for(unsigned i=0;i<cols*rows;i++){
        unsigned id=record[32+i];if(!id)continue;
        if(id>16||(seen&(1u<<id)))return false;
        seen|=1u<<id;
    }
    if((seen&132)!=132)return false;
    for(unsigned f=0;f<2;f++){
        bool end=false;
        for(unsigned j=0;j<6;j++){
            char ch=record[16+6*f+j];
            if(!ch){end=true;continue;}
            unsigned id=item(ch);
            if(end||j==5||!(seen&(1u<<(8+f)))||id>16||code(id)!=ch||!removable(id)||(seen&(1u<<id)))return false;
            seen|=1u<<id;
        }
    }
    for(unsigned j=0;j<4;j++){
        char ch=record[12+j];unsigned id=item(ch);
        if(record[8+j]>100||id>16||code(id)!=ch||folder(id)||(id&&(shortcuts&(1u<<id))))return false;
        shortcuts|=1u<<id;
    }
    for(int i=0;i<2;i++)if(record[28+i]>63||(record[28+i]&3)==3||(record[28+i]&12)==12)return false;
    if(record[1638]){
        if(record[1638]!=1||record[7]>2||record[30]>3||record[31]>100)return false;
        unsigned tiles=0;
        for(unsigned i=0;i<6;i++){
            unsigned id=record[1632+i];
            if(id>8||(id&&(tiles&(1u<<id))))return false;
            tiles|=1u<<id;
        }
    }
    return valid_puzzle(record+1640);
}
static void load_record(void){
    game_mode[0]=record[28];game_mode[1]=record[29];
    ui_style=material=0;material_strength=50;
    for(unsigned i=0;i<6;i++)system_tiles[i]=i+1;
    if(record[1638]==1){
        ui_style=record[7];material=record[30];material_strength=record[31];
        for(unsigned i=0;i<6;i++)system_tiles[i]=record[1632+i];
    }
    for(unsigned i=0;i<sizeof progress;i++)progress[i]=record[1640+i];
    columns=record[0];rows_count=record[1];
    dark=record[2]&1; automatic=record[2]&2;outline=record[2]&4;wall_on=record[2]&8;
    blocked_programs=record[6];nav=record[3];notices[0]=record[4];notices[1]=record[5];
    for(unsigned j=0;j<4;j++){effects[j]=record[8+j];quick[j]=record[12+j];}
    for(unsigned j=0;j<12;j++)members[j/6][j%6]=record[16+j];
    for(unsigned i=0;i<CELLS;i++)slots[i]=record[32+i];
    moving=CELLS;
}
static bool empty(uint8_t *p,unsigned n){
    for(unsigned i=0;i<n;i++)if(p[i])return false;
    return true;
}
static bool bank(unsigned i,uint32_t *generation,bool *blank){
    unsigned start=1+5*i;
    if(block_read_sector(start+4,commit)!=BLOCK_OK)return false;
    for(unsigned j=0;j<4;j++)if(block_read_sector(start+j,record+512*j)!=BLOCK_OK)return false;
    *blank=empty(commit,512)&&empty(record,2048);
    uint32_t n=read32(commit);
    *generation=(n&&read32(commit+508)==crc32_bytes(commit,508)&&read32(commit+4)==crc32_bytes(record,2048)&&
                 read32(record+2044)==n&&valid_record())?n:0;
    return true;
}
static bool matched(void){
    uint32_t sectors;
    if(!block_capacity(&sectors)||sectors!=11||block_read_sector(0,probe_sector)!=BLOCK_OK)return false;
    for(unsigned i=0;i<72;i++)if(probe_sector[i]!=(uint8_t)volume_tag[i])return false;
    return empty(probe_sector+72,440);
}
static void mount_screen(void){
    unsigned size;
    if(!block_capacity(&size))return;
    volume=-1;
    if(!matched())return;
    uint32_t a,b;bool empty_a,empty_b;
    if(!bank(0,&a,&empty_a)||!bank(1,&b,&empty_b))return;
    if(a==b){
        if(!a&&empty_a&&empty_b)volume=1;
        return;
    }
    active_bank=b>a?1:0;
    seq=active_bank?b:a;
    if(!active_bank&&(!bank(0,&a,&empty_a)||a!=seq))return;
    load_record();volume=1;
}
static bool write_screen(void){
    if(seq==0xffffffffu||!matched())return false;
    for(unsigned i=0;i<2048;i++)record[i]=0;
    record[0]=COLS;record[1]=ROWS;record[2]=dark+2*automatic+4*outline+8*wall_on;
    record[6]=blocked_programs;record[3]=nav;record[4]=notices[0];record[5]=notices[1];
    for(unsigned i=0;i<4;i++){record[8+i]=effects[i];record[12+i]=quick[i];}
    for(unsigned f=0;f<2;f++)for(unsigned j=0;j<5&&members[f][j];j++)record[16+f*6+j]=members[f][j];
    for(unsigned i=0;i<CELLS;i++)record[32+i]=slots[i];
    record[28]=game_mode[0];record[29]=game_mode[1];
    record[7]=ui_style;record[30]=material;record[31]=material_strength;record[1638]=1;
    for(unsigned i=0;i<6;i++)record[1632+i]=system_tiles[i];
    for(unsigned i=0;i<sizeof progress;i++)record[1640+i]=progress[i];
    write32(record+2044,seq+1);
    if(!valid_record())return false;
    unsigned target=active_bank^1,start=1+target*5;
    uint32_t sum=crc32_bytes(record,2048);
    for(unsigned j=0;j<4;j++)if(!block_layout_write(start+j,record+512*j))return false;
    if(!block_layout_flush())return false;
    for(unsigned j=0;j<512;j++)commit[j]=0;
    write32(commit,seq+1);write32(commit+4,sum);write32(commit+508,crc32_bytes(commit,508));
    if(!block_layout_write(start+4,commit)||!block_layout_flush())return false;
    uint32_t generation;bool blank;
    if(!bank(target,&generation,&blank)||generation!=seq+1||read32(commit+4)!=sum)return false;
    active_bank=target;seq=generation;return true;
}
static void save_screen_volume(void){
    if(volume==1&&!write_screen())volume=-1;
}
#else
static int volume;
static void save_screen_volume(void){}
#endif

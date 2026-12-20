enum{COLS=4,ROWS=6,CELLS=24};static unsigned nav=0;
static unsigned char slots[1600]={4,6,12,8,10,11,14,3,15,16,0,0,0,0,0,0,0,0,0,0,5,13,2,7};
static bool dark=0;
static bool automatic=1;
static bool outline=1;
static const uint32_t paper=0xffffffu;
static const uint32_t ink=0x000000u;
static unsigned char effects[4]={0,0,0,0};
static char members[2][6]={"1",""};
static const char *const folder_names[2]={"Сервис","Папка 2"};
static char quick[5]="2700";
static unsigned char notices[2]={31,31};
static const uint32_t *wallpaper=0;
static bool wall_on=0;
static unsigned char ui_style=0,material=0,material_strength=50;
static unsigned char system_tiles[6]={1,2,3,4,5,6};
static const uint8_t *const custom_icons[16]={0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0};
#ifdef MEILIS_SCREEN_VOLUME
static const char volume_tag[]="MEILUI014224365687f177cacd2402eb0b39f5ea482ccb4e67121be19f5bc4835cf56fd2";
#endif

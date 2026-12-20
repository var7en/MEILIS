enum{COLS=4,ROWS=6,CELLS=24};static unsigned nav=0;
static unsigned char slots[1600]={4,6,12,8,10,11,14,3,15,16,0,0,0,0,0,0,0,0,0,0,5,13,2,7};
static bool dark=0;
static bool automatic=1;
static bool outline=1;
static const uint32_t paper=0xffffffu;
static const uint32_t ink=0x000000u;
static unsigned char effects[4]={75,80,65,90};
static char members[2][6]={"1",""};
static const char *const folder_names[2]={"Сервис","Папка 2"};
static char quick[5]="2700";
static unsigned char notices[2]={31,31};
static const uint32_t *wallpaper=0;
static bool wall_on=0;
static unsigned char ui_style=0,material=3,material_strength=89;
static unsigned char system_tiles[6]={1,2,3,4,5,6};
static const uint8_t *const custom_icons[16]={0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0};
#ifdef MEILIS_SCREEN_VOLUME
static const char volume_tag[]="MEILUI01d6ce15db7f9458cd2cbe5bffdafd6da69dee0ec69313c258269b43ca625b3c5a";
#endif

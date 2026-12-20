/* IDs match enum view. The builder replaces this header only in its private build. */
enum{COLS=4,ROWS=6,CELLS=24};
static unsigned nav;
static unsigned char slots[1600] = {4,6,3,2,[20]=5,[21]=7,[23]=1};
static bool dark = false;
static const uint32_t paper=0xffffffu, ink=0u;
static const uint8_t *const custom_icons[16]={0};
static unsigned char effects[4]={0};
static char members[2][6]={{0}};
static const char *const folder_names[2]={"Папка 1","Папка 2"};
static bool outline=false, automatic=false;
static char quick[5]="2700";
static bool wall_on=false;
static const uint32_t *wallpaper=0;
static unsigned char notices[2]={31,31};
static unsigned char ui_style,material,material_strength=50;
static unsigned char system_tiles[6]={1,2,3,4,5,6};

#ifdef MEILIS_SCREEN_VOLUME
static const char volume_tag[]="MEILUI01320b6dee61aaaaea1ab1733eb610ea25f0a39e5372811571060dda7dee1a0f36";
#endif

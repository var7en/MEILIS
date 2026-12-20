#include "early.h"

/* QEMU fw_cfg MMIO/DMA and ramfb (DRM XRGB8888). */
enum {
    FW_CFG_BASE = 0x09020000, FW_CFG_SIGNATURE = 0, FW_CFG_ID = 1,
    FW_CFG_FILE_DIR = 0x19, FW_CFG_FIRST_FILE = 0x20, FW_CFG_DMA = 2,
    DMA_ERROR = 1, DMA_SELECT = 8, DMA_WRITE = 16, XRGB8888 = 0x34325258,
    WIDE_WIDTH = 880, WIDE_HEIGHT = 520, TALL_WIDTH = 480, TALL_HEIGHT = 800,
    TITLE_Y = 141, TAB_Y = 58, TAB_HEIGHT = 42,
    CARD_Y = 196, APP_Y = 244, APP_HEIGHT = 64, APP_ROWS = 2,
};

_Static_assert(WIDE_WIDTH * WIDE_HEIGHT * 4 <= FRAMEBUFFER_BYTES, "desktop framebuffer");
_Static_assert(TALL_WIDTH * TALL_HEIGHT * 4 <= FRAMEBUFFER_BYTES, "portrait framebuffer");

struct dma_access { uint32_t control, length; uint64_t address; };
struct box { unsigned x, y, w, h; };
struct glyph {
    uint32_t offset;
    int8_t left, top;
    uint8_t width, height, advance;
};

#include "ui/font_atlas.h"

#ifdef __ANDROID__
static const bool android=true;
static uint32_t storage[480*800+1+120*112],mobile_time,*pixels=storage;
#else
static const bool android=false;
static uint32_t *pixels = (void *)(uintptr_t)FRAMEBUFFER_BASE;
#endif
static _Alignas(16) volatile struct dma_access dma;
static _Alignas(8) uint32_t config[7];
static const char *screen_error;
static unsigned width = WIDE_WIDTH, height = WIDE_HEIGHT;
static bool portrait, keyboard_active, pointer_active;
enum view { OVERVIEW, LAUNCHER, DIAGNOSTICS, FILES, CALC, DIAL, WATCH, STORE, CHESS=10, CHECKERS, CALENDAR, SMS, BROWSER,SOKOBAN,SUDOKU };
static enum view view;
static unsigned selection, first_app, selected_file, first_file;
static const struct init_entry *last_launch;
static bool running;
static enum image_result launch_result;
static uint32_t launch_code;

#include "ui/layout.h"
#define BACKGROUND (dark ? ink : paper)
#define INK (dark ? paper : ink)
#define FOCUS ((ink==0 && paper==0xffffff) ? (dark ? 0x252525u : 0xeaeaeau) : mix(BACKGROUND,INK,2))
#define ACCENT INK
#define GOOD INK
#define MUTED INK
#define CARD BACKGROUND
#define LINE FOCUS

static void barrier(void)
{
    __asm__ volatile("dsb sy" ::: "memory");
}

#ifndef __ANDROID__
static void select_item(uint16_t key)
{
    *(volatile uint16_t *)(uintptr_t)(FW_CFG_BASE + 8) = __builtin_bswap16(key);
}

static uint8_t next_byte(void)
{
    return *(volatile uint8_t *)(uintptr_t)FW_CFG_BASE;
}

static uint32_t read_be(unsigned bytes)
{
    uint32_t value = 0;
    for (unsigned i = 0; i < bytes; ++i)
        value = (value << 8) | next_byte();
    return value;
}

static bool matches_name(const uint8_t *bytes, const char *name, unsigned size)
{
    bool ended = false;
    for (unsigned i = 0; i < size; ++i) {
        if (bytes[i] != (ended ? 0 : (uint8_t)*name))
            return false;
        if (!ended && !*name++)
            ended = true;
    }
    return ended || *name == 0;
}

static bool valid_key(uint32_t key)
{
    return key >= FW_CFG_FIRST_FILE && key < 0x4000;
}

static const char *attach(void)
{
    select_item(FW_CFG_SIGNATURE);
    if (read_be(4) != 0x51454d55)
        return "fw_cfg signature absent";
    select_item(FW_CFG_ID);
    if (!(__builtin_bswap32(read_be(4)) & FW_CFG_DMA))
        return "fw_cfg DMA unavailable";
    select_item(FW_CFG_FILE_DIR);
    const unsigned count = read_be(4);
    if (count > 256)
        return "fw_cfg directory exceeds limit";
    unsigned display_key = 0, layout_key = 0, layout_size = 0;
    for (unsigned i = 0; i < count; ++i) {
        const unsigned size = read_be(4), key = read_be(2), reserved = read_be(2);
        uint8_t name[56];
        for (unsigned j = 0; j < sizeof(name); ++j)
            name[j] = next_byte();
        if (matches_name(name, "etc/ramfb", sizeof(name))) {
            if (size != sizeof(config) || reserved || !valid_key(key) || display_key)
                return "invalid etc/ramfb directory entry";
            display_key = key;
        } else if (matches_name(name, "opt/meilis/layout", sizeof(name)) &&
                   !reserved && valid_key(key) && size >= 8 && size <= 9) {
            layout_key = key;
            layout_size = size;
        }
    }
    if (!display_key)
        return "etc/ramfb absent";
    if (layout_key) {
        uint8_t mode[9] = {0};
        select_item(layout_key);
        for (unsigned i = 0; i < layout_size; ++i)
            mode[i] = next_byte();
        portrait = matches_name(mode, "portrait", sizeof(mode));
    }
    if (portrait) {
        width = TALL_WIDTH;
        height = TALL_HEIGHT;
    }
    config[1] = __builtin_bswap32(FRAMEBUFFER_BASE);
    config[2] = __builtin_bswap32(XRGB8888);
    config[4] = __builtin_bswap32(width);
    config[5] = __builtin_bswap32(height);
    config[6] = __builtin_bswap32(width * 4);
    dma.control = __builtin_bswap32((display_key << 16) | DMA_SELECT | DMA_WRITE);
    dma.length = __builtin_bswap32(sizeof(config));
    dma.address = __builtin_bswap64((uintptr_t)config);
    barrier();
    *(volatile uint32_t *)(uintptr_t)(FW_CFG_BASE + 20) = __builtin_bswap32((uintptr_t)&dma);
    barrier();
    for (unsigned i = 0; i < 4096; ++i) {
        const unsigned state = __builtin_bswap32(dma.control);
        if (!state)
            return 0;
        if (state & DMA_ERROR)
            return "fw_cfg DMA rejected etc/ramfb";
    }
    return "fw_cfg DMA completion timeout";
}

#endif
static unsigned margin(void)
{
    return portrait ? 28 : 64;
}

static unsigned content_width(void)
{
    return width - 2 * margin();
}

static struct box tab(unsigned index)
{
    return (struct box){margin() + 92 * index, TAB_Y, 84, TAB_HEIGHT};
}

static struct box home_card(unsigned index)
{
    if (portrait)
        return (struct box){margin(), CARD_Y + 108 * index, content_width(), 94};
    const unsigned half = (content_width() - 16) / 2;
    return (struct box){margin() + (half + 16) * index, CARD_Y, half, 154};
}

static unsigned app_width(void)
{
    return portrait ? content_width() : 388;
}

static struct box app_row(unsigned row)
{
    return (struct box){margin() + 12, APP_Y + (APP_HEIGHT + 8) * row, app_width() - 24, APP_HEIGHT};
}

static struct box run_button(void)
{
    return (struct box){margin() + 20, 396, app_width() - 40, 48};
}

static void rectangle(struct box box, uint32_t color)
{
    if (box.x >= width || box.y >= height || box.w > width - box.x || box.h > height - box.y)
        return;
    for (unsigned y = box.y; y < box.y + box.h; ++y) {
        uint32_t *row = pixels + y * width + box.x;
        for (unsigned x = 0; x < box.w; ++x)
            row[x] = color;
    }
}

static uint32_t mix(uint32_t back, uint32_t front, unsigned alpha)
{
    uint32_t result = 0;
    for (unsigned shift = 0; shift < 24; shift += 8) {
        const unsigned a = (back >> shift) & 255, b = (front >> shift) & 255;
        result |= ((a * (16 - alpha) + b * alpha + 8) >> 4) << shift;
    }
    return result;
}

static void surface(struct box box, unsigned radius, uint32_t color)
{
    if (box.w < radius * 2 || box.h < radius * 2 ||
        box.x + box.w > width || box.y + box.h > height)
        return;
    rectangle((struct box){box.x + radius, box.y, box.w - 2 * radius, box.h}, color);
    rectangle((struct box){box.x, box.y + radius, radius, box.h - 2 * radius}, color);
    rectangle((struct box){box.x + box.w - radius, box.y + radius, radius, box.h - 2 * radius}, color);
    const int limit = (int)radius * 8;
    for (unsigned y = 0; y < radius; ++y) {
        for (unsigned x = 0; x < radius; ++x) {
            unsigned coverage = 0;
            for (int sy = 1; sy < 8; sy += 2) {
                for (int sx = 1; sx < 8; sx += 2) {
                    const int dx = limit - ((int)x * 8 + sx);
                    const int dy = limit - ((int)y * 8 + sy);
                    coverage += dx * dx + dy * dy <= limit * limit;
                }
            }
            const unsigned indices[] = {
                (box.y + y) * width + box.x + x,
                (box.y + y) * width + box.x + box.w - 1 - x,
                (box.y + box.h - 1 - y) * width + box.x + x,
                (box.y + box.h - 1 - y) * width + box.x + box.w - 1 - x,
            };
            for (unsigned i = 0; i < sizeof(indices) / sizeof(*indices); ++i)
                pixels[indices[i]] = mix(pixels[indices[i]], color, coverage);
        }
    }
}

static unsigned decode(const char **value)
{
    unsigned c=(uint8_t)*(*value)++,extra,minimum;
    if(c<128)return c;
    if(c>=0xc2&&c<=0xdf){extra=1;minimum=0x80;c&=31;}
    else if(c>=0xe0&&c<=0xef){extra=2;minimum=0x800;c&=15;}
    else if(c>=0xf0&&c<=0xf4){extra=3;minimum=0x10000;c&=7;}
    else return '?';
    const char *p=*value;
    for(unsigned i=0;i<extra;i++){
        unsigned next=(uint8_t)*p;
        if((next&192)!=128)return '?';
        c=(c<<6)|(next&63);p++;
    }
    *value=p;
    return c<minimum||c>0x10ffff||(c>=0xd800&&c<=0xdfff)?'?':c;
}

static const struct glyph *glyph_for(unsigned ch, unsigned size)
{
    if (ch>=1040 && ch<=1103) return &ui_fonts[size][95+ch-1040];
    if (ch==1025 || ch==1105) return &ui_fonts[size][ch==1025?159:160];
    return &ui_fonts[size][(ch >= 32 && ch <= 126 ? ch : '?') - 32];
}

static void text(unsigned x, unsigned baseline, const char *value, unsigned size, uint32_t color)
{
    while (*value) {
        const unsigned ch = decode(&value);
        const struct glyph *glyph = glyph_for(ch, size);
        for (unsigned row = 0; row < glyph->height; ++row) {
            const int y = (int)baseline + glyph->top + (int)row;
            if (y < 0 || (unsigned)y >= height)
                continue;
            for (unsigned col = 0; col < glyph->width; ++col) {
                const int dest = (int)x + glyph->left + (int)col;
                if (dest < 0 || (unsigned)dest >= width)
                    continue;
                const unsigned offset = row * glyph->width + col;
                const uint8_t packed = ui_coverage[glyph->offset + offset / 2];
                const unsigned coverage = (offset % 2 ? packed & 15 : packed >> 4);
                uint32_t *pixel = pixels + (unsigned)y * width + (unsigned)dest;
                if (coverage)
                    *pixel = mix(*pixel, color, coverage + (coverage == 15));
            }
        }
        x += glyph->advance;
    }
}

static void number(unsigned x, unsigned y, uint32_t value, unsigned size, uint32_t color)
{
    char digits[11];
    unsigned start = sizeof(digits) - 1;
    digits[start] = 0;
    do {
        digits[--start] = (char)('0' + value % 10);
        value /= 10;
    } while (value);
    text(x, y, digits + start, size, color);
}

static const char *launch_status(void)
{
    if (!last_launch)
        return "READY";
    if (running)
        return "RUNNING";
    if (launch_result == IMAGE_EXITED)
        return "EXITED";
    if (launch_result == IMAGE_TIMED_OUT)
        return "TIMED OUT";
    return launch_result==IMAGE_CLOSED?"CLOSED":"FAILED";
}

static const char *launch_summary(void)
{
    if (!last_launch)
        return "Выберите тест";
    if (running)
        return "Выполняется";
    if(launch_result==IMAGE_CLOSED)return "Закрыто";
    if (launch_result == IMAGE_EXITED)
        return "Завершено";
    if (launch_result == IMAGE_TIMED_OUT)
        return "Время вышло";
    return (blocked_programs&(1u<<selection))?"В карантине":"Ошибка запуска";
}

static void icon(unsigned x, unsigned y, bool apps, uint32_t color)
{
    if (apps) {
        for (unsigned row = 0; row < 2; ++row)
            for (unsigned col = 0; col < 2; ++col)
                surface((struct box){x + col * 9, y + row * 9, 7, 7}, 2, color);
    } else {
        for (unsigned row = 0; row < 3; ++row)
            surface((struct box){x, y + row * 7, 16 - row * 3, 3}, 1, color);
    }
}

static bool is_inside(struct box box, unsigned x, unsigned y);
#include "ui/phone.h"
#include "ui/panels.h"

#ifndef __ANDROID__
static void draw_home(void)
{
    text(margin(), TITLE_Y + 16, "Главный экран", 3, INK);
    for (unsigned i = 0; i < 2; ++i) {
        const struct box card = home_card(i);
        surface(card, 20, CARD);
        const unsigned icon_x = card.x + 20, icon_y = card.y + 22;
        surface((struct box){icon_x, icon_y, 40, 40}, 13, FOCUS);
        icon(icon_x + 12, icon_y + 12, i == 0, ACCENT);
        if (portrait) {
            text(card.x + 78, card.y + 39, i == 0 ? "Тесты" : "Файлы", 2, INK);
            text(card.x + 78, card.y + 64, i == 0 ? "Проверка запуска программ" : "Чтение встроенных файлов", 0, MUTED);
        } else {
            text(card.x + 22, card.y + 100, i == 0 ? "Тесты" : "Файлы", 2, INK);
            text(card.x + 22, card.y + 126, i == 0 ? "Проверка запуска программ" : "Чтение встроенных файлов", 0, MUTED);
        }
    }
}

static void draw_apps(void)
{
    text(margin(), TITLE_Y + 16, "Тесты", 3, INK);
    surface((struct box){margin(), CARD_Y, app_width(), 270}, 20, CARD);
    text(margin() + 20, 225, "Программы для проверки ядра", 0, MUTED);
    for (unsigned i = 0; i < APP_ROWS; ++i) {
        const struct init_entry *program = init_program_at(first_app + i);
        if (!program)
            break;
        const struct box row = app_row(i);
        const bool selected = selection == first_app + i;
        if (selected)
            surface(row, 12, FOCUS);
        surface((struct box){row.x + 12, row.y + 19, 27, 27}, 8, selected ? ACCENT : BACKGROUND);
        const char *name = init_program_name(program);
        char initial[] = {(char)(*name >= 'a' && *name <= 'z' ? *name - 'a' + 'A' : *name), 0};
        text(row.x + 20, row.y + 38, initial, 0, selected ? CARD : ACCENT);
        text(row.x + 52, row.y + 38, *name=='h'?"hello  /  Ответ 451":"longcalc  /  Лимит времени", 1, INK);
    }
    const struct box button = run_button();
    surface(button, 12, running ? FOCUS : ACCENT);
    text(button.x + 16, button.y + 30, running ? "Выполняется" : "Запустить тест", 1, running ? ACCENT : CARD);

    const unsigned x = portrait ? margin() : margin() + app_width() + 16;
    const unsigned y = portrait ? 490 : CARD_Y;
    const unsigned w = portrait ? content_width() : content_width() - app_width() - 16;
    surface((struct box){x, y, w, 270}, 20, CARD);
    text(x + 22, y + 32, "Последний запуск", 0, MUTED);
    if (last_launch) {
        text(x + 22, y + 80, init_program_name(last_launch), 2, INK);
        text(x + 22, y + 111, launch_summary(), 1, launch_result == IMAGE_EXITED && !running ? GOOD : ACCENT);
    } else {
        text(x + 22, y + 80, "Тесты ещё не запускались", 1, INK);
        text(x + 22, y + 111, launch_summary(), 0, MUTED);
    }
    if (last_launch && !running && launch_result == IMAGE_EXITED) {
        rectangle((struct box){x + 22, y + 136, w - 44, 1}, LINE);
        text(x + 22, y + 174, "Результат", 0, MUTED);
        number(x + 22, y + 226, launch_code, 3, INK);
    }
}

static const uint8_t *file_at(unsigned index)
{
    const char *name;
    unsigned length;
    return init_text_at(index, &name, &length);
}

static struct box file_row(unsigned row)
{
    return (struct box){margin() + 12, CARD_Y + 48 + 62 * row,
                        (portrait ? content_width() : 250) - 24, 54};
}

static void document(struct box area, const uint8_t *data, unsigned length)
{
    unsigned x = area.x, y = area.y;
    for (unsigned i = 0; i < length; ++i) {
        char label[3]={(char)data[i],0,0};
        if (data[i]>=128 && i+1<length) label[1]=(char)data[++i];
        const char *cursor=label;
        const unsigned ch=decode(&cursor);
        const unsigned advance = glyph_for(ch, 1)->advance;
        if (ch == '\n' || x + advance > area.x + area.w) {
            x = area.x;
            y += 29;
        }
        if (y >= area.y + area.h) {
            text(area.x, area.y + area.h, "Показана первая страница", 0, MUTED);
            return;
        }
        if (ch != '\n') {

            text(x, y, label, 1, INK);
            x += advance;
        }
    }
}

static void draw_files(void)
{
    text(margin(), TITLE_Y + 16, "Файлы", 3, INK);
    surface((struct box){margin(), CARD_Y, portrait ? content_width() : 250, 184}, 20, CARD);
    text(margin() + 20, CARD_Y + 29, "Только чтение", 0, MUTED);
    for (unsigned row = 0; row < 2; ++row) {
        const char *name;
        unsigned length;
        const unsigned index = first_file + row;
        if (!init_text_at(index, &name, &length))
            break;
        const struct box item = file_row(row);
        if (index == selected_file)
            surface(item, 12, FOCUS);
        text(item.x + 14, item.y + 32, name, 1, INK);
    }
    const struct box panel = portrait ?
        (struct box){margin(), 404, content_width(), 340} :
        (struct box){margin() + 266, CARD_Y, content_width() - 266, 270};
    surface(panel, 20, CARD);
    const char *name;
    unsigned length;
    const uint8_t *data = init_text_at(selected_file, &name, &length);
    if (data) {
        text(panel.x + 22, panel.y + 40, name, 2, INK);
        document((struct box){panel.x + 22, panel.y + 83, panel.w - 44, panel.h - 112},
                 data, length);
    } else {
        text(panel.x + 22, panel.y + 40, "Нет файлов", 1, MUTED);
    }
}

static void draw_system(const struct page_pool *pool)
{
    if(portrait){device_pages=pages_stats(pool);phone_settings(true,0,0);return;}
    text(margin(), TITLE_Y + 16, portrait?"Настройки":"Система", 3, INK);
    if (portrait) {
        setting(490,"Оформление");
        setting(570,"Расставить значки");
        setting(650,"Управление приложениями");
    }
    const struct page_stats stats = pages_stats(pool);
    const char *const names[] = {"Свободно страниц", "Занято страниц", "В резерве", "Прерывания таймера", "Превышения времени"};
    const unsigned values[] = {stats.free, stats.used, stats.reserved, timer_irq_count(), task_timeout_irq_count()};
    surface((struct box){margin(), CARD_Y, content_width(), 270}, 20, CARD);
    for (unsigned i = 0; i < sizeof(values) / sizeof(*values); ++i) {
        const unsigned y = CARD_Y + (portrait?22:44) + (portrait?36:45)*i;
        text(margin() + 22, y, names[i], 1, INK);
        number(width - margin() - 112, y, values[i], 1, ACCENT);
        if (i + 1 < sizeof(values) / sizeof(*values))
            rectangle((struct box){margin() + 22, y + 14, content_width() - 44, 1}, LINE);
    }
    if(portrait) {
        action_button(28,402,202,outline?"Линии":"Плитки",false);
        action_button(250,402,202,automatic?"По времени":dark?"Ночь":"День",false);
    }
}

static void draw_base(const struct page_pool *pool)
{
    rectangle((struct box){0, 0, width, height}, BACKGROUND);
    const unsigned base = margin();
    if (portrait) {
        nav_draw();
        if (view==OVERVIEW) { phone_home(); barrier(); return; }
        text(base,39,"<  На главный экран",1,INK);
        text(360,39,"Закрыть",1,INK);
        if (view==STORE) { draw_store(); barrier(); return; }
        if(view==CHESS||view==CHECKERS){game_ui(true,0,0);barrier();return;}
        if(view==SOKOBAN||view==SUDOKU){puzzle_ui(true,0,0);barrier();return;}
        if (view>=CALC) { draw_tool(); barrier(); return; }
    } else text(base,39,"MEILIS",1,INK);
    if (running) text(portrait?224:width-base-116,38,"Выполняется",0,INK);
    if (keyboard_active || pointer_active) {
        for (unsigned i=0;i<4;i++) {
            if (portrait && i && slot_of(i)==CELLS) continue;
            struct box b=tab(i);
            if ((unsigned)view==i) surface(b,12,FOCUS);
            centered(b.x+b.w/2,b.y+26,!portrait && i==2?"Система":titles[i],0,INK);
        }
    }
    rectangle((struct box){base,108,content_width(),1},LINE);
    switch (view) {
        case OVERVIEW: draw_home(); break;
        case LAUNCHER: draw_apps(); break;
        case DIAGNOSTICS: draw_system(pool); break;
        case FILES: draw_files(); if(portrait)action_button(28,685,424,"Файлы и медиа на Mac",true); break;
        default: break;
    }
    if (!portrait && keyboard_active)
        text(base, 499, "1 Домой    2 Система    3 Тесты    4 Файлы    Стрелки для выбора    Enter для запуска", 0, MUTED);
    barrier();
}

static void draw(const struct page_pool *pool)
{
    entry_sync();
    draw_base(pool);
    if (pane) { panel_draw(); barrier(); }
    if(ringing){draw_ring();barrier();}
}

void screen_init(const struct page_pool *pool)
{
    screen_error = attach();
    if (!screen_error) {
#ifdef MEILIS_SCREEN_VOLUME
        if(portrait){mount_screen();if(volume<0)blocked_programs=3;}
#endif
        if(portrait)civil_init();
#ifdef MEILIS_SCREEN_VOLUME
        if(portrait&&seq&&volume==1)report_layout();
#endif
        keyboard_active = keyboard_init();
        pointer_active = pointer_init();
        if(portrait){
            for(unsigned ck=0;ck<2;ck++){
                setup_board(&games[ck],ck);
                game_mode[ck]=draft_mode[ck]=2;player[ck]=0;inverted[ck]=menu_open[ck]=false;
                remember_move(ck,&games[ck]);
                play(&games[ck],ck,ck?40:52,ck?33:36,QUEEN);
            }
            start_search(&games[1],true,3,123);
            for(unsigned i=0;i<17;i++)search_node();
            slots[4]=CHESS;slots[5]=CHECKERS;view=CHESS;dark=automatic=false;
        }
        draw(pool);
    }
}

#endif
static bool is_inside(struct box box, unsigned x, unsigned y)
{
    return x >= box.x && x < box.x + box.w && y >= box.y && y < box.y + box.h;
}

#ifndef __ANDROID__
static bool launch(struct page_pool *pool)
{
    const struct init_entry *program = init_program_at(selection);
    if (running || view != LAUNCHER || !program)
        return false;
    last_launch = program;
    running = init_program_begin(pool, program);
    if (!running)
        launch_result = IMAGE_FAILED;
    return true;
}

#endif
static bool change_view(enum view next)
{
    if (portrait && next!=OVERVIEW && slot_of(next)==CELLS) return false;
    if (next == view)
        return false;
    section=removing=0;
    typing_note=recipient=no_service=resetting=false;communication_result=browser_result=ADAPT_IDLE;page=0;
    view = next;
    return true;
}

static bool pointer_action(const struct pointer_tap *tap, struct page_pool *pool)
{
    const unsigned x = tap->x * (width - 1) / POINTER_RANGE;
    const unsigned y = tap->y * (height - 1) / POINTER_RANGE;
    const unsigned sx=tap->from_x*(width-1)/POINTER_RANGE;
    const unsigned sy=tap->from_y*(height-1)/POINTER_RANGE;
    if(ringing) {
        if(compact){if(y<105){if(x>395)ringing=0;else compact=false;}return true;}
        if(y>=470&&y<518) {
            if(x<235)due_min[ringing-1]=now/60+5;
            ringing=0;
        }
        return true;
    }
    if (pane) { panel_action(sx,sy,x,y); return true; }
    if (portrait && !editing && sy<54 &&
        (y>sy+55 || (view==OVERVIEW && sx>=170 && sx<310 && y<54))) {
        pane=1; tile_groups.open=0; removing=0; return true;
    }
    if(portrait && sy>=773 && y+60<sy){phone_action(240,785);return true;}
    if(portrait && view!=OVERVIEW && sx<=16 && x>90){phone_back();return true;}
    unsigned distance=(COLS>16||ROWS>24)&&view==OVERVIEW?5:20;
    if (x+distance<sx || sx+distance<x || y+distance<sy || sy+distance<y) {
        if(portrait&&view==SOKOBAN&&!select_level[0]&&!won(false)&&sy>156&&sy<560){
            int dx=(int)x-(int)sx,dy=(int)y-(int)sy;
            push(magnitude(dx)>magnitude(dy)?(dx>0?1:3):(dy>0?2:0));puzzle_commit(false);return true;
        }
        if (!portrait || view!=OVERVIEW) return false;
        unsigned from=CELLS, to=CELLS;
        for (unsigned i=0;i<CELLS;i++) {
            if (is_inside(slot_box(i),sx,sy)) from=i;
            if (is_inside(slot_box(i),x,y)) to=i;
        }
        if(magnified&&(from==CELLS||!slots[from])){
            int cx=(int)grid_x+((int)sx-(int)x)/80,cy=(int)grid_y+((int)sy-(int)y)/80;
            unsigned mx=COLS>4?COLS-4:0,my=ROWS>6?ROWS-6:0;
            grid_x=cx<0?0:(unsigned)cx>mx?mx:(unsigned)cx;
            grid_y=cy<0?0:(unsigned)cy>my?my:(unsigned)cy;return true;
        }
        if (from==CELLS || to==CELLS || from==to || !slots[from]) return false;
        move_slot(from,to);
        moving=CELLS;
        if (!editing) emit_layout();
        return true;
    }
    if (portrait) {
#ifndef __ANDROID__
        if(view==LAUNCHER&&running&&((x>=330&&y<58)||
            (y>=773&&((nav==1&&x>=320)||(nav==2&&x<160))))){
            launch_result=task_launch_close(pool)?IMAGE_CLOSED:IMAGE_FAILED;
            running=false;
        }
#endif
        if (phone_action(x,y)) return true;
        if (view==OVERVIEW || view>=CALC) return false;
    }
    for (unsigned i = 0; i < 4; ++i)
        if (!android && is_inside(tab(i), x, y))
            return change_view((enum view)i);
#ifdef __ANDROID__
    return false;
}
#else
    if (view == OVERVIEW) {
        if (is_inside(home_card(0), x, y))
            return change_view(LAUNCHER);
        if (is_inside(home_card(1), x, y))
            return change_view(FILES);
    }
    if (view == FILES) {
        for (unsigned row = 0; row < 2; ++row) {
            const unsigned index = first_file + row;
            if (is_inside(file_row(row), x, y) && index != selected_file && file_at(index)) {
                selected_file = index;
                return true;
            }
        }
    }
    if (view == LAUNCHER) {
        if (is_inside(run_button(), x, y))
            return launch(pool);
        for (unsigned row = 0; row < APP_ROWS; ++row) {
            const unsigned index = first_app + row;
            if (init_program_at(index) && is_inside(app_row(row), x, y)) {
                if (selection == index)
                    return false;
                selection = index;
                return true;
            }
        }
    }
    return false;
}

static bool keyboard_action(enum keyboard_action action, struct page_pool *pool)
{
    if(ringing&&action!=KEYBOARD_FAILED){ringing=0;return true;}
    if (pane && action!=KEYBOARD_FAILED) { panel_back(); return true; }
    if (editing && action!=KEYBOARD_FAILED) return phone_action(240,786);
    switch (action) {
        case KEYBOARD_OVERVIEW: return change_view(OVERVIEW);
        case KEYBOARD_DIAGNOSTICS: return change_view(DIAGNOSTICS);
        case KEYBOARD_LAUNCHER: return change_view(LAUNCHER);
        case KEYBOARD_FILES: return change_view(FILES);
        case KEYBOARD_PREVIOUS:
            if (view == FILES && selected_file) {
                if (--selected_file < first_file)
                    first_file = selected_file;
                return true;
            }
            if (view != LAUNCHER || !selection)
                return false;
            if (--selection < first_app)
                first_app = selection;
            return true;
        case KEYBOARD_NEXT:
            if (view == FILES && file_at(selected_file + 1)) {
                if (++selected_file >= first_file + 2)
                    first_file = selected_file - 1;
                return true;
            }
            if (view != LAUNCHER || !init_program_at(selection + 1))
                return false;
            if (++selection >= first_app + APP_ROWS)
                first_app = selection - APP_ROWS + 1;
            return true;
        case KEYBOARD_RUN: return launch(pool);
        case KEYBOARD_FAILED:
            keyboard_active = false;
            if (!pointer_active)
                view = OVERVIEW;
            return true;
    }
    return false;
}

void screen_poll(struct page_pool *pool)
{
    bool redraw = false;
    entry_sync();
    if (keyboard_active) {
        struct keyboard_event events[KEYBOARD_BATCH];
        const unsigned count = keyboard_raw_poll(events);
        for (unsigned i = 0; i < count; ++i) {
            const struct keyboard_event *event=&events[i];
            if(event->failed){
                te_blur(&editor);
                for(unsigned j=0;j<TE_KEYS;j++)editor.down[j]=false;
                redraw|=keyboard_action(KEYBOARD_FAILED,pool);break;
            }
            entry_sync();
            bool down=event->code<TE_KEYS&&editor.down[event->code];
            bool focused=editor.token!=0;
            redraw|=te_event(&editor,event->code,event->value);entry_counts();
            if(event->value!=1||down)continue;
            if(portrait&&event->code==1){
                if(ringing)ringing=0;
                else if(pane)panel_back();
                else phone_back();
                redraw=true;
            }else if(!focused){
                enum keyboard_action action;
                if(keyboard_navigation(event->code,&action))redraw|=keyboard_action(action,pool);
            }
        }
    }
    if (pointer_active) {
        struct pointer_tap taps[KEYBOARD_BATCH];
        const unsigned count = pointer_poll(taps, &pointer_active);
        for (unsigned i = 0; i < count; ++i) {
            redraw |= pointer_action(&taps[i], pool);
            entry_sync();
        }
        if (!pointer_active) {
            if (!keyboard_active)
                view = OVERVIEW;
            redraw = true;
        }
    }
    if(portrait&&!screen_error){redraw|=tick_clock();redraw|=tick_game();}
    if (redraw)
        draw(pool);
}

void screen_step(struct page_pool *pool)
{
    if (!running)
        return;
    const enum image_result result = task_launch_step(pool, &launch_code);
    if (result != IMAGE_RUNNING) {
        running = false;
        launch_result = result;
        draw(pool);
    }
}

void screen_adaptive_report(void)
{
    entry_sync();
    console_write("input: focus=");console_decimal(editor.token?editor.field.id:0);
    console_write(" bytes=");console_decimal(editor.token?editor.field.length:0);
    console_write(" cursor=");console_decimal(editor.token?editor.field.cursor:0);
    console_write(" anchor=");console_decimal(editor.token?editor.field.anchor:0);
    console_write(" layout=");console_write(editor.layout==TI_JCUKEN?"ru":"en");
    console_write(" upper=");console_decimal(editor.upper);console_line("");
    console_write("organizer: active=");console_decimal(organizer.active);
    console_write(" composing=");console_decimal(organizer.composing);
    console_write(" kind=");console_decimal(organizer.kind);
    console_write(" count=");console_decimal(ou_count(&organizer));
    console_write(" page=");console_decimal(organizer.page);
    console_write(" result=");console_decimal(organizer.result);
    console_write(" completed=");console_decimal(organizer.draft.completed);
    console_write(" due=");console_decimal((uint32_t)organizer.draft.due_utc);
    console_write(" delivery=absent persistence=absent");console_line("");
    console_write("tile-groups: active=");
    console_decimal((tile_groups.store.groups[0].active?1:0)|(tile_groups.store.groups[1].active?2:0));
    console_write(" open=");console_decimal(tile_groups.open);
    console_write(" selected=");console_decimal(tile_groups.selected);
    console_write(" renaming=");console_decimal(tile_groups.renaming);
    console_write(" deleting=");console_decimal(tile_groups.deleting);
    console_write(" owners=");
    for(unsigned id=1;id<=TG_ACTIONS;id++)console_putc('0'+tg_owner(&tile_groups.store,id));
    console_write(" persistence=absent");console_line("");
    console_write("panel-effects: reduced=");console_decimal(reduced_effects);
    console_write(" persistence=absent");console_line("");
    static const char *const states[]={"unknown","unavailable","local","session","external","failed"};
    static const char *const results[]={"idle","need-number","need-text","bad-text","unavailable","failed","requested"};
    console_write("adaptive: private-v1 section=");console_decimal(section);
    console_write(" communication=");console_write(results[communication_result]);
    console_write(" browser=");console_line(results[browser_result]);
    for(unsigned i=0;i<ADAPT_COUNT;i++){
        struct adaptive_status status=service_info((enum adaptive_service)i);
        console_write("service ");console_decimal(i);console_putc(' ');console_write(states[status.state]);
        console_write(" bridge=");console_decimal(status.request);console_line("");
    }
}

void screen_refresh(const struct page_pool *pool)
{
    if (screen_error) {
        console_write("screen: unavailable: ");
        console_line(screen_error);
        return;
    }
    draw(pool);
    console_write("screen: ramfb ");
    console_decimal(width);
    console_putc('x');
    console_decimal(height);
    console_write(" free=");
    console_decimal(pages_stats(pool).free);
    console_write(" timer_test_irqs=");
    console_decimal(timer_irq_count());
    console_write(" task_timeout_irqs=");
    console_decimal(task_timeout_irq_count());
    if (keyboard_active || pointer_active) {
        console_write(" view=");
        const char *const labels[] = {"overview", "launcher", "diagnostics", "files", "calc", "dial", "watch", "store","","","chess","checkers","calendar","sms","browser","sokoban","sudoku"};
        console_write(labels[view]);
        if(ringing){console_write(" ringing=");console_decimal(ringing);}
        if(view==SOKOBAN||view==SUDOKU)console_write(won(view==SUDOKU)?" solved":" playing");
        if(view==CHESS||view==CHECKERS){console_write(" moves=");console_decimal(games[view==CHECKERS].turn);}
        if(view==SMS){console_write(" bytes=");console_decimal(letters);}
        if (pane) { console_write(" panel="); console_decimal(pane); }
        if (view==CALC) {
            console_write(" value=");
            if (arithmetic_error) console_write("error");
            else {
                char value[24];decimal(value,input,-1);console_write(value);
            }
        }
        if (view==DIAL) { console_write(" digits="); console_decimal(digits); }
        if (view==WATCH) console_write(ticking?" ticking":" stopped");
        if (view == FILES) {
            const char *name;
            unsigned length;
            if (init_text_at(selected_file, &name, &length)) {
                console_write(" selected=");
                console_write(name);
            }
        }
    }
    if (running && view != LAUNCHER)
        console_write(" launch=RUNNING");
    if (view == LAUNCHER) {
        const struct init_entry *selected = init_program_at(selection);
        console_write(" selected=");
        console_write(selected ? init_program_name(selected) : "none");
        if (last_launch) {
            console_write(" last=");
            console_write(init_program_name(last_launch));
        }
        console_write(" state=");
        console_write(launch_status());
        if (last_launch && !running && launch_result == IMAGE_EXITED) {
            console_write(" result=");
            console_decimal(launch_code);
        }
    }
    console_line("");
}

#endif

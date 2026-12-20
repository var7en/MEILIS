#include "early.h"

enum {
    HEADER_SIZE = 16,
    NAME_SIZE = 16,
    ENTRY_SIZE = NAME_SIZE + 12,
    MAX_ENTRIES = 8,
    MAX_IMAGE = 16384,
    MAX_TEXT = 1024,
    TEXT_FILE = 1,
    USER_PROGRAM = 2,
};

extern const uint8_t init_image_start[], init_image_end[];

struct init_entry {
    const char *name;
    const uint8_t *data;
    uint32_t length;
    uint32_t kind;
};

static struct init_entry entries[MAX_ENTRIES];
static uint32_t entry_count;

static uint32_t le32(const uint8_t *bytes)
{
    return bytes[0] | (uint32_t)bytes[1] << 8 |
           (uint32_t)bytes[2] << 16 | (uint32_t)bytes[3] << 24;
}

static bool atom(uint8_t ch)
{
    return (ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9');
}

static bool valid_name(const uint8_t *name)
{
    if (!atom(name[0]))
        return false;
    unsigned i = 1;
    while (i < NAME_SIZE && (atom(name[i]) || name[i] == '.' || name[i] == '_' || name[i] == '-'))
        ++i;
    if (i == NAME_SIZE)
        return false;
    while (i < NAME_SIZE) {
        if (name[i++] != 0)
            return false;
    }
    return true;
}

static bool same_name(const char *left, const char *right)
{
    while (*left && *left == *right) {
        ++left;
        ++right;
    }
    return *left == *right;
}

static bool text_valid(const uint8_t *data, uint32_t length)
{
    if (length > MAX_TEXT)
        return false;
    for (uint32_t i = 0; i < length; ++i) {
        if ((data[i]==0xd0 || data[i]==0xd1) && i+1<length) {
            unsigned code=((data[i]&31)<<6) | (data[i+1]&63);
            if ((data[i+1]&192)!=128 || !((code>=1040 && code<=1103) || code==1025 || code==1105))
                return false;
            ++i;
            continue;
        }
        if (data[i] != '\n' && (data[i] < 32 || data[i] > 126))
            return false;
    }
    return true;
}

unsigned blocked_programs;
bool init_image_check(void)
{
    unsigned size=(uintptr_t)init_image_end-(uintptr_t)init_image_start;
    return size<=MAX_IMAGE && crc32_bytes(init_image_start,size)==MEILIS_INIT_CRC;
}
bool init_image_validate(void)
{
    entry_count = 0; /* No entry is visible until the whole image validates. */
    if(!init_image_check())return false;
    const uint8_t *image = init_image_start;
    const uintptr_t size = (uintptr_t)init_image_end - (uintptr_t)init_image_start;
    if (size < HEADER_SIZE || size > MAX_IMAGE || le32(image) != 0x494e494d ||
        le32(image + 4) != 0 || le32(image + 8) != size)
        return false;
    const uint32_t count = le32(image + 12);
    if (!count || count > MAX_ENTRIES || count > (size - HEADER_SIZE) / ENTRY_SIZE)
        return false;
    uint32_t next = HEADER_SIZE + ENTRY_SIZE * count;
    for (uint32_t i = 0; i < count; ++i) {
        const uint8_t *entry = image + HEADER_SIZE + ENTRY_SIZE * i;
        const uint32_t kind = le32(entry + NAME_SIZE);
        const uint32_t offset = le32(entry + NAME_SIZE + 4);
        const uint32_t length = le32(entry + NAME_SIZE + 8);
        /* Contiguous payloads are required: rejects overlap, gaps, and
           pointers into the directory without doing offset+length first. */
        if (!valid_name(entry) || offset != next || !length || length > size - next)
            return false;
        const uint8_t *data = image + next;
        if (kind == TEXT_FILE) {
            if (!text_valid(data, length))
                return false;
        } else if (kind != USER_PROGRAM || length > PAGE_SIZE || length % 4) {
            return false;
        }
        const char *name = (const char *)entry;
        for (uint32_t j = 0; j < i; ++j) {
            if (same_name(entries[j].name, name))
                return false;
        }
        entries[i] = (struct init_entry){name, data, length, kind};
        next += length;
    }
    if (next != size)
        return false;
    entry_count = count;
    return true;
}

static const struct init_entry *find(const char *name)
{
    for (uint32_t i = 0; i < entry_count; ++i) {
        if (same_name(entries[i].name, name))
            return &entries[i];
    }
    console_line("error: no such file");
    return 0;
}

void init_image_list(void)
{
    for (uint32_t i = 0; i < entry_count; ++i) {
        console_write(entries[i].kind == TEXT_FILE ? "file " : "exec ");
        console_line(entries[i].name);
    }
}

void init_image_cat(const char *name)
{
    const struct init_entry *file = find(name);
    if (!file)
        return;
    if (file->kind != TEXT_FILE) {
        console_line("error: not a text file");
        return;
    }
    for (uint32_t i = 0; i < file->length; ++i) {
        if (file->data[i] == '\n')
            console_putc('\r');
        console_putc((char)file->data[i]);
    }
    if (file->data[file->length - 1] != '\n')
        console_line("");
}

static const struct init_entry *find_program(const char *name)
{
    const struct init_entry *file = find(name);
    if (!file)
        return 0;
    if (file->kind != USER_PROGRAM) {
        console_line("error: not executable");
        return 0;
    }
    return file;
}

const struct init_entry *init_program_at(unsigned index)
{
    for (uint32_t i = 0; i < entry_count; ++i) {
        if (entries[i].kind != USER_PROGRAM)
            continue;
        if (index == 0)
            return &entries[i];
        --index;
    }
    return 0;
}

const uint8_t *init_text_at(unsigned index, const char **name, unsigned *length)
{
    for (uint32_t i = 0; i < entry_count; ++i) {
        if (entries[i].kind != TEXT_FILE)
            continue;
        if (index == 0) {
            *name = entries[i].name;
            *length = entries[i].length;
            return entries[i].data;
        }
        --index;
    }
    return 0;
}

const char *init_program_name(const struct init_entry *program)
{
    return program->name;
}

static bool permitted(const struct init_entry *program)
{
    if(!program || program->kind!=USER_PROGRAM || !init_image_check())return false;
    for(unsigned i=0;i<MAX_ENTRIES;i++)
        if(init_program_at(i)==program)return !(blocked_programs&(1u<<i));
    return false;
}
bool init_program_begin(struct page_pool *pool, const struct init_entry *program)
{
    return permitted(program) && task_launch_begin(pool, program->data, program->length);
}

enum image_result init_program_run(struct page_pool *pool, const struct init_entry *program,
                                   uint32_t *code)
{
    if (!permitted(program))
        return IMAGE_FAILED;
    return task_run_image(pool, program->data, program->length, code);
}

void init_image_run(struct page_pool *pool, const char *name)
{
    const struct init_entry *file = find_program(name);
    if (!file)
        return;
    uint32_t code;
    const enum image_result result = init_program_run(pool, file, &code);
    if (result == IMAGE_TIMED_OUT) {
        console_line("run: time budget exceeded resources=released");
        return;
    }
    if (result != IMAGE_EXITED) {
        console_line("error: program launch or exit failed");
        return;
    }
    console_write("run: exit result=");
    console_decimal(code);
    console_line(" resources=released");
}

static void queue_status(const struct init_entry *program, const char *status)
{
    console_write("queue: ");
    console_write(program->name);
    console_write(" ");
    console_write(status);
}

void init_image_queue(struct page_pool *pool, const char *first, const char *second)
{
    const struct init_entry *programs[2];
    programs[0] = find_program(first);
    if (!programs[0])
        return;
    programs[1] = find_program(second);
    if (!programs[1])
        return;

    for (unsigned i = 0; i < 2; ++i)
        queue_status(programs[i], "ready\r\n");
    for (unsigned i = 0; i < 2; ++i) {
        const struct init_entry *program = programs[i];
        queue_status(program, "running\r\n");
        uint32_t code;
        const enum image_result result = init_program_run(pool, program, &code);
        if (result == IMAGE_EXITED) {
            queue_status(program, "done result=");
            console_decimal(code);
            console_line(" resources=released");
        } else if (result == IMAGE_TIMED_OUT) {
            queue_status(program, "timed-out resources=released\r\n");
        } else {
            queue_status(program, "failed\r\n");
            return;
        }
    }
}

#ifndef MEILIS_EARLY_H
#define MEILIS_EARLY_H

#include <stdbool.h>
#include <stdint.h>

enum {
    RAM_BASE = 0x40000000,
    RAM_END = 0x60000000,
    PAGE_SIZE = 4096,
    EARLY_POOL_BASE = 0x40400000,
    EARLY_POOL_END = EARLY_POOL_BASE + 4 * PAGE_SIZE,
    EARLY_POOL_RESERVED = EARLY_POOL_BASE + PAGE_SIZE,
    EARLY_POOL_GUARD = 0x47554152,
    MAP_PROBE_BASE = 0x40600000,
    FRAMEBUFFER_BASE = 0x40800000,
    FRAMEBUFFER_BYTES = 2 * 1024 * 1024,
    MAX_RESERVES = 5,
    BOOT_MAGIC = 0x53494c4d,
    VIRT_PROFILE = 1,
};

struct range {
    uint32_t base;
    uint32_t size;
};

/* Private to this image and adapter. No public or persistent ABI. */
struct boot_record {
    uint32_t magic, version, length, profile, count;
    struct range ram;
    struct range reserved[MAX_RESERVES];
};

enum { POOL_PAGES = (EARLY_POOL_END - EARLY_POOL_BASE) / PAGE_SIZE };

/* Private single-CPU early allocator state, not application capabilities. */
struct page_pool {
    uint32_t reserved_mask;
    uint32_t owner[POOL_PAGES];
};

struct page_stats {
    uint32_t free, used, reserved;
};

struct mmu_context {
    uint32_t ttbcr, ttbr0, dacr, sctlr;
};

enum {
    MMU_SECTION_SHIFT = 20,
    MMU_L1_ENTRIES = 4096,
    MMU_IMAGE_SECTION = 0x40200000,
    MMU_KERNEL_SECTION = 2 | (1u << 10) | (1u << 12),
    GIC_BASE = 0x08000000,
    MMU_KERNEL_DEVICE = 2 | (1u << 10) | (1u << 2) | (1u << 4) | (1u << 16),
};

extern char image_start[], image_end[], handoff_start[], handoff_end[];
void console_init(void);
void console_putc(char byte);
void console_write(const char *text);
void console_line(const char *text);
enum { CONSOLE_NO_BYTE = -2 };
int console_try_getc(void);
uint32_t elapsed_seconds(uint64_t ticks, uint32_t frequency);

uint64_t timer_ticks(void);
uint32_t timer_frequency(void);
uint32_t timer_irq_count(void);
uint32_t task_timeout_irq_count(void);
bool timer_self_check(void);
void task_timer_start(uint32_t interval, bool final_interval);
bool task_timer_finish(void);
enum translation_result { TRANSLATION_OK, TRANSLATION_FAILED, MAP_PROTECTION_FAILED };
enum translation_result translation_self_check(const volatile struct boot_record *record);
void mmu_enter(const uint32_t *table, struct mmu_context *previous);
void mmu_leave(const struct mmu_context *previous);
void pages_init(struct page_pool *pool, const volatile struct boot_record *record);
struct page_stats pages_stats(const struct page_pool *pool);
void screen_init(const struct page_pool *pool);
void screen_refresh(const struct page_pool *pool);
void screen_adaptive_report(void);
void screen_step(struct page_pool *pool);
void screen_poll(struct page_pool *pool);
enum { KEYBOARD_BATCH = 32 };
enum keyboard_action {
    KEYBOARD_OVERVIEW, KEYBOARD_DIAGNOSTICS, KEYBOARD_LAUNCHER,
    KEYBOARD_FILES, KEYBOARD_PREVIOUS, KEYBOARD_NEXT, KEYBOARD_RUN, KEYBOARD_FAILED,
};
bool keyboard_init(void);
struct keyboard_event { uint16_t code; uint8_t value; bool failed; };
unsigned keyboard_raw_poll(struct keyboard_event events[static KEYBOARD_BATCH]);
bool keyboard_navigation(uint16_t code, enum keyboard_action *action);
unsigned keyboard_poll(enum keyboard_action actions[static KEYBOARD_BATCH]);
struct pointer_tap { uint16_t x, y, from_x, from_y; };
enum { POINTER_RANGE = 0x7fff };
bool pointer_init(void);
unsigned pointer_poll(struct pointer_tap taps[static KEYBOARD_BATCH], bool *active);
bool pages_invariants(const struct page_pool *pool, const volatile struct boot_record *record);
bool pages_self_check(struct page_pool *pool);
uintptr_t pages_acquire(struct page_pool *pool, uint32_t owner);
bool pages_release(struct page_pool *pool, uint32_t owner, uintptr_t base);
bool task_launch_active(void);
bool task_launch_close(struct page_pool *pool);
bool task_launch_begin(struct page_pool *pool, const uint8_t *bytes, uint32_t length);
bool task_run(struct page_pool *pool, bool check);
bool task_run_supervisor(struct page_pool *pool, uint32_t argument, uint64_t *result);
uint64_t supervisor_svc(uintptr_t request, uint32_t length);
bool supervisor_slice_run(struct page_pool *pool);
enum image_result { IMAGE_EXITED, IMAGE_TIMED_OUT, IMAGE_FAILED, IMAGE_RUNNING, IMAGE_CLOSED };
enum image_result task_launch_step(struct page_pool *pool, uint32_t *exit_code);
enum image_result task_run_image(struct page_pool *pool, const uint8_t *bytes, uint32_t length,
                                 uint32_t *exit_code);
extern unsigned blocked_programs;
bool init_image_check(void);
bool init_image_validate(void);
struct init_entry;
const struct init_entry *init_program_at(unsigned index);
const char *init_program_name(const struct init_entry *program);
bool init_program_begin(struct page_pool *pool, const struct init_entry *program);
enum image_result init_program_run(struct page_pool *pool, const struct init_entry *program,
                                   uint32_t *code);
const uint8_t *init_text_at(unsigned index, const char **name, unsigned *length);
void init_image_list(void);
void init_image_cat(const char *name);
void init_image_run(struct page_pool *pool, const char *name);
void init_image_queue(struct page_pool *pool, const char *first, const char *second);
void disk_info(void);
void disk_read(uint32_t sector);
enum { BLOCK_SECTOR_SIZE = 512 };
enum block_result { BLOCK_OK, BLOCK_UNAVAILABLE, BLOCK_OUT_OF_RANGE };
#ifdef MEILIS_SCREEN_VOLUME
bool block_layout_write(uint32_t sector,const uint8_t input[static 512]);
bool block_layout_flush(void);
#endif
bool block_capacity(uint32_t *sectors);
enum block_result block_read_sector(uint32_t sector, uint8_t output[static BLOCK_SECTOR_SIZE]);
void block_report(enum block_result result);
uint32_t crc32_bytes(const uint8_t *bytes, uint32_t size);
#ifdef MEILIS_PERSIST_EXPERIMENT
enum block_result block_experiment_write(uint32_t sector, const uint8_t input[static BLOCK_SECTOR_SIZE]);
enum block_result block_experiment_flush(void);
enum { NAMESPACE_BANK_SECTORS = 130, NAMESPACE_SCRATCH_SECTORS = 262 };
void namespace_get(void);
void namespace_cat(const char *name);
void namespace_set(char *arguments);
bool disk_validate_snapshot(const uint8_t *image, uint32_t sectors);
bool disk_valid_file_name(const uint8_t name[static 16]);
void persist_get(void);
void persist_set(const char *value);
#endif
void disk_list_files(void);
void disk_cat_file(const char *name);
void console_decimal(uint32_t value);
_Noreturn void console_run(const volatile struct boot_record *record, struct page_pool *pool,
                           uint64_t boot_ticks);
unsigned probe_undefined(void);
_Noreturn void stop(void);
_Noreturn void kernel_entry(uintptr_t address);

#endif

#include <stdbool.h>
#include <stdint.h>
#include "guest_support.h"

#define RIGHT_READ 1u
#define RIGHT_WRITE 2u
#define RIGHT_COMMIT 4u

enum state { CREATED, STARTING, ACTIVE, STOPPING, EXITED, REAPED };
enum result { COMMITTED, NOT_COMMITTED, UNCERTAIN };

struct fixture {
    bool security_ready;
    enum state state;
    uint32_t root_rights;
    uint32_t child_rights;
    bool root_live;
    bool child_live;
    uint8_t queued[64];
    uint32_t queued_size;
    uint8_t committed[16];
    uint32_t committed_size;
};

static bool can_use(const struct fixture *f, uint32_t rights)
{
    return f->child_live && (f->child_rights & rights) == rights;
}

static bool start_sensitive(struct fixture *f)
{
    if (!f->security_ready || f->state != CREATED) return false;
    f->state = STARTING;
    return true;
}

static bool ready(struct fixture *f)
{
    if (f->state != STARTING) return false;
    f->state = ACTIVE;
    return true;
}

static bool stop(struct fixture *f)
{
    if (f->state != ACTIVE) return false;
    f->state = STOPPING;
    return true;
}

static bool exit_service(struct fixture *f)
{
    if (f->state != STOPPING) return false;
    f->state = EXITED;
    return true;
}

static bool reap(struct fixture *f)
{
    if (f->state != EXITED) return false;
    f->state = REAPED;
    return true;
}

static bool send_copy(struct fixture *f, const uint8_t *source, uint32_t length)
{
    uint32_t i;
    if (!can_use(f, RIGHT_WRITE) || length > sizeof(f->queued)) return false;
    for (i = 0; i < length; ++i) f->queued[i] = source[i];
    f->queued_size = length;
    return true;
}

static enum result commit(struct fixture *f, const uint8_t *draft, uint32_t length, enum result outcome)
{
    uint32_t i;
    if (!can_use(f, RIGHT_COMMIT) || length > sizeof(f->committed)) return NOT_COMMITTED;
    if (outcome == COMMITTED) {
        for (i = 0; i < length; ++i) f->committed[i] = draft[i];
        f->committed_size = length;
    }
    return outcome;
}

int guest_main(void)
{
    struct fixture f = {0};
    uint8_t first[] = {'v', '1'};
    uint8_t later[] = {'v', '2'};
    uint8_t message[] = {'h', 'e', 'l', 'l', 'o'};

    CHECK(!start_sensitive(&f));
    f.security_ready = true;
    CHECK(start_sensitive(&f));
    CHECK(ready(&f));
    CHECK(stop(&f));
    CHECK(exit_service(&f));
    CHECK(reap(&f));
    CHECK(f.state == REAPED);

    f.root_rights = RIGHT_READ | RIGHT_WRITE | RIGHT_COMMIT;
    f.child_rights = RIGHT_READ | RIGHT_WRITE;
    f.root_live = true;
    f.child_live = true;
    CHECK((f.child_rights & ~f.root_rights) == 0u);
    CHECK(!can_use(&f, RIGHT_COMMIT));
    f.root_live = false;
    f.child_live = false;
    CHECK(!can_use(&f, RIGHT_READ));

    f.child_live = true;
    f.child_rights = RIGHT_WRITE | RIGHT_COMMIT;
    CHECK(send_copy(&f, message, sizeof(message)));
    message[0] = 'x';
    CHECK(f.queued_size == sizeof(message));
    CHECK(f.queued[0] == 'h' && f.queued[4] == 'o');
    CHECK(!send_copy(&f, message, 65));

    CHECK(commit(&f, first, sizeof(first), COMMITTED) == COMMITTED);
    CHECK(f.committed_size == sizeof(first) && f.committed[0] == 'v' && f.committed[1] == '1');
    CHECK(commit(&f, later, sizeof(later), NOT_COMMITTED) == NOT_COMMITTED);
    CHECK(f.committed[1] == '1');
    CHECK(commit(&f, later, sizeof(later), UNCERTAIN) == UNCERTAIN);
    CHECK(f.committed[1] == '1');

    puts("D-13 common-contract directed fixture PASS");
    guest_exit(0);
}

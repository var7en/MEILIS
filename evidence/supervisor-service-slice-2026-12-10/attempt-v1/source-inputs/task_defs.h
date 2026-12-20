#ifndef MEILIS_TASK_DEFS_H
#define MEILIS_TASK_DEFS_H

/* Image-local contract shared by the C launcher and ARM exception code. */
#define TASK_CODE_VA 0x10000000
#define TASK_STACK_TOP 0x10002000
#define TASK_GUARD_VA TASK_STACK_TOP
#define TASK_EXIT_CALL 1
#define TASK_SUPERVISOR_CALL 3
#define TASK_OK 0
#define TASK_BAD_CALL 1
#define TASK_UNMAPPED_READ 2
#define TASK_EXECUTABLE_WRITE 3
#define TASK_KERNEL_READ 4
#define TASK_OTHER_EXCEPTION 5
#define TASK_TIMEOUT 6
#define TASK_PAUSED 7

#endif

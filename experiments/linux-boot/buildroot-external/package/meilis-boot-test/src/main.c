#include <stddef.h>
#include <unistd.h>

int main(void)
{
	static const char marker[] = "MEILIS_LINUX_BOOT_OK\n";
	const ssize_t written = write(STDOUT_FILENO, marker, sizeof(marker) - 1);

	return written == (ssize_t)(sizeof(marker) - 1) ? 0 : 1;
}

"""Minimal Unix-socket NBD fixture for a deterministic second FLUSH error."""

from contextlib import contextmanager
import errno
import os
import socket
import struct
from threading import Thread


def serve(connection, disk, check_flush=None):
    flushes = 0
    with connection, connection.makefile("rb") as incoming, disk.open("r+b", buffering=0) as file:
        def read(size):
            data = incoming.read(size)
            if len(data) != size:
                raise EOFError("short NBD request")
            return data

        def send(format, *values):
            connection.sendall(struct.pack(format, *values))

        option_magic = 0x49484156454F5054
        transmission_flags = 1 | 4  # HAS_FLAGS | SEND_FLUSH
        size = disk.stat().st_size
        send(">QQH", 0x4E42444D41474943, option_magic, 3)
        client_flags, = struct.unpack(">I", read(4))
        while True:
            magic, option, length = struct.unpack(">QII", read(16))
            if magic != option_magic or length > 4096:
                raise ValueError("invalid NBD option")
            read(length)
            if option == 1:  # EXPORT_NAME
                send(">QH", size, transmission_flags)
                if not client_flags & 2:
                    connection.sendall(bytes(124))
                break
            if option in (6, 7):  # INFO, GO
                send(">QIIIHQH", 0x3E889045565A9, option, 3, 12, 0, size, transmission_flags)
                send(">QIIIHIII", 0x3E889045565A9, option, 3, 14, 3, 512, 4096, 1048576)
                send(">QIII", 0x3E889045565A9, option, 1, 0)
                if option == 7:
                    break
            else:
                send(">QIII", 0x3E889045565A9, option, 0x80000001, 0)

        while True:
            header = incoming.read(28)
            if not header:
                break
            magic, flags, operation, handle, offset, length = struct.unpack(">IHHQQI", header)
            if magic != 0x25609513 or flags or offset + length > size:
                raise ValueError("invalid NBD request")
            if operation == 2:  # DISC
                break
            error, payload = 0, b""
            if operation == 0:  # READ
                file.seek(offset)
                payload = file.read(length)
            elif operation == 1:  # WRITE
                file.seek(offset)
                if file.write(read(length)) != length:
                    raise OSError("short fixture write")
            elif operation == 3:  # FLUSH
                flushes += 1
                if check_flush is not None:
                    check_flush(flushes, disk.read_bytes())
                elif flushes <= 2:
                    file.seek(512)
                    published = file.read(8) == b"MEILTX01"
                    if published != (flushes == 2):
                        raise ValueError("descriptor write must fall between the two FLUSH requests")
                if flushes == 2:
                    error = errno.EIO
                else:
                    os.fsync(file.fileno())
            else:
                error = errno.EINVAL
            send(">IIQ", 0x67446698, error, handle)
            if payload:
                connection.sendall(payload)
    # QEMU can flush again as it closes the backend.
    if flushes < 2:
        raise ValueError(f"second FLUSH was never issued: saw {flushes}")


@contextmanager
def second_flush_fault(disk, address, check_flush=None):
    errors = []
    with socket.socket(socket.AF_UNIX) as listener:
        listener.bind(str(address))
        listener.listen(1)
        listener.settimeout(8)

        def worker():
            try:
                connection, _ = listener.accept()
                connection.settimeout(8)
                serve(connection, disk, check_flush)
            except Exception as error:
                errors.append(error)

        thread = Thread(target=worker, daemon=True)
        thread.start()
        try:
            yield address
        finally:
            thread.join(timeout=9)
            address.unlink(missing_ok=True)
        if thread.is_alive():
            raise RuntimeError("NBD fixture did not exit")
        if errors:
            raise errors[0]

import ctypes
import ctypes.util


def release_freed_memory() -> None:
    # Kembalikan halaman heap yang sudah dibebaskan ke OS setelah alokasi startup.
    try:
        libc = ctypes.CDLL(ctypes.util.find_library("c") or "libc.so.6")
        libc.malloc_trim(0)
    except (OSError, AttributeError):
        pass

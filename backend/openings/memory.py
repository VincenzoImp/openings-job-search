"""Give freed heap memory back to the operating system after a background task."""

import ctypes
import ctypes.util


def _malloc_trim():
    """glibc's malloc_trim, or None with another C library (macOS, musl)."""
    try:
        trim = ctypes.CDLL(ctypes.util.find_library("c") or "libc.so.6").malloc_trim
    except OSError, AttributeError:
        return None
    trim.argtypes = [ctypes.c_size_t]
    trim.restype = ctypes.c_int
    return trim


MALLOC_TRIM = _malloc_trim()


def release():
    """Return the free pages of every malloc arena to the system; True when some were.

    A collection parses listings of many megabytes. glibc keeps the freed memory in
    the arena of the thread that used it, so a long-running server grows by the
    largest past collections. Trimming after each task keeps its resident memory
    near what it really holds.
    """
    return bool(MALLOC_TRIM(0)) if MALLOC_TRIM else False

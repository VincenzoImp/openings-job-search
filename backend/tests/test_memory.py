"""Freed heap memory goes back to the system where the C library supports it."""

import platform

from openings import memory


def test_release_trims_with_glibc_and_is_a_no_op_elsewhere():
    if platform.system() == "Linux" and platform.libc_ver()[0] == "glibc":
        assert memory.MALLOC_TRIM is not None
        bytearray(64 * 1024 * 1024)  # a large temporary, freed at once
        assert isinstance(memory.release(), bool)
    else:
        assert memory.MALLOC_TRIM is None
        assert memory.release() is False


def test_release_without_glibc_does_nothing(monkeypatch):
    monkeypatch.setattr(memory, "MALLOC_TRIM", None)
    assert memory.release() is False

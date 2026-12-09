"""A per-user OS lock, inherited by measured processes across controller exits."""

import fcntl
import os
import stat
from contextvars import ContextVar
from pathlib import Path


class Busy(ValueError):
    pass


_active_fd = ContextVar("measurement_lock_fd", default=None)


class Lease:
    def __init__(self, file):
        self.file = file

    def __enter__(self):
        self.token = _active_fd.set(self.file.fileno())
        return self

    def __exit__(self, *args):
        _active_fd.reset(self.token)
        self.close()

    def close(self):
        self.file.close()


def inherited_fds():
    fd = _active_fd.get()
    return () if fd is None else (fd,)


def lock_host():
    folder = Path("/tmp") / f"greenbench-lock-{os.getuid()}"
    folder.mkdir(mode=0o700, exist_ok=True)
    info = folder.lstat()
    if (
        not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or info.st_mode & 0o077
    ):
        raise ValueError(
            "Measurement lock directory has incompatible ownership or permissions"
        )
    file = os.fdopen(
        os.open(folder / "package.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600),
        "r+",
    )
    try:
        fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        file.close()
        raise Busy("Another campaign, calibration or correctness check holds the host")
    return Lease(file)

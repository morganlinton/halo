"""Evaluate one candidate on in-memory fixture copies after denying filesystem and network access."""

import base64
import ctypes
import ctypes.util
import errno
import json
import os
import resource
import socket
import sqlite3
import sys

# This file is started with python -I. Only stdin, stdout and stderr are inherited.
ALLOWED_FUNCTIONS = frozenset(
    "abs avg cast ceil ceiling char coalesce concat count date datetime dense_rank first_value floor "
    "glob group_concat ifnull iif instr julianday lag last_value lead length like lower ltrim max min "
    "nullif percent_rank rank replace round row_number rtrim sign strftime substr substring sum time "
    "total trim typeof unixepoch upper".split()
)


def restrict_process():
    if sys.platform == "darwin":
        lib = ctypes.CDLL("/usr/lib/libsandbox.dylib")
        profile = b"(version 1)(allow default)(deny file*)(deny network*)(deny process-fork)(deny process-exec)"
        error = ctypes.c_char_p()
        if lib.sandbox_init(profile, 0, ctypes.byref(error)):
            raise RuntimeError("macOS sandbox refused the worker profile")
    elif sys.platform.startswith("linux"):
        libname = ctypes.util.find_library("seccomp")
        if not libname:
            raise RuntimeError("libseccomp is required")
        lib = ctypes.CDLL(libname)
        lib.seccomp_init.restype = ctypes.c_void_p
        context = ctypes.c_void_p(lib.seccomp_init(0x00050000 | errno.EPERM))
        if not context:
            raise RuntimeError("seccomp initialization failed")
        allowed = (
            "read write close brk mmap mmap2 munmap mremap mprotect madvise futex "
            "clock_gettime clock_gettime64 gettimeofday rt_sigreturn rt_sigprocmask "
            "getpid gettid exit exit_group"
        ).split()
        for name in allowed:
            number = lib.seccomp_syscall_resolve_name(name.encode())
            if number >= 0 and lib.seccomp_rule_add(context, 0x7FFF0000, number, 0):
                raise RuntimeError("seccomp allowlist failed")
        if lib.seccomp_load(context):
            raise RuntimeError("seccomp load failed")
        lib.seccomp_release(context)
    else:
        raise RuntimeError("Supported sandbox platforms are macOS and Linux")

    try:
        os.close(os.open("/etc/passwd", os.O_RDONLY))
    except PermissionError:
        pass
    else:
        raise RuntimeError("filesystem restriction inactive")
    try:
        # macOS may allow socket creation but denies connecting.
        with socket.socket() as probe:
            probe.connect(("127.0.0.1", 9))
    except PermissionError:
        pass
    else:
        raise RuntimeError("network restriction inactive")


def open_fixture(data):
    conn = sqlite3.connect(":memory:")
    conn.deserialize(base64.b64decode(data))
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
    conn.executescript(
        "PRAGMA hard_heap_limit=33554432; PRAGMA temp_store=MEMORY; PRAGMA trusted_schema=OFF; PRAGMA query_only=ON;"
    )
    for name, n in (
        ("LENGTH", 65536),
        ("SQL_LENGTH", 8192),
        ("COLUMN", 40),
        ("EXPR_DEPTH", 64),
        ("COMPOUND_SELECT", 12),
        ("VDBE_OP", 20000),
        ("ATTACHED", 0),
    ):
        conn.setlimit(getattr(sqlite3, "SQLITE_LIMIT_" + name), n)

    def authorize(op, a, b, db, trigger):
        ok = (
            op in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_RECURSIVE)
            or (op == sqlite3.SQLITE_READ and a in tables)
            or (op == sqlite3.SQLITE_FUNCTION and b in ALLOWED_FUNCTIONS)
        )
        return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY

    conn.set_authorizer(authorize)
    return conn


def query(conn, sql):
    ticks = 0

    def progress():
        nonlocal ticks
        ticks += 1
        return int(ticks > 1000)

    conn.set_progress_handler(progress, 100)
    rows = []
    size = 0
    try:
        cursor = conn.execute(sql)
        if cursor.description is None:
            return {"error": "invalid_sql"}
        for row in cursor:
            row = [({"blob": v.hex()} if isinstance(v, bytes) else v) for v in row]
            size += len(json.dumps(row))
            if len(rows) >= 512 or size > 65536:
                return {"error": "query_limit"}
            rows.append(row)
        return {"rows": rows, "columns": len(cursor.description)}
    except (sqlite3.Error, MemoryError, ValueError, OverflowError) as exc:
        if ticks > 1000 or isinstance(exc, MemoryError):
            return {"error": "query_limit"}
        # Keep raw SQLite messages and identifiers inside the worker.
        for prefix, category in (("no such column:", "missing_column"), ("no such table:", "missing_table")):
            if str(exc).startswith(prefix):
                return {"error": "invalid_sql", "reason": category}
        return {"error": "invalid_sql"}


if __name__ == "__main__":
    request = json.load(sys.stdin)
    dbs = [open_fixture(blob) for blob in request["fixtures"]]
    resource.setrlimit(resource.RLIMIT_CPU, (2, 3))
    if sys.platform.startswith("linux"):
        # Interpreters under translation can reserve a large virtual address space at startup.
        with open("/proc/self/statm") as stats:
            baseline_bytes = int(stats.read().split()[0]) * os.sysconf("SC_PAGE_SIZE")
        ceiling = baseline_bytes + (128 << 20)
        resource.setrlimit(resource.RLIMIT_AS, (ceiling, ceiling))
    restrict_process()
    json.dump([query(db, request["sql"]) for db in dbs], sys.stdout)

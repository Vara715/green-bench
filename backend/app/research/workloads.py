"""Portable binary fixture contract and independent, serial output oracle."""

import hashlib
import json
import struct
from pathlib import Path

PORTS = {
    "Matrix Multiplication": "matrix_mult",
    "Sorting": "sorting",
    "JSON Parsing": "json_parse",
    "Cryptographic Hashing": "hash_bench",
    "File Processing": "file_proc",
}
SIZES = {
    "matrix_mult": (16, 64, 128),
    "sorting": (256, 65536, 524288),
    "json_parse": (16, 1024, 8192),
    "hash_bench": (16, 2048, 16384),
    "file_proc": (8, 64, 256),
}
UNITS = dict(zip(SIZES, ["output cells", "integers", "documents", "blocks", "files"]))
PROFILES = ("small", "standard", "large")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fixture(workload, size, seed, directory):
    key = PORTS[workload]
    n = SIZES[key][PROFILES.index(size)]
    count = {"matrix_mult": 2 * n * n, "sorting": n, "json_parse": n * 16}.get(
        key, n * 256
    )
    state = seed
    values = bytearray(count)
    for i in range(count):
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        values[i] = state >> 24
    data = bytes(values)
    if key == "matrix_mult":
        a = [data[i * n : (i + 1) * n] for i in range(n)]
        b = [data[(i + n) * n : (i + n + 1) * n] for i in range(n)]
        output = b"".join(
            struct.pack("<I", sum(x * y for x, y in zip(row, col)))
            for row in a
            for col in zip(*b)
        )
    elif key == "sorting":
        output = bytes(sorted(data))
    elif key == "json_parse":
        docs = [list(data[i : i + 16]) for i in range(0, len(data), 16)]
        data = b"\n".join(
            json.dumps(doc, separators=(",", ":")).encode() for doc in docs
        )
        output = b"".join(bytes(doc) for doc in docs)
    elif key == "hash_bench":
        output = b"".join(
            digest(data[i : i + 256]).encode() for i in range(0, len(data), 256)
        )
    else:
        output = bytes(v ^ 0x5A for v in data)
    path = Path(directory, "input.bin")
    path.write_bytes(data)
    path.chmod(0o444)
    return {
        "workload": key,
        "input_size": n,
        "input_identifier": digest(data),
        "seed": seed,
        "completed_work_units": n * n if key == "matrix_mult" else n,
        "work_unit_type": UNITS[key],
        "bytes_processed": len(data),
        "output_checksum": digest(output),
    }


def verify(output, expected, workers):
    required = dict(
        expected, requested_workers=workers, effective_workers=workers, status="success"
    )
    mismatches = [
        k
        for k, v in required.items()
        if type(output.get(k)) is not type(v) or output.get(k) != v
    ]
    if mismatches:
        raise ValueError("Benchmark verification failed: " + ", ".join(mismatches))

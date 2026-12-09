import hashlib
import heapq
import json
import multiprocessing
import struct
import sys
from pathlib import Path

UNITS = {
    "matrix_mult": "output cells",
    "sorting": "integers",
    "json_parse": "documents",
    "hash_bench": "blocks",
    "file_proc": "files",
}


def partition(key, data, start, end, n, pipe):
    if key == "matrix_mult":
        part = bytearray()
        for i in range(start, end):
            for j in range(n):
                value = sum(data[i * n + k] * data[n * n + k * n + j] for k in range(n))
                part.extend(struct.pack("<I", value))
    elif key == "sorting":
        part = bytes(sorted(data[start:end]))
    elif key == "json_parse":
        part = b"".join(
            bytes(json.loads(line)) for line in data.splitlines()[start:end]
        )
    elif key == "hash_bench":
        part = b"".join(
            hashlib.sha256(data[i * 256 : (i + 1) * 256]).hexdigest().encode()
            for i in range(start, end)
        )
    else:
        part = bytearray()
        for i in range(start, end):
            path = Path(f"file-{i}")
            path.write_bytes(data[i * 256 : (i + 1) * 256])
            path.write_bytes(bytes(x ^ 0x5A for x in path.read_bytes()))
            part.extend(path.read_bytes())
            path.unlink()
    pipe.send_bytes(part)
    pipe.close()


def run(key):
    workers, n, seed = map(int, sys.argv[1:4])
    data = Path("input.bin").read_bytes()
    jobs = []
    # Explicit processes, one non-empty contiguous partition per process.
    ctx = multiprocessing.get_context("fork")
    for i in range(workers):
        reader, writer = ctx.Pipe(False)
        process = ctx.Process(
            target=partition,
            args=(key, data, i * n // workers, (i + 1) * n // workers, n, writer),
        )
        process.start()
        writer.close()
        jobs.append((reader, process))
    chunks = []
    for reader, process in jobs:
        chunks.append(reader.recv_bytes())
        reader.close()
        process.join()
        if process.exitcode:
            raise RuntimeError("Worker failed")
    output = bytes(heapq.merge(*chunks)) if key == "sorting" else b"".join(chunks)
    print(
        json.dumps(
            dict(
                workload=key,
                input_identifier=hashlib.sha256(data).hexdigest(),
                input_size=n,
                seed=seed,
                requested_workers=workers,
                effective_workers=len(chunks),
                completed_work_units=n * n if key == "matrix_mult" else n,
                work_unit_type=UNITS[key],
                bytes_processed=len(data),
                output_checksum=hashlib.sha256(output).hexdigest(),
                status="success",
            )
        )
    )

import os
import sys
import json
import tempfile
import argparse
import hashlib

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--optimization", type=str, default="Default")
    parser.add_argument("--file-size-mb", type=int, default=15)
    args = parser.parse_args()

    total_mb = args.file_size_mb
    block_size = 64 * 1024  # 64 KB
    num_blocks = (total_mb * 1024 * 1024) // block_size

    # Prepare temp dir
    temp_dir = tempfile.mkdtemp(prefix="greenbench_io_")
    src_file = os.path.join(temp_dir, "benchmark_source.bin")
    dst_file = os.path.join(temp_dir, "benchmark_target.bin")

    bytes_written = 0
    bytes_read = 0

    try:
        # Phase 1: Sequential Write
        pattern = b"GREENBENCH_ENERGY_BENCHMARK_PAYLOAD_DATA_BLOCK_0123456789ABCDEF"
        block_data = (pattern * ((block_size // len(pattern)) + 1))[:block_size]

        with open(src_file, "wb") as f:
            for _ in range(num_blocks):
                f.write(block_data)
                bytes_written += block_size
            f.flush()
            os.fsync(f.fileno())

        # Phase 2: Read, transform, and write to target
        hasher = hashlib.sha256()
        with open(src_file, "rb") as f_in, open(dst_file, "wb") as f_out:
            while True:
                chunk = f_in.read(block_size)
                if not chunk:
                    break
                bytes_read += len(chunk)
                hasher.update(chunk)
                # Simple bitwise transform
                inverted = bytes(~b & 0xFF for b in chunk[:256]) + chunk[256:]
                f_out.write(inverted)
                bytes_written += len(inverted)
            f_out.flush()
            os.fsync(f_out.fileno())

        digest = hasher.hexdigest()
        total_io = bytes_written + bytes_read

        result = {
            "status": "success",
            "workload": "File Processing",
            "operations": num_blocks * 2,
            "bytes_processed": total_io,
            "checksum": digest[:16]
        }
        print(json.dumps(result))

    finally:
        # Cleanup
        try:
            if os.path.exists(src_file):
                os.remove(src_file)
            if os.path.exists(dst_file):
                os.remove(dst_file)
            if os.path.exists(temp_dir):
                os.rmdir(temp_dir)
        except Exception:
            pass

if __name__ == "__main__":
    main()

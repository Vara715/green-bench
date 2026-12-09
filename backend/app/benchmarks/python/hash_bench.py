import sys
import json
import hashlib
import argparse
from concurrent.futures import ThreadPoolExecutor

def hash_worker(worker_id: int, num_blocks: int, block_size: int):
    # Deterministic block payload
    seed_data = f"greenbench-benchmark-block-seed-{worker_id}-".encode("utf-8")
    padding = b"x" * max(0, block_size - len(seed_data))
    payload = seed_data + padding

    hasher = hashlib.sha256()
    for i in range(num_blocks):
        hasher.update(payload)
        hasher.update(i.to_bytes(4, "little"))
    return hasher.hexdigest(), num_blocks * (block_size + 4)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--optimization", type=str, default="Default")
    parser.add_argument("--total-blocks", type=int, default=40000)
    parser.add_argument("--block-size", type=int, default=1024)
    args = parser.parse_args()

    total_blocks = args.total_blocks
    block_size = args.block_size
    concurrency = max(1, args.concurrency)

    blocks_per_worker = total_blocks // concurrency
    total_bytes = 0
    hashes = []

    if concurrency > 1:
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            futures = [
                executor.submit(hash_worker, w, blocks_per_worker, block_size)
                for w in range(concurrency)
            ]
            for f in futures:
                digest, b_count = f.result()
                hashes.append(digest)
                total_bytes += b_count
    else:
        digest, b_count = hash_worker(0, total_blocks, block_size)
        hashes.append(digest)
        total_bytes += b_count

    result = {
        "status": "success",
        "workload": "Cryptographic Hashing",
        "operations": total_blocks,
        "bytes_processed": total_bytes,
        "algorithm": "SHA-256",
        "digest_sample": hashes[0][:16]
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()

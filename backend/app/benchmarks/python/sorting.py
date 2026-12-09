import sys
import json
import argparse
from concurrent.futures import ThreadPoolExecutor

def generate_data(count: int):
    # Linear congruential generator with fixed seed
    state = 42
    data = []
    a = 1664525
    c = 1013904223
    m = 2**32
    for _ in range(count):
        state = (a * state + c) % m
        data.append(state)
    return data

def sort_chunk(chunk):
    return sorted(chunk)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--optimization", type=str, default="Default")
    parser.add_argument("--count", type=int, default=1000000)
    args = parser.parse_args()

    count = args.count
    data = generate_data(count)

    if args.concurrency > 1:
        chunk_size = count // args.concurrency
        chunks = [data[i * chunk_size : (i + 1) * chunk_size if i < args.concurrency - 1 else count] for i in range(args.concurrency)]
        with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
            sorted_chunks = list(executor.map(sort_chunk, chunks))
        # Merge sorted chunks
        import heapq
        data = list(heapq.merge(*sorted_chunks))
    else:
        data.sort()

    checksum = sum(data[:1000]) % (10**9)
    result = {
        "status": "success",
        "workload": "Sorting",
        "operations": count,
        "checksum": int(checksum)
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()

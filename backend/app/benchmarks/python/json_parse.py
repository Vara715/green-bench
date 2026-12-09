import sys
import json
import argparse
from concurrent.futures import ThreadPoolExecutor

def generate_sample_dataset(num_records: int):
    records = []
    for i in range(num_records):
        records.append({
            "id": i,
            "uuid": f"usr-{i:06x}-greenbench",
            "metric": {
                "cpu_load": (i * 17) % 100,
                "memory_mb": 128 + (i * 31) % 1024,
                "temperature_c": 45.5 + (i % 30),
                "tags": [f"env-{i % 5}", f"cluster-{i % 3}", "production"]
            },
            "history": [
                {"timestamp": 1700000000 + j * 60, "value": ((i + j) * 7) % 50}
                for j in range(5)
            ],
            "active": (i % 2 == 0)
        })
    return records

def parse_cycle(json_str: str, iterations: int):
    total_len = 0
    for _ in range(iterations):
        parsed = json.loads(json_str)
        total_len += len(parsed)
        # Reserialize
        _ = json.dumps(parsed)
    return total_len

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--optimization", type=str, default="Default")
    parser.add_argument("--records", type=int, default=5000)
    parser.add_argument("--iterations", type=int, default=15)
    args = parser.parse_args()

    records = generate_sample_dataset(args.records)
    json_str = json.dumps(records)
    raw_bytes = len(json_str.encode("utf-8"))

    if args.concurrency > 1:
        iters_per_worker = max(1, args.iterations // args.concurrency)
        with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
            futures = [executor.submit(parse_cycle, json_str, iters_per_worker) for _ in range(args.concurrency)]
            _ = [f.result() for f in futures]
    else:
        parse_cycle(json_str, args.iterations)

    total_ops = args.records * args.iterations
    total_bytes = raw_bytes * args.iterations * 2  # read + write

    result = {
        "status": "success",
        "workload": "JSON Parsing",
        "operations": total_ops,
        "bytes_processed": total_bytes,
        "records": args.records,
        "iterations": args.iterations
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()

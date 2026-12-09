import sys
import json
import argparse
from concurrent.futures import ThreadPoolExecutor

def generate_matrix(n: int, offset: int):
    # Deterministic generation
    matrix = []
    for i in range(n):
        row = [((i * j + offset) % 100) / 10.0 for j in range(n)]
        matrix.append(row)
    return matrix

def multiply_row(args):
    i, n, A_row, B = args
    row_result = [0.0] * n
    for k in range(n):
        aik = A_row[k]
        B_k = B[k]
        for j in range(n):
            row_result[j] += aik * B_k[j]
    return i, row_result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--optimization", type=str, default="Default")
    parser.add_argument("--size", type=int, default=300)
    args = parser.parse_args()

    n = args.size
    A = generate_matrix(n, 1)
    B = generate_matrix(n, 2)

    C = [[0.0] * n for _ in range(n)]

    if args.concurrency > 1:
        tasks = [(i, n, A[i], B) for i in range(n)]
        with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
            for i, row_res in executor.map(multiply_row, tasks):
                C[i] = row_res
    else:
        for i in range(n):
            for k in range(n):
                aik = A[i][k]
                for j in range(n):
                    C[i][j] += aik * B[k][j]

    # Deterministic checksum
    checksum = sum(C[i][i] for i in range(n))
    # Standard matrix multiplication does 2 * N^3 operations (N^3 mults + N^3 adds)
    ops = 2 * (n ** 3)
    result = {
        "status": "success",
        "workload": "Matrix Multiplication",
        "operations": ops,
        "size": n,
        "checksum": round(checksum, 4)
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()

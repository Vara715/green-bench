package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"sync"
)

type Result struct {
	Status     string  `json:"status"`
	Workload   string  `json:"workload"`
	Operations int64   `json:"operations"`
	Size       int     `json:"size"`
	Checksum   float64 `json:"checksum"`
}

func generateMatrix(n int, offset int) [][]float64 {
	mat := make([][]float64, n)
	for i := 0; i < n; i++ {
		mat[i] = make([]float64, n)
		for j := 0; j < n; j++ {
			mat[i][j] = float64((i*j+offset)%100) / 10.0
		}
	}
	return mat
}

func main() {
	size := flag.Int("size", 300, "matrix dimension")
	concurrency := flag.Int("concurrency", 1, "worker threads")
	_ = flag.String("optimization", "Default", "optimization level")
	flag.Parse()

	n := *size
	workers := *concurrency
	if workers < 1 {
		workers = 1
	}

	A := generateMatrix(n, 1)
	B := generateMatrix(n, 2)
	C := make([][]float64, n)
	for i := 0; i < n; i++ {
		C[i] = make([]float64, n)
	}

	var wg sync.WaitGroup
	chunkSize := (n + workers - 1) / workers

	for w := 0; w < workers; w++ {
		start := w * chunkSize
		end := start + chunkSize
		if end > n {
			end = n
		}
		if start >= end {
			break
		}

		wg.Add(1)
		go func(rStart, rEnd int) {
			defer wg.Done()
			for i := rStart; i < rEnd; i++ {
				for k := 0; k < n; k++ {
					aik := A[i][k]
					for j := 0; j < n; j++ {
						C[i][j] += aik * B[k][j]
					}
				}
			}
		}(start, end)
	}
	wg.Wait()

	var checksum float64
	for i := 0; i < n; i++ {
		checksum += C[i][i]
	}

	res := Result{
		Status:     "success",
		Workload:   "Matrix Multiplication",
		Operations: 2 * int64(n) * int64(n) * int64(n),
		Size:       n,
		Checksum:   checksum,
	}

	data, _ := json.Marshal(res)
	fmt.Println(string(data))
}

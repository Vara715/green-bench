package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"sort"
)

type Result struct {
	Status     string `json:"status"`
	Workload   string `json:"workload"`
	Operations int    `json:"operations"`
	Checksum   int64  `json:"checksum"`
}

func generateData(count int) []uint32 {
	arr := make([]uint32, count)
	var state uint64 = 42
	var a uint64 = 1664525
	var c uint64 = 1013904223
	var m uint64 = 4294967296 // 2^32

	for i := 0; i < count; i++ {
		state = (a*state + c) % m
		arr[i] = uint32(state)
	}
	return arr
}

func main() {
	count := flag.Int("count", 1000000, "number of elements")
	_ = flag.Int("concurrency", 1, "concurrency")
	_ = flag.String("optimization", "Default", "optimization")
	flag.Parse()

	n := *count
	data := generateData(n)

	sort.Slice(data, func(i, j int) bool {
		return data[i] < data[j]
	})

	var checksum int64
	limit := 1000
	if n < limit {
		limit = n
	}
	for i := 0; i < limit; i++ {
		checksum = (checksum + int64(data[i])) % 1000000000
	}

	res := Result{
		Status:     "success",
		Workload:   "Sorting",
		Operations: n,
		Checksum:   checksum,
	}

	out, _ := json.Marshal(res)
	fmt.Println(string(out))
}

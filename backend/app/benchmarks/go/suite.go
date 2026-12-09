package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"os"
	"sort"
	"strconv"
	"sync"
)

func check(err error) {
	if err != nil {
		panic(err)
	}
}
func digest(b []byte) string { return fmt.Sprintf("%x", sha256.Sum256(b)) }
func number(s string) int    { n, err := strconv.Atoi(s); check(err); return n }
func partition(key string, data []byte, start, end, n int) []byte {
	var out bytes.Buffer
	switch key {
	case "matrix_mult":
		for i := start; i < end; i++ {
			for j := 0; j < n; j++ {
				var v uint32
				for k := 0; k < n; k++ {
					v += uint32(data[i*n+k]) * uint32(data[n*n+k*n+j])
				}
				check(binary.Write(&out, binary.LittleEndian, v))
			}
		}
	case "sorting":
		p := bytes.Clone(data[start:end])
		sort.Slice(p, func(i, j int) bool { return p[i] < p[j] })
		return p
	case "json_parse":
		for _, line := range bytes.Split(data, []byte{'\n'})[start:end] {
			var v []uint8
			check(json.Unmarshal(line, &v))
			out.Write(v)
		}
	default:
		for i := start; i < end; i++ {
			block := data[i*256 : (i+1)*256]
			if key == "hash_bench" {
				out.WriteString(digest(block))
				continue
			}
			path := fmt.Sprintf("file-%d", i)
			check(os.WriteFile(path, block, 0600))
			b, err := os.ReadFile(path)
			check(err)
			for j := range b {
				b[j] ^= 0x5a
			}
			check(os.WriteFile(path, b, 0600))
			b, err = os.ReadFile(path)
			check(err)
			out.Write(b)
			check(os.Remove(path))
		}
	}
	return out.Bytes()
}
func merge(a, b []byte) []byte {
	out := make([]byte, 0, len(a)+len(b))
	for len(a) > 0 && len(b) > 0 {
		if a[0] <= b[0] {
			out = append(out, a[0])
			a = a[1:]
		} else {
			out = append(out, b[0])
			b = b[1:]
		}
	}
	return append(append(out, a...), b...)
}
func run(key string) {
	w, n, seed := number(os.Args[1]), number(os.Args[2]), number(os.Args[3])
	data, err := os.ReadFile("input.bin")
	check(err)
	parts := make([][]byte, w)
	var wg sync.WaitGroup
	for i := 0; i < w; i++ {
		wg.Add(1)
		go func(i int) { defer wg.Done(); parts[i] = partition(key, data, i*n/w, (i+1)*n/w, n) }(i)
	}
	wg.Wait()
	var output []byte
	completed := 0
	for _, p := range parts {
		if len(p) > 0 {
			completed++
		}
		if key == "sorting" {
			output = merge(output, p)
		} else {
			output = append(output, p...)
		}
	}
	units := map[string]string{"matrix_mult": "output cells", "sorting": "integers", "json_parse": "documents", "hash_bench": "blocks", "file_proc": "files"}
	work := n
	if key == "matrix_mult" {
		work = n * n
	}
	check(json.NewEncoder(os.Stdout).Encode(map[string]any{"workload": key, "input_identifier": digest(data), "input_size": n, "seed": seed, "requested_workers": w, "effective_workers": completed, "completed_work_units": work, "work_unit_type": units[key], "bytes_processed": len(data), "output_checksum": digest(output), "status": "success"}))
}

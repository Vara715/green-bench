package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"os"
	"path/filepath"
)

type Result struct {
	Status         string `json:"status"`
	Workload       string `json:"workload"`
	Operations     int    `json:"operations"`
	BytesProcessed int64  `json:"bytes_processed"`
	Checksum       string `json:"checksum"`
}

func main() {
	fileSizeMb := flag.Int("file-size-mb", 15, "file size in MB")
	_ = flag.Int("concurrency", 1, "concurrency")
	_ = flag.String("optimization", "Default", "optimization")
	flag.Parse()

	blockSize := 64 * 1024
	numBlocks := (*fileSizeMb * 1024 * 1024) / blockSize

	tmpDir, err := os.MkdirTemp("", "greenbench_go_io_")
	if err != nil {
		fmt.Printf(`{"status":"error","message":"%s"}\n`, err.Error())
		return
	}
	defer os.RemoveAll(tmpDir)

	srcPath := filepath.Join(tmpDir, "benchmark_src.bin")
	dstPath := filepath.Join(tmpDir, "benchmark_dst.bin")

	pattern := []byte("GREENBENCH_ENERGY_BENCHMARK_PAYLOAD_DATA_BLOCK_0123456789ABCDEF")
	blockBuf := make([]byte, blockSize)
	for i := 0; i < blockSize; i++ {
		blockBuf[i] = pattern[i%len(pattern)]
	}

	fSrc, err := os.Create(srcPath)
	if err != nil {
		fmt.Printf(`{"status":"error","message":"%s"}\n`, err.Error())
		return
	}

	var bytesWritten int64
	for i := 0; i < numBlocks; i++ {
		n, _ := fSrc.Write(blockBuf)
		bytesWritten += int64(n)
	}
	fSrc.Sync()
	fSrc.Close()

	// Read, transform, write
	fIn, err := os.Open(srcPath)
	if err != nil {
		fmt.Printf(`{"status":"error","message":"%s"}\n`, err.Error())
		return
	}
	defer fIn.Close()

	fOut, err := os.Create(dstPath)
	if err != nil {
		fmt.Printf(`{"status":"error","message":"%s"}\n`, err.Error())
		return
	}
	defer fOut.Close()

	hasher := sha256.New()
	readBuf := make([]byte, blockSize)
	var bytesRead int64

	for {
		nr, rerr := fIn.Read(readBuf)
		if nr > 0 {
			bytesRead += int64(nr)
			hasher.Write(readBuf[:nr])
			limit := 256
			if nr < limit {
				limit = nr
			}
			for j := 0; j < limit; j++ {
				readBuf[j] = ^readBuf[j]
			}
			nw, _ := fOut.Write(readBuf[:nr])
			bytesWritten += int64(nw)
		}
		if rerr == io.EOF {
			break
		}
	}
	fOut.Sync()

	digest := hex.EncodeToString(hasher.Sum(nil))

	res := Result{
		Status:         "success",
		Workload:       "File Processing",
		Operations:     numBlocks * 2,
		BytesProcessed: bytesWritten + bytesRead,
		Checksum:       digest[:16],
	}

	out, _ := json.Marshal(res)
	fmt.Println(string(out))
}

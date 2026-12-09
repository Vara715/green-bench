package main

import (
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
)

type Result struct {
	Status         string `json:"status"`
	Workload       string `json:"workload"`
	Operations     int    `json:"operations"`
	BytesProcessed int64  `json:"bytes_processed"`
	Algorithm      string `json:"algorithm"`
	DigestSample   string `json:"digest_sample"`
}

func main() {
	totalBlocks := flag.Int("total-blocks", 40000, "total blocks")
	blockSize := flag.Int("block-size", 1024, "block size")
	_ = flag.Int("concurrency", 1, "concurrency")
	_ = flag.String("optimization", "Default", "optimization")
	flag.Parse()

	prefix := []byte("greenbench-benchmark-block-seed-0-")
	payload := make([]byte, *blockSize)
	copy(payload, prefix)
	for i := len(prefix); i < *blockSize; i++ {
		payload[i] = 'x'
	}

	hasher := sha256.New()
	intBuf := make([]byte, 4)

	for i := 0; i < *totalBlocks; i++ {
		hasher.Write(payload)
		binary.LittleEndian.PutUint32(intBuf, uint32(i))
		hasher.Write(intBuf)
	}

	sum := hasher.Sum(nil)
	digest := hex.EncodeToString(sum)
	totalBytes := int64(*totalBlocks) * int64(*blockSize+4)

	res := Result{
		Status:         "success",
		Workload:       "Cryptographic Hashing",
		Operations:     *totalBlocks,
		BytesProcessed: totalBytes,
		Algorithm:      "SHA-256",
		DigestSample:   digest[:16],
	}

	out, _ := json.Marshal(res)
	fmt.Println(string(out))
}

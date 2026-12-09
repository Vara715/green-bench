package main

import (
	"encoding/json"
	"flag"
	"fmt"
)

type HistoryItem struct {
	Timestamp int64 `json:"timestamp"`
	Value     int   `json:"value"`
}

type Metric struct {
	CPULoad      int      `json:"cpu_load"`
	MemoryMB     int      `json:"memory_mb"`
	TemperatureC float64  `json:"temperature_c"`
	Tags         []string `json:"tags"`
}

type Record struct {
	ID      int           `json:"id"`
	UUID    string        `json:"uuid"`
	Metric  Metric        `json:"metric"`
	History []HistoryItem `json:"history"`
	Active  bool          `json:"active"`
}

type Result struct {
	Status         string `json:"status"`
	Workload       string `json:"workload"`
	Operations     int    `json:"operations"`
	BytesProcessed int64  `json:"bytes_processed"`
	Records        int    `json:"records"`
	Iterations     int    `json:"iterations"`
}

func generateSampleDataset(numRecords int) []Record {
	records := make([]Record, numRecords)
	for i := 0; i < numRecords; i++ {
		records[i] = Record{
			ID:   i,
			UUID: fmt.Sprintf("usr-%06x-greenbench", i),
			Metric: Metric{
				CPULoad:      (i * 17) % 100,
				MemoryMB:     128 + (i*31)%1024,
				TemperatureC: 45.5 + float64(i%30),
				Tags:         []string{fmt.Sprintf("env-%d", i%5), fmt.Sprintf("cluster-%d", i%3), "production"},
			},
			History: []HistoryItem{
				{Timestamp: 1700000000, Value: ((i + 0) * 7) % 50},
				{Timestamp: 1700000060, Value: ((i + 1) * 7) % 50},
				{Timestamp: 1700000120, Value: ((i + 2) * 7) % 50},
				{Timestamp: 1700000180, Value: ((i + 3) * 7) % 50},
				{Timestamp: 1700000240, Value: ((i + 4) * 7) % 50},
			},
			Active: (i%2 == 0),
		}
	}
	return records
}

func main() {
	recordsCount := flag.Int("records", 5000, "records count")
	iterationsCount := flag.Int("iterations", 15, "iterations count")
	_ = flag.Int("concurrency", 1, "concurrency")
	_ = flag.String("optimization", "Default", "optimization")
	flag.Parse()

	data := generateSampleDataset(*recordsCount)
	rawBytes, _ := json.Marshal(data)
	rawLen := int64(len(rawBytes))

	for i := 0; i < *iterationsCount; i++ {
		var parsed []Record
		_ = json.Unmarshal(rawBytes, &parsed)
		reserialized, _ := json.Marshal(parsed)
		_ = reserialized
	}

	totalOps := (*recordsCount) * (*iterationsCount)
	totalBytes := rawLen * int64(*iterationsCount) * 2

	res := Result{
		Status:         "success",
		Workload:       "JSON Parsing",
		Operations:     totalOps,
		BytesProcessed: totalBytes,
		Records:        *recordsCount,
		Iterations:     *iterationsCount,
	}

	out, _ := json.Marshal(res)
	fmt.Println(string(out))
}

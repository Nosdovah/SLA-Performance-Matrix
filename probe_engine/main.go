package main

import (
	"fmt"
	"log"
	"net/http"
	"sync"
	"time"
)

// ProbeResult stores the outcome of a single request
type ProbeResult struct {
	Endpoint     string
	StatusCode   int
	ResponseTime time.Duration
	Error        error
}

// Config for the SLA probe engine
const (
	ConcurrentUsers = 50
	TimeoutSeconds  = 10
)

var targets = []string{
	"http://localhost:8080/api/v1/products", // Replace with vendor staging URLs
	"http://localhost:8080/api/v1/cart/add",
	"http://localhost:8080/api/v1/checkout",
}

func main() {
	fmt.Println("Starting AV-PAP Concurrent SLA Probe Engine...")

	// Channels to collect results
	results := make(chan ProbeResult, len(targets)*ConcurrentUsers)
	var wg sync.WaitGroup

	client := &http.Client{
		Timeout: time.Second * TimeoutSeconds,
	}

	// Launch concurrent probes
	startTime := time.Now()
	for _, target := range targets {
		for i := 0; i < ConcurrentUsers; i++ {
			wg.Add(1)
			go probeEndpoint(client, target, &wg, results)
		}
	}

	// Close the results channel when all probes are done
	go func() {
		wg.Wait()
		close(results)
	}()

	// Analyze results
	analyzeResults(results, time.Since(startTime))
}

func probeEndpoint(client *http.Client, url string, wg *sync.WaitGroup, results chan<- ProbeResult) {
	defer wg.Done()

	start := time.Now()
	resp, err := client.Get(url)
	duration := time.Since(start)

	result := ProbeResult{
		Endpoint:     url,
		ResponseTime: duration,
		Error:        err,
	}

	if err == nil {
		result.StatusCode = resp.StatusCode
		resp.Body.Close()
	}

	results <- result
}

func analyzeResults(results <-chan ProbeResult, totalDuration time.Duration) {
	var totalRequests int
	var successCount int
	var errorCount int

	fmt.Println("\n--- Probe Results ---")
	for res := range results {
		totalRequests++
		if res.Error != nil || res.StatusCode >= 400 {
			errorCount++
			log.Printf("[FAIL] %s - Status: %d, Error: %v, Time: %v", res.Endpoint, res.StatusCode, res.Error, res.ResponseTime)
		} else {
			successCount++
			// Uncomment to see all successful requests (verbose)
			// log.Printf("[OK] %s - Status: %d, Time: %v", res.Endpoint, res.StatusCode, res.ResponseTime)
		}
	}

	fmt.Println("\n--- Summary ---")
	fmt.Printf("Total Requests: %d\n", totalRequests)
	fmt.Printf("Successful: %d\n", successCount)
	fmt.Printf("Errors/Latency Failures: %d\n", errorCount)
	fmt.Printf("Total Execution Time: %v\n", totalDuration)
	
	// Future enhancement: Write these results to PostgreSQL/Turso
}

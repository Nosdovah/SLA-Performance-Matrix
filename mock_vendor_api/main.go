package main

import (
	"fmt"
	"math/rand"
	"net/http"
	"time"
)

func main() {
	// Seed random number generator
	rand.Seed(time.Now().UnixNano())

	// Define our dummy endpoints matching the probe engine
	http.HandleFunc("/api/v1/products", simulateEndpoint)
	http.HandleFunc("/api/v1/cart/add", simulateEndpoint)
	http.HandleFunc("/api/v1/checkout", simulateEndpoint)

	fmt.Println("Mock Vendor API starting on port 8080...")
	fmt.Println("Available endpoints:")
	fmt.Println("- GET /api/v1/products")
	fmt.Println("- GET /api/v1/cart/add")
	fmt.Println("- GET /api/v1/checkout")
	
	if err := http.ListenAndServe(":8080", nil); err != nil {
		fmt.Printf("Failed to start server: %v\n", err)
	}
}

func simulateEndpoint(w http.ResponseWriter, r *http.Request) {
	// 1. Simulate API processing time (latency between 50ms and 600ms)
	delay := time.Duration(rand.Intn(550)+50) * time.Millisecond
	time.Sleep(delay)

	// 2. Introduce artificial failure rate to test our SLA probes
	roll := rand.Intn(100)
	
	if roll < 5 {
		// 5% chance of a 500 Internal Server Error
		w.WriteHeader(http.StatusInternalServerError)
		w.Write([]byte(`{"error": "Internal Database Connection Error"}`))
		return
	} else if roll < 15 {
		// 10% chance of a 400 Bad Request
		w.WriteHeader(http.StatusBadRequest)
		w.Write([]byte(`{"error": "Invalid payload provided"}`))
		return
	}

	// 3. Return success for the remaining 85%
	w.WriteHeader(http.StatusOK)
	w.Write([]byte(`{"status": "success", "data": "dummy payload"}`))
}

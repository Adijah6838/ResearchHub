package main

import (
	"fmt"
	"log"
	"net/http"

	"researchhub/pipeline/internal/api"
)

func main() {
	handler := api.NewHandler()

	mux := http.NewServeMux()
	mux.HandleFunc("/api/schedule", handler.HandleSchedule)

	addr := ":8090"
	fmt.Printf("pipeline-go listening on %s\n", addr)
	log.Fatal(http.ListenAndServe(addr, mux))
}

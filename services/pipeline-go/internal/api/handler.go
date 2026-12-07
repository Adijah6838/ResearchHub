package api

import (
	"encoding/json"
	"net/http"

	"researchhub/pipeline/internal/graph"
	"researchhub/pipeline/internal/model"
)

type Handler struct{}

func NewHandler() *Handler {
	return &Handler{}
}

func (h *Handler) HandleSchedule(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	var dag model.PipelineDAG
	if err := json.NewDecoder(r.Body).Decode(&dag); err != nil {
		http.Error(w, "Invalid JSON", http.StatusBadRequest)
		return
	}

	result := graph.SchedulePipeline(dag)

	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(result)
}

package graph

import (
	"researchhub/pipeline/internal/model"
	"testing"
)

func TestScheduleValidDAG(t *testing.T) {
	dag := model.PipelineDAG{
		Nodes: []model.Node{
			{Key: "A", Type: "extract"},
			{Key: "B", Type: "clean"},
			{Key: "C", Type: "load"},
		},
		Edges: []model.Edge{
			{From: "A", To: "B"},
			{From: "B", To: "C"},
		},
	}

	result := SchedulePipeline(dag)
	if !result.IsValid {
		t.Fatalf("Expected valid DAG, got error: %s", result.Error)
	}
	if len(result.ExecutionOrder) != 3 {
		t.Fatalf("Expected 3 nodes in order, got %d", len(result.ExecutionOrder))
	}
	// A must come before B, B before C
	if result.ExecutionOrder[0] != "A" || result.ExecutionOrder[2] != "C" {
		t.Fatalf("Incorrect execution order: %v", result.ExecutionOrder)
	}
}

func TestScheduleCyclicDAG(t *testing.T) {
	dag := model.PipelineDAG{
		Nodes: []model.Node{
			{Key: "A", Type: "extract"},
			{Key: "B", Type: "clean"},
		},
		Edges: []model.Edge{
			{From: "A", To: "B"},
			{From: "B", To: "A"}, // Cycle!
		},
	}

	result := SchedulePipeline(dag)
	if result.IsValid {
		t.Fatal("Expected invalid DAG (cycle), but got valid")
	}
	if result.Error == "" {
		t.Fatal("Expected error message for cycle, got empty")
	}
}

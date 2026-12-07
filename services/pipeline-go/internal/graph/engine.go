package graph

import (
	"fmt"
	"researchhub/pipeline/internal/model"
)

func SchedulePipeline(dag model.PipelineDAG) model.ScheduleResult {
	// 1. Build adjacency list and in-degree map
	adj := make(map[string][]string)
	inDegree := make(map[string]int)

	// Initialize all nodes with 0 in-degree
	for _, node := range dag.Nodes {
		inDegree[node.Key] = 0
		adj[node.Key] = []string{}
	}

	// Populate edges
	for _, edge := range dag.Edges {
		if _, ok := inDegree[edge.From]; !ok {
			return model.ScheduleResult{IsValid: false, Error: fmt.Sprintf("Edge references unknown node: %s", edge.From)}
		}
		if _, ok := inDegree[edge.To]; !ok {
			return model.ScheduleResult{IsValid: false, Error: fmt.Sprintf("Edge references unknown node: %s", edge.To)}
		}
		adj[edge.From] = append(adj[edge.From], edge.To)
		inDegree[edge.To]++
	}

	// 2. Kahn's Algorithm for Topological Sort
	var queue []string
	for node, degree := range inDegree {
		if degree == 0 {
			queue = append(queue, node)
		}
	}

	var order []string
	for len(queue) > 0 {
		// Pop from queue
		curr := queue[0]
		queue = queue[1:]
		order = append(order, curr)

		// Reduce in-degree for neighbors
		for _, neighbor := range adj[curr] {
			inDegree[neighbor]--
			if inDegree[neighbor] == 0 {
				queue = append(queue, neighbor)
			}
		}
	}

	// 3. Check for cycles
	if len(order) != len(dag.Nodes) {
		return model.ScheduleResult{
			IsValid: false,
			Error:   "Pipeline contains a cycle (circular dependency). Cannot schedule.",
		}
	}

	return model.ScheduleResult{
		IsValid:        true,
		ExecutionOrder: order,
	}
}

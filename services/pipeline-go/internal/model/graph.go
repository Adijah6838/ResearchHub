package model

type Node struct {
	Key  string `json:"key"`
	Type string `json:"type"`
}

type Edge struct {
	From string `json:"from"`
	To   string `json:"to"`
}

type PipelineDAG struct {
	Nodes []Node `json:"nodes"`
	Edges []Edge `json:"edges"`
}

type ScheduleResult struct {
	ExecutionOrder []string `json:"execution_order"`
	IsValid        bool     `json:"is_valid"`
	Error          string   `json:"error,omitempty"`
}

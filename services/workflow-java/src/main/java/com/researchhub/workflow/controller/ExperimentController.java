package com.researchhub.workflow.controller;

import com.researchhub.workflow.entity.Experiment;
import com.researchhub.workflow.repository.ExperimentRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;
import java.util.Optional;

@RestController
@RequestMapping("/api/experiments")
public class ExperimentController {

    @Autowired
    private ExperimentRepository repository;

    @PostMapping
    public ResponseEntity<Experiment> createExperiment(@RequestBody Experiment exp) {
        exp.setStatus("draft");
        Experiment saved = repository.save(exp);
        return ResponseEntity.ok(saved);
    }

    @PatchMapping("/{id}/status")
    public ResponseEntity<?> updateStatus(@PathVariable Integer id, @RequestBody Map<String, String> payload) {
        Optional<Experiment> opt = repository.findById(id);
        if (opt.isEmpty()) {
            return ResponseEntity.notFound().build();
        }

        Experiment exp = opt.get();
        String newStatus = payload.get("status");
        String currentStatus = exp.getStatus();

        // Enforce workflow state machine
        if ("published".equals(currentStatus) || "rejected".equals(currentStatus)) {
            return ResponseEntity.badRequest().body("Cannot modify a published or rejected experiment.");
        }
        
        if ("published".equals(newStatus) && !"pending_review".equals(currentStatus)) {
            return ResponseEntity.badRequest().body("Experiment must be pending_review before it can be published.");
        }

        exp.setStatus(newStatus);
        repository.save(exp);
        return ResponseEntity.ok(exp);
    }
}
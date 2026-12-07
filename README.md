# ResearchHub 🔬

A reproducible research platform for managing datasets, executing pipeline DAGs, and tracking experiment lineage. Built with a polyglot microservice architecture.

## 🏗 Architecture

The system is split into 5 services, communicating via REST and a shared PostgreSQL database.

```text
[ React Frontend ] (Vite + TypeScript + Tailwind)
       │
       ├──► [ Python API ] (FastAPI, Port 8092) ──► [ PostgreSQL ]
       │
       └──► [ Go Pipeline Engine ] (Port 8090)
            
[ Rust Validator ] (Port 8089)
            
[ Java Workflow ] (Spring Boot, Port 8091) ──► [ PostgreSQL ]
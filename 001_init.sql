-- ============================================================
-- ResearchHub — Initial Schema
-- Migration: 001_init
-- ============================================================

BEGIN;

-- ---------- 1. datasets ----------
CREATE TABLE datasets (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(120) NOT NULL UNIQUE,
    description     TEXT,
    owner_id        INTEGER NOT NULL,
    license         VARCHAR(60) NOT NULL DEFAULT 'CC-BY-4.0',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- 2. dataset_versions ----------
-- Immutable versions. Once created, they cannot be updated.
CREATE TABLE dataset_versions (
    id              BIGSERIAL PRIMARY KEY,
    dataset_id      INTEGER NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
    version_number  INTEGER NOT NULL,
    checksum_sha256 VARCHAR(64) NOT NULL,
    record_count    INTEGER NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(dataset_id, version_number)
);
CREATE INDEX idx_ds_versions_ds ON dataset_versions(dataset_id);

-- ---------- 3. dataset_files ----------
CREATE TABLE dataset_files (
    id              BIGSERIAL PRIMARY KEY,
    version_id      BIGINT NOT NULL REFERENCES dataset_versions(id) ON DELETE CASCADE,
    file_name       VARCHAR(255) NOT NULL,
    file_type       VARCHAR(20) NOT NULL CHECK (file_type IN ('csv', 'json', 'parquet')),
    file_size_bytes BIGINT NOT NULL,
    storage_path    TEXT NOT NULL
);
CREATE INDEX idx_ds_files_version ON dataset_files(version_id);

-- ---------- 4. schemas ----------
CREATE TABLE schemas (
    id              BIGSERIAL PRIMARY KEY,
    version_id      BIGINT NOT NULL REFERENCES dataset_versions(id) ON DELETE CASCADE,
    schema_json     JSONB NOT NULL, -- e.g. {"columns": [{"name": "id", "type": "int"}]}
    is_compatible   BOOLEAN NOT NULL DEFAULT TRUE
);

-- ---------- 5. pipeline_definitions ----------
CREATE TABLE pipeline_definitions (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(120) NOT NULL UNIQUE,
    description     TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- 6. pipeline_versions ----------
CREATE TABLE pipeline_versions (
    id              BIGSERIAL PRIMARY KEY,
    pipeline_id     INTEGER NOT NULL REFERENCES pipeline_definitions(id) ON DELETE CASCADE,
    version_number  INTEGER NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(pipeline_id, version_number)
);

-- ---------- 7. pipeline_nodes ----------
CREATE TABLE pipeline_nodes (
    id              BIGSERIAL PRIMARY KEY,
    version_id      BIGINT NOT NULL REFERENCES pipeline_versions(id) ON DELETE CASCADE,
    node_key        VARCHAR(60) NOT NULL, -- e.g., 'step_1'
    node_type       VARCHAR(40) NOT NULL, -- e.g., 'clean_data', 'aggregate'
    config          JSONB NOT NULL DEFAULT '{}'::jsonb,
    UNIQUE(version_id, node_key)
);

-- ---------- 8. pipeline_edges ----------
CREATE TABLE pipeline_edges (
    id              BIGSERIAL PRIMARY KEY,
    version_id      BIGINT NOT NULL REFERENCES pipeline_versions(id) ON DELETE CASCADE,
    from_node_key   VARCHAR(60) NOT NULL,
    to_node_key     VARCHAR(60) NOT NULL,
    UNIQUE(version_id, from_node_key, to_node_key),
    CHECK (from_node_key <> to_node_key)
);

-- ---------- 9. pipeline_runs ----------
CREATE TABLE pipeline_runs (
    id              BIGSERIAL PRIMARY KEY,
    pipeline_version_id BIGINT NOT NULL REFERENCES pipeline_versions(id),
    dataset_version_id  BIGINT NOT NULL REFERENCES dataset_versions(id),
    status          VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed')),
    started_at      TIMESTAMPTZ,
    completed_at    TIMESTAMPTZ,
    error_message   TEXT,
    config_snapshot JSONB NOT NULL DEFAULT '{}'::jsonb -- For reproducibility
);
CREATE INDEX idx_runs_pipeline ON pipeline_runs(pipeline_version_id);

-- ---------- 10. step_runs ----------
CREATE TABLE step_runs (
    id              BIGSERIAL PRIMARY KEY,
    run_id          BIGINT NOT NULL REFERENCES pipeline_runs(id) ON DELETE CASCADE,
    node_key        VARCHAR(60) NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed')),
    started_at      TIMESTAMPTZ,
    completed_at    TIMESTAMPTZ,
    retry_count     INTEGER NOT NULL DEFAULT 0,
    output_ref      TEXT,
    UNIQUE(run_id, node_key)
);

-- ---------- 11. experiments ----------
CREATE TABLE experiments (
    id              SERIAL PRIMARY KEY,
    run_id          BIGINT NOT NULL REFERENCES pipeline_runs(id),
    name            VARCHAR(120) NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'pending_review', 'published', 'rejected')),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- 12. experiment_metrics ----------
CREATE TABLE experiment_metrics (
    id              BIGSERIAL PRIMARY KEY,
    experiment_id   INTEGER NOT NULL REFERENCES experiments(id) ON DELETE CASCADE,
    metric_name     VARCHAR(60) NOT NULL,
    metric_value    NUMERIC(14,4) NOT NULL
);

-- ---------- 13. reviewers ----------
CREATE TABLE reviewers (
    id              SERIAL PRIMARY KEY,
    full_name       VARCHAR(120) NOT NULL,
    email           VARCHAR(160) NOT NULL UNIQUE,
    active          BOOLEAN NOT NULL DEFAULT TRUE
);

-- ---------- 14. approvals ----------
CREATE TABLE approvals (
    id              BIGSERIAL PRIMARY KEY,
    experiment_id   INTEGER NOT NULL REFERENCES experiments(id) ON DELETE CASCADE,
    reviewer_id     INTEGER NOT NULL REFERENCES reviewers(id),
    status          VARCHAR(20) NOT NULL CHECK (status IN ('approved', 'rejected')),
    comments        TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(experiment_id, reviewer_id)
);

-- ---------- 15. artifact_records ----------
CREATE TABLE artifact_records (
    id              BIGSERIAL PRIMARY KEY,
    run_id          BIGINT NOT NULL REFERENCES pipeline_runs(id) ON DELETE CASCADE,
    artifact_type   VARCHAR(40) NOT NULL,
    storage_path    TEXT NOT NULL,
    checksum_sha256 VARCHAR(64) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- 16. audit_events ----------
CREATE TABLE audit_events (
    id              BIGSERIAL PRIMARY KEY,
    occurred_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    actor           VARCHAR(120) NOT NULL,
    action          VARCHAR(80) NOT NULL,
    entity_type     VARCHAR(60) NOT NULL,
    entity_id       VARCHAR(60) NOT NULL,
    details         JSONB NOT NULL DEFAULT '{}'::jsonb
);
CREATE INDEX idx_audit_entity ON audit_events(entity_type, entity_id);

COMMIT;
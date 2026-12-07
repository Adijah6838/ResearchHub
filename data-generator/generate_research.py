import os
import random
import uuid
import json
from datetime import datetime, timedelta
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
from faker import Faker

load_dotenv()

PG = dict(
    host=os.getenv("PGHOST", "localhost"),
    port=int(os.getenv("PGPORT", "5432")),
    dbname=os.getenv("PGDATABASE", "researchhub"),
    user=os.getenv("PGUSER", "postgres"),
    password=os.getenv("PGPASSWORD", ""),
)

RNG = random.Random(42)
FAKE = Faker()
FAKE.seed_instance(42)

NUM_DATASETS = 50
NUM_PIPELINES = 20
NUM_RUNS = 100

def connect():
    return psycopg2.connect(**PG)

def wipe(conn):
    tables = [
        "audit_events", "artifact_records", "approvals", "reviewers",
        "experiment_metrics", "experiments", "step_runs", "pipeline_runs",
        "pipeline_edges", "pipeline_nodes", "pipeline_versions",
        "pipeline_definitions", "schemas", "dataset_files",
        "dataset_versions", "datasets"
    ]
    with conn.cursor() as cur:
        cur.execute("TRUNCATE " + ", ".join(tables) + " RESTART IDENTITY CASCADE")
    conn.commit()
    print("[wipe] all tables truncated")

def seed_datasets(conn):
    datasets = []
    for _ in range(NUM_DATASETS):
        datasets.append((
            f"Dataset-{uuid.uuid4().hex[:6]}", FAKE.sentence(), 1,
            RNG.choice(["CC-BY-4.0", "MIT", "Apache-2.0", "GPL-3.0"])
        ))
    with conn.cursor() as cur:
        execute_values(cur, "INSERT INTO datasets(name, description, owner_id, license) VALUES %s RETURNING id", datasets)
        ds_ids = [r[0] for r in cur.fetchall()]
    conn.commit()
    print(f"[datasets] {len(ds_ids)} inserted")
    return ds_ids

def seed_dataset_versions(conn, ds_ids):
    versions = []
    files = []
    schemas = []
    
    for ds_id in ds_ids:
        num_versions = RNG.randint(1, 3)
        for v in range(1, num_versions + 1):
            checksum = uuid.uuid4().hex
            versions.append((ds_id, v, checksum, RNG.randint(1000, 10000)))
            
    with conn.cursor() as cur:
        execute_values(cur, "INSERT INTO dataset_versions(dataset_id, version_number, checksum_sha256, record_count) VALUES %s RETURNING id", versions)
        v_ids = [r[0] for r in cur.fetchall()]
        
        for v_id in v_ids:
            for _ in range(RNG.randint(1, 2)):
                files.append((v_id, f"{uuid.uuid4().hex[:8]}.csv", "csv", RNG.randint(1000, 5000000), f"/storage/{v_id}"))
            
            schema_json = json.dumps({
                "columns": [
                    {"name": "id", "type": "int"},
                    {"name": "value", "type": "float"}
                ]
            })
            schemas.append((v_id, schema_json))
            
        execute_values(cur, "INSERT INTO dataset_files(version_id, file_name, file_type, file_size_bytes, storage_path) VALUES %s", files)
        execute_values(cur, "INSERT INTO schemas(version_id, schema_json) VALUES %s", schemas)
        
    conn.commit()
    print(f"[dataset_versions] {len(v_ids)} inserted")
    return v_ids

def seed_pipelines(conn):
    pipelines = []
    for _ in range(NUM_PIPELINES):
        pipelines.append((f"Pipeline-{uuid.uuid4().hex[:6]}", FAKE.sentence()))
        
    with conn.cursor() as cur:
        execute_values(cur, "INSERT INTO pipeline_definitions(name, description) VALUES %s RETURNING id", pipelines)
        pipe_ids = [r[0] for r in cur.fetchall()]
    conn.commit()
    print(f"[pipeline_definitions] {len(pipe_ids)} inserted")
    return pipe_ids

def seed_pipeline_versions(conn, pipe_ids):
    versions = []
    for pipe_id in pipe_ids:
        versions.append((pipe_id, 1))
        
    with conn.cursor() as cur:
        execute_values(cur, "INSERT INTO pipeline_versions(pipeline_id, version_number) VALUES %s RETURNING id", versions)
        v_ids = [r[0] for r in cur.fetchall()]
        
        for v_id in v_ids:
            nodes = [
                (v_id, "extract", "extract_data", '{}'),
                (v_id, "transform", "clean_data", '{}'),
                (v_id, "load", "load_data", '{}')
            ]
            execute_values(cur, "INSERT INTO pipeline_nodes(version_id, node_key, node_type, config) VALUES %s", nodes)
            
            edges = [
                (v_id, "extract", "transform"),
                (v_id, "transform", "load")
            ]
            execute_values(cur, "INSERT INTO pipeline_edges(version_id, from_node_key, to_node_key) VALUES %s", edges)
            
    conn.commit()
    print(f"[pipeline_versions] {len(v_ids)} inserted")
    return v_ids

def seed_runs(conn, pipe_v_ids, ds_v_ids):
    runs = []
    steps = []
    for _ in range(NUM_RUNS):
        pipe_v_id = RNG.choice(pipe_v_ids)
        ds_v_id = RNG.choice(ds_v_ids)
        status = RNG.choice(["pending", "running", "completed", "failed"])
        started = datetime.now() - timedelta(hours=RNG.randint(1, 100))
        completed = started + timedelta(minutes=RNG.randint(1, 60)) if status in ["completed", "failed"] else None
        
        config_snapshot = json.dumps({"param1": RNG.randint(1, 10), "param2": "test"})
        
        runs.append((pipe_v_id, ds_v_id, status, started, completed, config_snapshot))
        
    with conn.cursor() as cur:
        execute_values(cur, "INSERT INTO pipeline_runs(pipeline_version_id, dataset_version_id, status, started_at, completed_at, config_snapshot) VALUES %s RETURNING id", runs)
        run_ids = [r[0] for r in cur.fetchall()]
        
        for run_id in run_ids:
            for node_key in ["extract", "transform", "load"]:
                step_status = RNG.choice(["pending", "running", "completed", "failed"])
                s_started = datetime.now() - timedelta(minutes=RNG.randint(1, 60))
                s_completed = s_started + timedelta(seconds=RNG.randint(10, 300)) if step_status in ["completed", "failed"] else None
                steps.append((run_id, node_key, step_status, s_started, s_completed))
                
        execute_values(cur, "INSERT INTO step_runs(run_id, node_key, status, started_at, completed_at) VALUES %s", steps)
        
    conn.commit()
    print(f"[pipeline_runs] {len(run_ids)} inserted")
    return run_ids

def main():
    print("ResearchHub Data Generator")
    conn = connect()
    try:
        wipe(conn)
        ds_ids = seed_datasets(conn)
        ds_v_ids = seed_dataset_versions(conn, ds_ids)
        pipe_ids = seed_pipelines(conn)
        pipe_v_ids = seed_pipeline_versions(conn, pipe_ids)
        seed_runs(conn, pipe_v_ids, ds_v_ids)
        
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM dataset_versions")
            n_dv = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM pipeline_runs")
            n_runs = cur.fetchone()[0]
            
        print(f"\n=== SUMMARY ===")
        print(f"dataset versions: {n_dv}")
        print(f"pipeline runs: {n_runs}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
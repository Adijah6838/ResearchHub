from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .db import get_db_connection
from pydantic import BaseModel
from typing import List, Optional
import datetime

app = FastAPI(title="ResearchHub Main API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Dataset(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    owner_id: int
    license: str
    created_at: datetime.datetime

class PipelineRun(BaseModel):
    id: int
    pipeline_version_id: int
    dataset_version_id: int
    status: str
    started_at: Optional[datetime.datetime] = None
    completed_at: Optional[datetime.datetime] = None

@app.get("/api/datasets", response_model=List[Dataset])
def get_datasets():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, description, owner_id, license, created_at FROM datasets ORDER BY id DESC LIMIT 50")
            rows = cur.fetchall()
        return [
            Dataset(
                id=r[0], name=r[1], description=r[2], owner_id=r[3],
                license=r[4], created_at=r[5]
            ) for r in rows
        ]
    finally:
        conn.close()

@app.get("/api/runs", response_model=List[PipelineRun])
def get_runs():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, pipeline_version_id, dataset_version_id, status, started_at, completed_at FROM pipeline_runs ORDER BY id DESC LIMIT 50")
            rows = cur.fetchall()
        return [
            PipelineRun(
                id=r[0], pipeline_version_id=r[1], dataset_version_id=r[2],
                status=r[3], started_at=r[4], completed_at=r[5]
            ) for r in rows
        ]
    finally:
        conn.close()
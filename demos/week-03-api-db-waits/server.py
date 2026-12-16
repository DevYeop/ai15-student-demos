from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import FileResponse

from api_eval import generate

app = FastAPI()
jobs = {}


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


async def finish(job_id, case, improved):
    jobs[job_id] = await generate(case, improved)


@app.post("/jobs", status_code=202)
async def create_job(background: BackgroundTasks,
                     case: Literal["normal", "slow", "flaky"], improved: bool):
    job_id = uuid4().hex
    jobs[job_id] = {"status": "running"}
    background.add_task(finish, job_id, case, improved)
    return {"jobId": job_id}


@app.get("/jobs/{job_id}")
async def read_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "작업을 찾을 수 없습니다.")
    return jobs[job_id]

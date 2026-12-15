from asyncio import sleep
from pathlib import Path
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import FileResponse

app = FastAPI()
# ponytail: 실습용 메모리 저장소입니다. 여러 서버에서는 공용 DB에 상태를 저장합니다.
jobs = {}


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


async def generate(job_id: str, fail: bool):
    # 5초짜리 생성 작업을 흉내 냅니다.
    await sleep(5)
    if fail:
        jobs[job_id] = {"status": "failed", "result": "생성 작업이 실패했습니다."}
    else:
        jobs[job_id] = {"status": "completed", "result": "시안이 완성됐습니다."}


@app.post("/jobs", status_code=202)
async def create_job(background: BackgroundTasks, fail: bool = False):
    job_id = uuid4().hex
    jobs[job_id] = {"status": "running"}
    background.add_task(generate, job_id, fail)
    return {"jobId": job_id}


@app.get("/jobs/{job_id}")
async def read_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "작업을 찾을 수 없습니다.")
    return jobs[job_id]

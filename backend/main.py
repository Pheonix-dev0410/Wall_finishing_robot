import time
import logging
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from .database import SessionLocal, init_db, Trajectory
from .models import PlanRequest, PlanResponse
from .planner import CoveragePlanner

init_db()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="Wall Finishing Robot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_request_time(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    logger.info(f"{request.method} {request.url.path} - {duration:.4f}s")
    response.headers["X-Process-Time"] = str(duration)
    return response


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/plan", response_model=PlanResponse)
def create_plan(req: PlanRequest, db: Session = Depends(get_db)):
    planner = CoveragePlanner(req.width, req.height)
    
    obstacles_data = []
    for obs in req.obstacles:
        planner.add_obstacle(obs.x, obs.y, obs.w, obs.h)
        obstacles_data.append(obs.model_dump())

    path = planner.generate_path()

    trajectory = Trajectory(
        width=req.width,
        height=req.height,
        obstacles=obstacles_data,
        path=path
    )
    db.add(trajectory)
    db.commit()
    db.refresh(trajectory)

    return trajectory


@app.get("/trajectories", response_model=List[PlanResponse])
def list_trajectories(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(Trajectory).order_by(Trajectory.created_at.desc()).offset(skip).limit(limit).all()


@app.get("/trajectories/{trajectory_id}", response_model=PlanResponse)
def get_trajectory(trajectory_id: int, db: Session = Depends(get_db)):
    traj = db.query(Trajectory).filter(Trajectory.id == trajectory_id).first()
    if not traj:
        raise HTTPException(status_code=404, detail="Trajectory not found")
    return traj

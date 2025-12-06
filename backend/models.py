from pydantic import BaseModel, ConfigDict
from typing import List, Tuple
from datetime import datetime


class Obstacle(BaseModel):
    x: float
    y: float
    w: float
    h: float


class PlanRequest(BaseModel):
    width: float
    height: float
    obstacles: List[Obstacle] = []


class PlanResponse(BaseModel):
    id: int
    width: float
    height: float
    obstacles: List[Obstacle]
    path: List[Tuple[float, float]]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

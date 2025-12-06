import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from wall_finishing_robot.backend.main import app, get_db
from wall_finishing_robot.backend.database import Base

TEST_DB_URL = "sqlite:///./test.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

Base.metadata.create_all(bind=test_engine)


def get_test_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = get_test_db
client = TestClient(app)


class TestPlanCreation:
    def test_basic_plan(self):
        response = client.post("/plan", json={
            "width": 5.0,
            "height": 5.0,
            "obstacles": [{"x": 2.0, "y": 2.0, "w": 1.0, "h": 1.0}]
        })
        assert response.status_code == 200
        data = response.json()
        assert data["width"] == 5.0
        assert len(data["path"]) > 0
        assert "id" in data

    def test_no_obstacles(self):
        response = client.post("/plan", json={
            "width": 5.0,
            "height": 5.0,
            "obstacles": []
        })
        assert response.status_code == 200
        assert len(response.json()["path"]) > 0

    def test_zero_width(self):
        response = client.post("/plan", json={
            "width": 0.0,
            "height": 5.0,
            "obstacles": []
        })
        assert response.status_code == 200
        assert len(response.json()["path"]) == 0

    def test_negative_dimensions(self):
        response = client.post("/plan", json={
            "width": -5.0,
            "height": 5.0,
            "obstacles": []
        })
        assert response.status_code == 200
        assert len(response.json()["path"]) == 0


class TestObstacleHandling:
    def test_obstacle_outside_wall(self):
        response = client.post("/plan", json={
            "width": 5.0,
            "height": 5.0,
            "obstacles": [{"x": 10.0, "y": 10.0, "w": 1.0, "h": 1.0}]
        })
        assert response.status_code == 200
        assert len(response.json()["path"]) >= 20

    def test_wall_fully_blocked(self):
        response = client.post("/plan", json={
            "width": 5.0,
            "height": 5.0,
            "obstacles": [{"x": 0.0, "y": 0.0, "w": 6.0, "h": 6.0}]
        })
        assert response.status_code == 200
        assert len(response.json()["path"]) == 0

    def test_overlapping_obstacles(self):
        response = client.post("/plan", json={
            "width": 5.0,
            "height": 5.0,
            "obstacles": [
                {"x": 2.0, "y": 2.0, "w": 1.0, "h": 1.0},
                {"x": 2.5, "y": 2.5, "w": 1.0, "h": 1.0}
            ]
        })
        assert response.status_code == 200
        assert len(response.json()["path"]) > 0

    def test_many_small_obstacles_performance(self):
        obstacles = [{"x": i * 0.2, "y": i * 0.2, "w": 0.1, "h": 0.1} for i in range(20)]
        response = client.post("/plan", json={
            "width": 5.0,
            "height": 5.0,
            "obstacles": obstacles
        })
        assert response.status_code == 200
        assert len(response.json()["path"]) > 0


class TestTrajectoryRetrieval:
    def test_list_trajectories(self):
        response = client.get("/trajectories")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_pagination(self):
        for _ in range(5):
            client.post("/plan", json={"width": 1.0, "height": 1.0, "obstacles": []})
        
        response = client.get("/trajectories?skip=0&limit=3")
        assert response.status_code == 200
        assert len(response.json()) == 3

    def test_get_by_id(self):
        create_res = client.post("/plan", json={
            "width": 3.0,
            "height": 3.0,
            "obstacles": []
        })
        traj_id = create_res.json()["id"]
        
        response = client.get(f"/trajectories/{traj_id}")
        assert response.status_code == 200
        assert response.json()["id"] == traj_id

    def test_invalid_id(self):
        response = client.get("/trajectories/99999")
        assert response.status_code == 404

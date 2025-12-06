# 🤖 Wall Finishing Robot - Coverage Path Planner

A sophisticated autonomous path planning system for wall finishing robots using the Boustrophedon algorithm with intelligent obstacle avoidance.

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## 📹 Video Demo

**[Watch the complete project walkthrough →](https://drive.google.com/file/d/1vG1q1G7Gc78xV48iFpDrQIHZm5XIYJfh/view?usp=sharing)**

---

## ✨ Features

- **🧠 Boustrophedon Coverage Planning** — Efficient lawnmower-pattern algorithm for complete wall coverage
- **🚧 Intelligent Obstacle Avoidance** — Navigates around windows, doors, and irregular obstacles with 90° precision
- **💾 Persistent Storage** — SQLite database with SQLAlchemy ORM for plan history and retrieval
- **🎨 Interactive Visualization** — Real-time Canvas API rendering with playback animation
- **⚡ RESTful API** — FastAPI backend with comprehensive endpoint documentation
- **✅ Comprehensive Testing** — 12 test cases covering edge scenarios and performance

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- pip
- Modern web browser

### Installation

```bash
# Clone repository
git clone <your-repo-url>
cd wall_finishing_robot

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### Running the Application

**Terminal 1 - Backend:**
```bash
uvicorn wall_finishing_robot.backend.main:app --reload
```
Backend runs at `http://localhost:8000`

**Terminal 2 - Frontend:**
```bash
python3 -m http.server 8080 --directory wall_finishing_robot/frontend
```
Frontend runs at `http://localhost:8080`

### Running Tests

```bash
PYTHONPATH=. pytest wall_finishing_robot/backend/tests/test_api.py -v
```

---

## 📖 API Documentation

### `POST /plan`
Generate a new coverage plan.

**Request:**
```json
{
  "width": 5.0,
  "height": 5.0,
  "obstacles": [
    {"x": 2.0, "y": 2.0, "w": 0.5, "h": 0.5}
  ]
}
```

**Response:**
```json
{
  "id": 1,
  "width": 5.0,
  "height": 5.0,
  "obstacles": [...],
  "path": [[0.25, 0.0], [0.25, 5.0], ...],
  "created_at": "2025-12-06T12:00:00Z"
}
```

### `GET /trajectories`
List all saved plans (with pagination).

**Query Parameters:**
- `skip`: Offset (default: 0)
- `limit`: Max results (default: 10)

### `GET /trajectories/{id}`
Retrieve a specific plan by ID.

---

## 🧮 Algorithm Details

The **Boustrophedon Coverage Algorithm** works as follows:

1. **Strip Division** — Wall is divided into vertical strips of `tool_width`
2. **Direction Alternation** — Robot alternates between upward and downward motion
3. **Obstacle Detection** — Each strip is scanned for obstacles, creating valid segments
4. **Boundary Tracing** — When encountering obstacles, robot traces around edges with horizontal and vertical moves only
5. **Complete Coverage** — All non-obstructed areas are covered exactly once

**Key optimizations:**
- Sampling resolution tied to tool width (`step = tool_width / 10`)
- Spatial indexing for O(1) average obstacle lookup
- Edge-hugging navigation for minimal path length

---

## 🎯 Use Cases

- **Autonomous Wall Painting** — Industrial robots for commercial buildings
- **Surface Finishing** — Drywall smoothing, texture application
- **Inspection Systems** — Automated wall defect detection
- **Research & Education** — Coverage planning algorithm demonstrations

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | FastAPI, Pydantic, SQLAlchemy |
| Database | SQLite |
| Testing | Pytest |
| Frontend | Vanilla JavaScript, Canvas API |
| Styling | Modern CSS with dark theme |

---

## 📊 Test Coverage

```
✅ Basic plan creation
✅ No obstacles scenario
✅ Zero/negative dimensions edge cases
✅ Obstacles outside wall boundaries
✅ Fully blocked wall scenario
✅ Overlapping obstacles
✅ Performance with many small obstacles
✅ Pagination and retrieval
✅ Invalid ID handling
```

**12 tests | 100% pass rate | <1s execution**

---

## 👨‍💻 Author

**Pranav Garg**  
3rd Year Computer Science Student  
Netaji Subhas University of Technology (NSUT)

## 🔗 Links

- **Video Demo:** [Google Drive](https://drive.google.com/file/d/1vG1q1G7Gc78xV48iFpDrQIHZm5XIYJfh/view?usp=sharing)

---

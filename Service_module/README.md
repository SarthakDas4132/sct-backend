# TractorOS Service Module

The independent **Service Module** for TractorOS, an AI-powered Tractor Dealership Management System.

This module manages everything that happens after a customer requests servicing. It acts as an automated Service Department: receiving requests, determining the responsible branch geographically, filtering and scoring mechanics, assigning the best mechanic, creating job cards, and populating mechanic dashboards—all without manual coordination.

---

## 🛠️ Technology Stack

- **FastAPI**: Core API layer.
- **SQLAlchemy**: ORM for PostgreSQL and SQLite.
- **Pydantic**: Input validation and response serialization.
- **Repository Pattern**: Abstracted database queries for cleaner service logic.
- **Layered Architecture**: Strict separation of concerns (`API -> Service -> Repository -> Database`).

---

## 📂 Folder Structure

```text
Service_module/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py         # Endpoints for SRs, JobCards, Mechanics, Dashboards
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py         # Configuration settings via pydantic-settings
│   │   └── database.py       # Engine creation, Sessionmaker, get_db dependency
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py           # Declarative base
│   │   ├── branch.py
│   │   ├── customer.py
│   │   ├── mechanic.py
│   │   ├── tractor.py
│   │   ├── service_request.py
│   │   ├── job_card.py
│   │   └── notification.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── base.py           # Generic CRUD Base Repository
│   │   ├── branch.py
│   │   ├── customer.py
│   │   ├── mechanic.py
│   │   ├── tractor.py
│   │   ├── service_request.py
│   │   └── job_card.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── assignment.py     # Core Mechanic Assignment Engine
│   │   ├── service_request.py
│   │   └── job_card.py
│   └── utils/
│       ├── __init__.py
│       └── distance.py       # Haversine distance calculator
├── seed/
│   ├── __init__.py
│   └── seeder.py             # Realistic prototype data generator (45+ entities)
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Pytest database & client fixtures
│   └── test_assignment.py    # Unit tests for scoring, routing, and workflows
├── main.py                   # FastAPI Application Entrypoint
├── requirements.txt          # Module dependencies
└── README.md                 # Setup & usage documentation
```

---

## 🎯 Mechanic Assignment Engine & Scoring Logic

When a `ServiceRequest` is created:
1. **Identify Location**: Retrieves coordinates from the request (defaults to the customer's home coordinates if not provided).
2. **Responsible Branch**: Determines the nearest branch (from *Junnar*, *Ambegaon*, *Parner*) using geodesic Haversine distance.
3. **Filter Candidates**: Retrieves mechanics belonging to that branch who are `Available` and have active workloads below their daily limit.
4. **Generate Assignment Score**: Computes a penalty score (lower is better) combining distance and workload:
   $$\text{Score} = (\text{Distance in km} \times 1.0) + (\text{Active Jobs} \times 5.0)$$
5. **Assign**: Assigns the candidate with the lowest score, transitions request status to `Assigned`, increments mechanic active jobs, automatically creates a `JobCard` parent document, and posts a notification.

---

## 🚀 Setup & Execution

### 1. Installation
Create and activate a virtual environment, then install dependencies:
```bash
# From the Service_module directory
python -m venv venv
venv\Scripts\activate       # Windows PowerShell / CMD
pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file in the `Service_module` directory. By default, it will fall back to using the postgres credentials matching the main project, or SQLite if PostgreSQL is unavailable:
```env
DATABASE_URL=postgresql+psycopg2://postgres:password@localhost:5432/tractoros
DATABASE_ECHO=false
DEBUG=true
```

### 3. Database Seeding
Initialize the database schemas and populate with 3 branches, 10 mechanics, 30 customers, 30 tractors, and 15 service requests (which will be automatically routed & assigned):
```bash
python seed/seeder.py
```

### 4. Running the Development Server
Start the FastAPI server:
```bash
uvicorn main:app --reload --port 8001
```
Open [http://localhost:8001/docs](http://localhost:8001/docs) in your browser to interact with the API Swagger UI.

### 5. Running Tests
Run pytest to verify distance formulas, assignment weights, and status transition workflows:
```bash
pytest
```

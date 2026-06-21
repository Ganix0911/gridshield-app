# GridShield - Setup Guide

## Prerequisites

Before running GridShield, ensure you have the following installed:

| Tool | Version | Purpose |
|------|---------|---------|
| Docker | 20.10+ | Containerization |
| Docker Compose | 2.0+ | Multi-container orchestration |
| Node.js | 18+ | Frontend development |
| Python | 3.11+ | Backend development |
| kubectl | 1.27+ | Kubernetes management |
| Terraform | 1.0+ | Infrastructure provisioning |

## Quick Start (Docker Compose)

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/gridshield.git
cd gridshield
```

### Step 2: Start the Application

```bash
docker compose up --build
```

This starts three containers:
- **PostgreSQL** on port `5432`
- **Flask Backend** on port `5000`
- **React Frontend** on port `3000`

### Step 3: Verify the Application

| Service | URL | Expected |
|---------|-----|----------|
| Frontend | http://localhost:3000 | Dashboard with substations |
| Backend API | http://localhost:5000/api/substations | JSON array of substations |
| Health Check | http://localhost:5000/health | `{"status": "healthy"}` |
| Metrics | http://localhost:5000/metrics | Prometheus metrics |

### Step 4: Test the Simulation Endpoints

```bash
# Simulate a substation failure
curl -X POST http://localhost:5000/api/simulate-failure

# Simulate a communication outage
curl -X POST http://localhost:5000/api/simulate-outage
```

## Local Development (Without Docker)

### Backend

```bash
cd backend
pip install -r requirements.txt

# Set environment variables
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=gridshield
export DB_USER=gridshield
export DB_PASSWORD=gridshield123

python app.py
```

### Frontend

```bash
cd frontend
npm install
npm start
```

The React dev server runs on http://localhost:3000.

## Running Tests

### Backend Tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Stopping the Application

```bash
docker compose down

# To also remove volumes (database data):
docker compose down -v
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Port already in use | Stop other services or change ports in `docker-compose.yml` |
| Database connection failed | Wait 10-15 seconds for PostgreSQL to be ready |
| Frontend shows "Connection Error" | Ensure backend is running on port 5000 |
| Docker build fails | Run `docker system prune` and retry |

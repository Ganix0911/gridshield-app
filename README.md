# ⚡ GridShield - National Energy Grid Monitoring Platform

A college-level DevOps project demonstrating 11 core DevOps concepts through a Power Grid Monitoring Dashboard.

![Status](https://img.shields.io/badge/status-active-brightgreen)
![Docker](https://img.shields.io/badge/Docker-✓-blue)
![Kubernetes](https://img.shields.io/badge/Kubernetes-✓-blue)
![Terraform](https://img.shields.io/badge/Terraform-✓-purple)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [DevOps Concepts Demonstrated](#devops-concepts-demonstrated)
- [API Endpoints](#api-endpoints)
- [Documentation](#documentation)

---

## Overview

GridShield is a simulated Power Grid Monitoring system that tracks substation telemetry data (voltage, current, temperature, status). The application is intentionally simple — the focus is on the DevOps infrastructure surrounding it.

### Features

- 📊 Real-time substation monitoring dashboard
- 🔄 Simulated telemetry data (auto-generated every 5 seconds)
- 🚨 Alert system (high temperature, low voltage, communication failure)
- 📈 Telemetry history storage
- 🔥 Failure and outage simulation endpoints

---

## Architecture

### High-Level Architecture

```mermaid
graph TB
    User["👤 User"] -->|HTTP| Frontend["⚛️ React Frontend<br/>Nginx - Port 3000"]
    Frontend -->|/api proxy| Backend["🐍 Flask Backend<br/>Gunicorn - Port 5000"]
    Backend -->|SQL| DB["🐘 PostgreSQL<br/>Port 5432"]
    Backend -->|/metrics| Prometheus["📊 Prometheus<br/>Port 9090"]
    Prometheus --> Grafana["📈 Grafana<br/>Port 3001"]
    Backend -->|JSON logs| Logstash["📝 Logstash<br/>Port 5044"]
    Logstash --> Elasticsearch["🔍 Elasticsearch<br/>Port 9200"]
    Elasticsearch --> Kibana["📋 Kibana<br/>Port 5601"]
    Backend -.->|Secret retrieval| Vault["🔐 HashiCorp Vault<br/>Port 8200"]
```

### Deployment Architecture

```mermaid
graph TB
    subgraph "Developer Workflow"
        Dev["👨‍💻 Developer"] -->|push| GitHub["📦 GitHub"]
        GitHub -->|webhook| Jenkins["🔧 Jenkins CI/CD"]
        Jenkins -->|build & push| DockerHub["🐳 Docker Hub"]
    end

    subgraph "Infrastructure (Terraform)"
        Terraform["🏗️ Terraform"] -->|provisions| AWS["☁️ AWS"]
        AWS --> VPC["🌐 VPC"]
        VPC --> Subnet1["Subnet 1"]
        VPC --> Subnet2["Subnet 2"]
        Subnet1 --> EKS["☸️ EKS Cluster"]
        Subnet2 --> EKS
    end

    subgraph "Kubernetes Cluster"
        EKS --> FE["Frontend<br/>2 replicas"]
        EKS --> BE["Backend<br/>2-5 replicas<br/>HPA"]
        EKS --> PG["PostgreSQL<br/>1 replica + PVC"]
    end

    DockerHub -->|pull images| EKS

    subgraph "Observability"
        BE --> Prom["Prometheus"]
        Prom --> Graf["Grafana"]
        BE --> ELK["ELK Stack"]
    end
```

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 18 | Dashboard UI |
| Backend | Flask (Python) | REST API |
| Database | PostgreSQL 15 | Data storage |
| Containerization | Docker | Container packaging |
| Orchestration | Kubernetes (EKS) | Container management |
| CI/CD | Jenkins | Automated pipeline |
| IaC | Terraform | AWS provisioning |
| Monitoring | Prometheus + Grafana | Metrics & dashboards |
| Logging | ELK Stack | Centralized logging |
| Secrets | HashiCorp Vault | Secret management |

---

## Project Structure

```
gridshield/
├── frontend/                  # React Frontend
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.jsx           # Main dashboard component
│   │   ├── index.js           # React entry point
│   │   └── index.css          # Styles
│   ├── nginx.conf             # Nginx reverse proxy config
│   ├── Dockerfile             # Multi-stage build
│   └── package.json
│
├── backend/                   # Flask Backend
│   ├── app.py                 # Main application
│   ├── init_db.sql            # Database schema & seed data
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile
│   └── tests/
│       └── test_app.py        # Unit tests
│
├── k8s/                       # Kubernetes Manifests
│   ├── configmap.yaml
│   ├── secrets.yaml
│   ├── postgres-deployment.yaml
│   ├── backend-deployment.yaml
│   ├── frontend-deployment.yaml
│   ├── services.yaml
│   └── hpa.yaml
│
├── terraform/                 # Infrastructure as Code
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   ├── vpc.tf
│   └── eks.tf
│
├── jenkins/                   # CI/CD
│   └── Jenkinsfile
│
├── monitoring/                # Prometheus + Grafana
│   ├── prometheus.yml
│   ├── grafana-dashboard.json
│   └── grafana-datasource.yml
│
├── logging/                   # ELK Stack
│   ├── elasticsearch.yml
│   ├── logstash.conf
│   ├── kibana.yml
│   └── docker-compose.elk.yml
│
├── vault/                     # Secret Management
│   ├── vault-config.hcl
│   ├── vault-setup.sh
│   └── vault-policy.hcl
│
├── docs/                      # Documentation
│   ├── setup-guide.md
│   ├── deployment-guide.md
│   ├── monitoring-guide.md
│   ├── logging-guide.md
│   ├── disaster-recovery.md
│   └── viva-questions.md
│
├── docker-compose.yml         # Local dev stack
└── README.md                  # This file
```

---

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Git

### Run Locally

```bash
# Clone the repository
git clone https://github.com/your-username/gridshield.git
cd gridshield

# Start the stack
docker compose up --build

# Open the dashboard
open http://localhost:3000
```

### Test API

```bash
# Get substations
curl http://localhost:5000/api/substations

# Get telemetry
curl http://localhost:5000/api/telemetry

# Simulate failure
curl -X POST http://localhost:5000/api/simulate-failure

# Simulate outage
curl -X POST http://localhost:5000/api/simulate-outage
```

---

## DevOps Concepts Demonstrated

| # | Concept | Implementation |
|---|---------|---------------|
| 1 | **Docker** | Dockerfiles for frontend/backend, docker-compose for local dev |
| 2 | **Kubernetes** | Deployments, Services, ConfigMaps, Secrets, PVC |
| 3 | **Jenkins CI/CD** | 6-stage pipeline: checkout → test → build → deploy |
| 4 | **Terraform** | AWS VPC, Subnets, IGW, Security Groups, EKS |
| 5 | **Prometheus** | Backend metrics: request count, latency, errors |
| 6 | **Grafana** | 6-panel dashboard with real-time visualization |
| 7 | **ELK Stack** | Structured JSON logging → Elasticsearch → Kibana |
| 8 | **Vault** | Database credential storage and retrieval |
| 9 | **Disaster Recovery** | Pod failure, node failure, DB recovery, traffic spike |
| 10 | **Auto Scaling** | HPA: 2-5 replicas at 70% CPU threshold |
| 11 | **Infrastructure as Code** | All infrastructure defined in Terraform files |

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/substations` | List all substations with latest telemetry |
| GET | `/api/telemetry?limit=N` | Get recent telemetry records |
| POST | `/api/simulate-failure` | Simulate a substation failure |
| POST | `/api/simulate-outage` | Simulate a communication outage |
| GET | `/health` | Health check |
| GET | `/metrics` | Prometheus metrics |

---

## Documentation

| Document | Description |
|----------|-------------|
| [Setup Guide](docs/setup-guide.md) | Prerequisites and local setup |
| [Deployment Guide](docs/deployment-guide.md) | AWS deployment with Terraform & K8s |
| [Monitoring Guide](docs/monitoring-guide.md) | Prometheus & Grafana setup |
| [Logging Guide](docs/logging-guide.md) | ELK Stack configuration |
| [Disaster Recovery](docs/disaster-recovery.md) | DR scenarios and recovery |
| [Viva Questions](docs/viva-questions.md) | 35 Q&A for exam preparation |

---

## License

This project is created for educational purposes as part of a DevOps course.

---

*Built with ⚡ by GridShield Team*

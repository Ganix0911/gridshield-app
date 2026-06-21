# GridShield - Deployment Guide

## Overview

This guide covers deploying GridShield to AWS using:
- **Terraform** to provision infrastructure (VPC, EKS)
- **Docker Hub** for container images
- **Kubernetes** for orchestration
- **Jenkins** for CI/CD automation

## Step 1: Provision Infrastructure with Terraform

### 1.1 Configure AWS Credentials

```bash
export AWS_ACCESS_KEY_ID="your-access-key"
export AWS_SECRET_ACCESS_KEY="your-secret-key"
export AWS_DEFAULT_REGION="ap-south-1"
```

### 1.2 Initialize and Apply Terraform

```bash
cd terraform

# Initialize Terraform
terraform init

# Preview changes
terraform plan

# Apply infrastructure
terraform apply
```

This creates:
- VPC with 2 public subnets
- Internet Gateway and Route Table
- Security Group
- EKS Cluster with 2 worker nodes (t3.medium)

### 1.3 Configure kubectl

```bash
aws eks update-kubeconfig --name gridshield-cluster --region ap-south-1
kubectl get nodes  # Verify nodes are ready
```

## Step 2: Build and Push Docker Images

```bash
# Login to Docker Hub
docker login

# Build images
docker build -t your-dockerhub-user/gridshield-backend:v1 ./backend
docker build -t your-dockerhub-user/gridshield-frontend:v1 ./frontend

# Push images
docker push your-dockerhub-user/gridshield-backend:v1
docker push your-dockerhub-user/gridshield-frontend:v1
```

## Step 3: Deploy to Kubernetes

### 3.1 Update Image Names

Edit `k8s/backend-deployment.yaml` and `k8s/frontend-deployment.yaml` to use your Docker Hub username:

```yaml
image: your-dockerhub-user/gridshield-backend:v1
```

### 3.2 Apply Kubernetes Manifests

```bash
# Apply in order (dependencies first)
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/postgres-deployment.yaml
kubectl apply -f k8s/services.yaml
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/hpa.yaml
```

### 3.3 Verify Deployment

```bash
# Check all pods are running
kubectl get pods

# Check services
kubectl get services

# Check HPA
kubectl get hpa

# Get frontend external URL
kubectl get service frontend-service
```

## Step 4: Jenkins CI/CD Setup

### 4.1 Install Jenkins

```bash
# Using Docker
docker run -d -p 8080:8080 -p 50000:50000 \
  -v jenkins_home:/var/jenkins_home \
  jenkins/jenkins:lts
```

### 4.2 Configure Jenkins Credentials

In Jenkins Dashboard → Manage Jenkins → Credentials, add:

| ID | Type | Description |
|----|------|-------------|
| `docker-hub-credentials` | Username/Password | Docker Hub login |
| `kubeconfig` | Secret File | Kubernetes config file |

### 4.3 Create Pipeline

1. New Item → Pipeline
2. Pipeline Definition: "Pipeline script from SCM"
3. SCM: Git → Repository URL
4. Script Path: `jenkins/Jenkinsfile`
5. Save and Build

### 4.4 Pipeline Stages

| Stage | What it does |
|-------|-------------|
| Checkout | Pulls latest code from Git |
| Install Dependencies | Installs Python and Node packages |
| Run Tests | Runs pytest and npm test |
| Build Docker Images | Builds frontend + backend images |
| Push Images | Pushes to Docker Hub |
| Deploy to Kubernetes | Applies K8s manifests and updates images |

## Step 5: Teardown

```bash
# Delete Kubernetes resources
kubectl delete -f k8s/

# Destroy Terraform infrastructure
cd terraform
terraform destroy
```

## Cost Estimation (AWS)

| Resource | Monthly Cost (approx.) |
|----------|----------------------|
| EKS Cluster | ~$73 |
| 2x t3.medium nodes | ~$60 |
| Load Balancer | ~$18 |
| **Total** | **~$151/month** |

> **Tip**: Destroy infrastructure when not in use to avoid charges.

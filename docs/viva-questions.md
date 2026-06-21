# GridShield - Viva Questions and Answers

## Docker

**Q1: What is Docker and why did you use it in this project?**
A: Docker is a containerization platform that packages applications with their dependencies into containers. We used it to ensure GridShield runs consistently across different environments (dev, staging, production). Our frontend, backend, and database each run in their own container.

**Q2: Explain the difference between a Docker image and a container.**
A: A Docker image is a read-only template with application code and dependencies (like a blueprint). A container is a running instance of an image. You can create multiple containers from the same image.

**Q3: What is a multi-stage Docker build?**
A: A multi-stage build uses multiple `FROM` statements to create smaller final images. In our frontend Dockerfile, Stage 1 uses Node.js to build the React app, and Stage 2 uses Nginx to serve it. The final image doesn't include Node.js, making it much smaller.

**Q4: What is Docker Compose and how is it used here?**
A: Docker Compose is a tool for defining multi-container applications using a YAML file. Our `docker-compose.yml` defines three services (frontend, backend, postgres), their networks, volumes, and dependencies. `docker compose up` starts the entire stack.

**Q5: What are Docker volumes and why are they important?**
A: Volumes persist data beyond the container lifecycle. We use a volume for PostgreSQL so database data isn't lost when the container restarts.

---

## Kubernetes

**Q6: What is Kubernetes and why is it needed?**
A: Kubernetes (K8s) is a container orchestration platform. While Docker runs containers, K8s manages them at scale — handling deployment, scaling, load balancing, and self-healing. We use it to run GridShield in production with multiple replicas and auto-scaling.

**Q7: Explain Pods, Deployments, and Services in Kubernetes.**
A: 
- **Pod**: Smallest deployable unit, wraps one or more containers
- **Deployment**: Manages pods, ensures desired replica count, handles rolling updates
- **Service**: Provides stable network endpoint to access pods (which have dynamic IPs)

**Q8: What is a Horizontal Pod Autoscaler (HPA)?**
A: HPA automatically scales the number of pods based on metrics like CPU usage. Our backend HPA scales from 2 to 5 replicas when average CPU exceeds 70%.

**Q9: What is the difference between ClusterIP and LoadBalancer service types?**
A: ClusterIP is internal-only (accessible within the cluster). LoadBalancer exposes the service externally via a cloud load balancer. Our backend uses ClusterIP (internal), and frontend uses LoadBalancer (external access).

**Q10: What are ConfigMaps and Secrets?**
A: ConfigMaps store non-sensitive configuration (database host, ports). Secrets store sensitive data (passwords, tokens) in base64-encoded format. Both are injected into pods as environment variables.

---

## Jenkins CI/CD

**Q11: What is CI/CD and why is it important?**
A: CI (Continuous Integration) automatically builds and tests code on every commit. CD (Continuous Delivery/Deployment) automatically deploys to production. It reduces manual errors, speeds up releases, and ensures code quality.

**Q12: Explain the stages in your Jenkinsfile.**
A: 
1. **Checkout**: Pull latest code from Git
2. **Install Dependencies**: Install Python/Node packages
3. **Run Tests**: Execute pytest and npm test
4. **Build Docker Images**: Build frontend and backend images
5. **Push Images**: Push to Docker Hub
6. **Deploy to Kubernetes**: Apply K8s manifests and update images

**Q13: What are Jenkins credentials and how are they used?**
A: Jenkins credentials securely store sensitive data like Docker Hub passwords and Kubernetes config files. We reference them using `credentials('id')` in the Jenkinsfile, so secrets aren't hardcoded.

---

## Terraform

**Q14: What is Terraform and what is Infrastructure as Code (IaC)?**
A: Terraform is an IaC tool by HashiCorp. IaC means defining infrastructure (servers, networks, clusters) as code files instead of clicking through a cloud console. Benefits: version control, repeatability, and documentation.

**Q15: Explain the Terraform workflow.**
A: 
1. `terraform init` — Download provider plugins
2. `terraform plan` — Preview changes without applying
3. `terraform apply` — Create/update infrastructure
4. `terraform destroy` — Remove all infrastructure

**Q16: What AWS resources does your Terraform create?**
A: VPC, 2 public subnets, Internet Gateway, Route Table, Security Group, EKS Cluster with 2 worker nodes, and IAM roles for cluster and node access.

**Q17: What is Terraform state and why is it important?**
A: Terraform state is a file that tracks which real-world resources Terraform manages. It maps config to actual infrastructure. Without it, Terraform can't know what exists and would try to recreate everything.

---

## Prometheus

**Q18: What is Prometheus and how does it work?**
A: Prometheus is an open-source monitoring system. It works on a pull model — it scrapes metrics from HTTP endpoints (`/metrics`) at regular intervals and stores them as time series data.

**Q19: What metrics does GridShield expose?**
A: 
- `gridshield_request_total`: HTTP request count by method/endpoint/status
- `gridshield_request_latency_seconds`: Request duration histogram
- `gridshield_errors_total`: Error count by type
- `gridshield_telemetry_events_total`: Telemetry generation count

**Q20: What is PromQL? Give an example.**
A: PromQL is Prometheus Query Language. Example: `rate(gridshield_request_total[5m])` calculates the per-second request rate over the last 5 minutes.

---

## Grafana

**Q21: What is Grafana and how does it integrate with Prometheus?**
A: Grafana is a visualization platform. It connects to Prometheus as a data source and displays metrics as dashboards with graphs, gauges, and tables. We auto-provision the Prometheus data source using a YAML config.

**Q22: What panels does your Grafana dashboard have?**
A: Active substations, failed substations, telemetry events per minute, API response time (P50/P95), CPU usage, and memory usage.

---

## ELK Stack

**Q23: What is the ELK Stack?**
A: ELK = Elasticsearch + Logstash + Kibana.
- **Elasticsearch**: Stores and indexes logs
- **Logstash**: Collects, parses, and transforms logs
- **Kibana**: Web UI for searching and visualizing logs

**Q24: How does logging work in GridShield?**
A: Flask outputs JSON-formatted logs → Logstash receives them via TCP → Logstash parses JSON and adds metadata → Logs are stored in Elasticsearch → Kibana provides a search interface.

**Q25: Why use structured (JSON) logging instead of plain text?**
A: JSON logs are machine-parseable, making them easy for Logstash to process. Fields like `level`, `timestamp`, and `module` can be indexed and filtered in Kibana without complex regex parsing.

---

## Vault

**Q26: What is HashiCorp Vault and why is it needed?**
A: Vault is a secrets management tool. Instead of hardcoding passwords in code or config files, we store them in Vault and retrieve them at runtime. This prevents secrets from leaking through Git or logs.

**Q27: How does GridShield use Vault?**
A: The Flask backend tries to read database credentials from Vault first. If Vault is unavailable, it falls back to environment variables. This demonstrates the concept without making Vault a hard dependency.

**Q28: What is a Vault policy?**
A: A Vault policy defines what secrets a token can access. Our `gridshield-readonly` policy allows reading secrets at `secret/data/gridshield/*` but not modifying them.

---

## Disaster Recovery

**Q29: How does Kubernetes handle pod failures?**
A: The Deployment controller continuously monitors pod count. If a pod crashes, it automatically creates a replacement. With `replicas: 2`, one pod serves traffic while the other recovers (~20-30 seconds).

**Q30: How does the HPA handle traffic spikes?**
A: HPA monitors CPU usage every 15 seconds. When average CPU exceeds 70%, it gradually increases replicas (up to 5). When load decreases, it scales back down. This takes ~40-60 seconds.

**Q31: How is database data preserved during failures?**
A: PostgreSQL uses a PersistentVolumeClaim (PVC) backed by cloud storage (EBS). When the pod crashes and restarts, it mounts the same volume, so no data is lost.

---

## General DevOps

**Q32: What is the difference between monolithic and microservice architecture?**
A: Monolithic = single codebase/deployment. Microservices = independent services communicating via APIs. GridShield uses a simple 3-tier architecture (frontend, backend, database) which is appropriate for its scale.

**Q33: What is auto-scaling and how is it implemented?**
A: Auto-scaling automatically adjusts compute resources based on demand. We implement it at two levels: Pod-level (HPA scales backend pods) and Node-level (EKS ASG adds/removes EC2 instances).

**Q34: How do health checks work in your application?**
A: The backend exposes a `/health` endpoint returning `{"status": "healthy"}`. Kubernetes uses this for:
- **Liveness probe**: Restart pod if health check fails
- **Readiness probe**: Only route traffic to healthy pods

**Q35: What would you improve if this were a production system?**
A: 
- HTTPS/TLS everywhere
- Database replication (master-slave)
- Multi-region deployment
- Proper secret rotation in Vault
- Automated database backups
- Chaos engineering testing
- Network policies in Kubernetes
- Role-based access control (RBAC)

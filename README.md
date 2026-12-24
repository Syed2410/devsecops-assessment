# DevSecOps Kubernetes Assessment

## Overview
Local DevSecOps platform demonstrating Kubernetes orchestration, Docker security, Helm deployments, TLS ingress, vulnerability scanning, monitoring and data services.

## Architecture
- 3-node Kind Kubernetes cluster
- NGINX Ingress Controller
- Cert-Manager TLS with local CA
- Prometheus and Grafana monitoring
- Trivy container vulnerability scanning
- PostgreSQL and RabbitMQ deployed using Helm

## Application Services

| Service | Image | Replicas |
|---|---|---:|
| API | devsecops-api-service:1.0.5 | 2 |
| Worker | devsecops-worker-service:1.0.0 | 1 |
| Auth | devsecops-auth-service:1.0.0 | 1 |

## Data Services

| Component | Helm Chart | Status | Persistent Storage |
|---|---|---|---|
| PostgreSQL | 18.12.34 | Deployed, 1/1 Running | 1Gi PVC Bound |
| RabbitMQ | 16.0.14 | Deployed, 1/1 Running | 1Gi PVC Bound |

- PostgreSQL database: `assessmentdb`
- PostgreSQL application user: `assessment`
- PostgreSQL connection/authentication test completed successfully.
- RabbitMQ health check completed successfully using `rabbitmq-diagnostics -q ping`.
- Credentials are stored in Kubernetes Secrets.
- Worker application is not yet integrated with RabbitMQ.

## Project Structure
- `services/` - Application source and Dockerfiles
- `helm/` - Helm charts for application services
- `infrastructure/kubernetes/` - Kubernetes manifests
- `monitoring/` - Prometheus and Grafana configuration
- `security/reports/` - Trivy scan reports
- `security/SECURITY-ASSESSMENT.md` - Security findings and limitations
- `docs/` - Deployment evidence

## Deployment Verification

```bash
kubectl get nodes
kubectl get pods -n api-service
kubectl get pods -n worker-service
kubectl get pods -n auth-service
kubectl get pods,pvc -n data-services
helm list -A

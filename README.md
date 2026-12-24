# DevSecOps Kubernetes Assessment

## Overview
Local DevSecOps platform demonstrating Kubernetes, Docker security, Helm deployments, TLS ingress, vulnerability scanning and monitoring.

## Architecture
- 3-node Kind Kubernetes cluster
- NGINX Ingress Controller
- Cert-Manager TLS with local CA
- Prometheus and Grafana monitoring
- Trivy container vulnerability scanning

## Application Services

| Service | Image | Replicas |
|---|---|---:|
| API | devsecops-api-service:1.0.5 | 2 |
| Worker | devsecops-worker-service:1.0.0 | 1 |
| Auth | devsecops-auth-service:1.0.0 | 1 |

## Project Structure
- `services/` - Application source and Dockerfiles
- `helm/` - Helm charts for all three services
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
helm list -A

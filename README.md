# DevSecOps Kubernetes Assessment

## 1. Project Overview

This project demonstrates a local DevSecOps environment for deploying and securing containerized microservices on Kubernetes.

It includes containerized API, Worker and Auth services, Helm-based deployments, ingress TLS, vulnerability scanning, Kubernetes security controls, monitoring, and supporting data services.

The environment is built using a three-node Kind cluster and is intended for assessment and demonstration purposes.

## 2. Architecture

### Infrastructure
- Three-node Kubernetes cluster using Kind.
- NGINX Ingress Controller for external HTTP/HTTPS access.
- Cert-Manager for certificate lifecycle management.
- Local CA and TLS certificate for the API ingress.
- Separate Kubernetes namespaces for application services.
- PostgreSQL and RabbitMQ deployed using Helm.

### Application Services

| Service | Image | Replicas | Purpose |
|---|---|---:|---|
| API | devsecops-api-service:1.0.5 | 2 | REST API and API key authentication |
| Worker | devsecops-worker-service:1.0.0 | 1 | Demonstration background job processing |
| Auth | devsecops-auth-service:1.0.0 | 1 | Credential verification API |

### Data Services

| Component | Helm Chart | Status | Persistent Storage |
|---|---|---|---|
| PostgreSQL | 18.12.34 | 1/1 Running | 1Gi PVC Bound |
| RabbitMQ | 16.0.14 | 1/1 Running | 1Gi PVC Bound |

- PostgreSQL database: `assessmentdb`
- PostgreSQL user: `assessment`
- PostgreSQL connection test completed.
- RabbitMQ diagnostic health check completed successfully.
- Credentials are stored in Kubernetes Secrets.
- Worker-to-RabbitMQ application integration is not yet implemented.

## 3. Technology Stack

| Category | Technologies |
|---|---|
| Containerization | Docker, Multi-stage Dockerfiles |
| Orchestration | Kubernetes, Kind |
| Package Management | Helm |
| Ingress | NGINX Ingress Controller |
| TLS | Cert-Manager, Local CA |
| Application | Python, FastAPI |
| Data Services | PostgreSQL, RabbitMQ |
| Monitoring | Prometheus, Grafana |
| Security Scanning | Trivy |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |

## 4. Container Security

The application containers implement the following security controls:

- Multi-stage Docker builds.
- Minimal Python Alpine base images.
- Non-root application users (UID 101).
- Privilege escalation disabled.
- Read-only root filesystem configured.
- Linux capabilities dropped.
- RuntimeDefault seccomp profile.
- Container health and readiness checks.
- Resource requests and limits configured.

## 5. Kubernetes Security

- Separate namespaces for API, Worker and Auth.
- Dedicated ServiceAccounts.
- Service account token automount disabled for application workloads.
- No unnecessary Kubernetes API permissions granted to application ServiceAccounts.
- Pod Security Admission configured with `restricted` enforcement, warning and audit labels.
- API NetworkPolicy manifest created.
- Resource requests and limits configured.

**NetworkPolicy note:** Enforcement has not been independently verified with the current Kind CNI.

## 6. API Security

- API key authentication implemented for protected API endpoints.
- Constant-time credential comparison using `secrets.compare_digest`.
- Unauthorized requests return HTTP 401.
- API credentials injected from Kubernetes Secrets.
- TLS ingress configured through Cert-Manager.
- Metrics endpoint is not exposed through public ingress.
- Health and readiness endpoints configured.

## 7. Vulnerability Scanning

Trivy vulnerability scans were performed against:

- `devsecops-api-service:1.0.5`
- `devsecops-worker-service:1.0.0`
- `devsecops-auth-service:1.0.0`

**Reported results:**
- HIGH vulnerabilities: 0
- CRITICAL vulnerabilities: 0

Scan reports are available under `security/reports/`.

Note: These results represent the scans performed for this assessment and do not guarantee that images are vulnerability-free.

## 8. Monitoring and Observability

- Prometheus deployed using kube-prometheus-stack.
- Grafana dashboard created for API monitoring.
- API request rate monitored.
- API pod availability monitored.
- P95 request latency monitored.
- API 5xx error rate monitored.
- ServiceMonitor configured and API targets verified healthy.
- API Service Down alert rule created.

Grafana SMTP alert delivery has not been verified. Centralized log aggregation using Loki or ELK is not configured.

## 9. CI/CD Security Checks

GitHub Actions workflow is available at:

`.github/workflows/security.yml`

The workflow includes:
- Helm lint checks for API, Worker and Auth charts.
- Trivy filesystem scanning.
- Vulnerability, secret and misconfiguration scanning.
- HIGH and CRITICAL severity checks.
- Pipeline failure for findings matching the configured security gate.

## 10. Deployment Verification

Run the following commands to inspect the environment:

```bash
kubectl get nodes
kubectl get namespaces
kubectl get pods -n api-service
kubectl get pods -n worker-service
kubectl get pods -n auth-service
kubectl get pods,pvc -n data-services
kubectl get ingress -n api-service
kubectl get certificates -A
helm list -A
```

RabbitMQ health check:

```bash
kubectl exec rabbitmq-0 -n data-services -- rabbitmq-diagnostics -q ping
```

PostgreSQL connection verification was performed using the configured application user and database.

## 11. Screenshots and Evidence

Screenshots are available in the `screenshots/` directory:

- `01-kubernetes-deployment.png` - Kubernetes deployment evidence.
- `02-grafana-dashboard.png` - Grafana monitoring dashboard.
- `03-trivy-security-scan.png` - Trivy vulnerability scan.
- `04-https-tls-verification.png` - HTTPS and TLS verification.

Additional evidence:
- `docs/deployment-evidence.txt`
- `security/SECURITY-ASSESSMENT.md`
- `security/reports/`

## 12. Project Structure

```text
devsecops-assessment/
├── .github/
│   └── workflows/
│       └── security.yml
├── docs/
│   └── deployment-evidence.txt
├── helm/
│   ├── api-service/
│   ├── worker-service/
│   ├── auth-service/
│   └── monitoring-values.example.yaml
├── infrastructure/
│   └── kubernetes/
├── monitoring/
│   ├── grafana/
│   └── prometheus/
├── screenshots/
├── security/
│   ├── reports/
│   └── SECURITY-ASSESSMENT.md
└── services/
    ├── api-service/
    ├── worker-service/
    └── auth-service/
```

## 13. Known Limitations

- Worker job processing is a demonstration implementation; RabbitMQ integration is pending.
- Application-to-PostgreSQL integration is pending.
- NetworkPolicy enforcement has not been independently verified.
- Grafana SMTP delivery has not been verified.
- Centralized log aggregation is not configured.
- Kubernetes Secrets encryption at rest has not been configured or verified.
- Grafana local assessment credentials must be replaced for production.
- RabbitMQ uses the `bitnamilegacy` image because the original Bitnami image was unavailable. This legacy image may have limited support and security updates.
- PostgreSQL chart installation emitted an authentication configuration warning. Authentication configuration should be independently verified before production use.

## 14. Production Recommendations

- Integrate Worker with RabbitMQ and application services with PostgreSQL.
- Use maintained, supported and pinned container images.
- Enforce NetworkPolicies using a compatible CNI.
- Use an external secrets manager and enable Kubernetes Secrets encryption at rest.
- Configure centralized logging and reliable alert delivery.
- Implement persistent data backup and recovery procedures.
- Extend CI/CD with image scanning and deployment security gates.
- Validate authentication, TLS and access controls before production deployment.

## 15. Repository

GitHub: https://github.com/Syed2410/devsecops-assessment

Branch: `main`

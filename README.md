# AWS SRE Self-Healing Infrastructure POC

## Objective
Demonstrate a production-ready AWS infrastructure pattern with self-healing automation, proactive monitoring, and CI/CD validation, aligned to Site Reliability Engineering best practices.

## Scope
- Terraform-managed AWS infrastructure (VPC, EKS, ALB)
- Self-healing automation scripts (Python + Bash)
- Kubernetes deployments with health checks and auto-restart
- Prometheus alerting rules for proactive monitoring
- GitHub Actions CI pipeline for Terraform validation

## Architecture
- **Cloud:** AWS
- **Network:** VPC with public/private subnets, NAT Gateway, security groups
- **Compute:** EKS cluster with managed node groups
- **Load Balancing:** Application Load Balancer (ALB) for ingress
- **Monitoring:** Prometheus + Grafana for metrics and alerting
- **Automation:** Python boto3 scripts for instance health remediation

## Repository Structure
```
.
├── terraform/
│   ├── main.tf          # AWS infra (VPC, EKS, EC2, ALB)
│   ├── variables.tf     # Environment config
│   └── outputs.tf       # Resource outputs
├── k8s/
│   └── deployment.yaml  # K8s manifests with health checks
├── scripts/
│   ├── self_heal.py     # Python self-healing automation
│   └── health_check.sh  # Bash health check script
├── .github/
│   └── workflows/
│       └── ci.yaml      # CI/CD pipeline
└── monitoring/
    └── alerts.yaml      # Prometheus alerting rules
```

## Key Features

### Self-Healing Automation
- Python script detects unhealthy EC2 instances via CloudWatch and auto-remediates (restart or replace)
- Bash health check script validates endpoint availability and triggers alerts

### Kubernetes Health Validation
- Liveness and readiness probes for automatic pod restart on failure
- Horizontal Pod Autoscaler (HPA) for load-based scaling
- Resource limits and requests for cluster stability

### Proactive Monitoring
- Prometheus alert rules for high CPU, excessive pod restarts, and node failures
- Configured thresholds aligned to SRE golden signals (latency, traffic, errors, saturation)

### CI/CD Pipeline
- GitHub Actions workflow runs `terraform fmt`, `terraform validate`, and `tflint`
- Python linting with `flake8` for automation scripts
- Blocks merge on validation failures

## Quick Start
```bash
# Initialize Terraform
cd terraform && terraform init

# Plan infrastructure
terraform plan -var="environment=dev"

# Apply infrastructure
terraform apply -var="environment=dev"

# Run health check
bash scripts/health_check.sh

# Run self-healing script
python scripts/self_heal.py
```

## Professional Links
- GitHub: https://github.com/ramagopalb
- LinkedIn: https://www.linkedin.com/in/ram-gopal-reddy-b-29b110261/

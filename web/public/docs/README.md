# AutoOps — CI/CD, Infrastructure as Code & Observability Platform

An end-to-end, reproducible DevOps engineering platform integrating a containerized Python FastAPI microservice, Docker Compose orchestration, Terraform local infrastructure, Puppet desired-state configuration management, Ansible deployment playbooks, Nagios Core synthetic observability, GitHub Actions quality gates, and an interactive React/Vite showcase dashboard.

> Looking for a quick beginner walkthrough? See [HOW_TO_USE.md](HOW_TO_USE.md) for a step-by-step operator guide.

---

## 1. Project Overview & Objectives

**AutoOps** is built for local reproducibility without incurring cloud infrastructure spend, demonstrating industry-standard practices across the complete DevOps lifecycle.

The primary objectives are:
- **Reproducible Containerized Application**: A production-conscious HTTP microservice written in Python using FastAPI, packaged as a lightweight, non-root (`UID 10001`), health-checked Docker container with an immutable root filesystem (`read_only: true`) and dropped Linux capabilities (`cap_drop: [ALL]`).
- **Docker Compose Service Orchestration**: Declarative runtime management for application and observability services via `compose.yaml`.
- **Local Infrastructure as Code**: Automated provisioning of auxiliary local Docker networks, volumes, and validator containers using Terraform with strict resource ownership boundaries.
- **Desired-State Configuration Management**: Idempotent host configuration and automatic drift recovery using Puppet (`puppet apply`).
- **Orchestrated Deployments**: Automated preflight, deployment, smoke verification, and error-handling playbooks using Ansible.
- **Active Observability & Recovery**: Semantic HTTP/TCP probing, synthetic failure injection, and automated recovery detection using Nagios Core bound strictly to loopback (`127.0.0.1:8080`).
- **Interactive Showcase Web Dashboard**: A React 18 + TypeScript + Vite 6 dashboard featuring Cmd+K search, interactive architecture inspection, inline Markdown report viewing, and a single-click automated demonstration modal with exportable audit reports.
- **Automated Validation**: Non-destructive CI pipeline enforcement via GitHub Actions (`.github/workflows/ci.yml`).

---

## 2. Problem Statement

Modern software systems require coordinated automation across infrastructure provisioning, configuration management, application delivery, and monitoring. Disjointed tools frequently lead to state collisions (such as Terraform and Docker Compose competing for container ownership), security vulnerabilities (running containers as root or committing credentials into documentation/config), unhandled edge cases, and lack of verified observability during runtime failures. AutoOps resolves these challenges by defining strict operational boundaries, zero-secret repository hygiene, hardened container runtime directives, and evidence-backed automated verification.

---

## 3. Main Features

- **FastAPI Microservice (`app/main.py`)**: Exposes `GET /health` with RFC-3339 / ISO-8601 UTC timestamps and dynamic uptime plus `GET /` metadata, structured stdout request logging, and sanitized JSON exception handlers.
- **Container Hardening (`Dockerfile` & `compose.yaml`)**: Runs as non-root `appuser`, enforces `read_only: true`, mounts volatile `tmpfs` `/tmp` (`noexec,nosuid,size=64m`), drops all kernel capabilities, sets `no-new-privileges: true`, and caps memory/CPU limits.
- **Split IaC & Runtime State (`terraform/`)**: Manages isolated network `autoops-infra-net` (`172.28.0.0/16`), persistent volume `autoops-data-storage`, and validator container `autoops-infra-sandbox` without colliding with Compose containers.
- **Self-Healing Host Policy (`puppet/`)**: Enforces `/etc/autoops/autoops_policy.conf` permissions (`0644`) and detects/heals unauthorized configuration drift.
- **Modular Playbook Pipeline (`ansible/`)**: Five single-responsibility playbooks covering preflight validation, Compose rolling deploy, HTTP smoke tests, post-deploy audit, and rescue/error interception.
- **Loopback-Protected Nagios Monitoring (`nagios/`)**: Rapid 10-second check / 5-second retry (`interval_length=5`) probes on `HTTP-Health`, `HTTP-Root`, and `TCP-Port-5000`, protected by Apache Basic Auth on `127.0.0.1:8080`.
- **Interactive Web Showcase (`web/`)**: Built in the *Tomorrow Editorial Orchid & Electric Tangerine* theme with quick-jump navigation, Cmd+K search palette, live architecture diagram, QA verification matrix, inline report reader, and one-click Quick Demo runner (`QuickDemoModal.tsx`).
- **Local & Cloud CI Quality Gates (`.github/workflows/ci.yml`, `scripts/`)**: Secret scanning (`scripts/check_secrets.sh`), documentation integrity checks (`scripts/validate_docs.sh`), Python linting/tests, Terraform/Ansible/Puppet/Nagios syntax checks.

---

## 4. Technology Stack

| Domain | Technology | Role in AutoOps | Version Constrained |
| :--- | :--- | :--- | :--- |
| **Operating System** | Ubuntu 24.04 via WSL2 | Host virtualization runtime with systemd | 24.04 LTS (Noble) |
| **Application Runtime** | Python / FastAPI / Uvicorn | Production-conscious HTTP microservice | Python 3.12, FastAPI 0.115.6 |
| **Web Showcase UI** | React / TypeScript / Vite | Interactive dashboard & Quick Demo runner | React 18.3, Vite 6.x, TS 5.6 |
| **Container Engine** | Docker & Docker Compose | Containerization and runtime service engine | Docker 29.1+, Compose 2.40+ |
| **Infrastructure as Code** | Terraform (`kreuzwerker/docker`) | Docker provider auxiliary resources | Terraform 1.9.8, Provider 3.0.2 |
| **Config Management** | Puppet | Host-level desired-state configuration | 8.4+ |
| **Orchestration** | Ansible | Deployment playbooks and health checks | 9.2+ (core 2.16) |
| **Observability** | Nagios Core | Proactive synthetic monitoring and alerting | 4.x |
| **Version Control & CI** | Git & GitHub Actions | Repository hygiene and automated lint/test | Actions v4 |

---

## 5. Architecture & Component Ownership

```mermaid
flowchart TD
    subgraph CI ["Continuous Integration (GitHub Actions)"]
        GHA["Automated Workflow"]
        GHA --> SEC["Secret & Hygiene Scan"]
        GHA --> LINT["Flake8 Syntax & Style"]
        GHA --> UNIT["Pytest Unit Test Suite"]
        GHA --> IAC["Terraform Format & Validate"]
        GHA --> PLAY["Ansible Syntax Verification"]
        GHA --> PUP["Puppet Parser & Lint"]
        GHA --> NAG["Nagios Pre-Flight Check"]
    end

    subgraph Host ["Local Environment (WSL2 Ubuntu 24.04)"]
        VENV[".venv/ Isolated Python Runtime"]
        WEB["web/ Vite + React Showcase (Port 5173)"]
        PUPPET["Puppet: Desired State (/etc/autoops/)"]
        TF["Terraform: Auxiliary Infrastructure"]
        ANSIBLE["Ansible: Deployment Orchestration"]
    end

    subgraph DockerEngine ["Docker Application & Infrastructure Runtime"]
        DOCKERD["Docker Daemon (systemd, min-api-version 1.41)"]

        subgraph ComposeScope ["Docker Compose Application Scope"]
            APP["autoops-app Container\n(FastAPI / Non-Root appuser / Port 5000)"]
            NAGIOS["autoops-nagios Container\n(Observability Engine / 127.0.0.1:8080)"]
            NET_APP["autoops-network (Bridge)\nSubnet: 172.18.0.0/16"]
            APP <-->|autoops-network| NAGIOS
        end

        subgraph TFScope ["Terraform Infrastructure Scope"]
            VOL_DATA["autoops-data-storage Volume\n(Auxiliary Persistent Storage)"]
            NET_INFRA["autoops-infra-net Network (Bridge)\nSubnet: 172.28.0.0/16"]
            SANDBOX["autoops-infra-sandbox Container\n(Storage & Network Validator)"]
            SANDBOX -->|Attaches to| NET_INFRA
            SANDBOX -->|Mounts| VOL_DATA
        end

        DOCKERD --> ComposeScope
        DOCKERD --> TFScope
    end

    VENV --> APP
    ANSIBLE --> ComposeScope
    TF --> TFScope
```

### Resource Ownership Matrix

To eliminate state collisions and conflicting lifecycle operations, ownership is strictly partitioned:

| Resource Identifier | Resource Type | Managing Tool | Manifest File | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **`autoops-app`** | Container | **Docker Compose** | `compose.yaml` | Application runtime exposing port 5000 |
| **`autoops-network`** | Docker Network | **Docker Compose** | `compose.yaml` | Dedicated bridge network (172.18.0.0/16) for app & monitoring |
| **`autoops-nagios`** | Container | **Docker Compose** | `compose.yaml` | Synthetic observability engine polling `/health` |
| **`autoops-infra-net`** | Docker Network | **Terraform** | `terraform/main.tf` | Isolated infrastructure audit network (172.28.0.0/16) |
| **`autoops-data-storage`** | Docker Volume | **Terraform** | `terraform/main.tf` | Auxiliary persistent volume for operational backups |
| **`autoops-infra-sandbox`** | Container | **Terraform** | `terraform/main.tf` | Ephemeral validator verifying storage write permissions |

---

## 6. Complete Project Directory Structure

```text
AutoOps/
├── .github/
│   └── workflows/
│       └── ci.yml                       # GitHub Actions automated quality gates pipeline
├── app/
│   ├── __init__.py                      # Package metadata and version definition
│   └── main.py                          # FastAPI microservice with /health and request logging
├── tests/
│   ├── test_health.py                   # Pytest unit suite for HTTP endpoints & contracts
│   ├── test_ci_workflow.py              # Pytest suite for CI workflow schema & security
│   └── test_hygiene_and_docs.py         # Pytest suite for doc mirrors & secret hygiene
├── web/
│   ├── index.html                       # HTML entry point & Google Fonts links
│   ├── package.json                     # Frontend dependencies & Vite/TypeScript scripts
│   ├── package-lock.json                # Locked npm dependency tree
│   ├── tsconfig.json                    # Strict TypeScript compiler configuration
│   ├── vite.config.ts                   # Vite 6 dev/preview configuration
│   ├── README.md                        # Frontend architecture & UI documentation
│   ├── public/
│   │   ├── favicon.svg                  # Custom geometric infrastructure favicon
│   │   └── docs/                        # Verified static Markdown documentation copies for UI reader
│   └── src/
│       ├── main.tsx                     # React application root mount
│       ├── App.tsx                      # Page layout & modal state composition
│       ├── context/ThemeContext.tsx     # Editorial Tomorrow theme context
│       ├── data/projectData.ts          # Evidence-grounded platform catalog & telemetry data
│       ├── styles/                      # Design tokens (tokens.css) & responsive styles (global.css)
│       ├── types/index.ts               # Shared TypeScript interfaces
│       └── components/                  # Navbar, HeroSection, QuickDemoModal, QuickSearchModal, etc.
├── terraform/
│   ├── .terraform.lock.hcl              # Locked kreuzwerker/docker provider checksums
│   ├── versions.tf                      # Terraform & provider version constraints
│   ├── main.tf                          # Docker network, volume, image, and sandbox resources
│   ├── variables.tf                     # Input variables for subnets, volume names, environments
│   └── outputs.tf                       # Infrastructure resource IDs and outputs
├── puppet/
│   ├── manifests/
│   │   └── site.pp                      # Puppet top-level site manifest declaring policy
│   └── modules/
│       └── autoops_policy/              # Host desired-state policy module
│           ├── manifests/init.pp        # Directory and file resource enforcement
│           └── templates/autoops_policy.conf.epp
├── ansible/
│   ├── ansible.cfg                      # Ansible local connection & yaml callback config
│   ├── inventory/hosts.ini              # Localhost inventory definition
│   └── playbooks/                       # 01_preflight, 02_deploy, 03_smoke_test, 04_verify, 99_error_handling
├── nagios/
│   ├── nagios.cfg                       # Nagios Core config (interval_length=5, conf.d include)
│   ├── conf.d/autoops.cfg               # Host autoops-app and HTTP/TCP probe definitions
│   └── .env.example                     # Credentials template for Nagios container
├── scripts/
│   ├── check_secrets.sh                 # Secret scanning & repository hygiene auditor
│   ├── validate_docs.sh                 # Documentation & web public asset sync validator
│   ├── validate_ci.py                   # GitHub Actions workflow schema and trigger validator
│   ├── test_ci_local.sh                 # Local CI quality gates simulation runner
│   ├── run_milestone_06_qa.sh           # Milestone 06 comprehensive QA runner
│   ├── verify_app.sh                    # Health check verification shell script
│   ├── test_local_server.sh             # Local Uvicorn smoke test script
│   ├── test_docker_container.sh         # Standalone container security & health audit
│   ├── test_compose.sh                  # Docker Compose startup & health test runner
│   ├── test_puppet.sh                   # Puppet syntax, idempotency, and drift test runner
│   ├── test_ansible.sh                  # Ansible playbook syntax and execution test runner
│   └── test_nagios.sh                   # Nagios failure injection & recovery test runner
├── docs/
│   ├── architecture/                    # Ownership & monitoring architecture specifications
│   ├── evidence/                        # Verified command execution and test output logs
│   └── report/                          # Engineering report chapters & baselines
├── .dockerignore                        # Excludes caches, venv, git, tests, and frontend artifacts
├── .env.example                         # Root environment variable template (copy to .env)
├── .gitignore                           # Excludes .env, secrets, venv, tfstate, node_modules, dist
├── compose.yaml                         # Docker Compose orchestration for app & Nagios
├── Dockerfile                           # Pinned Python 3.12-slim non-root container image
├── HOW_TO_USE.md                        # Beginner step-by-step usage manual
├── Makefile                             # Standardized task automation across all layers
├── milestone-00-environment-and-architecture.md
├── pytest.ini                           # Pytest discovery and pythonpath settings
├── requirements.txt                     # Production Python dependencies
├── requirements-dev.txt                 # Development, linting, and Pytest dependencies
└── README.md                            # Complete platform documentation
```

---

## 7. Prerequisites, Installation & Environment Configuration

### Prerequisites
- **OS / Virtualization:** Ubuntu 24.04 LTS (native Linux or Windows 11 with WSL2 systemd enabled).
- **Container Engine:** Docker (`29.1+`) and Docker Compose v2 (`2.40+`).
- **Python:** Python `3.12` with `python3-venv` and `pip`.
- **Node.js & npm:** Node.js `18+` and npm `9+` (for building and running `web/`).
- **Optional Infrastructure Tools:** Terraform (`1.9.8+`), Ansible Core (`2.16+`), and Puppet (`8.4+`) for running local IaC/CM playbooks.

### Installation & Dependencies
```bash
# 1. Clone the repository
git clone <repository-url> AutoOps
cd AutoOps

# 2. Install Python virtual environment and dev/test dependencies (.venv/)
make install

# 3. Install frontend showcase dependencies (web/node_modules/)
make web-install
```

### Environment Configuration
AutoOps keeps runtime credentials strictly outside version control. Before starting Docker Compose or running Nagios checks, create `.env` from the sanitized template:

```bash
cp .env.example .env
```

Edit `.env` and set a strong custom value for `NAGIOSADMIN_PASS`. Never commit `.env` or write real passwords into tracked Markdown or scripts.

| Variable | Template Default (`.env.example`) | Purpose | Consumed By |
| :--- | :--- | :--- | :--- |
| `NAGIOSADMIN_USER` | `nagiosadmin` | Nagios Apache Basic Auth username | `compose.yaml`, `Makefile`, `scripts/test_nagios.sh` |
| `NAGIOSADMIN_PASS` | `ChangeMeToAStrongPassword123!` | Strong Nagios password (**rotate locally**) | `compose.yaml`, `Makefile`, `scripts/test_nagios.sh` |
| `NAGIOS_TIMEZONE` | `UTC` | Olson timezone inside Nagios container | `compose.yaml` |
| `APP_PORT` | `5000` | HTTP port bound for FastAPI service | `Makefile`, `compose.yaml` |
| `NAGIOS_PORT` | `8080` | Localhost loopback port for Nagios UI | `Makefile`, `compose.yaml` |
| `ENVIRONMENT` | `development` | Deployment profile label | Application / local environment |

### Database Setup
AutoOps is a **stateless microservice architecture**: the FastAPI service (`app/main.py`) computes live uptime and UTC RFC-3339 health contracts in memory and does **not** connect to any SQL/relational database, so no database schema migrations or DB servers are required. Persistent storage testing is modeled solely through the auxiliary Docker volume `autoops-data-storage` managed by Terraform (`terraform/main.tf`).

---

## 8. Local Execution, Building & Orchestration

### Quick Start (Recommended)
```bash
# 1. Ensure .env exists (created from .env.example)
cp -n .env.example .env

# 2. Build and start FastAPI microservice + Nagios monitoring
docker compose up -d

# 3. Launch the interactive Web Showcase Dashboard (http://localhost:5173/)
make web-dev
```
Open **`http://localhost:5173/`** in your browser and click **`[ ⚡ QUICK DEMO RUN (AUTOMATIC) ]`** to step through the 7 platform verification checks and generate a downloadable Markdown audit report.

### Production Builds
```bash
# Build hardened FastAPI production container image
make docker-build

# Type-check and compile frontend static bundle into web/dist/
make web-build
```

### Orchestration & Deployment Tasks
```bash
# Docker Compose runtime lifecycle
make compose-up          # Start autoops-app + autoops-nagios
make compose-ps          # Inspect running containers and health state
make docker-health       # Query FastAPI GET /health contract
make compose-down        # Stop and clean up containers

# Terraform local infrastructure (auxiliary scope)
make tf-init             # Initialize kreuzwerker/docker provider
make tf-plan             # Preview infrastructure changes (0 drift when applied)
make tf-apply            # Provision autoops-infra-net, autoops-data-storage, sandbox
make tf-destroy          # Safely tear down Terraform-managed resources

# Puppet host desired-state policy
make puppet-validate     # Validate Puppet manifest & EPP syntax
make puppet-lint         # Check Puppet style rules
make puppet-apply        # Apply /etc/autoops/autoops_policy.conf policy locally
make puppet-test         # Run dry-run, apply, idempotency, and drift-healing test

# Ansible deployment automation
make ansible-syntax      # Syntax-check all 5 Ansible playbooks
make ansible-preflight   # Verify host Docker daemon and policy readiness
make ansible-deploy      # Build image and perform Compose rolling restart
make ansible-smoke       # Run live HTTP /health, /, and 404 smoke tests
make ansible-verify      # Run consolidated post-deployment architecture audit
make ansible-test        # Execute complete Ansible integration suite

# Nagios observability & active failure recovery
make nagios-verify       # Pre-flight validate nagios.cfg & autoops.cfg via container
make nagios-dashboard    # Probe 127.0.0.1:8080/nagios/ with .env credentials
make nagios-logs         # Stream Nagios container logs
make nagios-test         # Run synthetic failure injection and auto-recovery test
```

---

## 9. Automated Testing, CI & Verification

### Unit Tests, Linting & Hygiene
```bash
# Python bytecode compilation, Flake8 PEP8 linting, and Pytest suite
make lint
make test

# Secret scanning and documentation sync validation
make check-secrets
make validate-docs

# Frontend TypeScript check & production bundle verification
npm --prefix web run typecheck
npm --prefix web run build
```

### Integration & Master QA Suites
```bash
./scripts/test_docker_container.sh   # Standalone container hardening & health audit
./scripts/test_compose.sh            # Compose runtime integration verification
./scripts/test_puppet.sh             # Puppet idempotency & drift remediation check
./scripts/test_ansible.sh            # End-to-end Ansible orchestration verification
./scripts/test_nagios.sh             # Nagios CRITICAL alert & recovery lifecycle check
./scripts/test_ci_local.sh           # Simulate all GitHub Actions CI gates locally
./scripts/run_milestone_06_qa.sh     # Comprehensive Milestone 06 QA acceptance runner
```

### Viva & Project Evaluation Demonstration Checklist
For project demonstration or viva evaluation, follow this structured execution procedure:

1. **Verify Static Code Quality & CI Quality Gates**:
   ```bash
   make ci-test
   ```
   *Validates secret scanning, Flake8 PEP8 linting, Pytest tests, Terraform schema, Ansible syntax across 5 playbooks, Puppet lint, and Nagios pre-flight check.*

2. **Inspect Runtime Application & Health Endpoint**:
   ```bash
   make compose-ps
   curl -s http://127.0.0.1:5000/health | python3 -m json.tool
   ```
   *Demonstrates non-root containerized FastAPI app returning dynamic uptime and UTC ISO 8601 timestamps.*

3. **Verify Container Security Hardening**:
   ```bash
   docker inspect autoops-app --format 'Readonly: {{.HostConfig.ReadonlyRootfs}}, CapDrop: {{.HostConfig.CapDrop}}, SecurityOpt: {{.HostConfig.SecurityOpt}}, Memory: {{.HostConfig.Memory}}'
   ```
   *Confirms immutable root filesystem (`Readonly: true`), all kernel capabilities dropped (`CapDrop: [ALL]`), and 512 MB memory limit.*

4. **Demonstrate Terraform Local Infrastructure (Zero Drift)**:
   ```bash
   cd terraform && terraform plan -no-color
   ```
   *Confirms isolated infrastructure network and auxiliary volume remain managed with 0 drift.*

5. **Demonstrate Puppet Desired-State Policy Enforcement & Drift Healing**:
   ```bash
   make puppet-test
   ```
   *Applies host policy, asserts idempotency, injects unauthorized port modification, and observes automatic drift recovery.*

6. **Demonstrate Ansible Deployment Automation & Error Handling**:
   ```bash
   make ansible-test
   ```
   *Executes preflight check, rolling deploy, HTTP smoke tests, architecture boundary audit, and graceful error interception.*

7. **Demonstrate Nagios Observability, Failure Detection & Recovery**:
   ```bash
   make nagios-test
   ```
   *Executes intra-container probe, stops `autoops-app`, observes Nagios detect CRITICAL failure, restarts `autoops-app`, and observes automated recovery back to OK.*

---

## 10. Continuous Integration Architecture & Quality Gates

AutoOps implements an automated continuous integration pipeline defined in `.github/workflows/ci.yml`:
- **Triggers**: Push to `main`, pull requests targeting `main`, and manual `workflow_dispatch`.
- **Least Privilege**: Restricted to read-only permissions (`permissions: contents: read`).
- **Non-Destructive Execution**: Validates syntax, tests, and schemas without mutating live host state or applying cloud/local infrastructure.

| Job Name | Identifier | Purpose & Tools | Runner Environment |
| :--- | :--- | :--- | :--- |
| **Repository Hygiene** | `hygiene` | Scans for tracked secrets, `.env` files, and retired credentials via `scripts/check_secrets.sh` | `ubuntu-latest` |
| **Python Quality** | `python-quality` | Bytecode compilation (`compileall`), Flake8 PEP8 linting, and Pytest unit tests | `ubuntu-latest` (Python 3.12) |
| **Terraform Validation** | `terraform-validate` | Canonical HCL formatting check (`fmt -check`), init without backend, schema validation | `ubuntu-latest` (TF 1.9.8) |
| **Ansible Validation** | `ansible-validate` | Inventory check and playbook syntax validation across all 5 playbooks | `ubuntu-latest` (Ansible Core) |
| **Puppet Validation** | `puppet-validate` | Manifest syntax (`parser validate`), EPP validation, and `puppet-lint` | `ubuntu-latest` (Ruby 3.2) |
| **Nagios Validation** | `nagios-validate` | Pre-flight syntax and object check using `jasonrivers/nagios:latest` | `ubuntu-latest` (Docker) |

---

## 11. Milestone Status

| Milestone | Title | Status | Evidence Location |
| :--- | :--- | :--- | :--- |
| **Milestone 00** | Environment Verification & Architecture Lock | **COMPLETED** | `milestone-00-environment-and-architecture.md` |
| **Milestone 01** | Repository Setup & Application Microservice | **COMPLETED** | `docs/evidence/` |
| **Milestone 02** | Docker Compose & Terraform Local Infrastructure | **COMPLETED** | `docs/evidence/` |
| **Milestone 03** | Puppet Configuration & Ansible Deployment | **COMPLETED** | `docs/evidence/puppet_verification.txt`, `docs/evidence/ansible_verification.txt` |
| **Milestone 04** | Nagios Observability & Failure Recovery | **COMPLETED** | `docs/evidence/nagios_verification.txt` |
| **Milestone 05** | Continuous Integration (GitHub Actions) | **COMPLETED** | `.github/workflows/ci.yml`, `docs/evidence/ci_verification.txt` |
| **Milestone 06** | Hardening, Project Report & Final Delivery | **COMPLETED** | `docs/report/AutoOps_Final_Project_Report.md`, `docs/evidence/milestone-06-verification.txt` |

---

## 12. Troubleshooting & Technical Notes

- **Container Security Hardening**: The application container enforces `read_only: true`, volatile `/tmp` `tmpfs` (`noexec,nosuid`), `cap_drop: [ALL]`, `no-new-privileges: true`, and `mem_limit: 512m`.
- **Docker Daemon API Compatibility**: Docker 29.x defaults to minimum API version 1.44; `/etc/docker/daemon.json` configures `"min-api-version": "1.41"` so `kreuzwerker/docker` operates cleanly.
- **Port 80 & Windows Port 5000 Avoidance**: Host Apache binds port 80; AutoOps binds Nagios to `127.0.0.1:8080` and FastAPI to port `5000`. If Windows binds host port 5000 externally, `autoops-app` remains accessible inside WSL2 and the Docker bridge network `autoops-network`.
- **WSL2 Idle Sleep**: WSL2 pauses background processes shortly after interactive shells exit; run `wsl -d Ubuntu-24.04 bash -c "sleep infinity"` when keeping containers active for demonstrations.
- **Ansible DrvFs Permissions**: On Windows `/mnt/d/...` mounts, set `export ANSIBLE_CONFIG=$(pwd)/ansible/ansible.cfg` so Ansible does not ignore config inside world-writable directories.
- **Nagios Granular Timing (`interval_length=5`)**: Enables 10-second check intervals and 5-second retries for rapid fault detection and recovery verification.

---

## 13. Contribution Guidelines

1. Branch off `main` cleanly (`git checkout -b feat/<topic>`).
2. Never commit `.env`, private keys, credentials, or local build/state artifacts (`.venv/`, `node_modules/`, `web/dist/`, `*.tfstate*`).
3. Keep `README.md`, `HOW_TO_USE.md`, and `docs/report/*.md` synchronized with `web/public/docs/` whenever documentation changes.
4. Ensure all local quality checks pass prior to pushing:
   ```bash
   ./scripts/check_secrets.sh
   ./scripts/validate_docs.sh
   flake8 app tests scripts && pytest -v tests
   npm --prefix web run typecheck && npm --prefix web run build
   ```

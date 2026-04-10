# revampERP

Collaborative ERPNext customization workspace for the Suncurate rollout.

This repository is a working fork/sandbox around ERPNext with:

- local Docker setup for fast onboarding
- Suncurate login and post-login UI customization
- deployment assets for local and Proxmox environments
- sample business flows for sales and medical equipment use cases

The goal is simple: make it easy for the next developer to clone, run, understand the structure, and continue the revamp without guessing.

## What Is Included

- `erpnext/`
  Upstream ERPNext application source that came from the original fork base.

- `erpnext-src/`
  Active local Docker-oriented source and working configuration used in this workspace.

- `deploy/local-login/`
  Suncurate branding for login, post-login business hub page, and helper apply scripts.

- `deploy/proxmox/`
  Production deployment notes, compose files, restore scripts, and Cloudflare/Proxmox helpers.

- `docker-compose.yml`
  Root entry point for local Docker development. It includes the compose stack from `erpnext-src/docker-compose.yml`.

## Quick Start

### 1. Prerequisites

- Docker Desktop
- Git
- PowerShell 5+ on Windows

### 2. Run locally

From the repository root:

```powershell
docker compose up -d
```

Local app will be available at:

```text
http://localhost:8080
```

### 3. Apply Suncurate branding

```powershell
powershell -ExecutionPolicy Bypass -File .\deploy\local-login\apply-suncurate-login.ps1 -SiteName frontend -ComposeFile .\docker-compose.yml
```

This applies:

- custom login page
- Suncurate post-login hub page
- local branding assets

### 4. Login

Current local login that was verified in this workspace:

- Username: `administrator`
- Password: `Suncurate123!`

If that password no longer works, reset it with:

```powershell
docker compose exec backend bash -lc "cd /home/frappe/frappe-bench && bench --site frontend set-admin-password 'NewPasswordHere'"
```

## Repository Layout For Contributors

### UI and branding

- `deploy/local-login/suncurate-login.html`
- `deploy/local-login/suncurate-hub.html`
- `deploy/local-login/suncurate-hub.py`
- `deploy/local-login/suncurate-hub-api.py`

### Docker and bootstrapping

- `docker-compose.yml`
- `erpnext-src/docker-compose.yml`

### Deployment

- `deploy/proxmox/docker-compose.prod.yml`
- `deploy/proxmox/docker-compose.tunnel.yml`
- `deploy/proxmox/scripts/`

## Common Commands

Start stack:

```powershell
docker compose up -d
```

Stop stack:

```powershell
docker compose down
```

Check containers:

```powershell
docker compose ps
```

Open backend shell:

```powershell
docker compose exec backend bash
```

Reset admin password:

```powershell
docker compose exec backend bash -lc "cd /home/frappe/frappe-bench && bench --site frontend set-admin-password 'Suncurate123!'"
```

Re-apply login customization:

```powershell
powershell -ExecutionPolicy Bypass -File .\deploy\local-login\apply-suncurate-login.ps1 -SiteName frontend -ComposeFile .\docker-compose.yml
```

## Collaboration Notes

- Treat `deploy/local-login/` as the main area for branding and login-flow work.
- Use the root `docker compose` commands first; they are already wired to the working local stack.
- If you change UI templates, re-run the apply script above and hard refresh the browser.
- If you work on production deployment, keep changes inside `deploy/proxmox/` isolated and documented.

## Suggested Next Work

- move branding assets into a clearer `assets/` directory
- convert login/hub customizations into a proper custom app instead of runtime patching
- add screenshot-based documentation for key user flows
- add sample seed data scripts for demo environments

## Upstream Reference

This workspace started from ERPNext/Frappe sources. For upstream reference, keep a remote pointing to the original project:

```text
https://github.com/frappe/erpnext
```

## Contributor Workspace Image

A helper `Dockerfile` is included at the root so collaborators can open a consistent shell with the same ERPNext base image:

```powershell
docker build -t revamperp-workspace .
docker run --rm -it -v ${PWD}:/workspace/revampERP revamperp-workspace
```

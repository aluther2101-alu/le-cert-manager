# ADR 001: Tech Stack & Storage Strategy

**Status:** Proposed
**Date:** 2026-12-28

## Context
The project requires a containerized manager for Let's Encrypt certificates with a web interface and background automation. It must be lightweight, secure, and easy to deploy.

## Decision
We will use the following stack:
- **Backend:** FastAPI (Python 3.11+)
- **Frontend:** React with Tailwind CSS
- **Database:** SQLite (for metadata)
- **Cert Management:** Certbot / ACME Python library
- **Deployment:** Docker Compose

## Rationale
- **FastAPI:** High performance, native async support (essential for ACME challenges), and automatic OpenAPI documentation.
- **React + Tailwind:** Rapid development of a responsive, WCAG-compliant UI.
- **SQLite:** No separate DB container needed; sufficient for managing a handful of certificates.
- **Certbot:** The industry standard for ACME; ensures compatibility with Let's Encrypt.

## Consequences
- **Backend:** Python environment must be managed carefully in the Docker image.
- **Frontend:** Requires a build step (npm/vite) before deployment.
- **Storage:** `/etc/letsencrypt` must be mapped as a persistent volume to avoid losing keys on restart.

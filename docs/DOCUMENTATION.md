# 📜 Let's Encrypt Certificate Manager - Documentation

## 🌟 Overview
The **Let's Encrypt Certificate Manager** is a containerized solution designed to simplify the request, management, and renewal of SSL/TLS certificates from Let's Encrypt. It provides a user-friendly web interface for manual control and an automated background process for renewals.

### Key Features
- **Web-Based Management:** Request and renew certificates without touching the CLI.
- **Automated Renewal:** A background scheduler checks for expiring certificates and renews them automatically.
- **Secure Access:** Integrated Basic Authentication to protect the administrative interface.
- **Flexible Deployment:** Configurable protocol (HTTP/HTTPS) and port mappings via environment variables.
- **Certificate Export:** Direct download of `fullchain.pem` and `privkey.pem` via the UI.
- **Persistent Logging:** Detailed logs of all ACME communications for auditing and troubleshooting.

---

## 🏗️ Architecture

### Tech Stack
- **Backend:** FastAPI (Python)
- **Frontend:** React + Tailwind CSS
- **Database:** SQLite (for tracking certificate metadata)
- **ACME Client:** Certbot
- **Reverse Proxy:** Nginx
- **Deployment:** Docker & Docker Compose

### Port Mapping
| Component | Host Port | Container Port | Purpose |
| :--- | :--- | :--- | :--- |
| **Frontend** | `3000` | `80` or `443` | User Interface |
| **Backend** | `12345` | `8000` | API & Certbot Logic |

---

## 🚀 Deployment

### Prerequisites
- Docker & Docker Compose installed.
- Port 80 open on the host (required for Let's Encrypt HTTP-01 challenges).

### Installation
1. Navigate to the project directory:
   ```bash
   cd /srv/user/andreas/.openclaw/workspace/le-cert-manager/docker
   ```
2. Create a `.env` file based on `.env.example`:
   ```bash
   cp .env.example .env
   ```
3. Start the containers:
   ```bash
   docker compose up --build -d
   ```

### Configuration (`.env`)
| Variable | Default | Description |
| :--- | :--- | :--- |
| `FRONTEND_PORT` | `3000` | The port used to access the UI from the browser. |
| `FRONTEND_INTERNAL_PORT` | `80` | `80` for HTTP, `443` for HTTPS (requires existing certs). |
| `ADMIN_USER` | `admin` | Username for Basic Auth. |
| `ADMIN_PASSWORD` | `password` | Password for Basic Auth. |
| `DATABASE_URL` | `...` | Path to the SQLite database. |

---

## 🖥️ Usage Guide

### 1. Accessing the Dashboard
Open your browser and go to: `http://localhost:3000` (or `https://` if configured). Enter the credentials defined in your `.env` file.

### 2. Requesting a Certificate
1. Click on **"Request New Certificate"**.
2. Enter the **Domain Name** (e.g., `example.com`) and your **Email Address**.
3. Select the **Challenge Type** (e.g., `HTTP-01`).
4. Click **Submit**. The system will trigger Certbot to perform the ACME handshake.

### 3. Downloading Certificates
Once a certificate is marked as `VALID`, use the **Download** buttons in the dashboard to save the `fullchain.pem` and `privkey.pem` files to your local machine.

### 4. Manual Renewal
If you need to rotate a certificate before its expiry, use the **"Renew"** button next to the certificate entry.

---

## 🛠️ Maintenance & Troubleshooting

### Logs
Communication with Let's Encrypt is logged for troubleshooting:
- **File Path:** `/srv/user/andreas/.openclaw/workspace/le-cert-manager/docker/logs/certmanager.log`
- **Via Docker:** `docker compose logs -f backend`

### Certificate Storage
All certificates are stored persistently in:
`/srv/user/andreas/.openclaw/workspace/le-cert-manager/letsencrypt/live/`

### Common Issues
- **Permission Denied:** If the host user cannot access the certificates, run:
  `docker run --rm -v /path/to/letsencrypt:/letsencrypt alpine chmod -R 755 /letsencrypt`
- **Port 80 Conflict:** Ensure no other web server is occupying port 80 on the host during the certificate request process.

---

## 🔒 Security Notes
- **Basic Auth:** The UI is protected by Nginx Basic Authentication.
- **Root Privileges:** The backend runs as root within the container to allow Certbot to bind to port 80 for challenges.
- **Secrets:** Never commit the `.env` file to version control.

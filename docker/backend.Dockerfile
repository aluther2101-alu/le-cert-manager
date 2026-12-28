# Backend Dockerfile
FROM python:3.11-slim

# Install Certbot and system dependencies
RUN apt-get update && apt-get install -y \
    certbot \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY backend/app ./app

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV DATABASE_URL=sqlite:///./le_cert_manager.db
ENV LETSENCRYPT_HOME=/etc/letsencrypt

# Use a non-root user for security, but we need to be able to bind port 80
# For simplicity in this PoC, we run as root but in production we'd use capabilities
EXPOSE 8000 80

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

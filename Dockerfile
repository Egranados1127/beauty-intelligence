# Production Multi-Stage Dockerfile: BEAUTY INTELLIGENCE (v2.1)
# Security: Non-Root User UID 1001, compiled React+Vite+MediaPipe bundle + FastAPI
# Compatible with Azure Container Apps, Render, Railway y Google Cloud Run

# Stage 1: Compilar Frontend React + Vite + Tailwind + MediaPipe
FROM node:22-alpine AS frontend-builder
WORKDIR /web
COPY apps/web/package.json apps/web/package-lock.json* ./
RUN npm ci --no-audit --no-fund || npm install --no-audit --no-fund
COPY apps/web/tsconfig.json apps/web/vite.config.ts apps/web/tailwind.config.js apps/web/postcss.config.js apps/web/index.html ./
COPY apps/web/src/ ./src/
RUN npm run build

# Stage 2: Instalar dependencias Python
FROM python:3.12-slim AS builder
WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Stage 3: Runtime mínimo no-root (UID 1001)
FROM python:3.12-slim AS runner
WORKDIR /app

RUN groupadd -g 1001 appgroup && \
    useradd -u 1001 -g appgroup -s /bin/sh -m appuser

COPY --from=builder /install /usr/local

COPY --chown=appuser:appgroup src/ /app/src/
COPY --chown=appuser:appgroup CONTRATOS/ /app/CONTRATOS/
COPY --chown=appuser:appgroup apps/web/public/ /app/apps/web/public/
COPY --from=frontend-builder --chown=appuser:appgroup /web/dist/ /app/apps/web/dist/

RUN mkdir -p /app/data && chown -R appuser:appgroup /app/data

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000 \
    APP_ENV=production

USER 1001:1001

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import os, urllib.request; p=os.environ.get('PORT','8000'); urllib.request.urlopen(f'http://127.0.0.1:{p}/health')" || exit 1

CMD ["sh", "-c", "python -m uvicorn src.shared_kernel.entrypoint:app --host 0.0.0.0 --port ${PORT:-8000}"]

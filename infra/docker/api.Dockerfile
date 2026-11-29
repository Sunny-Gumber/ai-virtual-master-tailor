# SPDX-License-Identifier: AGPL-3.0-or-later
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY packages/ /app/packages/
COPY services/api/ /app/services/api/

RUN pip install --upgrade pip \
    && pip install /app/services/api \
    && pip install --no-deps /app/packages/pattern-engine /app/packages/fabric-engine /app/packages/pdf-engine /app/packages/knowledge-base

RUN useradd --create-home --shell /bin/bash navic \
    && chown -R navic:navic /app

USER navic
WORKDIR /app/services/api

EXPOSE 8000

# Single lean worker tuned for 0.5 vCPU / 512MB–1GB Vultr VMs
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1 --limit-concurrency 20"]

# Stage 1: Dependency compilation environment
FROM python:3.13-slim AS builder

# Install uv binary directly from official source distribution
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Bind configuration locks first to exploit Docker layer caching optimizations
COPY pyproject.toml uv.lock ./

# Synchronize virtual environment tracking without development tools
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable

# Stage 2: Minimalist runtime footprint environment
FROM python:3.13-slim AS runtime

# Establish restricted system orchestration anchors
RUN groupadd -g 10001 appuser && \
    useradd -u 10001 -g appuser -m -s /bin/bash appuser

WORKDIR /app

# Pull compiled environment and core source logic fields
COPY --from=builder --chown=appuser:appuser /app/.venv /app/.venv
COPY --chown=appuser:appuser . /app

# Force systemic environment pathways to favor the uv virtualenv bin tree
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Compile optimized asset pipelines for WhiteNoise delivery models
RUN SECRET_KEY=build-time-fallback-key-only \
    DATABASE_URL=sqlite:///:memory: \
    OIDC_RP_CLIENT_ID=builder \
    OIDC_RP_CLIENT_SECRET=builder \
    OIDC_RP_CALLBACK_URL=builder \
    python manage.py collectstatic --noinput

# Ensure staticfiles are readable by appuser
RUN chown -R appuser:appuser /app/staticfiles

USER appuser

EXPOSE 8000

ENTRYPOINT ["/app/docker-entrypoint.sh"]

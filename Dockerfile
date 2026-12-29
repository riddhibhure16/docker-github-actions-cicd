# ---- Build stage: compile bytecode, keep build tools out of the final image
FROM python:3.12-slim AS builder
WORKDIR /build
COPY app/ ./app/
RUN python -m compileall -q app

# ---- Runtime stage: slim, non-root, health-checked
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080
WORKDIR /app

RUN groupadd --system app && useradd --system --gid app --no-create-home app
COPY --from=builder --chown=app:app /build/app ./app
USER app

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')" || exit 1

CMD ["python", "-m", "app.main"]

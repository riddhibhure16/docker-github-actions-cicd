# Docker + GitHub Actions CI/CD

A small Python web app packaged with a **multi-stage, non-root Dockerfile**
and shipped by a **GitHub Actions** pipeline: test → build → vulnerability
scan → smoke test → push to **Amazon ECR** (OIDC, no stored AWS keys) →
gated deploy.

> I use Docker containers, Linux commands and GitHub Actions CI/CD basics in
> my projects; this repo shows that workflow end to end, honestly scoped.

## Pipeline

```mermaid
flowchart LR
    PUSH[push / PR] --> TEST[Unit tests\nPython 3.12]
    TEST --> BUILD[docker build\nmulti-stage]
    BUILD --> SCAN[Trivy scan\nHIGH/CRITICAL gate]
    SCAN --> SMOKE[Smoke test\n/health endpoint]
    SMOKE -->|main + AWS enabled| ECR[Push to ECR\nOIDC auth]
    ECR --> DEPLOY[Deploy\nproduction environment approval]
```

## Run locally

```bash
# Tests (no dependencies)
python3 -m unittest discover -s tests -v

# Docker
docker build -t cloud-demo-app .
docker run -p 8080:8080 cloud-demo-app
curl http://127.0.0.1:8080/health
curl "http://127.0.0.1:8080/hello?name=Riddhi"

# Or Compose (read-only FS, dropped capabilities)
docker compose up --build
```

## Dockerfile choices

- **Multi-stage build** — build artefacts only in the runtime image.
- **Non-root user** (`app`), slim base image, `HEALTHCHECK` on `/health`.
- `.dockerignore` keeps tests, git data and docs out of the image.

## Linux / Docker commands used in this project

```bash
docker build -t cloud-demo-app .        # build image
docker run -d -p 8080:8080 cloud-demo-app
docker ps                               # running containers
docker logs -f <container>              # follow logs
docker exec -it <container> sh          # shell inside container
docker images                           # local images
docker system prune                     # reclaim disk
ss -tlnp | grep 8080                    # check listening port on host
curl -fs http://127.0.0.1:8080/health   # health check
```

## Enabling the AWS deploy job

The deploy job is off by default so forks/PRs stay green. To enable:
set repository variable `AWS_DEPLOY_ENABLED=true` and secrets `AWS_ROLE_ARN`
(an IAM role trusting GitHub's OIDC provider), `AWS_REGION`, `ECR_REPOSITORY`.
The `production` environment adds a manual approval gate before deploy.

## What I learned

- CI should fail fast: tests first, then image build/scan, deploy last.
- OIDC federation beats storing AWS access keys in GitHub secrets.
- Tagging images with the git SHA makes every deploy traceable and rollback easy.

## Author

Riddhi Sunil Bhure — AWS Cloud Engineer ·
[LinkedIn](https://linkedin.com/in/riddhibhure)

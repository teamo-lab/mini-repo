# mini-repo

A minimal Python HTTP service for testing CI/CD pipelines.

## Endpoint

- `GET /health` — returns all environment variables as JSON

## Run locally

```bash
python app.py
# or
docker build -t mini-repo . && docker run -p 8080:8080 mini-repo
```

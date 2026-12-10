FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Includes frontend/ for the demo SPA at /
ENV PYTHONPATH=/app/src

RUN python scripts/ingest.py || true

EXPOSE 8000
# API only. The MCP server is stdio and runs as its own compose service (see docker-compose.yml).
CMD ["uvicorn", "ska.api:app", "--host", "0.0.0.0", "--port", "8000"]

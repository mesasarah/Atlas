FROM python:3.11-slim

WORKDIR /app

# docker-cli is required so python_executor can shell out to `docker run`
# against the host's Docker daemon (socket is mounted in docker-compose.yml).
RUN apt-get update && apt-get install -y --no-install-recommends \
    docker.io curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

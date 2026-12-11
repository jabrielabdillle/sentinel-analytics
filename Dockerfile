FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
COPY src src
COPY sql sql
EXPOSE 8000
CMD ["uvicorn","src.sentinel.api:app","--host","0.0.0.0","--port","8000"]

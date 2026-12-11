# Reproduction and local services

Python 3.12 and Node 22. Install requirements.lock in a virtual environment. Run generation, validation, training, then web build. Generated CSV/JSON and trained joblib are not committed; the pipeline creates them from pinned code and configuration.

```sh
python -m src.sentinel.generate
python -m src.sentinel.validate
python -m src.sentinel.train
cd web
npm ci
npm run build
npm test
```

On Apple Silicon when XGBoost cannot find libomp, the tested invocation is:

```sh
DYLD_LIBRARY_PATH="$PWD/.venv/lib/python3.12/site-packages/sklearn/.dylibs" .venv/bin/python -m src.sentinel.train
```

For database import, follow DATABASE.md. Start FastAPI locally after migrations and training:

```sh
uvicorn src.sentinel.api:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for request schemas. Scoring takes precomputed event-time features; the caller is responsible for computing the documented history. Cases and event history persist in PostgreSQL. The service is a local development API with a fixed local-demo actor; it is not authenticated multi-user production software. Do not expose it to the internet.

Use `mlflow ui --backend-store-uri sqlite:///artifacts/mlflow.db --host 127.0.0.1` to inspect actual experiment runs. Model artifact hashes identify loaded versions. Back up the database volume and artifacts together before migrations. No service performs an automatic model promotion.

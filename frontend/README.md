# Presentation Frontend

FastAPI + Jinja2 demo frontend for the AI-Powered Lab Equipment Booking Marketplace.

The frontend talks only to the API Gateway:

```text
http://localhost:8000
```

## Run Backend

From the project root:

```bash
docker compose up --build
```

## Run Frontend

From the project root:

```bash
cd frontend
source .venv/bin/activate
uvicorn app:app --reload --port 8501
```

If the virtual environment does not exist yet:

```bash
cd frontend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8501
```

Open:

```text
http://127.0.0.1:8501
```

# keka-service

## Setup (once)
With uv:

    uv venv
    uv pip install -r requirements.txt

Or with plain Python:

    python -m venv .venv
    .venv\Scripts\activate            (Windows cmd; PowerShell: .venv\Scripts\Activate.ps1)
    pip install -r requirements.txt

## Run
    .venv\Scripts\activate            (macOS/Linux: source .venv/bin/activate)
    python -m uvicorn app.main:app --reload --port 8000

Docs (try requests in the browser): http://localhost:8000/docs

## Try it (Git Bash)
    curl -s -X POST localhost:8000/items -H "Content-Type: application/json" -d '{"name":"first"}'
    curl -s localhost:8000/items/<id>
    curl -s "localhost:8000/items?name=first"   # filter = query param
    curl -s -X POST localhost:8000/items -H "Content-Type: application/json" -d '{"name":""}'   # 422
    curl -s -X PATCH localhost:8000/items/<id>/status -H "Content-Type: application/json" -d '{"status":"IN_PROGRESS"}'   # 200; skipping to DONE -> 409
    curl -s -X DELETE localhost:8000/items/<id> -o /dev/null -w "%{http_code}\n"   # 204, then 404

## Test
    python -m unittest -v

## Layers
- `api.py`        routes: HTTP in, DTO out, nothing else
- `schemas.py`    request/response DTOs (pydantic validates input)
- `models.py`     entities, status enum, ALLOWED_TRANSITIONS (the state machine)
- `service.py`    business rules and state changes
- `repository.py` one InMemoryRepository for any entity (one line per entity in deps.py); update_status = compare-and-set
- `clients.py`    outbound HTTP to the provider (timeout, bounded retries, error mapping)
- `errors.py`     app errors, each with its HTTP status
- `deps.py`       wires everything together once

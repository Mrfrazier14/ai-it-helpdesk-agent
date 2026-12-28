# AI IT Help Desk Agent

This local FastAPI prototype gives a service desk a first pass at routing a ticket. It covers Microsoft 365, identity, networking, endpoints and suspected security incidents. The response includes a suggested queue, priority, matched terms and a next step. A support analyst can review the recommendation before taking action.

## Run locally

Use Python 3.11 or later.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app:app
```

Open the [interactive API docs](http://127.0.0.1:8000/docs) or send a sample ticket.

```sh
curl http://127.0.0.1:8000/triage \
  -H 'Content-Type: application/json' \
  -d '{"title":"VPN outage","description":"The whole support team lost the VPN connection.","impact":"team"}'
```

The sample routes to Network Operations with priority P2. Use synthetic tickets for this local prototype. Routing runs in memory with deterministic rules. Microsoft Graph, Azure, model inference, knowledge retrieval and a React interface are future integrations.

## Run tests

```sh
python -m unittest discover -s tests -v
```

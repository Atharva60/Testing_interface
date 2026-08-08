# Incident Solver

Minimal deterministic incident-testing API backed by MongoDB and instrumented for New Relic.

## Run locally

```bash
npm install
npm start
```

## Endpoints

- `GET /health` checks the API and MongoDB connection.
- `POST /test/reset` recreates the deterministic fixtures.
- `GET /incidents/INC-001` retrieves a fixture.
- `POST /test/incidents/database-timeout` emits a predictable failure and structured log.
- `POST /test/incidents/invalid-input` emits a second predictable failure.

## Render

Create a Blueprint from this repository using `render.yaml`. Add `MONGODB_URI` and
`NEW_RELIC_LICENSE_KEY` as secret environment variables in the Render dashboard.

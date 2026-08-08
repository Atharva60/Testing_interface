# Database Testing Environment

Simple Python and HTML database testing environment backed by MongoDB.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Database helpers live in `db_util.py`. The page lets you create generic tables,
insert JSON rows, view stored data, and delete rows. In MongoDB, a "table" is a
collection and a "row" is a document.

Open `http://localhost:3000` to use the testing environment.

## Render

Create a Blueprint from this repository using `render.yaml`. Add `MONGODB_URI` as
a secret environment variable in the Render dashboard.

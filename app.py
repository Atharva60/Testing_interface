import json
import logging
import os
import time
import uuid

from bson import ObjectId
from flask import Flask, g, redirect, render_template, request, url_for
from werkzeug.exceptions import HTTPException

from db_util import create_table, delete_row, get_rows, insert_row, list_tables
from logging_util import configure_logging


app = Flask(__name__)
configure_logging()
logger = logging.getLogger("application")


@app.before_request
def log_request_started():
    g.request_id = str(uuid.uuid4())
    g.started_at = time.monotonic()
    logger.info(
        {
            "event": "request_started",
            "request_id": g.request_id,
            "method": request.method,
            "path": request.path,
        }
    )


@app.after_request
def log_request_completed(response):
    duration_ms = round((time.monotonic() - g.started_at) * 1000, 2)
    logger.info(
        {
            "event": "request_completed",
            "request_id": g.request_id,
            "method": request.method,
            "path": request.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        }
    )
    response.headers["X-Request-ID"] = g.request_id
    return response


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    if isinstance(error, HTTPException):
        return error
    logger.exception(
        {
            "event": "unhandled_error",
            "request_id": getattr(g, "request_id", None),
            "error_type": type(error).__name__,
            "message": str(error),
        }
    )
    return {"error": "internal_server_error", "request_id": getattr(g, "request_id", None)}, 500


@app.get("/health")
def health():
    logger.info({"event": "health_check", "request_id": g.request_id})
    return {"status": "ok"}


@app.get("/")
def home():
    logger.info({"event": "page_load_started", "request_id": g.request_id})
    tables = list_tables()
    selected_table = request.args.get("table", "")
    rows = []

    if selected_table in tables:
        logger.info({"event": "table_selected", "request_id": g.request_id, "table": selected_table})
        for row in get_rows(selected_table):
            row_id = str(row.pop("_id"))
            rows.append({"id": row_id, "data": json.dumps(row, indent=2, default=str)})

    response = render_template(
        "index.html",
        tables=tables,
        selected_table=selected_table,
        rows=rows,
        error=request.args.get("error"),
    )
    logger.info({"event": "page_load_completed", "request_id": g.request_id, "table_count": len(tables)})
    return response


@app.post("/tables")
def add_table():
    table_name = request.form["table_name"].strip()
    logger.info({"event": "create_table_requested", "request_id": g.request_id, "table": table_name})
    if table_name:
        create_table(table_name)
    return redirect(url_for("home", table=table_name))


@app.post("/tables/<table_name>/rows")
def add_row(table_name):
    logger.info({"event": "insert_row_requested", "request_id": g.request_id, "table": table_name})
    try:
        row = json.loads(request.form["row_data"])
        if not isinstance(row, dict):
            raise ValueError("A row must be a JSON object")
        insert_row(table_name, row)
        return redirect(url_for("home", table=table_name))
    except (json.JSONDecodeError, ValueError) as error:
        logger.warning(
            {
                "event": "row_validation_failed",
                "request_id": g.request_id,
                "table": table_name,
                "message": str(error),
            }
        )
        return redirect(url_for("home", table=table_name, error=str(error)))


@app.post("/tables/<table_name>/rows/<row_id>/delete")
def remove_row(table_name, row_id):
    logger.info(
        {"event": "delete_row_requested", "request_id": g.request_id, "table": table_name, "row_id": row_id}
    )
    delete_row(table_name, {"_id": ObjectId(row_id)})
    return redirect(url_for("home", table=table_name))


if __name__ == "__main__":
    logger.info({"event": "application_starting", "port": int(os.getenv("PORT", "3000"))})
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "3000")), debug=True)

import json
import os

from bson import ObjectId
from flask import Flask, redirect, render_template, request, url_for

from db_util import create_table, delete_row, get_rows, insert_row, list_tables


app = Flask(__name__)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def home():
    tables = list_tables()
    selected_table = request.args.get("table", "")
    rows = []

    if selected_table in tables:
        for row in get_rows(selected_table):
            row_id = str(row.pop("_id"))
            rows.append({"id": row_id, "data": json.dumps(row, indent=2, default=str)})

    return render_template(
        "index.html",
        tables=tables,
        selected_table=selected_table,
        rows=rows,
        error=request.args.get("error"),
    )


@app.post("/tables")
def add_table():
    table_name = request.form["table_name"].strip()
    if table_name:
        create_table(table_name)
    return redirect(url_for("home", table=table_name))


@app.post("/tables/<table_name>/rows")
def add_row(table_name):
    try:
        row = json.loads(request.form["row_data"])
        if not isinstance(row, dict):
            raise ValueError("A row must be a JSON object")
        insert_row(table_name, row)
        return redirect(url_for("home", table=table_name))
    except (json.JSONDecodeError, ValueError) as error:
        return redirect(url_for("home", table=table_name, error=str(error)))


@app.post("/tables/<table_name>/rows/<row_id>/delete")
def remove_row(table_name, row_id):
    delete_row(table_name, {"_id": ObjectId(row_id)})
    return redirect(url_for("home", table=table_name))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "3000")), debug=True)

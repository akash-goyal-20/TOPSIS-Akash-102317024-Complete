from flask import Flask, request, jsonify, render_template, send_file
import pandas as pd
import numpy as np
import os
import io
import json

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max

# ─────────────────────────────────────────
# TOPSIS Core
# ─────────────────────────────────────────
def run_topsis(df, weights, impacts):
    matrix = df.iloc[:, 1:].values.astype(float)
    num_criteria = matrix.shape[1]

    w = [float(x) for x in str(weights).split(",")]
    imp = [x.strip() for x in str(impacts).split(",")]

    if len(w) != num_criteria:
        raise ValueError(f"Number of weights ({len(w)}) must match number of criteria ({num_criteria}).")
    if len(imp) != num_criteria:
        raise ValueError(f"Number of impacts ({len(imp)}) must match number of criteria ({num_criteria}).")
    for i in imp:
        if i not in ("+", "-"):
            raise ValueError("Each impact must be '+' or '-'.")

    # Normalise
    norm = matrix / np.sqrt((matrix ** 2).sum(axis=0))

    # Weighted
    w_arr = np.array(w)
    w_norm = w_arr / w_arr.sum()
    weighted = norm * w_norm

    # Ideal best / worst
    ideal_best  = np.array([weighted[:, j].max() if imp[j] == "+" else weighted[:, j].min() for j in range(num_criteria)])
    ideal_worst = np.array([weighted[:, j].min() if imp[j] == "+" else weighted[:, j].max() for j in range(num_criteria)])

    # Distances
    dist_best  = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    dist_worst = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))

    # Score & rank
    score = dist_worst / (dist_best + dist_worst)
    rank  = score.argsort()[::-1].argsort() + 1

    result_df = df.copy()
    result_df["Topsis Score"] = np.round(score, 4)
    result_df["Rank"]         = rank
    return result_df


# ─────────────────────────────────────────
# Routes
# ─────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/topsis", methods=["POST"])
def api_topsis():
    """
    Accepts multipart/form-data with:
      - file    : CSV file
      - weights : "1,1,2,1"
      - impacts : "+,+,-,+"
    Returns JSON with results array.
    """
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file uploaded."}), 400

        f = request.files["file"]
        weights = request.form.get("weights", "")
        impacts = request.form.get("impacts", "")

        if not f.filename.endswith(".csv"):
            return jsonify({"error": "Only CSV files are supported."}), 400

        df = pd.read_csv(f)

        if df.shape[1] < 3:
            return jsonify({"error": "CSV must have at least 3 columns (1 name + 2 criteria)."}), 400

        result_df = run_topsis(df, weights, impacts)
        records   = result_df.to_dict(orient="records")
        columns   = list(result_df.columns)

        return jsonify({"success": True, "columns": columns, "data": records})

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/topsis/download", methods=["POST"])
def api_download():
    """Same as /api/topsis but returns the result as a downloadable CSV."""
    try:
        f       = request.files["file"]
        weights = request.form.get("weights", "")
        impacts = request.form.get("impacts", "")
        df      = pd.read_csv(f)
        result  = run_topsis(df, weights, impacts)

        buf = io.StringIO()
        result.to_csv(buf, index=False)
        buf.seek(0)
        return send_file(
            io.BytesIO(buf.getvalue().encode()),
            mimetype="text/csv",
            as_attachment=True,
            download_name="topsis_result.csv"
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/topsis/json", methods=["POST"])
def api_json_input():
    """
    Accepts raw JSON body:
    {
      "data": [{"name":"M1","p1":0.84,...}, ...],
      "weights": "1,1,2,1",
      "impacts": "+,+,-,+"
    }
    """
    try:
        body    = request.get_json(force=True)
        df      = pd.DataFrame(body["data"])
        weights = body["weights"]
        impacts = body["impacts"]
        result  = run_topsis(df, weights, impacts)
        return jsonify({"success": True, "columns": list(result.columns), "data": result.to_dict(orient="records")})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5000)

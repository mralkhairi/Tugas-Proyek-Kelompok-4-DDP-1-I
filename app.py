from flask import Flask, jsonify, render_template, request, send_file

from src.analyzer import analyze_sales
from src.data_handler import (
    DEFAULT_CSV_PATH,
    MONTH_ORDER,
    append_transaction,
    ensure_data_file,
    load_sales_data,
    replace_csv_from_text,
    write_dummy_data,
)

app = Flask(__name__)


@app.route("/")
def index():
    ensure_data_file(DEFAULT_CSV_PATH)
    return render_template("index.html")


@app.route("/api/report", methods=["GET"])
def api_report():
    try:
        sma = max(1, int(request.args.get("sma", 3)))
        growth_pct = float(request.args.get("growth", 5))
        buffer_pct = max(0.0, float(request.args.get("buffer", 15)))
    except ValueError:
        return jsonify({"error": "Parameter harus berupa angka yang valid."}), 400

    data = load_sales_data(DEFAULT_CSV_PATH)
    report = analyze_sales(
        data,
        sma_window=sma,
        growth_rate=growth_pct / 100.0,
        buffer_rate=buffer_pct / 100.0,
    )
    return jsonify(report)


@app.route("/api/transactions", methods=["POST"])
def api_add_transaction():
    payload = request.get_json(silent=True) or {}
    bulan = str(payload.get("bulan", "")).strip()
    kategori = str(payload.get("kategori", "")).strip()

    if bulan.lower() not in MONTH_ORDER:
        return jsonify({"error": "Nama bulan harus valid (Januari - Desember)."}), 400
    if not kategori:
        return jsonify({"error": "Kategori produk tidak boleh kosong."}), 400

    try:
        unit = int(payload.get("jumlah_terjual"))
        pendapatan = float(payload.get("total_pendapatan"))
        if unit < 0 or pendapatan < 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "Jumlah terjual dan pendapatan harus angka positif."}), 400

    append_transaction(bulan, kategori, unit, pendapatan, DEFAULT_CSV_PATH)
    return jsonify({"message": "Transaksi berhasil ditambahkan ke sales_history.csv."}), 201


@app.route("/api/upload", methods=["POST"])
def api_upload_csv():
    if "file" not in request.files:
        return jsonify({"error": "File CSV tidak ditemukan dalam permintaan."}), 400

    uploaded = request.files["file"]
    if not uploaded.filename or not uploaded.filename.lower().endswith(".csv"):
        return jsonify({"error": "File harus berformat .csv."}), 400

    try:
        content = uploaded.read().decode("utf-8-sig")
        row_count = replace_csv_from_text(content, DEFAULT_CSV_PATH)
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    except Exception:
        return jsonify({"error": "Gagal membaca file CSV. Pastikan encoding UTF-8."}), 400

    return jsonify({"message": f"Berhasil mengimpor {row_count} baris transaksi."})


@app.route("/api/download", methods=["GET"])
def api_download_csv():
    ensure_data_file(DEFAULT_CSV_PATH)
    return send_file(
        DEFAULT_CSV_PATH,
        mimetype="text/csv",
        as_attachment=True,
        download_name="sales_history.csv",
    )


@app.route("/api/reset", methods=["POST"])
def api_reset_dummy():
    write_dummy_data(DEFAULT_CSV_PATH)
    return jsonify({"message": "Dataset berhasil dikembalikan ke data contoh awal."})


if __name__ == "__main__":
    ensure_data_file(DEFAULT_CSV_PATH)
    app.run(debug=True, port=5000)

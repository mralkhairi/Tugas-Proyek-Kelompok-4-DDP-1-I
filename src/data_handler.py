import csv
import io
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CSV_PATH = os.path.join(BASE_DIR, "data", "sales_history.csv")

CSV_HEADERS = ["Bulan", "Kategori_Produk", "Jumlah_Terjual", "Total_Pendapatan"]

MONTH_ORDER = {
    "januari": 1,
    "februari": 2,
    "maret": 3,
    "april": 4,
    "mei": 5,
    "juni": 6,
    "juli": 7,
    "agustus": 8,
    "september": 9,
    "oktober": 10,
    "november": 11,
    "desember": 12,
}

DUMMY_ROWS = [
    ["Januari", "Elektronik", 120, 36000000],
    ["Januari", "Pakaian", 250, 12500000],
    ["Februari", "Elektronik", 135, 40500000],
    ["Februari", "Pakaian", 210, 10500000],
    ["Maret", "Elektronik", 150, 45000000],
    ["Maret", "Pakaian", 300, 15000000],
]


def get_month_index(bulan: str) -> int:
    return MONTH_ORDER.get(bulan.strip().lower(), 99)


def normalize_month_name(bulan: str) -> str:
    return bulan.strip().capitalize()


def write_dummy_data(filepath: str = DEFAULT_CSV_PATH) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(CSV_HEADERS)
        writer.writerows(DUMMY_ROWS)


def ensure_data_file(filepath: str = DEFAULT_CSV_PATH) -> None:
    if not os.path.exists(filepath):
        write_dummy_data(filepath)


def load_sales_data(filepath: str = DEFAULT_CSV_PATH) -> list[dict]:
    ensure_data_file(filepath)
    records = []

    with open(filepath, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                bulan = normalize_month_name(row["Bulan"])
                kategori = row["Kategori_Produk"].strip()
                unit = int(float(row["Jumlah_Terjual"].strip()))
                pendapatan = float(row["Total_Pendapatan"].strip())

                if not bulan or not kategori or unit < 0 or pendapatan < 0:
                    continue

                records.append(
                    {
                        "bulan": bulan,
                        "kategori": kategori,
                        "unit": unit,
                        "pendapatan": pendapatan,
                    }
                )
            except (KeyError, ValueError, AttributeError):
                continue

    records.sort(key=lambda item: (get_month_index(item["bulan"]), item["kategori"].lower()))
    return records


def append_transaction(
    bulan: str,
    kategori: str,
    jumlah_terjual: int,
    total_pendapatan: float,
    filepath: str = DEFAULT_CSV_PATH,
) -> None:
    ensure_data_file(filepath)
    with open(filepath, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                normalize_month_name(bulan),
                kategori.strip(),
                int(jumlah_terjual),
                int(total_pendapatan) if float(total_pendapatan).is_integer() else total_pendapatan,
            ]
        )


def replace_csv_from_text(csv_text: str, filepath: str = DEFAULT_CSV_PATH) -> int:
    """Memvalidasi isi file CSV yang diunggah lalu menyimpannya sebagai dataset aktif."""
    stream = io.StringIO(csv_text.strip())
    reader = csv.DictReader(stream)

    if not reader.fieldnames:
        raise ValueError("Header CSV tidak ditemukan.")

    missing_cols = [col for col in CSV_HEADERS if col not in reader.fieldnames]
    if missing_cols:
        raise ValueError(f"Kolom wajib tidak lengkap: {', '.join(missing_cols)}")

    valid_rows = []
    for row in reader:
        bulan = normalize_month_name(row["Bulan"])
        kategori = row["Kategori_Produk"].strip()
        unit = int(float(row["Jumlah_Terjual"].strip()))
        pendapatan = float(row["Total_Pendapatan"].strip())

        if bulan.lower() not in MONTH_ORDER:
            raise ValueError(f"Nama bulan tidak valid: {row['Bulan']}")
        if not kategori or unit < 0 or pendapatan < 0:
            raise ValueError("Kategori tidak boleh kosong dan angka tidak boleh negatif.")

        valid_rows.append(
            [
                bulan,
                kategori,
                unit,
                int(pendapatan) if pendapatan.is_integer() else pendapatan,
            ]
        )

    if not valid_rows:
        raise ValueError("File CSV tidak memiliki baris data yang valid.")

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(CSV_HEADERS)
        writer.writerows(valid_rows)

    return len(valid_rows)

import math
import statistics
from src.data_handler import get_month_index


def _group_monthly_by_category(data: list[dict]) -> dict[str, dict[str, dict]]:
    grouped: dict[str, dict[str, dict]] = {}
    for row in data:
        kategori = row["kategori"]
        bulan = row["bulan"]

        if kategori not in grouped:
            grouped[kategori] = {}
        if bulan not in grouped[kategori]:
            grouped[kategori][bulan] = {"unit": 0, "pendapatan": 0.0}

        grouped[kategori][bulan]["unit"] += row["unit"]
        grouped[kategori][bulan]["pendapatan"] += row["pendapatan"]

    return grouped


def analyze_sales(
    data: list[dict],
    sma_window: int = 3,
    growth_rate: float = 0.05,
    buffer_rate: float = 0.15,
) -> dict:
    if not data:
        return {"empty": True}

    all_months = sorted({row["bulan"] for row in data}, key=get_month_index)
    grouped = _group_monthly_by_category(data)

    category_results = []
    grand_total_units = 0
    grand_total_revenue = 0.0
    total_pred_units = 0
    total_pred_revenue = 0

    for kategori, monthly_map in grouped.items():
        sorted_months = sorted(monthly_map.keys(), key=get_month_index)
        units_series = [monthly_map[m]["unit"] for m in sorted_months]
        revenue_series = [monthly_map[m]["pendapatan"] for m in sorted_months]

        total_unit = sum(units_series)
        total_revenue = sum(revenue_series)
        grand_total_units += total_unit
        grand_total_revenue += total_revenue

        window_units = units_series[-sma_window:]
        window_revenue = revenue_series[-sma_window:]

        avg_unit = statistics.mean(window_units)
        avg_revenue = statistics.mean(window_revenue)

        pred_unit = round(avg_unit * (1 + growth_rate))
        pred_revenue = round(avg_revenue * (1 + growth_rate))
        buffer_stock = math.ceil(pred_unit * (1 + buffer_rate))

        total_pred_units += pred_unit
        total_pred_revenue += pred_revenue

        if len(units_series) >= 2:
            if units_series[-1] > units_series[-2]:
                trend = "Naik"
            elif units_series[-1] < units_series[-2]:
                trend = "Turun"
            else:
                trend = "Stabil"
        else:
            trend = "Stabil"

        category_results.append(
            {
                "kategori": kategori,
                "jumlah_bulan": len(sorted_months),
                "total_unit": total_unit,
                "total_pendapatan": round(total_revenue),
                "unit_terakhir": units_series[-1],
                "rata_rata_unit": round(avg_unit, 1),
                "prediksi_unit": pred_unit,
                "prediksi_omzet": pred_revenue,
                "stok_buffer": buffer_stock,
                "tren": trend,
            }
        )

    category_results.sort(key=lambda x: x["total_pendapatan"], reverse=True)

    top_volume = max(category_results, key=lambda x: x["total_unit"])
    top_revenue = max(category_results, key=lambda x: x["total_pendapatan"])

    top_volume_share = (
        round(top_volume["total_unit"] / grand_total_units * 100, 1) if grand_total_units else 0.0
    )
    top_revenue_share = (
        round(top_revenue["total_pendapatan"] / grand_total_revenue * 100, 1)
        if grand_total_revenue
        else 0.0
    )

    recommendations = []
    buffer_pct = round(buffer_rate * 100)

    for item in category_results:
        kat = item["kategori"]
        if item["tren"] == "Naik":
            recommendations.append(
                {
                    "tipe": "warning",
                    "kategori": kat,
                    "pesan": (
                        f"Tren penjualan meningkat (bulan terakhir {item['unit_terakhir']} unit). "
                        f"Siapkan minimal {item['prediksi_unit']} unit (+{buffer_pct}% buffer = "
                        f"~{item['stok_buffer']} unit) untuk mencegah out-of-stock."
                    ),
                }
            )
        elif item["tren"] == "Turun":
            recommendations.append(
                {
                    "tipe": "alert",
                    "kategori": kat,
                    "pesan": (
                        f"Tren penjualan melambat (bulan terakhir {item['unit_terakhir']} unit). "
                        f"Batasi restok di kisaran {item['prediksi_unit']} unit dan evaluasi promo "
                        f"untuk mencegah overstock."
                    ),
                }
            )
        else:
            recommendations.append(
                {
                    "tipe": "info",
                    "kategori": kat,
                    "pesan": (
                        f"Permintaan relatif stabil. Jaga ketersediaan stok di kisaran "
                        f"{item['prediksi_unit']} unit untuk bulan depan."
                    ),
                }
            )

    recommendations.append(
        {
            "tipe": "success",
            "kategori": "Strategi Promosi",
            "pesan": (
                f"Prioritaskan kampanye bundling/promo pada '{top_revenue['kategori']}' "
                f"(penyumbang omzet terbesar) dan pastikan ketersediaan stok '{top_volume['kategori']}' "
                f"(volume penjualan tertinggi)."
            ),
        }
    )

    chart_series = []
    for kategori, monthly_map in grouped.items():
        chart_series.append(
            {
                "kategori": kategori,
                "units": [monthly_map.get(m, {}).get("unit", 0) for m in all_months],
                "revenues": [round(monthly_map.get(m, {}).get("pendapatan", 0)) for m in all_months],
            }
        )

    return {
        "empty": False,
        "periode": f"{all_months[0]} - {all_months[-1]}" if len(all_months) > 1 else all_months[0],
        "jumlah_periode": len(all_months),
        "sma_window": sma_window,
        "growth_pct": round(growth_rate * 100, 1),
        "buffer_pct": buffer_pct,
        "total_hist_units": grand_total_units,
        "total_hist_revenue": round(grand_total_revenue),
        "total_pred_units": total_pred_units,
        "total_pred_revenue": total_pred_revenue,
        "categories": category_results,
        "top_volume": {
            "kategori": top_volume["kategori"],
            "total_unit": top_volume["total_unit"],
            "persentase": top_volume_share,
        },
        "top_revenue": {
            "kategori": top_revenue["kategori"],
            "total_pendapatan": top_revenue["total_pendapatan"],
            "persentase": top_revenue_share,
        },
        "recommendations": recommendations,
        "chart": {
            "months": all_months,
            "series": chart_series,
        },
        "raw_data": data,
    }

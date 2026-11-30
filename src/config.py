"""Konfigurasi global KAZE no NIWA: path, kurs, ambang aturan bisnis, dan brand token."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_CLEAN = os.path.join(ROOT, "data", "clean")
ASSETS = os.path.join(ROOT, "assets")
GEO_REF = os.path.join(os.path.dirname(DATA_CLEAN), "..", "..", "scripts_geo_reference.json")
# referensi geografis disalin ke src agar aplikasi mandiri
GEO_REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geo_reference.json")

# Kurs acuan tetap (parameter konfigurasi, bukan nilai hidup).
# Sumber: Investing.com JPY/IDR, 30 November 2026 (rentang hari 113,70-114,19).
FX_JPY_IDR = 113.94
FX_SOURCE = "Investing.com JPY/IDR, 30 November 2026"

PERIOD_START = "2026-10-05"
PERIOD_END = "2026-11-01"

# Ambang aturan bisnis (dipakai mesin insight dan rubrik target Bab I)
MARGIN_MIN = 0.25          # margin menu minimum (Low Margin Alert)
DELAY_TARGET = 0.10        # target pesanan terlambat maksimal (Delayed Orders Alert)
OCC_TARGET = 0.55          # target okupansi meja
WASTE_TARGET = 0.04        # target food waste maksimal (Food Waste Alert)
REV_DECLINE_PCT = -10.0    # batas penurunan pendapatan mingguan (Revenue Decline Alert)
PEAK_DELAY_ALERT = 25.0    # keterlambatan jam puncak (Peak Congestion Alert)
DWELL_MIN = 75.0           # estimasi durasi makan (menit)
OPEN_HOURS = 8.0           # dua shift layanan: 11:00-15:00 dan 17:30-21:30
STOCK_BUFFER_RATIO = 0.14  # reorder level = 14% konsumsi periode

BRAND = {
    "ivory": "#FAF7F0",
    "paper": "#FDFBF7",
    "forest": "#2E4B3F",
    "sage": "#8AA189",
    "charcoal": "#2B2B28",
    "stone_text": "#6B6963",
    "beige": "#E7DECF",
    "mist": "#7C9AB0",
    "mist_text": "#4E7490",
    "line": "#DDD6C9",
    "success": "#3F7D55",
    "warning": "#C69A2D",
    "danger": "#A8443C",
}

PAGE_META = {
    "overview": {"title": "Overview", "url_path": "overview"},
    "orders": {"title": "Orders", "url_path": "orders"},
    "tables": {"title": "Meja & Reservasi", "url_path": "tables"},
    "kitchen": {"title": "Kitchen", "url_path": "kitchen"},
    "inventory": {"title": "Inventory", "url_path": "inventory"},
    "foodcost": {"title": "Food Cost & Profit", "url_path": "food-cost"},
    "sales": {"title": "Sales & Reports", "url_path": "sales"},
}


def format_idr(value, with_dec=False):
    """Format Rupiah gaya Indonesia: Rp25.000 / Rp2.500.000."""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "-"
    if with_dec:
        s = f"{v:,.2f}"
    else:
        s = f"{v:,.0f}"
    return "Rp" + s.replace(",", ".")

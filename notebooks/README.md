# KAZE no NIWA: Sistem Dashboard Restoran dan Business Intelligence

Restoran Jepang modern dan kafe musiman fiktif di Okayama City, Jepang.
Proyek akhir mata kuliah Visualisasi Data (DIF61143), S1 Informatika, Universitas Andalas.

Dataset sintetis (seed 20261101, 28 hari operasi) diubah menjadi dashboard
interaktif Streamlit dengan 8 KPI, 4 filter global, 6 aturan insight otomatis,
dan visualisasi kualitatif, kuantitatif, serta geografis sesuai ketentuan mata kuliah.

## Struktur

```
data/raw/         8 CSV mentah + generation_config.json (seed, distribusi, kurs)
data/clean/       8 CSV bersih + fact_order_items.csv
notebooks/        01_generate_dataset.py, 02_clean_dataset.py, 03_explore_dataset.py, 04_static_charts.py
src/              config.py (kurs & ambang aturan), data_loader.py, metrics.py (KPI + insight),
                  charts.py (grafik Plotly), theme.py (CSS + tema), geo_reference.json
app/              main.py (st.navigation), common.py (sidebar & filter global), views/ (7 halaman)
assets/           logo, brand.json, palet, contrast_report.json
reports/          analysis_facts.json, cleaning_log.json, test_results.json, validation_kpi.json,
                  exploration.json, chart_meta.json, figures/ (12 grafik PNG)
requirements.txt  dependensi
README.md         berkas ini
```

## Cara menjalankan dashboard

1. Python 3.11 atau 3.12 (diuji pada 3.12.16, Linux x86_64).
2. `python -m venv .venv` lalu aktifkan (`source .venv/bin/activate`).
3. `pip install -r requirements.txt`
4. `streamlit run app/main.py` dari folder ini.
5. Buka http://localhost:8501 di Chrome/Firefox.

## Mereproduksi dataset dan grafik

```
python notebooks/01_generate_dataset.py   # data/raw (seed 20261101)
python notebooks/02_clean_dataset.py      # data/clean + reports/cleaning_log.json
python notebooks/03_explore_dataset.py    # reports/exploration.json
python notebooks/04_static_charts.py      # reports/figures/*.png + chart_meta.json
```

## Konvensi penting

- Transaksi simulasi terekam dalam JPY; seluruh pelaporan dikonversi ke Rupiah
  dengan kurs tetap 1 JPY = Rp113,94 (Investing.com JPY/IDR, 30 November 2026),
  parameter tetap pada src/config.py.
- Tujuh halaman dashboard: Overview, Orders, Meja & Reservasi, Kitchen, Inventory,
  Food Cost & Profit, Sales & Reports.
- Enam aturan insight: Low Margin, Critical Inventory, Delayed Orders,
  Revenue Decline (per cabang), Peak Congestion, Food Waste.
- Pengujian: 15 kasus otomatis di reports/test_results.json; validasi KPI
  independen di reports/validation_kpi.json (selisih 0).

## Identitas

Brand fiktif untuk proyek akademik, terinspirasi karya Fujii Kaze tanpa afiliasi
(fujiikaze.com). Estetika mengambil arah masshiro (EP, 2025): putih hangat,
minimalis editorial. Konteks Okayama (Land of Sunshine, peach Hakuto, Muscat,
Korakuen) diverifikasi ke sumber resmi dan dikutip pada laporan.

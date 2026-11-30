"""Halaman Inventory: stok vs titik pesan ulang, limbah, dan nilai persediaan."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd
import streamlit as st

from app.common import footer, get_context, render_alerts
from src import config
from src.charts import bar_stock, bar_waste
from src.metrics import compute_kpis

st.title("Inventory")
st.caption("Kondisi persediaan bahan baku, peringatan stok kritis, dan limbah per kategori")

ctx = get_context()
if ctx["empty"]:
    st.info("Tidak ada data untuk kombinasi filter ini.")
    footer()
    st.stop()

F = config.format_idr
inv = ctx["inv"]
k = compute_kpis(ctx["co"], ctx["items"], inv)
crit = inv[inv["is_critical"]]

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Item Stok Kritis", f"{len(crit)} / {len(inv)}", "stok < reorder level",
              delta_color="inverse" if len(crit) else "normal")
with c2:
    st.metric("Nilai Persediaan", F(float(inv["stock_value_jpy"].sum()) * config.FX_JPY_IDR))
with c3:
    st.metric("Food Waste", f"{k['waste_pct']:.1f}%", "target < 4%",
              delta_color="inverse" if (k["waste_pct"] or 0) > 4 else "normal")
with c4:
    st.metric("Total Limbah", f"{float(inv['waste_qty'].sum()):,.0f} unit".replace(",", "."),
              F(float(inv["waste_cost_jpy"].sum()) * config.FX_JPY_IDR), delta_color="off")

st.divider()
left, right = st.columns([3, 2])
with left:
    st.plotly_chart(bar_stock(inv), use_container_width=True)
with right:
    st.subheader("Insight otomatis")
    render_alerts(ctx["alerts"], kategori={"Critical Inventory Alert", "Food Waste Alert"})
    st.plotly_chart(bar_waste(inv), use_container_width=True)

st.divider()
st.subheader("Daftar bahan di bawah titik pesan ulang")
cd = crit.copy()
cd["stock_txt"] = cd.apply(lambda r: f"{r['stock_qty']:.1f} {r['unit']}", axis=1)
cd["reorder_txt"] = cd.apply(lambda r: f"{r['reorder_level']:.1f} {r['unit']}", axis=1)
cd["nilai"] = (cd["stock_qty"] * cd["unit_cost_jpy"]).apply(
    lambda v: F(v * config.FX_JPY_IDR))
st.dataframe(cd[["item_name", "category", "stock_txt", "reorder_txt", "supplier", "last_delivery_date", "nilai"]],
             use_container_width=True, hide_index=True)
st.caption("Nilai dalam Rupiah menggunakan kurs tetap 1 JPY = Rp113,94.")

footer()

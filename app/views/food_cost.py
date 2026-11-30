"""Halaman Food Cost & Profit: pareto menu, peta margin, dan menu bermasalah."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import streamlit as st

from app.common import footer, get_context, render_alerts
from src import config
from src.charts import pareto, scatter_margin
from src.metrics import compute_kpis

st.title("Food Cost & Profit")
st.caption("Struktur biaya bahan, margin menu, dan konsentrasi pendapatan")

ctx = get_context()
if ctx["empty"]:
    st.info("Tidak ada data untuk kombinasi filter ini.")
    footer()
    st.stop()

F = config.format_idr
k = compute_kpis(ctx["co"], ctx["items"], ctx["inv"])
low = ctx["menu"][ctx["menu"]["margin_ratio"] < config.MARGIN_MIN]

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Total Revenue", F(k["revenue"]))
with c2:
    st.metric("Total Food Cost", F(k["food_cost"]))
with c3:
    st.metric("Profit Margin", f"{k['profit_margin']:.1f}%", "target >= 60%", delta_color="off")
with c4:
    st.metric("Menu Margin < 25%", f"{len(low)} menu",
              "ambang aturan bisnis", delta_color="inverse" if len(low) else "normal")

st.divider()
left, right = st.columns([3, 2])
with left:
    st.plotly_chart(pareto(ctx["items"]), use_container_width=True)
with right:
    st.subheader("Insight otomatis")
    render_alerts(ctx["alerts"], kategori={"Low Margin Alert", "Food Waste Alert"})
    st.plotly_chart(scatter_margin(ctx["menu"], ctx["items"]), use_container_width=True)

st.divider()
st.subheader("Menu di bawah ambang margin 25%")
ld = low.copy()
ld["harga"] = ld["price_jpy"].apply(lambda v: F(v * config.FX_JPY_IDR))
ld["biaya"] = ld["food_cost_jpy"].apply(lambda v: F(v * config.FX_JPY_IDR))
ld["margin"] = (ld["margin_ratio"] * 100).round(1).astype(str) + "%"
ld["kontribusi"] = ld["margin_ratio"].apply(lambda m: "tinjau biaya bahan" if m < 0.25 else "aman")
st.dataframe(ld[["menu_name", "category", "harga", "biaya", "margin", "is_signature"]],
             use_container_width=True, hide_index=True)
st.caption("Harga dan biaya dikonversi ke Rupiah dengan kurs tetap 1 JPY = Rp113,94.")

footer()

"""Halaman Overview: 8 KPI, tren, mix, dan seluruh panel insight otomatis."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import streamlit as st

from app.common import footer, get_context, page_header, render_alerts
from src import config
from src.charts import (bar_category, bar_channel_mix, heatmap_hour,
                        line_daily_revenue)
from src.metrics import compute_kpis

st.title("Overview")
st.caption("Ringkasan kinerja KAZE no NIWA dengan delapan KPI dan insight otomatis")

ctx = get_context()
if ctx["empty"]:
    st.info("Tidak ada data untuk kombinasi filter ini. Perlebar rentang tanggal atau pilihan cabang, kategori, dan kanal.")
    footer()
    st.stop()

F = config.format_idr
k = compute_kpis(ctx["co"], ctx["items"], ctx["inv"])

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Total Revenue", F(k["revenue"]), "target >= Rp333 jt/minggu", delta_color="off")
with c2:
    st.metric("Total Orders", f"{k['orders']:,}".replace(",", "."),
              f"AOV {F(k['aov'])}", delta_color="off")
with c3:
    st.metric("Avg Preparation Time", f"{k['avg_prep']:.1f} menit", "target <= 20 menit", delta_color="off")
with c4:
    st.metric("Delayed Orders", f"{k['delayed_pct']:.1f}%",
              f"{k['delayed_n']:,} pesanan".replace(",", "."), delta_color="inverse" if k["delayed_pct"] > 10 else "normal")

c5, c6, c7, c8 = st.columns(4)
with c5:
    st.metric("Occupancy Rate", f"{k['occupancy']:.1f}%", "target 55%", delta_color="off")
with c6:
    st.metric("Profit Margin", f"{k['profit_margin']:.1f}%", "target >= 60%", delta_color="off")
with c7:
    st.metric("Food Waste", f"{k['waste_pct']:.1f}%" if k["waste_pct"] else "-", "target < 4%",
              delta_color="inverse" if (k["waste_pct"] or 0) > 4 else "normal")
with c8:
    rating = ctx["fb"]["rating"].mean() if len(ctx["fb"]) else None
    st.metric("Avg Rating", f"{rating:.2f} / 5" if rating else "-",
              f"{len(ctx['fb']):,} ulasan".replace(",", "."), delta_color="off")

st.divider()
left, right = st.columns([3, 2])
with left:
    st.plotly_chart(line_daily_revenue(ctx["co"]), use_container_width=True)
    st.plotly_chart(heatmap_hour(ctx["co"]), use_container_width=True)
with right:
    st.subheader("Insight otomatis")
    render_alerts(ctx["alerts"])
    st.plotly_chart(bar_channel_mix(ctx["co"]), use_container_width=True)
    st.plotly_chart(bar_category(ctx["items"]), use_container_width=True)

footer()

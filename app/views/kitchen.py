"""Halaman Kitchen: antrian pesanan, waktu persiapan, dan pola jam sibuk."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd
import streamlit as st

from app.common import footer, get_context, render_alerts
from src import config
from src.charts import bar_delay, heatmap_hour, hist_prep
from src.metrics import compute_kpis

st.title("Kitchen")
st.caption("Kinerja dapur: antrian pesanan, waktu persiapan, dan tekanan jam puncak")

ctx = get_context()
if ctx["empty"]:
    st.info("Tidak ada data untuk kombinasi filter ini.")
    footer()
    st.stop()

k = compute_kpis(ctx["co"], ctx["items"], ctx["inv"])
co = ctx["co"].copy()
co["h"] = pd.to_datetime(co["order_ts"]).dt.hour + pd.to_datetime(co["order_ts"]).dt.minute / 60
peak = co[co["h"].between(12, 13.5) | co["h"].between(18, 20.5)]
peak_delay = (peak["prep_actual_min"] > peak["prep_target_min"]).mean() * 100 if len(peak) else 0

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Pesanan Selesai", f"{k['orders']:,}".replace(",", "."))
with c2:
    st.metric("Avg Prep Time", f"{k['avg_prep']:.1f} menit", "target <= 20 menit", delta_color="off")
with c3:
    st.metric("Delayed Orders", f"{k['delayed_pct']:.1f}%", "target < 10%",
              delta_color="inverse" if k["delayed_pct"] > 10 else "normal")
with c4:
    st.metric("Keterlambatan Jam Puncak", f"{peak_delay:.1f}%", "ambang alert 25%",
              delta_color="inverse" if peak_delay > 25 else "normal")

st.divider()
left, right = st.columns([3, 2])
with left:
    st.subheader("Histogram waktu persiapan aktual")
    st.plotly_chart(hist_prep(ctx["co"]), use_container_width=True)
with right:
    st.subheader("Insight otomatis")
    render_alerts(ctx["alerts"], kategori={"Delayed Orders Alert", "Peak Congestion Alert"})

st.divider()
st.plotly_chart(bar_delay(ctx["co"]), use_container_width=True)
st.plotly_chart(heatmap_hour(ctx["co"]), use_container_width=True)

footer()

"""Halaman Sales & Reports: tren mingguan, peta geografis, dan peringkat."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd
import streamlit as st

from app.common import footer, get_context, render_alerts
from src import config
from src.charts import (bar_origin, bar_rating, bar_top_menu, line_weekly,
                        map_origins)
from src.metrics import compute_kpis, weekly_revenue

st.title("Sales & Reports")
st.caption("Laporan penjualan lintas cabang, asal pelanggan, dan kepuasan")

ctx = get_context()
if ctx["empty"]:
    st.info("Tidak ada data untuk kombinasi filter ini.")
    footer()
    st.stop()

F = config.format_idr
k = compute_kpis(ctx["co"], ctx["items"], ctx["inv"])
wk = weekly_revenue(ctx["co"])
last_w = int(wk["week"].max())
wk_last = float(wk.loc[wk["week"] == last_w, "total_jpy"].sum()) * config.FX_JPY_IDR
outside = (~ctx["co"]["customer_city"].str.contains("Ward, Okayama")).mean() * 100

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric(f"Revenue Minggu ke-{last_w}", F(wk_last))
with c2:
    sig = ctx["items"][(ctx["items"]["status"] == "Completed") &
                       (ctx["items"]["is_signature"] == 1)]["line_total_jpy"].sum()
    tot = ctx["items"][ctx["items"]["status"] == "Completed"]["line_total_jpy"].sum()
    st.metric("Kontribusi Menu Signature", f"{sig / tot * 100:.1f}%")
with c3:
    st.metric("Pelanggan di Luar Okayama City", f"{outside:.1f}%")
with c4:
    rating = ctx["fb"]["rating"].mean() if len(ctx["fb"]) else None
    st.metric("Avg Rating", f"{rating:.2f} / 5" if rating else "-",
              f"{len(ctx['fb']):,} ulasan".replace(",", "."), delta_color="off")

st.divider()
left, right = st.columns([3, 2])
with left:
    st.plotly_chart(line_weekly(ctx["co"]), use_container_width=True)
    st.plotly_chart(bar_top_menu(ctx["items"]), use_container_width=True)
with right:
    st.subheader("Insight otomatis")
    render_alerts(ctx["alerts"], kategori={"Revenue Decline Alert", "Revenue Trend Sehat"})
    st.plotly_chart(map_origins(ctx["co"], ctx["branches"], ctx["geo"]),
                    use_container_width=True)
    st.plotly_chart(bar_origin(ctx["co"]), use_container_width=True)
    st.plotly_chart(bar_rating(ctx["fb"]), use_container_width=True)

footer()

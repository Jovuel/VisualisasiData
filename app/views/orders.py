"""Halaman Orders: tabel transaksi terkini, distribusi nilai, persiapan, pembayaran."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd
import streamlit as st

from app.common import footer, get_context, render_alerts
from src import config
from src.charts import box_prep, hist_aov, bar_payment
from src.metrics import compute_kpis

st.title("Orders")
st.caption("Aliran transaksi, nilai pesanan, dan perilaku pembayaran per kanal")

ctx = get_context()
if ctx["empty"]:
    st.info("Tidak ada data untuk kombinasi filter ini.")
    footer()
    st.stop()

F = config.format_idr
k = compute_kpis(ctx["co"], ctx["items"], ctx["inv"])

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Total Orders", f"{k['orders']:,}".replace(",", "."))
with c2:
    st.metric("Average Order Value", F(k["aov"]))
with c3:
    st.metric("Avg Prep Time", f"{k['avg_prep']:.1f} menit")
with c4:
    st.metric("Delayed Orders", f"{k['delayed_pct']:.1f}%",
              f"{k['delayed_n']:,} pesanan".replace(",", "."),
              delta_color="inverse" if k["delayed_pct"] > 10 else "normal")

st.divider()
left, right = st.columns([3, 2])
with left:
    st.subheader("Pesanan terkini")
    show = ctx["co"].sort_values("order_ts", ascending=False).head(40).copy()
    show["waktu"] = show["order_ts"].dt.strftime("%d %b %H:%M")
    show["cabang"] = show["branch_id"].map(ctx["name_by_id"])
    show["total"] = show["total_jpy"].apply(F)
    tbl = show[["order_id", "waktu", "cabang", "channel", "party_size", "customer_city",
                "payment_method", "prep_target_min", "prep_actual_min", "total"]]
    tbl.columns = ["ID", "Waktu", "Cabang", "Kanal", "Orang", "Asal", "Pembayaran",
                   "Target (mnt)", "Aktual (mnt)", "Total"]
    st.dataframe(tbl, use_container_width=True, height=430, hide_index=True)
with right:
    st.subheader("Insight otomatis")
    render_alerts(ctx["alerts"], kategori={"Delayed Orders Alert", "Peak Congestion Alert"})
    st.plotly_chart(hist_aov(ctx["co"]), use_container_width=True)

left2, right2 = st.columns([2, 3])
with left2:
    st.plotly_chart(box_prep(ctx["co"]), use_container_width=True)
with right2:
    st.plotly_chart(bar_payment(ctx["co"]), use_container_width=True)

footer()

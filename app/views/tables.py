"""Halaman Meja & Reservasi: status meja, okupansi, dan daftar reservasi."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import numpy as np
import pandas as pd
import streamlit as st

from app.common import footer, get_context, render_alerts
from src import config
from src.charts import bar_occupancy
from src.metrics import compute_kpis, occupancy_by_branch

st.title("Meja & Reservasi")
st.caption("Okupansi meja, denah per zona, dan reservasi pada tanggal terakhir periode")

ctx = get_context()
if ctx["empty"]:
    st.info("Tidak ada data untuk kombinasi filter ini.")
    footer()
    st.stop()

k = compute_kpis(ctx["co"], ctx["items"], ctx["inv"])
occ = occupancy_by_branch(ctx["co"], ctx["tables"])
res = ctx["res"]
res_day = res[res["res_date"] == res["res_date"].max()]
no_show = (res["status"] == "No-show").mean() * 100

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Occupancy Rate", f"{k['occupancy']:.1f}%", "target 55%", delta_color="off")
with c2:
    st.metric("Meja Terisi (periode)", f"{ctx['co'].loc[ctx['co']['channel'] == 'Dine-in', 'table_id'].nunique()} / 33")
with c3:
    st.metric("Okupansi Tertinggi", f"{occ['occupancy_pct'].max():.1f}%",
              occ["branch_id"].loc[occ["occupancy_pct"].idxmax()], delta_color="off")
with c4:
    st.metric("No-show Reservasi", f"{no_show:.1f}%", f"{len(res):,} reservasi".replace(",", "."),
              delta_color="inverse" if no_show > 8 else "normal")

st.divider()
left, right = st.columns([2, 3])
with left:
    st.subheader("Status meja hari terakhir periode")
    used = set(ctx["co"].loc[(ctx["co"]["channel"] == "Dine-in") &
                             (ctx["co"]["order_date"] == ctx["co"]["order_date"].max()), "table_id"])
    t = ctx["tables"].copy()
    t["status"] = np.where(t["table_id"].isin(used), "Terpakai", "Kosong")
    t = t.sort_values(["branch_id", "table_code"])
    st.dataframe(t[["table_id", "table_code", "branch_id", "zone", "seats", "status"]],
                 use_container_width=True, height=420, hide_index=True)
with right:
    st.subheader(f"Reservasi {res_day['res_date'].iloc[0]}")
    rd = res_day.copy()
    rd["cabang"] = rd["branch_id"].map(ctx["name_by_id"])
    st.dataframe(rd[["reservation_id", "res_time", "cabang", "party_size", "status"]],
                 use_container_width=True, height=420, hide_index=True)

st.divider()
st.plotly_chart(bar_occupancy(ctx["co"], ctx["tables"]), use_container_width=True)
st.subheader("Insight otomatis")
render_alerts(ctx["alerts"], kategori=set())

footer()

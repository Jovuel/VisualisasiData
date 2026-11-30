"""Konteks bersama untuk seluruh halaman: sidebar brand, filter global, dan helper."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd
import streamlit as st

from src import config
from src.data_loader import city_coords, load_all
from src.metrics import compute_insights


def render_alerts(alerts, kategori=None):
    """Tampilkan daftar alert sebagai kartu insight bergaya brand."""
    if kategori:
        alerts = [a for a in alerts if a[1] in kategori]
    for level, title, detail, action in alerts:
        st.markdown(
            f'<div class="kaze-alert kaze-alert-{level}">'
            f'<div class="t">{title}</div>'
            f'<div class="d">{detail}</div>'
            f'<div class="a">Tindakan disarankan: {action}</div></div>',
            unsafe_allow_html=True)


def footer():
    st.markdown(
        f'<div class="kaze-foot">KAZE no NIWA, Okayama City, Jepang. '
        f'Data sintetis untuk proyek akademik Visualisasi Data (DIF61143). '
        f'Kurs tetap 1 JPY = Rp{str(config.FX_JPY_IDR).replace(".", ",")} '
        f'({config.FX_SOURCE}).</div>',
        unsafe_allow_html=True)


def page_header(title, subtitle):
    st.title(title)
    st.caption(subtitle)


import base64

def _logo_data_uri():
    path = os.path.join(ROOT, "assets", "logo_mark_forest.png")
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def get_context():
    """Sidebar, filter global, dan data yang sudah difilter."""
    if "ctx" not in st.session_state:
        pass
    data = load_all()
    branches, tables, menu = data["branches"], data["tables"], data["menu"]
    inv, co, items, fb = data["inventory"], data["co"], data["items"], data["fb"]
    res = data["reservations"]

    name_by_id = dict(zip(branches["branch_id"], branches["branch_name"]))
    id_by_name = {v: k for k, v in name_by_id.items()}

    st.sidebar.markdown(
        f'<div style="text-align:center; margin-bottom:4px;">'
        f'<img src="{_logo_data_uri()}" width="86"/>'
        f'</div>', unsafe_allow_html=True)
    st.sidebar.markdown(
        f'<div style="text-align:center;">'
        f'<div style="font-family:\'Noto Serif SC\',serif; font-size:1.15rem; font-weight:700;">'
        f'KAZE no NIWA</div>'
        f'<div style="font-size:0.72rem; letter-spacing:0.18em; margin-top:2px;">SEASONAL GARDEN DINING</div>'
        f'<div style="font-size:0.72rem; margin-top:6px;">Okayama City, Jepang</div></div>',
        unsafe_allow_html=True)
    st.sidebar.divider()
    st.sidebar.caption("Filter global")

    dmin, dmax = co["order_date"].min(), co["order_date"].max()
    date_range = st.sidebar.date_input(
        "Rentang tanggal", value=(dmin, dmax), min_value=dmin, max_value=dmax)
    branch_sel = st.sidebar.multiselect(
        "Cabang", list(name_by_id.values()), default=list(name_by_id.values()))
    cat_sel = st.sidebar.multiselect(
        "Kategori menu", sorted(menu["category"].unique()),
        default=sorted(menu["category"].unique()))
    chan_sel = st.sidebar.multiselect(
        "Kanal layanan", ["Dine-in", "Takeaway", "Delivery"],
        default=["Dine-in", "Takeaway", "Delivery"])
    st.sidebar.divider()
    st.sidebar.caption(f"Kurs tetap 1 JPY = Rp{str(config.FX_JPY_IDR).replace('.', ',')}")
    st.sidebar.caption(f"Periode data: {config.PERIOD_START} s.d. {config.PERIOD_END}")

    # normalisasi hasil filter
    if not isinstance(date_range, tuple) or len(date_range) < 2:
        date_range = (dmin, dmax)
    branch_ids = [id_by_name[n] for n in branch_sel]
    channels = chan_sel if chan_sel else ["Dine-in", "Takeaway", "Delivery"]

    co_f = co[(co["order_date"] >= pd.Timestamp(date_range[0]).date()) &
              (co["order_date"] <= pd.Timestamp(date_range[1]).date())]
    if branch_ids:
        co_f = co_f[co_f["branch_id"].isin(branch_ids)]
    co_f = co_f[co_f["channel"].isin(channels)]

    items_f = items[items["order_id"].isin(set(co_f["order_id"]))]
    items_f = items_f[items_f["category"].isin(cat_sel)] if cat_sel else items_f
    keep_orders = set(items_f["order_id"])
    co_items_f = co_f[co_f["order_id"].isin(keep_orders)]
    fb_f = fb[fb["order_id"].isin(set(co_f["order_id"]))]

    alerts = compute_insights(co_f, items_f, inv, menu)
    return {
        "data": data, "branches": branches, "tables": tables, "menu": menu,
        "inv": inv, "res": res, "co": co_f, "co_all": co_f, "co_item": co_items_f,
        "items": items_f, "fb": fb_f, "alerts": alerts, "name_by_id": name_by_id,
        "geo": city_coords(), "empty": len(co_f) == 0,
        "date_range": date_range, "branch_ids": branch_ids, "categories": cat_sel,
        "channels": channels,
    }

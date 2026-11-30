"""Pemuatan dataset bersih dengan cache Streamlit."""
import json
import os

import pandas as pd
import streamlit as st

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import config


@st.cache_data(ttl=0, show_spinner="Memuat data KAZE no NIWA...")
def load_all():
    p = lambda n: os.path.join(config.DATA_CLEAN, n)
    branches = pd.read_csv(p("branches.csv"))
    tables = pd.read_csv(p("tables.csv"))
    menu = pd.read_csv(p("menu_cost.csv"))
    inv = pd.read_csv(p("inventory.csv"))
    res = pd.read_csv(p("reservations.csv"))
    orders = pd.read_csv(p("orders.csv"))
    orders["order_ts"] = pd.to_datetime(orders["order_ts"])
    orders["order_date"] = orders["order_ts"].dt.date
    co = orders[orders["status"] == "Completed"].copy()

    items = pd.read_csv(p("order_items.csv"))
    items = items.merge(menu[["menu_id", "menu_name", "category", "price_jpy",
                              "food_cost_jpy", "prep_target_min", "is_signature",
                              "is_seasonal", "margin_ratio"]], on="menu_id", how="left")
    items = items.merge(orders[["order_id", "branch_id", "order_ts", "order_date",
                                "order_weekday", "order_hour", "channel", "status",
                                "customer_city"]], on="order_id", how="left")
    items["food_cost_line_jpy"] = items["qty"] * items["food_cost_jpy"]
    items["profit_line_jpy"] = items["line_total_jpy"] - items["food_cost_line_jpy"]

    fb = pd.read_csv(p("feedback.csv"))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "geo_reference.json")) as f:
        geo = json.load(f)
    return {
        "branches": branches, "tables": tables, "menu": menu, "inventory": inv,
        "reservations": res, "orders": orders, "co": co, "items": items, "fb": fb,
        "geo": geo,
    }


def city_coords():
    """Normalisasi kunci geografis agar cocok dengan nama kota di orders."""
    geo = load_all()["geo"]
    norm = {}
    for k, v in geo.items():
        if not v:
            continue
        nk = k.replace(", Japan", "").replace(", Okayama, Japan", "").replace(", Okayama", "")
        norm[nk] = v
    return norm

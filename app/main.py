"""Titik masuk dashboard KAZE no NIWA (Streamlit multipage).

Menjalankan: streamlit run app/main.py dari folder 03_SOURCE_CODE.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import streamlit as st

from src import config
from src.theme import CSS

st.set_page_config(
    page_title="KAZE no NIWA Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CSS, unsafe_allow_html=True)

pages = [
    st.Page("views/overview.py", title="Overview", url_path="overview", default=True),
    st.Page("views/orders.py", title="Orders", url_path="orders"),
    st.Page("views/tables.py", title="Meja & Reservasi", url_path="tables"),
    st.Page("views/kitchen.py", title="Kitchen", url_path="kitchen"),
    st.Page("views/inventory.py", title="Inventory", url_path="inventory"),
    st.Page("views/food_cost.py", title="Food Cost & Profit", url_path="food-cost"),
    st.Page("views/sales.py", title="Sales & Reports", url_path="sales"),
]
nav = st.navigation(pages)
nav.run()

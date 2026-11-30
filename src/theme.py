"""Antarmuka tematik KAZE no NIWA: CSS Streamlit dan template Plotly."""
import os

import plotly.graph_objects as go
import plotly.io as pio

from src import config

B = config.BRAND

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@600;700&family=Carlito:wght@400;700&display=swap');

.stApp {{
  background-color: {B['ivory']};
  color: {B['charcoal']};
  font-family: 'Carlito', 'Noto Sans SC', sans-serif;
}}
section[data-testid="stSidebar"] {{
  background-color: {B['forest']};
  min-width: 292px;
  overflow-x: hidden;
}}
section[data-testid="stSidebar"] * {{
  color: #E9EDE6 !important;
}}
section[data-testid="stSidebar"] [data-baseweb="tag"] {{
  background: rgba(255,255,255,0.14);
}}
section[data-testid="stSidebar"] [data-baseweb="tag"] svg {{
  fill: #E9EDE6 !important;
}}
div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
  font-family: 'Noto Serif SC', serif;
  color: {B['forest']};
  font-weight: 700;
  font-size: 1.32rem;
  white-space: normal !important;
  line-height: 1.25;
}}
div[data-testid="stMetricValue"] [class*="MarkdownEllipsis"] {{
  overflow: visible !important;
  -webkit-mask-image: none !important;
  mask-image: none !important;
  max-width: none !important;
  white-space: normal !important;
}}
section[data-testid="stSidebar"] .stSelectbox, section[data-testid="stSidebar"] .stMultiSelect,
section[data-testid="stSidebar"] .stDateInput {{
  background: rgba(255,255,255,0.06);
  border-radius: 8px;
}}
section[data-testid="stSidebar"] hr {{
  border-color: rgba(255,255,255,0.18) !important;
}}
h1, h2, h3 {{
  font-family: 'Noto Serif SC', serif !important;
  color: {B['forest']} !important;
  font-weight: 700 !important;
}}
div[data-testid="stMetric"] {{
  background: {B['paper']};
  border: 1px solid {B['line']};
  border-radius: 12px;
  padding: 14px 18px 10px 18px;
  box-shadow: 0 1px 2px rgba(43,43,40,0.05);
}}
div[data-testid="stMetric"] label {{
  color: {B['stone_text']} !important;
  font-size: 0.86rem !important;
}}
[data-testid="stDataFrame"] {{
  border: 1px solid {B['line']};
  border-radius: 12px;
  overflow: hidden;
}}
.stTabs [data-baseweb="tab-list"] {{ gap: 4px; }}
.stTabs [data-baseweb="tab"] {{
  background-color: transparent; border-radius: 8px 8px 0 0;
  color: {B['stone_text']};
}}
.stTabs [aria-selected="true"] {{ color: {B['forest']} !important; }}
.kaze-alert {{
  border-radius: 10px; padding: 12px 16px; margin-bottom: 8px;
  border-left: 5px solid; background: {B['paper']};
}}
.kaze-alert-danger  {{ border-color: {B['danger']}; }}
.kaze-alert-warning {{ border-color: {B['warning']}; }}
.kaze-alert-info    {{ border-color: {B['mist']}; }}
.kaze-alert-success {{ border-color: {B['success']}; }}
.kaze-alert .t {{ font-weight: 700; font-family: 'Noto Serif SC', serif; color: {B['forest']}; font-size: 0.95rem; }}
.kaze-alert .d {{ font-size: 0.88rem; color: {B['charcoal']}; margin-top: 2px; }}
.kaze-alert .a {{ font-size: 0.82rem; color: {B['stone_text']}; margin-top: 2px; }}
.kaze-foot {{
  color: {B['stone_text']}; font-size: 0.78rem; text-align: center;
  margin-top: 24px; border-top: 1px solid {B['line']}; padding-top: 10px;
}}
</style>
"""


def plotly_layout(fig, title=None, height=380, legend_h=True):
    """Terapkan gaya brand pada figur plotly."""
    fig.update_layout(
        title={"text": title, "font": {"family": "Noto Serif SC, serif", "size": 17,
                "color": B["forest"]}, "x": 0.01, "xanchor": "left"} if title else None,
        font={"family": "Carlito, sans-serif", "size": 13, "color": B["charcoal"]},
        paper_bgcolor=B["ivory"], plot_bgcolor=B["ivory"],
        height=height, margin={"l": 46, "r": 24, "t": 46, "b": 40},
        legend={"bgcolor": "rgba(0,0,0,0)", "orientation": "h", "y": -0.18} if legend_h else {},
        hoverlabel={"bgcolor": B["paper"], "font_size": 13,
                    "font_family": "Carlito", "bordercolor": B["line"]},
    )
    fig.update_xaxes(gridcolor=B["line"], linecolor=B["line"], zeroline=False)
    fig.update_yaxes(gridcolor=B["line"], linecolor=B["line"], zeroline=False)
    return fig


BRANCH_COLORS = {"BR-01": B["forest"], "BR-02": B["sage"], "BR-03": B["mist"]}
CAT_PALETTE = [B["forest"], B["sage"], B["mist"], B["stone_text"], B["beige"],
               B["mist_text"], "#A8B79A"]

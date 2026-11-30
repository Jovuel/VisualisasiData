"""Pembangun grafik Plotly bergaya brand KAZE no NIWA."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src import config
from src.theme import BRANCH_COLORS, CAT_PALETTE, plotly_layout

FX = config.FX_JPY_IDR
B = config.BRAND


def _rp(v):
    return "Rp" + f"{v:,.0f}".replace(",", ".")


def line_daily_revenue(co, name_map=None):
    d = co.groupby(["order_date", "branch_id"])["total_jpy"].sum().reset_index()
    d["revenue_idr"] = d["total_jpy"] * FX
    if name_map:
        d["branch_id"] = d["branch_id"].map(name_map)
    fig = px.line(d, x="order_date", y="revenue_idr", color="branch_id",
                  color_discrete_map=BRANCH_COLORS, markers=True)
    fig.update_traces(line=dict(width=2.2), marker=dict(size=6),
                      hovertemplate="%{fullData.name}<br>%{x|%d %b}<br>%{y:,.0f} IDR<extra></extra>")
    plotly_layout(fig, "Tren Pendapatan Harian per Cabang", 400)
    fig.update_yaxes(title="Pendapatan (IDR)", tickformat=",")
    fig.update_xaxes(title="Tanggal")
    return fig


def bar_top_menu(items, n=10):
    d = items[items["status"] == "Completed"].groupby("menu_name")["line_total_jpy"].sum()
    d = (d.sort_values(ascending=False).head(n) * FX).reset_index()
    fig = px.bar(d[::-1], x="line_total_jpy", y="menu_name", orientation="h",
                 color_discrete_sequence=[B["sage"]])
    fig.update_traces(hovertemplate="%{y}<br>%{x:,.0f} IDR<extra></extra>")
    plotly_layout(fig, "Sepuluh Menu dengan Pendapatan Terbesar", 420, legend_h=False)
    fig.update_xaxes(title="Pendapatan (IDR)", tickformat=",")
    fig.update_yaxes(title="")
    return fig


def hist_aov(co):
    aov = co.groupby("order_id")["total_jpy"].sum() * FX
    fig = px.histogram(x=aov, nbins=36, color_discrete_sequence=[B["sage"]])
    fig.update_traces(hovertemplate="Rentang %{x}<br>Jumlah %{y} pesanan<extra></extra>",
                      marker_line_color=B["ivory"], marker_line_width=0.6)
    plotly_layout(fig, "Distribusi Nilai Transaksi per Pesanan", 380, legend_h=False)
    fig.update_xaxes(title="Nilai transaksi (IDR)", tickformat=",")
    fig.update_yaxes(title="Jumlah pesanan")
    return fig


def hist_prep(co):
    fig = px.histogram(x=co["prep_actual_min"], nbins=32,
                       color_discrete_sequence=[B["mist"]])
    fig.update_traces(hovertemplate="%{x:.0f} menit<br>Jumlah %{y} pesanan<extra></extra>",
                      marker_line_color=B["ivory"], marker_line_width=0.6)
    plotly_layout(fig, "Distribusi Waktu Persiapan Aktual", 380, legend_h=False)
    fig.update_xaxes(title="Waktu persiapan (menit)")
    fig.update_yaxes(title="Jumlah pesanan")
    return fig


def box_prep(co):
    fig = px.box(co, x="channel", y="prep_actual_min", color="channel",
                 color_discrete_map={"Dine-in": B["forest"], "Takeaway": B["sage"],
                                     "Delivery": B["mist"]},
                 category_orders={"channel": ["Dine-in", "Takeaway", "Delivery"]},
                 points="outliers")
    fig.update_traces(hovertemplate="%{y:.1f} menit<extra></extra>")
    plotly_layout(fig, "Sebaran Waktu Persiapan per Kanal", 380, legend_h=False)
    fig.update_xaxes(title="")
    fig.update_yaxes(title="Menit")
    return fig


def scatter_margin(menu, items):
    rev = items[items["status"] == "Completed"].groupby("menu_id")["line_total_jpy"].sum()
    d = menu.copy()
    d["revenue_idr"] = d["menu_id"].map(rev).fillna(0) * FX
    d["margin_pct"] = d["margin_ratio"] * 100
    d["size"] = np.sqrt(d["revenue_idr"].clip(lower=0)) / 60 + 6
    d["warna"] = np.where(d["margin_pct"] < 25, B["danger"],
                          np.where(d["margin_pct"] < 30, B["warning"], B["sage"]))
    fig = px.scatter(d, x="margin_pct", y="price_jpy", size="size", color="warna",
                     color_discrete_map="identity", hover_name="menu_name",
                     hover_data={"category": True, "margin_pct": ":.1f", "size": False,
                                 "price_jpy": ":,.0f", "warna": False})
    fig.add_vline(x=25, line_dash="dash", line_color=B["danger"],
                  annotation_text="ambang 25%", annotation_position="top left")
    plotly_layout(fig, "Peta Margin dan Harga Menu", 420, legend_h=False)
    fig.update_xaxes(title="Margin kontribusi (%)", ticksuffix="%")
    fig.update_yaxes(title="Harga jual (JPY)", tickformat=",")
    return fig


def heatmap_hour(co):
    d = co.copy()
    d["h"] = pd.to_datetime(d["order_ts"]).dt.hour
    mat = d.pivot_table(index="h", columns="order_weekday", values="order_id", aggfunc="count")
    order_wd = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    mat = mat.reindex(columns=order_wd).fillna(0)
    wd_id = {w: ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"][i]
             for i, w in enumerate(order_wd)}
    fig = go.Figure(go.Heatmap(z=mat.T.values, x=mat.index, y=[wd_id[w] for w in mat.columns],
                               colorscale=[[0, B["ivory"]], [1, B["forest"]]],
                               hovertemplate="%{x}:00, %{y}<br>%{z} pesanan<extra></extra>",
                               colorbar=dict(title="Pesanan", thickness=12)))
    plotly_layout(fig, "Kepadatan Pesanan per Jam dan Hari", 400, legend_h=False)
    fig.update_xaxes(title="Jam (JST)", dtick=1)
    fig.update_yaxes(title="")
    return fig


def pareto(items):
    d = items[items["status"] == "Completed"].groupby("menu_name")["line_total_jpy"].sum()
    d = (d.sort_values(ascending=False) * FX).reset_index()
    d["cum_pct"] = d["line_total_jpy"].cumsum() / d["line_total_jpy"].sum() * 100
    fig = go.Figure()
    fig.add_bar(x=d["menu_name"], y=d["line_total_jpy"], marker_color=B["sage"],
                name="Pendapatan", hovertemplate="%{x}<br>%{y:,.0f} IDR<extra></extra>")
    fig.add_scatter(x=d["menu_name"], y=d["cum_pct"], mode="lines+markers",
                    line=dict(color=B["forest"], width=2), name="Kumulatif %",
                    yaxis="y2", hovertemplate="%{x}<br>%{y:.1f}%<extra></extra>")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 105],
                                  ticksuffix="%", title="Kumulatif"))
    plotly_layout(fig, "Pareto Kontribusi Pendapatan Menu", 430)
    fig.update_yaxes(title="Pendapatan (IDR)", tickformat=",")
    fig.update_xaxes(title="", tickangle=-45, tickfont=dict(size=9))
    return fig


def bar_delay(co, name_map=None):
    d = co.assign(late=co["prep_actual_min"] > co["prep_target_min"])
    d = d.groupby(["branch_id", "channel"])["late"].mean().reset_index()
    d["late_pct"] = d["late"] * 100
    if name_map:
        d["branch_id"] = d["branch_id"].map(name_map)
    fig = px.bar(d, x="branch_id", y="late_pct", color="channel", barmode="group",
                 color_discrete_map={"Dine-in": B["forest"], "Takeaway": B["sage"],
                                     "Delivery": B["mist"]})
    fig.add_hline(y=10, line_dash="dash", line_color=B["danger"],
                  annotation_text="target < 10%", annotation_position="top right")
    fig.update_traces(hovertemplate="%{x}, %{customdata[0]}<br>%{y:.1f}% terlambat<extra></extra>")
    plotly_layout(fig, "Tingkat Keterlambatan per Cabang dan Kanal", 400)
    fig.update_yaxes(title="Terlambat (%)", ticksuffix="%")
    fig.update_xaxes(title="")
    return fig


def bar_waste(inv):
    d = inv.assign(cv=inv["consumed_qty"] * inv["unit_cost_jpy"],
                   wv=inv["waste_qty"] * inv["unit_cost_jpy"]).groupby("category")[["cv", "wv"]].sum()
    d["pct"] = d["wv"] / d["cv"] * 100
    d = d.sort_values("pct", ascending=False).reset_index()
    d["warna"] = np.where(d["pct"] > 10, B["danger"], np.where(d["pct"] > 7, B["warning"], B["sage"]))
    fig = px.bar(d, x="category", y="pct", color="warna", color_discrete_map="identity")
    fig.add_hline(y=4, line_dash="dash", line_color=B["forest"],
                  annotation_text="target < 4%", annotation_position="top right")
    fig.update_traces(hovertemplate="%{x}<br>%{y:.1f}% dari konsumsi<extra></extra>")
    plotly_layout(fig, "Rasio Limbah Bahan per Kategori", 380, legend_h=False)
    fig.update_yaxes(title="Limbah / konsumsi", ticksuffix="%")
    fig.update_xaxes(title="")
    return fig


def bar_occupancy(co, tables, name_map=None):
    rows = []
    days = (pd.to_datetime(co["order_date"]).max() - pd.to_datetime(co["order_date"]).min()).days + 1
    for bid, g in co[co["channel"] == "Dine-in"].groupby("branch_id"):
        n_t = int(len(tables[tables["branch_id"] == bid]))
        oh = (g["prep_actual_min"] + config.DWELL_MIN).sum() / 60.0
        rows.append({"branch": bid, "occ": oh / (n_t * config.OPEN_HOURS * days) * 100})
    d = pd.DataFrame(rows)
    if name_map:
        d["branch"] = d["branch"].map(name_map)
    fig = px.bar(d, x="branch", y="occ", color="branch",
                 color_discrete_map=BRANCH_COLORS)
    fig.add_hline(y=55, line_dash="dash", line_color=B["danger"],
                  annotation_text="target 55%", annotation_position="top right")
    fig.update_traces(hovertemplate="%{x}<br>Okupansi %{y:.1f}%<extra></extra>", width=0.45)
    plotly_layout(fig, "Okupansi Meja per Cabang", 380, legend_h=False)
    fig.update_yaxes(title="Okupansi", ticksuffix="%")
    fig.update_xaxes(title="")
    return fig


def bar_channel_mix(co):
    d = co.groupby("channel")["order_id"].count().reset_index(name="orders")
    fig = px.bar(d, x="channel", y="orders", color="channel",
                 color_discrete_map={"Dine-in": B["forest"], "Takeaway": B["sage"],
                                     "Delivery": B["mist"]})
    fig.update_traces(hovertemplate="%{x}<br>%{y:,} pesanan<extra></extra>", width=0.45)
    plotly_layout(fig, "Komposisi Kanal Layanan", 360, legend_h=False)
    fig.update_yaxes(title="Pesanan")
    fig.update_xaxes(title="")
    return fig


def bar_category(items):
    d = items[items["status"] == "Completed"].groupby("category")["line_total_jpy"].sum()
    d = (d.sort_values(ascending=False) * FX).reset_index()
    fig = px.bar(d, x="line_total_jpy", y="category", orientation="h",
                 color_discrete_sequence=[B["forest"]])
    fig.update_traces(hovertemplate="%{y}<br>%{x:,.0f} IDR<extra></extra>")
    plotly_layout(fig, "Pendapatan per Kategori Menu", 380, legend_h=False)
    fig.update_xaxes(title="Pendapatan (IDR)", tickformat=",")
    fig.update_yaxes(title="")
    return fig


def bar_payment(co):
    d = co["payment_method"].value_counts().reset_index(name="orders").rename(columns={"index": "method"})
    d.columns = ["method", "orders"]
    fig = px.bar(d, x="method", y="orders", color_discrete_sequence=[B["mist"]])
    fig.update_traces(hovertemplate="%{x}<br>%{y:,} pesanan<extra></extra>", width=0.5)
    plotly_layout(fig, "Metode Pembayaran", 360, legend_h=False)
    fig.update_yaxes(title="Pesanan")
    fig.update_xaxes(title="")
    return fig


def bar_rating(fb):
    d = fb["rating"].value_counts().sort_index().reset_index()
    d.columns = ["rating", "n"]
    fig = px.bar(d, x="rating", y="n", color_discrete_sequence=[B["sage"]])
    fig.update_traces(hovertemplate="Rating %{x}<br>%{y:,} ulasan<extra></extra>")
    plotly_layout(fig, "Distribusi Rating Ulasan", 360, legend_h=False)
    fig.update_xaxes(title="Rating", dtick=1)
    fig.update_yaxes(title="Jumlah ulasan")
    return fig


def line_weekly(co, name_map=None):
    d = co.copy()
    d["week"] = ((pd.to_datetime(d["order_date"]) - pd.Timestamp(config.PERIOD_START)).dt.days // 7 + 1)
    d = d.groupby(["week", "branch_id"])["total_jpy"].sum().reset_index()
    d["rev"] = d["total_jpy"] * FX
    if name_map:
        d["branch_id"] = d["branch_id"].map(name_map)
    fig = px.line(d, x="week", y="rev", color="branch_id", color_discrete_map=BRANCH_COLORS,
                  markers=True)
    fig.update_traces(hovertemplate="Minggu %{x}<br>%{y:,.0f} IDR<extra></extra>")
    plotly_layout(fig, "Pendapatan Mingguan per Cabang", 400)
    fig.update_yaxes(title="Pendapatan (IDR)", tickformat=",")
    fig.update_xaxes(title="Minggu ke-", dtick=1)
    return fig


def bar_stock(inv, top=14):
    d = inv.copy()
    d["status"] = np.where(d["stock_qty"] < d["reorder_level"], "Kritis", "Aman")
    d = d.sort_values("ratio", key=lambda s: False, axis=0) if False else d
    d["r"] = d["stock_qty"] / d["reorder_level"].clip(lower=0.01)
    d = d.nsmallest(top, "r")
    fig = px.bar(d, x="r", y="item_name", orientation="h", color="status",
                 color_discrete_map={"Kritis": B["danger"], "Aman": B["sage"]})
    fig.add_vline(x=1, line_dash="dash", line_color=B["forest"],
                  annotation_text="titik pesan ulang", annotation_position="top")
    fig.update_traces(hovertemplate="%{y}<br>stok %{customdata[0]:.1f} %{customdata[1]} / reorder %{customdata[2]:.1f}<extra></extra>",
                      customdata=d[["stock_qty", "unit", "reorder_level"]].values)
    plotly_layout(fig, "Stok Berbanding Titik Pesan Ulang (14 terendah)", 430, legend_h=False)
    fig.update_xaxes(title="Stok / reorder level")
    fig.update_yaxes(title="")
    return fig


def map_origins(co, branches, geo_norm):
    orig = co["customer_city"].value_counts().reset_index()
    orig.columns = ["city", "orders"]
    rows = []
    for _, r in orig.iterrows():
        g = geo_norm.get(r["city"])
        if not g:
            for k, v in geo_norm.items():
                if k.startswith(r["city"]) or r["city"].startswith(k):
                    g = v
                    break
        if g:
            rows.append({"city": r["city"], "orders": int(r["orders"]),
                         "lat": g["lat"], "lon": g["lon"]})
    odf = pd.DataFrame(rows)
    fig = px.scatter_map(odf, lat="lat", lon="lon", size="orders", size_max=24,
                         color_discrete_sequence=[B["mist"]], hover_name="city",
                         zoom=7.4, center={"lat": 34.72, "lon": 133.85}, height=430)
    fig.add_trace(px.scatter_map(branches, lat="latitude", lon="longitude",
                                 size="seats", size_max=30,
                                 color_discrete_sequence=[B["forest"]],
                                 hover_name="branch_name",
                                 hover_data={"seats": True}).data[0])
    fig.update_traces(selector=1, marker=dict(symbol="triangle-up", size=24))
    fig.update_layout(map_style="open-street-map",
                      map_center={"lat": 34.72, "lon": 133.85}, map_zoom=7.4,
                      margin={"l": 10, "r": 10, "t": 46, "b": 10})
    plotly_layout(fig, "Asal Pelanggan dan Lokasi Cabang", 430, legend_h=False)
    return fig


def bar_origin(co, top=10):
    d = co["customer_city"].value_counts().head(top).reset_index()
    d.columns = ["kota", "orders"]
    fig = px.bar(d[::-1], x="orders", y="kota", orientation="h",
                 color_discrete_sequence=[B["mist"]])
    fig.update_traces(hovertemplate="%{y}<br>%{x:,} pesanan<extra></extra>")
    plotly_layout(fig, f"Sepuluh Asal Pelanggan Teratas", 400, legend_h=False)
    fig.update_xaxes(title="Pesanan")
    fig.update_yaxes(title="")
    return fig


def empty_note(fig, msg):
    fig.add_annotation(text=msg, xref="paper", yref="paper", x=0.5, y=0.5,
                       showarrow=False, font=dict(size=14, color=config.BRAND["stone_text"]))
    return fig

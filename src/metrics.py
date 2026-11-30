"""Metrik, KPI, dan mesin insight otomatis KAZE no NIWA.

Semua rumus konsisten dengan Bab IV.5 laporan dan diverifikasi Bab VII.2.
"""
import numpy as np
import pandas as pd

from src import config


def apply_filters(co, date_range, branch_ids, categories, channels):
    """Terapkan empat filter global. date_range = (awal, akhir) sebagai date."""
    d = co
    if date_range is not None:
        d = d[(d["order_date"] >= date_range[0]) & (d["order_date"] <= date_range[1])]
    if branch_ids:
        d = d[d["branch_id"].isin(branch_ids)]
    if channels:
        d = d[d["channel"].isin(channels)]
    return d


def apply_category(items, categories):
    if categories:
        return items[items["category"].isin(categories)]
    return items


def compute_kpis(co, items, inventory=None):
    """Hitung KPI inti dari pesanan selesai yang sudah terfilter."""
    n = len(co)
    if n == 0:
        return None
    rev = float(co["total_jpy"].sum()) * config.FX_JPY_IDR
    it = items[items["status"] == "Completed"]
    cost = float(it["food_cost_line_jpy"].sum()) * config.FX_JPY_IDR
    delayed = int((co["prep_actual_min"] > co["prep_target_min"]).sum())
    occ_hours = float(co.loc[co["channel"] == "Dine-in", "prep_actual_min"].add(config.DWELL_MIN).sum() / 60.0)
    avail = 33 * config.OPEN_HOURS * ((co["order_date"].max() - co["order_date"].min()).days + 1)
    kpi = {
        "revenue": rev,
        "orders": n,
        "aov": rev / n,
        "avg_prep": float(co["prep_actual_min"].mean()),
        "delayed_pct": delayed / n * 100,
        "delayed_n": delayed,
        "profit_margin": (rev - cost) / rev * 100 if rev else 0.0,
        "food_cost": cost,
        "occupancy": occ_hours / avail * 100 if avail else 0.0,
        "waste_pct": (float(inventory["waste_cost_jpy"].sum()) / float(it["food_cost_line_jpy"].sum()) * 100) if inventory is not None and it["food_cost_line_jpy"].sum() else None,
    }
    return kpi


def weekly_revenue(co, branch_col="branch_id"):
    d = co.copy()
    d["week"] = ((pd.to_datetime(d["order_date"]) - pd.Timestamp(config.PERIOD_START)).dt.days // 7 + 1)
    return d.groupby(["week", branch_col])["total_jpy"].sum().reset_index()


def compute_insights(co, items, inventory, menu, branches_map=None):
    """Mesin insight otomatis berbasis aturan bisnis Bab I.7.

    Mengembalikan daftar alert: (level, judul, detail, tindakan).
    Level: danger, warning, info, success.
    """
    alerts = []
    n = len(co)
    if n == 0:
        return alerts
    it = items[items["status"] == "Completed"]

    # 1. Low Margin Alert: menu dengan margin di bawah 25%
    low = menu[menu["margin_ratio"] < config.MARGIN_MIN]
    if len(low):
        names = ", ".join(f"{r.menu_name} ({r.margin_ratio*100:.1f}%)" for r in low.itertuples())
        alerts.append(("warning", "Low Margin Alert",
                       f"{len(low)} menu berada di bawah ambang margin 25%: {names}",
                       "Tinjau porsi biaya bahan atau harga jual menu terkait, atau posisikan sebagai item promo yang dibatasi"))

    # 2. Critical Inventory Alert: stok di bawah titik pesan ulang
    crit = inventory[inventory["is_critical"]]
    if len(crit):
        names = ", ".join(crit["item_name"].head(4).tolist())
        more = f" dan {len(crit)-4} item lain" if len(crit) > 4 else ""
        alerts.append(("danger", "Critical Inventory Alert",
                       f"{len(crit)} bahan di bawah titik pesan ulang: {names}{more}",
                       "Ajukan pesanan ulang ke pemasok hari ini, prioritaskan bahan menu signature"))

    # 3. Delayed Orders Alert: keterlambatan di atas target 10%
    delayed_pct = float((co["prep_actual_min"] > co["prep_target_min"]).mean() * 100)
    if delayed_pct > config.DELAY_TARGET * 100:
        worst = co.assign(late=co["prep_actual_min"] > co["prep_target_min"]).groupby("channel")["late"].mean()
        worst_ch = worst.idxmax()
        alerts.append(("danger", "Delayed Orders Alert",
                       f"{delayed_pct:.1f}% pesanan terlambat, di atas target 10%; kanal terburuk {worst_ch} ({worst.max()*100:.1f}%)",
                       "Tambah staf dapur pada jam puncak atau sederhanakan alur masakan menu terlambat"))

    # 4. Revenue Decline Alert: pendapatan mingguan per cabang turun > 10%
    wk = weekly_revenue(co)
    weeks = sorted(wk["week"].unique())
    if len(weeks) >= 2:
        last_w, prev_w = weeks[-1], weeks[-2]
        # penjaga minggu parsial: bandingkan hanya bila kedua minggu terpantau hampir penuh
        days_last = co[(pd.to_datetime(co["order_date"]) - pd.Timestamp(config.PERIOD_START)).dt.days // 7 + 1 == last_w]["order_date"].nunique()
        days_prev = co[(pd.to_datetime(co["order_date"]) - pd.Timestamp(config.PERIOD_START)).dt.days // 7 + 1 == prev_w]["order_date"].nunique()
        if days_last >= 5 and days_prev >= 5:
            bcol = branch_col_name(wk)
            cur = wk[wk["week"] == last_w].set_index(bcol)["total_jpy"]
            prev = wk[wk["week"] == prev_w].set_index(bcol)["total_jpy"]
            change = ((cur - prev) / prev * 100).dropna()
            if len(change) == 0:
                pass
            elif change.min() < config.REV_DECLINE_PCT:
                bid = str(change.idxmin())
                nm = (branches_map or {}).get(bid, bid)
                alerts.append(("danger", "Revenue Decline Alert",
                               f"Pendapatan {nm} pada minggu ke-{last_w} turun {abs(change.min()):.1f}% dibanding minggu ke-{prev_w}",
                               "Periksa faktor lokal cabang terkait (staf, parkir, kompetitor) dan jalankan aksi kunjungan"))
            else:
                alerts.append(("success", "Revenue Trend Sehat",
                               f"Pendapatan mingguan seluruh cabang berubah paling jauh {change.max():+.1f}%, dalam batas wajar",
                               "Pertahankan strategi menu dan promosi yang berjalan"))

    # 5. Peak Congestion Alert: keterlambatan pada jam puncak
    t = pd.to_datetime(co["order_ts"])
    frac = t.dt.hour + t.dt.minute / 60.0
    peak_mask = ((frac >= 12) & (frac < 13.5)) | ((frac >= 18) & (frac < 20.5))
    if peak_mask.sum() > 0:
        peak_delay = float((co.loc[peak_mask, "prep_actual_min"] > co.loc[peak_mask, "prep_target_min"]).mean() * 100)
        if peak_delay > config.PEAK_DELAY_ALERT:
            alerts.append(("warning", "Peak Congestion Alert",
                           f"Keterlambatan pada jam puncak {peak_delay:.1f}%",
                           "Siapkan mise en place lebih awal dan batasi jumlah item kompleks yang masuk bersamaan"))

    # 6. Food Waste Alert: limbah di atas target 4%
    if inventory is not None and it["food_cost_line_jpy"].sum() > 0:
        waste_pct = float(inventory["waste_cost_jpy"].sum() / it["food_cost_line_jpy"].sum() * 100)
        if waste_pct > config.WASTE_TARGET * 100:
            wc = inventory.assign(cv=inventory["consumed_qty"] * inventory["unit_cost_jpy"],
                                  wv=inventory["waste_qty"] * inventory["unit_cost_jpy"])
            worst_cat = (wc.groupby("category")[["cv", "wv"]].sum()
                         .assign(pct=lambda d: d["wv"] / d["cv"] * 100)["pct"].idxmax())
            alerts.append(("warning", "Food Waste Alert",
                           f"Limbah bahan {waste_pct:.1f}% dari nilai konsumsi, target 4%; kategori tertinggi {worst_cat}",
                           "Pangkas ukuran pesanan bahan segar dan terapkan porsi prabagi pada kategori tersebut"))

    return alerts


def branch_col_name(wk):
    return "branch_id" if "branch_id" in wk.columns else wk.columns[1]


def occupancy_by_branch(co, tables):
    rows = []
    for bid, g in co[co["channel"] == "Dine-in"].groupby("branch_id"):
        n_t = int(len(tables[tables["branch_id"] == bid]))
        days = (pd.to_datetime(g["order_date"]).max() - pd.to_datetime(g["order_date"]).min()).days + 1
        oh = (g["prep_actual_min"] + config.DWELL_MIN).sum() / 60.0
        rows.append({"branch_id": bid, "occupancy_pct": oh / (n_t * config.OPEN_HOURS * days) * 100,
                     "tables": n_t})
    return pd.DataFrame(rows)

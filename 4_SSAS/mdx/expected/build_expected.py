"""B1c: reference answers for the 10 questions, computed with pandas straight from the raw CSV files.

The script rebuilds Fact_Session exactly as specified in `3_SSIS/sql/00_design.md` (1 row = 1 session),
reconciles it with the figures in AGENTS.md section 4, then writes each question's answer to `Qxx_*.csv` in this folder.
The SSAS cube, MDX, Excel and Power BI must all return these numbers.

Run (from the repo root or anywhere):
    python 4_SSAS/mdx/expected/build_expected.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / "2_Dataset"
OUT = HERE

PRODUCT_PAGES = {"/the-original-mr-fuzzy", "/the-forever-love-bear",
                 "/the-birthday-sugar-panda", "/the-hudson-river-mini-bear"}
SHORT_NAME = {0: "No Order", 1: "Mr. Fuzzy", 2: "Love Bear", 3: "Sugar Panda", 4: "Mini Bear"}


# --------------------------------------------------------------------------- build the fact table
def build_fact() -> pd.DataFrame:
    s = pd.read_csv(DATA / "website_sessions.csv", keep_default_na=False, parse_dates=["created_at"])
    pv = pd.read_csv(DATA / "website_pageviews.csv", usecols=["website_pageview_id", "website_session_id", "pageview_url"])
    o = pd.read_csv(DATA / "orders.csv")
    oi = pd.read_csv(DATA / "order_items.csv")
    rf = pd.read_csv(DATA / "order_item_refunds.csv")

    # stg_session_pv
    pv = pv.sort_values("website_pageview_id")
    url = pv.pageview_url
    pv = pv.assign(products=(url == "/products").astype(int),
                   product_page=url.isin(PRODUCT_PAGES).astype(int),
                   cart=(url == "/cart").astype(int),
                   shipping=(url == "/shipping").astype(int),
                   billing=url.isin(["/billing", "/billing-2"]).astype(int))
    g = pv.groupby("website_session_id")
    spv = pd.DataFrame({
        "PageviewCount": g.size(),
        "LandingUrl": g.pageview_url.first(),
        "ReachedProducts": g.products.max(),
        "ReachedProductPage": g.product_page.max(),
        "ReachedCart": g.cart.max(),
        "ReachedShipping": g.shipping.max(),
        "ReachedBilling": g.billing.max(),
    })
    spv["IsBounce"] = (spv.PageviewCount == 1).astype(int)

    # stg_session_clean: channel rules (D5)
    src, ref = s.utm_source, s.http_referer
    paid = src.isin(["gsearch", "bsearch"])
    social = src.eq("socialbook")
    organic = src.eq("NULL") & ref.ne("NULL")
    s["ChannelGroup"] = np.select([paid, social, organic], ["Paid Search", "Paid Social", "Organic Search"], "Direct Type-in")
    ref_name = ref.str.extract(r"www\.(\w+)\.com", expand=False)
    s["Source"] = np.select([paid | social, organic], [src, ref_name], "direct")
    s["Campaign"] = np.select([paid | social, organic], [s.utm_campaign, "organic"], "direct")
    s["AdContent"] = np.where(paid | social, s.utm_content, "none")
    s["Device"] = s.device_type
    s["VisitorType"] = np.where(s.is_repeat_session == 1, "Repeat", "New")
    d = s.created_at.dt
    s["Date"] = s.created_at.dt.normalize()
    s["Year"] = d.year
    s["Quarter"] = d.year.astype(str) + "-Q" + d.quarter.astype(str)
    s["Month"] = d.strftime("%Y-%m")
    s["WeekStart"] = s.Date - pd.to_timedelta(d.dayofweek, unit="D")

    f = s[["website_session_id", "user_id", "Date", "Year", "Quarter", "Month", "WeekStart",
           "ChannelGroup", "Source", "Campaign", "AdContent", "Device", "VisitorType"]] \
        .rename(columns={"website_session_id": "SessionID", "user_id": "UserID"})
    f = f.merge(spv, left_on="SessionID", right_index=True, how="left", validate="1:1")
    f["SessionCount"] = 1

    # orders, items and refunds rolled up to session level
    sec = oi[oi.is_primary_item == 0].set_index("order_id")
    pri = oi[oi.is_primary_item == 1].set_index("order_id")
    rf2 = rf.merge(oi[["order_item_id", "is_primary_item"]], on="order_item_id")
    rg = rf2.groupby("order_id")
    ordr = o.set_index("order_id").assign(
        PrimaryRevenue=pri.price_usd,
        CrossSellRevenue=sec.price_usd,
        CrossSellProductKey=sec.product_id,
        RefundItems=rg.size(),
        PrimaryRefundItems=rg.is_primary_item.sum(),
        RefundAmount=rg.refund_amount_usd.sum(),
    ).fillna({"CrossSellRevenue": 0, "CrossSellProductKey": 0, "RefundItems": 0,
              "PrimaryRefundItems": 0, "RefundAmount": 0})
    ordr["CrossSellRefundItems"] = ordr.RefundItems - ordr.PrimaryRefundItems
    ordr = ordr.rename(columns={"price_usd": "Revenue", "cogs_usd": "COGS",
                                "items_purchased": "ItemsPurchased", "primary_product_id": "PrimaryProductKey"})
    ordr["IsOrder"] = 1
    cols = ["IsOrder", "ItemsPurchased", "Revenue", "COGS", "PrimaryRevenue", "CrossSellRevenue",
            "RefundItems", "PrimaryRefundItems", "CrossSellRefundItems", "RefundAmount",
            "PrimaryProductKey", "CrossSellProductKey"]
    f = f.merge(ordr.set_index("website_session_id")[cols], left_on="SessionID", right_index=True,
                how="left", validate="1:1")
    f[cols] = f[cols].fillna(0)
    for c in ["IsOrder", "ItemsPurchased", "RefundItems", "PrimaryRefundItems", "CrossSellRefundItems",
              "PrimaryProductKey", "CrossSellProductKey"]:
        f[c] = f[c].astype(int)
    f["OrderMixKey"] = f.PrimaryProductKey * 10 + f.CrossSellProductKey
    f["PrimaryProduct"] = f.PrimaryProductKey.map(SHORT_NAME)
    f["CrossSellProduct"] = np.where(f.IsOrder == 0, "No Order",
                                     np.where(f.CrossSellProductKey == 0, "None",
                                              f.CrossSellProductKey.map(SHORT_NAME)))
    return f


# --------------------------------------------------------------------------- measures
SUMS = ["SessionCount", "PageviewCount", "IsBounce", "ReachedProducts", "ReachedProductPage", "ReachedCart",
        "ReachedShipping", "ReachedBilling", "IsOrder", "ItemsPurchased", "Revenue", "COGS",
        "PrimaryRevenue", "CrossSellRevenue", "RefundItems", "PrimaryRefundItems", "CrossSellRefundItems",
        "RefundAmount"]


def div(a, b):
    return a / b.where(b != 0)


def agg(f: pd.DataFrame, by) -> pd.DataFrame:
    """Sum the base measures, then compute the calculated measures as total/total (D6)."""
    t = f.groupby(by, observed=True)[SUMS].sum() if by else f[SUMS].sum().to_frame().T
    t["ConversionRate"] = div(t.IsOrder, t.SessionCount)
    t["BounceRate"] = div(t.IsBounce, t.SessionCount)
    t["RevenuePerSession"] = div(t.Revenue, t.SessionCount)
    t["AOV"] = div(t.Revenue, t.IsOrder)
    t["GrossProfit"] = t.Revenue - t.COGS
    t["GrossMarginPct"] = div(t.GrossProfit, t.Revenue)
    t["CrossSellRate"] = div(t.ItemsPurchased - t.IsOrder, t.IsOrder)
    t["RefundRate"] = div(t.RefundItems, t.ItemsPurchased)
    t["PrimaryRefundRate"] = div(t.PrimaryRefundItems, t.IsOrder)
    return t


def save(df: pd.DataFrame, name: str, cols=None):
    out = df if cols is None else df[cols]
    out.round(4).to_csv(OUT / f"{name}.csv", encoding="utf-8-sig")
    return out


# --------------------------------------------------------------------------- reconciliation
def reconcile(f: pd.DataFrame):
    expected = {
        "Sessions": (f.SessionCount.sum(), 472871),
        "Pageviews": (f.PageviewCount.sum(), 1188124),
        "Bounce sessions": (f.IsBounce.sum(), 211640),
        "Orders": (f.IsOrder.sum(), 32313),
        "Items": (f.ItemsPurchased.sum(), 40025),
        "Revenue": (round(f.Revenue.sum(), 2), 1938509.75),
        "COGS": (round(f.COGS.sum(), 2), 722370.25),
        "Refund items": (f.RefundItems.sum(), 1731),
        "Refund amount": (round(f.RefundAmount.sum(), 2), 85338.69),
        "Days": (f.Date.nunique(), 1096),
        "ChannelGroup": (f.ChannelGroup.nunique(), 4),
        "Source (group, name)": (f[["ChannelGroup", "Source"]].drop_duplicates().shape[0], 6),
        "Campaign (channel_code)": (f[["ChannelGroup", "Source", "Campaign"]].drop_duplicates().shape[0], 9),
        "OrderMix (incl. 0)": (f.OrderMixKey.nunique(), 17),
        "Conversion % (2 decimals)": (round(100 * f.IsOrder.sum() / len(f), 2), 6.83),
    }
    rows = [{"Metric": k, "Computed": v[0], "Expected": v[1], "Result": "PASS" if abs(v[0] - v[1]) < 0.006 else "FAIL"}
            for k, v in expected.items()]
    r = pd.DataFrame(rows)
    r.to_csv(OUT / "00_reconcile.csv", index=False, encoding="utf-8-sig")
    print(r.to_string(index=False))
    assert (r["Result"] == "PASS").all(), "Some metric FAILED"


# --------------------------------------------------------------------------- the 10 questions
def questions(f: pd.DataFrame):
    base = ["SessionCount", "IsOrder", "ConversionRate", "Revenue"]

    # Q1: growth by Year → Quarter → Month
    y = agg(f, "Year")
    y["RevenueYoY"] = y.Revenue.pct_change()
    save(y, "Q01_year", base + ["RevenueYoY"])
    q = agg(f, "Quarter")
    q["RevenueYoY"] = q.Revenue / q.Revenue.shift(4) - 1  # same quarter last year (PARALLELPERIOD)
    save(q, "Q01_quarter", base + ["RevenueYoY"])
    m = agg(f, "Month")
    m["RevenueYoY"] = m.Revenue / m.Revenue.shift(12) - 1
    save(m, "Q01_month", base + ["RevenueYoY"])

    # Q2: channel at 3 levels (one file per level, like a drill-down)
    cols2 = ["SessionCount", "IsOrder", "ConversionRate", "RevenuePerSession", "BounceRate", "Revenue"]
    save(agg(f, "ChannelGroup"), "Q02_channel_group", cols2)
    save(agg(f, ["ChannelGroup", "Source"]), "Q02_source", cols2)
    save(agg(f, ["ChannelGroup", "Source", "Campaign"]).sort_values("ConversionRate", ascending=False),
         "Q02_campaign", cols2)

    # Q3: gsearch nonbrand, Device × Quarter
    gn = f[(f.ChannelGroup == "Paid Search") & (f.Source == "gsearch") & (f.Campaign == "nonbrand")]
    t3 = agg(gn, ["Quarter", "Device"])[["SessionCount", "IsOrder", "ConversionRate"]]
    save(t3.unstack("Device"), "Q03_gsearch_nonbrand_device_quarter")

    # Q4: landing pages compared within the same channel (gsearch nonbrand), device and quarter
    cols4 = ["SessionCount", "BounceRate", "ConversionRate"]
    save(agg(f, ["LandingUrl", "Device"]), "Q04_landing_device_all", cols4)
    t4 = agg(gn, ["Quarter", "Device", "LandingUrl"])
    save(t4, "Q04_gsearch_nonbrand_quarter_device_landing", cols4)

    # Q5: funnel by device
    t5 = agg(f, "Device")
    t5["Step_Products"] = t5.ReachedProducts / t5.SessionCount
    t5["Step_ProductPage"] = t5.ReachedProductPage / t5.ReachedProducts
    t5["Step_Cart"] = t5.ReachedCart / t5.ReachedProductPage
    t5["Step_Shipping"] = t5.ReachedShipping / t5.ReachedCart
    t5["Step_Billing"] = t5.ReachedBilling / t5.ReachedShipping
    t5["Step_Order"] = t5.IsOrder / t5.ReachedBilling
    # cumulative rate against sessions (the funnel line in Power BI)
    for c in ["ReachedProducts", "ReachedProductPage", "ReachedCart", "ReachedShipping", "ReachedBilling", "IsOrder"]:
        t5[f"Cum_{c}"] = t5[c] / t5.SessionCount
    save(t5, "Q05_funnel_device", ["SessionCount", "ReachedProducts", "ReachedProductPage", "ReachedCart",
                                   "ReachedShipping", "ReachedBilling", "IsOrder"]
         + [c for c in t5.columns if c.startswith(("Step_", "Cum_"))])

    # Q6: primary product (Order Mix branch) × Year
    od = f[f.IsOrder == 1]
    cols6 = ["IsOrder", "Revenue", "GrossProfit", "GrossMarginPct"]
    t6 = agg(od, "PrimaryProduct")
    t6["RevenueShare"] = t6.Revenue / t6.Revenue.sum()
    save(t6.sort_values("Revenue", ascending=False), "Q06_primary_product_total", cols6 + ["RevenueShare"])
    save(agg(od, ["Year", "PrimaryProduct"]), "Q06_primary_product_year", cols6)

    # Q7: primary item refund rate by quarter
    t7 = agg(od, ["PrimaryProduct", "Quarter"])[["IsOrder", "PrimaryRefundItems", "PrimaryRefundRate"]]
    save(t7, "Q07_primary_refund_quarter")
    save(t7[t7.PrimaryRefundRate > 0.08], "Q07_quarters_over_8pct")

    # Q8: returning visitors × channel group
    t8 = agg(f, ["VisitorType", "ChannelGroup"])
    t8["ShareWithinVisitorType"] = t8.SessionCount / t8.groupby(level=0).SessionCount.transform("sum")
    save(t8, "Q08_visitor_channel", ["SessionCount", "ShareWithinVisitorType", "IsOrder", "ConversionRate"])
    save(agg(f, "VisitorType"), "Q08_visitor_total", ["SessionCount", "IsOrder", "ConversionRate", "RevenuePerSession"])

    # Q9: session share by channel group × quarter
    t9 = f.pivot_table(index="Quarter", columns="ChannelGroup", values="SessionCount", aggfunc="sum", fill_value=0)
    share = t9.div(t9.sum(axis=1), axis=0)
    share["Free (Organic + Direct)"] = share["Organic Search"] + share["Direct Type-in"]
    save(share, "Q09_channel_share_quarter")
    save(t9, "Q09_channel_sessions_quarter")

    # Q10: cross-sell
    save(agg(od, "Quarter"), "Q10_crosssell_quarter", ["IsOrder", "ItemsPurchased", "CrossSellRate", "AOV"])
    mtx = od.pivot_table(index="PrimaryProduct", columns="CrossSellProduct", values="IsOrder",
                         aggfunc="sum", fill_value=0, margins=True, margins_name="Total")
    save(mtx, "Q10_primary_x_crosssell_orders")
    # extra detail for the Mini Bear pitfall: items sold by role
    oi = pd.read_csv(DATA / "order_items.csv")
    roles = oi.groupby(["product_id", "is_primary_item"]).size().unstack(fill_value=0) \
        .rename(index=SHORT_NAME, columns={0: "CrossSellItems", 1: "PrimaryItems"})
    save(roles, "Q10_items_by_role")


if __name__ == "__main__":
    fact = build_fact()
    reconcile(fact)
    questions(fact)
    print("Wrote", len(list(OUT.glob("Q*.csv"))), "answer files to", OUT)

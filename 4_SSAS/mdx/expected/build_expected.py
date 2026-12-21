"""B1c: reference answers for the 10 questions, computed with pandas straight from the dataset
`FuzzyFactory_Clean.csv` (1 row = 1 session), without going through SSIS or SSAS.

The script reconciles the dataset with the figures in AGENTS.md section 4, then writes each question's answer to `Qxx_*.csv` in this folder.
The SSAS cube, MDX, Excel and Power BI must all return these numbers.

Run (from the repo root or anywhere):
    python 4_SSAS/mdx/expected/build_expected.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / "3_SSIS" / "prep" / "output" / "FuzzyFactory_Clean.csv"
OUT = HERE

PRODUCT_PAGES = {"/the-original-mr-fuzzy", "/the-forever-love-bear",
                 "/the-birthday-sugar-panda", "/the-hudson-river-mini-bear"}
SHORT_NAME = {0: "No Order", 1: "Mr. Fuzzy", 2: "Love Bear", 3: "Sugar Panda", 4: "Mini Bear"}


# --------------------------------------------------------------------------- build the fact table
def build_fact() -> pd.DataFrame:
    """Read the dataset (1 row = 1 session) and keep the columns the 10 answers need, under short names."""
    c = pd.read_csv(DATA, keep_default_na=False, low_memory=False)
    f = pd.DataFrame({
        "SessionID": c.SessionID, "UserID": c.UserID,
        "Date": pd.to_datetime(c.FullDate), "Year": c.Year, "Quarter": c.QuarterLabel, "Month": c.MonthLabel,
        "WeekStart": pd.to_datetime(c.WeekStart),
        "ChannelGroup": c.ChannelGroupName, "Source": c.SourceName, "Campaign": c.CampaignName,
        "AdContent": c.AdContent, "Device": c.DeviceType, "VisitorType": c.VisitorType, "LandingUrl": c.LandingUrl,
    })
    for col in ["SessionCount", "PageviewCount", "IsBounce", "ReachedProducts", "ReachedProductPage", "ReachedCart",
                "ReachedShipping", "ReachedBilling", "IsOrder", "ItemsPurchased", "Revenue", "COGS",
                "PrimaryRevenue", "CrossSellRevenue", "RefundItems", "PrimaryRefundItems", "CrossSellRefundItems",
                "RefundAmount", "PrimaryProductKey", "CrossSellProductKey", "OrderMixKey"]:
        f[col] = c[col]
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
    # each order has exactly 1 primary item and at most 1 cross-sell item
    roles = pd.DataFrame({"CrossSellItems": od[od.CrossSellProductKey > 0].groupby("CrossSellProductKey").size(),
                          "PrimaryItems": od.groupby("PrimaryProductKey").size()}).fillna(0).astype(int)
    roles = roles.rename(index=SHORT_NAME).rename_axis(index="product_id", columns="is_primary_item")
    save(roles, "Q10_items_by_role")


if __name__ == "__main__":
    fact = build_fact()
    reconcile(fact)
    questions(fact)
    print("Wrote", len(list(OUT.glob("Q*.csv"))), "answer files to", OUT.relative_to(ROOT))

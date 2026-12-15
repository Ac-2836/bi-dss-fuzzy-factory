"""Chuan bi du lieu cho FuzzyFactoryDW (Buoc 3).

Doc 6 CSV goc trong 2_Dataset/, lam sach, tong hop, gan khoa thay the,
roi ghi MOT file CSV phang 3_SSIS/prep/output/FuzzyFactory_Clean.csv:
moi dong la 1 session, co du khoa thay the + thuoc tinh cua moi Dim + measure cua Fact.
SSIS doc file nay: Multicast tach thanh nhieu nhanh, moi nhanh Sort (bo dong trung theo khoa)
ra 1 bang Dim; nhanh Fact lay cot khoa + measure (xem 00_design.md muc 3).

Chay:  python 3_SSIS/prep/prepare_dw.py      (tu thu muc goc cua repo, ~20 giay)
Cuoi script co phan tu kiem tra voi so doi soat (AGENTS.md muc 4); sai la dung lai.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "2_Dataset"
OUT = Path(__file__).resolve().parent / "output"

# ---------- 1. Doc CSV goc ----------
ses = pd.read_csv(SRC / "website_sessions.csv", parse_dates=["created_at"], keep_default_na=False)
pv = pd.read_csv(SRC / "website_pageviews.csv")
orders = pd.read_csv(SRC / "orders.csv")
items = pd.read_csv(SRC / "order_items.csv")
refunds = pd.read_csv(SRC / "order_item_refunds.csv")
products = pd.read_csv(SRC / "products.csv", parse_dates=["created_at"])

# ---------- 2. Gom pageview ve tung session ----------
url = pv["pageview_url"]
pv = pv.assign(
    products=(url == "/products").astype(int),
    product_page=url.isin(["/the-original-mr-fuzzy", "/the-forever-love-bear",
                           "/the-birthday-sugar-panda", "/the-hudson-river-mini-bear"]).astype(int),
    cart=(url == "/cart").astype(int),
    shipping=(url == "/shipping").astype(int),
    billing=url.isin(["/billing", "/billing-2"]).astype(int),
).sort_values("website_pageview_id")
spv = pv.groupby("website_session_id").agg(
    PageviewCount=("website_pageview_id", "size"),
    LandingUrl=("pageview_url", "first"),          # pageview dau tien cua session
    ReachedProducts=("products", "max"),
    ReachedProductPage=("product_page", "max"),
    ReachedCart=("cart", "max"),
    ReachedShipping=("shipping", "max"),
    ReachedBilling=("billing", "max"),
)
spv["IsBounce"] = (spv["PageviewCount"] == 1).astype(int)

# ---------- 3. Phan kenh (quyet dinh D5) ----------
def channel(r):
    if r.utm_source in ("gsearch", "bsearch"):
        return "Paid Search", r.utm_source, r.utm_campaign, r.utm_content
    if r.utm_source == "socialbook":
        return "Paid Social", "socialbook", r.utm_campaign, r.utm_content
    if r.http_referer != "NULL":   # khong utm nhung co referer -> organic, nguon lay tu referer
        return "Organic Search", r.http_referer.split("www.")[1].split(".")[0], "organic", "none"
    return "Direct Type-in", "direct", "direct", "none"

combos = ses[["utm_source", "utm_campaign", "utm_content", "http_referer"]].drop_duplicates()
combos[["ChannelGroupName", "SourceName", "CampaignName", "AdContent"]] = combos.apply(channel, axis=1, result_type="expand")
ses = ses.merge(combos, on=["utm_source", "utm_campaign", "utm_content", "http_referer"], how="left")

# ---------- 4. Dimension (khoa thay the gan co dinh, sap theo ten) ----------
GROUPS = [("Paid Search", 1), ("Paid Social", 1), ("Organic Search", 0), ("Direct Type-in", 0)]
dim_group = pd.DataFrame(GROUPS, columns=["ChannelGroupName", "IsPaid"])
dim_group.insert(0, "ChannelGroupKey", range(1, len(dim_group) + 1))

src = ses[["ChannelGroupName", "SourceName"]].drop_duplicates().merge(dim_group, on="ChannelGroupName")
src = src.sort_values(["ChannelGroupKey", "SourceName"])
src.insert(0, "SourceKey", range(1, len(src) + 1))
dim_source = src[["SourceKey", "SourceName", "ChannelGroupKey"]]

camp = ses[["ChannelGroupName", "SourceName", "CampaignName", "AdContent"]].drop_duplicates().merge(
    src[["SourceKey", "ChannelGroupName", "SourceName"]], on=["ChannelGroupName", "SourceName"])
camp["ChannelCode"] = camp["ChannelGroupName"] + "|" + camp["SourceName"] + "|" + camp["CampaignName"]
camp = camp.sort_values(["SourceKey", "CampaignName"])
camp.insert(0, "CampaignKey", range(1, len(camp) + 1))
dim_campaign = camp[["CampaignKey", "CampaignName", "AdContent", "ChannelCode", "SourceKey"]]

def simple_dim(values, key, name):
    d = pd.DataFrame({name: sorted(values.unique())})
    d.insert(0, key, range(1, len(d) + 1))
    return d

dim_device = simple_dim(ses["device_type"], "DeviceKey", "DeviceType")
dim_visitor = simple_dim(ses["is_repeat_session"].map({0: "New", 1: "Repeat"}), "VisitorTypeKey", "VisitorType")
dim_landing = simple_dim(spv["LandingUrl"], "LandingPageKey", "LandingUrl")
dim_landing["PageType"] = dim_landing["LandingUrl"].map(lambda u: "Homepage" if u == "/home" else "Lander")

d = pd.Series(sorted(ses["created_at"].dt.normalize().unique()))
dim_date = pd.DataFrame({
    "DateKey": d.dt.strftime("%Y%m%d").astype(int),
    "FullDate": d.dt.strftime("%Y-%m-%d"),
    "DayOfMonth": d.dt.day,
    "Month": d.dt.month,
    "MonthName": d.dt.strftime("%B"),
    "MonthLabel": d.dt.strftime("%Y-%m"),
    "Quarter": d.dt.quarter,
    "QuarterLabel": d.dt.year.astype(str) + "-Q" + d.dt.quarter.astype(str),
    "Year": d.dt.year,
    "DayOfWeek": d.dt.dayofweek + 1,            # 1 = Thu Hai
    "DayName": d.dt.strftime("%A"),
    "IsWeekend": (d.dt.dayofweek >= 5).astype(int),
    "WeekStart": (d - pd.to_timedelta(d.dt.dayofweek, unit="D")).dt.strftime("%Y-%m-%d"),
})

price = items.groupby("product_id")[["price_usd", "cogs_usd"]].first()
dim_product = products.set_index("product_id").join(price).reset_index()
dim_product = pd.DataFrame({
    "ProductKey": dim_product["product_id"],
    "ProductName": dim_product["product_name"],
    "LaunchDate": dim_product["created_at"].dt.strftime("%Y-%m-%d"),
    "PriceUSD": dim_product["price_usd"],
    "CogsUSD": dim_product["cogs_usd"],
})
dim_product = pd.concat([pd.DataFrame([{"ProductKey": 0, "ProductName": "No Order", "LaunchDate": "",
                                        "PriceUSD": 0.0, "CogsUSD": 0.0}]), dim_product], ignore_index=True)
pname = dim_product.set_index("ProductKey")["ProductName"]

# ---------- 5. Gom don hang ve tung session ----------
items = items.merge(refunds[["order_item_id", "refund_amount_usd"]], on="order_item_id", how="left")
items["refunded"] = items["refund_amount_usd"].notna().astype(int)
prim, cross = items[items.is_primary_item == 1], items[items.is_primary_item == 0]
o = orders.set_index("order_id")
o["PrimaryRevenue"] = prim.groupby("order_id")["price_usd"].sum()
o["CrossSellRevenue"] = cross.groupby("order_id")["price_usd"].sum()
o["CrossSellProductKey"] = cross.groupby("order_id")["product_id"].first()  # moi don toi da 1 mon mua kem
o["PrimaryRefundItems"] = prim.groupby("order_id")["refunded"].sum()
o["CrossSellRefundItems"] = cross.groupby("order_id")["refunded"].sum()
o["RefundAmount"] = items.groupby("order_id")["refund_amount_usd"].sum()
o = o.fillna(0)
o["CrossSellProductKey"] = o["CrossSellProductKey"].astype(int)
o["OrderMixKey"] = o["primary_product_id"] * 10 + o["CrossSellProductKey"]

mix = o[["OrderMixKey", "primary_product_id", "CrossSellProductKey", "items_purchased"]].drop_duplicates()
mix = pd.concat([pd.DataFrame([{"OrderMixKey": 0, "primary_product_id": 0, "CrossSellProductKey": 0,
                                "items_purchased": 0}]), mix]).sort_values("OrderMixKey")
dim_ordermix = pd.DataFrame({
    "OrderMixKey": mix["OrderMixKey"],
    "PrimaryProductKey": mix["primary_product_id"],
    "CrossSellProductKey": mix["CrossSellProductKey"],
    "CrossSellProductName": mix["CrossSellProductKey"].map(lambda k: "None" if k == 0 else pname[k]),
    "ItemCount": mix["items_purchased"],
    "MixName": [("No Order" if p == 0 else pname[p] if c == 0 else f"{pname[p]} + {pname[c]}")
                for p, c in zip(mix["primary_product_id"], mix["CrossSellProductKey"])],
})

# ---------- 6. Fact_Session ----------
f = ses.join(spv, on="website_session_id")
f = f.merge(dim_campaign[["CampaignKey", "ChannelCode"]],
            left_on=f["ChannelGroupName"] + "|" + f["SourceName"] + "|" + f["CampaignName"], right_on="ChannelCode")
f = f.merge(dim_device, left_on="device_type", right_on="DeviceType")
f["VisitorType"] = f["is_repeat_session"].map({0: "New", 1: "Repeat"})
f = f.merge(dim_visitor, on="VisitorType").merge(dim_landing, on="LandingUrl")
f = f.merge(o.reset_index().rename(columns={"price_usd": "Revenue", "cogs_usd": "COGS",
                                            "items_purchased": "ItemsPurchased"}),
            on="website_session_id", how="left", suffixes=("", "_o"))
f["IsOrder"] = f["order_id"].notna().astype(int)
f = f.fillna({c: 0 for c in ["OrderMixKey", "ItemsPurchased", "Revenue", "COGS", "PrimaryRevenue",
                             "CrossSellRevenue", "PrimaryRefundItems", "CrossSellRefundItems", "RefundAmount"]})
f["RefundItems"] = f["PrimaryRefundItems"] + f["CrossSellRefundItems"]
f["DateKey"] = f["created_at"].dt.strftime("%Y%m%d").astype(int)
f["SessionCount"] = 1
f = f.rename(columns={"website_session_id": "SessionID", "user_id": "UserID"}).sort_values("SessionID")

FACT_COLS = ["SessionID", "UserID", "DateKey", "CampaignKey", "DeviceKey", "VisitorTypeKey", "LandingPageKey",
             "OrderMixKey", "SessionCount", "PageviewCount", "IsBounce", "ReachedProducts", "ReachedProductPage",
             "ReachedCart", "ReachedShipping", "ReachedBilling", "IsOrder", "ItemsPurchased", "Revenue", "COGS",
             "PrimaryRevenue", "CrossSellRevenue", "RefundItems", "PrimaryRefundItems", "CrossSellRefundItems",
             "RefundAmount"]
MONEY = ["Revenue", "COGS", "PrimaryRevenue", "CrossSellRevenue", "RefundAmount"]
fact = f[FACT_COLS].copy()
for c in FACT_COLS:
    if c not in MONEY:
        fact[c] = fact[c].astype(int)

# ---------- 7. Tu kiem tra voi so doi soat (AGENTS.md muc 4) ----------
def check(name, actual, expected):
    ok = round(float(actual), 2) == round(float(expected), 2)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {actual} (expected {expected})")
    return ok

results = [
    check("Fact rows", len(fact), 472871),
    check("Pageviews", fact.PageviewCount.sum(), 1188124),
    check("Bounce", fact.IsBounce.sum(), 211640),
    check("Reached cart", fact.ReachedCart.sum(), 94953),
    check("Reached billing", fact.ReachedBilling.sum(), 52058),
    check("Orders", fact.IsOrder.sum(), 32313),
    check("Items", fact.ItemsPurchased.sum(), 40025),
    check("Revenue", fact.Revenue.sum(), 1938509.75),
    check("Primary + CrossSell revenue", (fact.PrimaryRevenue + fact.CrossSellRevenue).sum(), 1938509.75),
    check("COGS", fact.COGS.sum(), 722370.25),
    check("Refund items", fact.RefundItems.sum(), 1731),
    check("Refund amount", fact.RefundAmount.sum(), 85338.69),
    check("Dim_ChannelGroup", len(dim_group), 4),
    check("Dim_Source", len(dim_source), 6),
    check("Dim_Campaign", len(dim_campaign), 9),
    check("Dim_Date", len(dim_date), 1096),
    check("Dim_Device", len(dim_device), 2),
    check("Dim_VisitorType", len(dim_visitor), 2),
    check("Dim_LandingPage", len(dim_landing), 6),
    check("Dim_Product", len(dim_product), 5),
    check("Dim_OrderMix", len(dim_ordermix), 17),
    check("Fact keys all in dims", fact.OrderMixKey.isin(dim_ordermix.OrderMixKey).all()
          and fact.DateKey.isin(dim_date.DateKey).all(), True),
]
if not all(results):
    raise SystemExit("Co chi so FAIL, khong ghi file.")

# ---------- 8. Ghep thanh 1 file phang ----------
wide = (fact
        .merge(dim_date, on="DateKey")
        .merge(dim_campaign, on="CampaignKey")
        .merge(dim_source, on="SourceKey")
        .merge(dim_group, on="ChannelGroupKey")
        .merge(dim_device, on="DeviceKey")
        .merge(dim_visitor, on="VisitorTypeKey")
        .merge(dim_landing, on="LandingPageKey")
        .merge(dim_ordermix, on="OrderMixKey")
        .merge(dim_product.rename(columns={"ProductKey": "PrimaryProductKey"}), on="PrimaryProductKey")
        .sort_values("SessionID"))

# Moi nhanh Sort trong SSIS: khoa sap xep -> cac cot di kem -> bang dich (cot PrimaryProductKey nap vao ProductKey)
BRANCHES = {
    "Dim_Date":         ("DateKey", list(dim_date.columns), 1096),
    "Dim_Device":       ("DeviceKey", list(dim_device.columns), 2),
    "Dim_VisitorType":  ("VisitorTypeKey", list(dim_visitor.columns), 2),
    "Dim_LandingPage":  ("LandingPageKey", list(dim_landing.columns), 6),
    "Dim_ChannelGroup": ("ChannelGroupKey", list(dim_group.columns), 4),
    "Dim_Product":      ("PrimaryProductKey", ["PrimaryProductKey"] + list(dim_product.columns[1:]), 5),
    "Dim_Source":       ("SourceKey", list(dim_source.columns), 6),
    "Dim_OrderMix":     ("OrderMixKey", list(dim_ordermix.columns), 17),
    "Dim_Campaign":     ("CampaignKey", list(dim_campaign.columns), 9),
}
results = [check("Wide rows", len(wide), 472871)]
for name, (key, cols, n) in BRANCHES.items():
    # Sort bo trung theo khoa chi dung khi moi khoa co dung 1 bo thuoc tinh
    results.append(check(f"{name}: Sort distinct {key}", wide[key].nunique(), n))
    results.append(check(f"{name}: 1 khoa = 1 bo thuoc tinh", len(wide[cols].drop_duplicates()), n))
if not all(results):
    raise SystemExit("Co chi so FAIL, khong ghi file.")

ORDER = FACT_COLS + [c for c in wide.columns if c not in FACT_COLS]
OUT.mkdir(exist_ok=True)
for old in OUT.glob("*.csv"):
    old.unlink()
# UTF-8, dau phay, CRLF, so thap phan dung dau cham, o rong = NULL (chi LaunchDate cua dong No Order)
wide[ORDER].to_csv(OUT / "FuzzyFactory_Clean.csv", index=False, lineterminator="\r\n", float_format="%.2f")
print(f"wrote FuzzyFactory_Clean.csv  ({len(wide):,} rows, {len(ORDER)} columns)")

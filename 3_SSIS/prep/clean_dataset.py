"""Lam sach dataset: 2_Dataset/flat/FuzzyFactory_Raw.csv -> 3_SSIS/prep/output/FuzzyFactory_Clean.csv

Moi dong la 1 session. Script:
  1. Dien o trong cua session khong mua hang: khoa san pham, OrderMixKey = 0; so tien, so mon = 0;
     ten san pham = "No Order". LaunchDate de trong (khong gan voi san pham nao).
  2. Dien o trong cua don khong mua kem (CrossSellProductKey = 0, ten "None", doanh thu mua kem = 0)
     va don khong hoan tien (cac cot hoan = 0).
  3. AdContent "NULL" (organic, direct khong co mau quang cao) -> "none".
  4. Tach created_at thanh DateKey (yyyymmdd) va cac cot ngay, thang, quy, nam, thu, dau tuan.
  5. Them cot dan xuat: SessionCount = 1, IsBounce (1 trang), IsOrder (co don), MixName (ten to hop).
  6. Tu doi soat voi so lieu chuan; sai thi dung, khong ghi file.

Chay tu thu muc goc repo:  python 3_SSIS/prep/clean_dataset.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "2_Dataset" / "flat" / "FuzzyFactory_Raw.csv"
OUT = Path(__file__).resolve().parent / "output" / "FuzzyFactory_Clean.csv"

df = pd.read_csv(RAW, keep_default_na=False, na_values=[""], parse_dates=["created_at"], low_memory=False)

# ---------- 1-2. O trong ----------
is_order = df["PrimaryProductKey"].notna()
fill_zero = ["OrderMixKey", "PrimaryProductKey", "CrossSellProductKey", "ItemCount", "PriceUSD", "CogsUSD",
             "ItemsPurchased", "Revenue", "COGS", "PrimaryRevenue", "CrossSellRevenue", "RefundItems",
             "PrimaryRefundItems", "CrossSellRefundItems", "RefundAmount"]
df[fill_zero] = df[fill_zero].fillna(0)
df["ProductName"] = df["ProductName"].fillna("No Order")
df["CrossSellProductName"] = df["CrossSellProductName"].fillna("None")
df["LaunchDate"] = df["LaunchDate"].fillna("")
# ---------- 3. AdContent ----------
df["AdContent"] = df["AdContent"].replace("NULL", "none")
# ---------- 4. Ngay ----------
d = df["created_at"].dt.normalize()
df["DateKey"] = d.dt.strftime("%Y%m%d").astype(int)
df["FullDate"] = d.dt.strftime("%Y-%m-%d")
df["DayOfMonth"] = d.dt.day
df["Month"] = d.dt.month
df["MonthName"] = d.dt.strftime("%B")
df["MonthLabel"] = d.dt.strftime("%Y-%m")
df["Quarter"] = d.dt.quarter
df["QuarterLabel"] = d.dt.year.astype(str) + "-Q" + d.dt.quarter.astype(str)
df["Year"] = d.dt.year
df["DayOfWeek"] = d.dt.dayofweek + 1                     # 1 = Thu Hai ... 7 = Chu nhat
df["DayName"] = d.dt.strftime("%A")
df["IsWeekend"] = (d.dt.dayofweek >= 5).astype(int)
df["WeekStart"] = (d - pd.to_timedelta(d.dt.dayofweek, unit="D")).dt.strftime("%Y-%m-%d")
# ---------- 5. Cot dan xuat ----------
df["SessionCount"] = 1
df["IsBounce"] = (df["PageviewCount"] == 1).astype(int)
df["IsOrder"] = is_order.astype(int)
df["MixName"] = [("No Order" if not o else p if c == "None" else f"{p} + {c}")
                 for o, p, c in zip(is_order, df["ProductName"], df["CrossSellProductName"])]

INT = ["OrderMixKey", "PrimaryProductKey", "CrossSellProductKey", "ItemCount", "ItemsPurchased", "RefundItems",
       "PrimaryRefundItems", "CrossSellRefundItems"]
df[INT] = df[INT].astype(int)

COLS = ["SessionID", "UserID", "DateKey", "CampaignKey", "DeviceKey", "VisitorTypeKey", "LandingPageKey",
        "OrderMixKey", "SessionCount", "PageviewCount", "IsBounce", "ReachedProducts", "ReachedProductPage",
        "ReachedCart", "ReachedShipping", "ReachedBilling", "IsOrder", "ItemsPurchased", "Revenue", "COGS",
        "PrimaryRevenue", "CrossSellRevenue", "RefundItems", "PrimaryRefundItems", "CrossSellRefundItems",
        "RefundAmount",                                                        # 26 cot cua Fact_Session
        "FullDate", "DayOfMonth", "Month", "MonthName", "MonthLabel", "Quarter", "QuarterLabel", "Year",
        "DayOfWeek", "DayName", "IsWeekend", "WeekStart", "CampaignName", "AdContent", "ChannelCode",
        "SourceKey", "SourceName", "ChannelGroupKey", "ChannelGroupName", "IsPaid", "DeviceType", "VisitorType",
        "LandingUrl", "PageType", "PrimaryProductKey", "CrossSellProductKey", "CrossSellProductName",
        "ItemCount", "MixName", "ProductName", "LaunchDate", "PriceUSD", "CogsUSD"]
df = df[COLS].sort_values("SessionID")

# ---------- 6. Doi soat ----------
def check(name, actual, expected):
    ok = round(float(actual), 2) == round(float(expected), 2)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {actual} (expected {expected})")
    return ok

DIMS = {"DateKey": 1096, "CampaignKey": 9, "SourceKey": 6, "ChannelGroupKey": 4, "DeviceKey": 2,
        "VisitorTypeKey": 2, "LandingPageKey": 6, "OrderMixKey": 17, "PrimaryProductKey": 5}
results = [
    check("Sessions", len(df), 472871),
    check("SessionID khong trung", df.SessionID.is_unique, True),
    check("Pageviews", df.PageviewCount.sum(), 1188124),
    check("Bounce", df.IsBounce.sum(), 211640),
    check("Orders", df.IsOrder.sum(), 32313),
    check("Items", df.ItemsPurchased.sum(), 40025),
    check("Revenue", df.Revenue.sum(), 1938509.75),
    check("Primary + CrossSell revenue", (df.PrimaryRevenue + df.CrossSellRevenue).sum(), 1938509.75),
    check("COGS", df.COGS.sum(), 722370.25),
    check("Refund items", df.RefundItems.sum(), 1731),
    check("Refund amount", df.RefundAmount.sum(), 85338.69),
    check("O trong con lai chi o LaunchDate", (df.drop(columns="LaunchDate") == "").sum().sum()
          + df.drop(columns="LaunchDate").isna().sum().sum(), 0),
] + [check(f"So gia tri {k}", df[k].nunique(), n) for k, n in DIMS.items()]
if not all(results):
    raise SystemExit("Co chi so FAIL, khong ghi file.")

OUT.parent.mkdir(exist_ok=True)
# UTF-8, dau phay, CRLF, so thap phan dung dau cham, o rong duy nhat: LaunchDate cua session khong mua
df.to_csv(OUT, index=False, lineterminator="\r\n", float_format="%.2f")
print(f"wrote {OUT.name}  ({len(df):,} rows, {len(COLS)} columns)")

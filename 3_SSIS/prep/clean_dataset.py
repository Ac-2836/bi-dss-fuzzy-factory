"""Lam sach dataset: 2_Dataset/flat/FuzzyFactory_Raw.csv -> 3_SSIS/prep/output/FuzzyFactory_Clean.csv

Moi dong la 1 session. Raw va Clean co cung 59 cot, cung thu tu; script chi xu ly gia tri khuyet:
  1. Session khong mua hang: khoa san pham, OrderMixKey = 0; so tien, so mon = 0;
     ten san pham va MixName = "No Order". LaunchDate de trong (khong gan voi san pham nao).
  2. Don khong mua kem: CrossSellProductKey = 0, ten "None", doanh thu mua kem = 0.
     Don khong hoan tien: cac cot hoan = 0.
  3. AdContent "NULL" (organic, direct khong co mau quang cao) -> "none".
  4. Tu doi soat voi so lieu chuan; sai thi dung, khong ghi file.

Chay tu thu muc goc repo:  python 3_SSIS/prep/clean_dataset.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "2_Dataset" / "flat" / "FuzzyFactory_Raw.csv"
if not RAW.exists():
    RAW = RAW.with_suffix(".zip")      # ban nen tren GitHub (file csv 115 MB vuot gioi han 100 MB)
OUT = Path(__file__).resolve().parent / "output" / "FuzzyFactory_Clean.csv"

df = pd.read_csv(RAW, keep_default_na=False, na_values=[""], low_memory=False)

# ---------- 1-2. O trong ----------
INT = ["OrderMixKey", "PrimaryProductKey", "CrossSellProductKey", "ItemCount", "ItemsPurchased", "RefundItems",
       "PrimaryRefundItems", "CrossSellRefundItems"]
MONEY = ["PriceUSD", "CogsUSD", "Revenue", "COGS", "PrimaryRevenue", "CrossSellRevenue", "RefundAmount"]
df[INT + MONEY] = df[INT + MONEY].fillna(0)
df[INT] = df[INT].astype(int)
df = df.fillna({"ProductName": "No Order", "MixName": "No Order", "CrossSellProductName": "None", "LaunchDate": ""})
# ---------- 3. AdContent ----------
df["AdContent"] = df["AdContent"].replace("NULL", "none")

# ---------- 4. Doi soat ----------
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
print(f"wrote {OUT.name}  ({len(df):,} rows, {df.shape[1]} columns)")

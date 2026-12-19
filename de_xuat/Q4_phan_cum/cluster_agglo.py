"""So khop K-Means voi Agglomerative (Ward) tren cung mau, ve dendrogram. Dung cung dac trung voi cluster_try.py."""
import sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score, silhouette_score
from scipy.cluster.hierarchy import linkage, dendrogram

df = pd.read_csv(sys.argv[1], usecols=["PageviewCount", "ReachedProducts", "ReachedProductPage", "ReachedCart",
    "ReachedShipping", "ReachedBilling", "IsOrder", "DeviceType", "VisitorType", "IsPaid", "PageType", "Revenue"])
F = pd.DataFrame({
    "LogPageviews": np.log1p(df.PageviewCount),
    "FunnelDepth": df[["ReachedProducts", "ReachedProductPage", "ReachedCart", "ReachedShipping", "ReachedBilling", "IsOrder"]].sum(axis=1),
    "IsMobile": (df.DeviceType == "mobile").astype(int),
    "IsRepeat": (df.VisitorType == "Repeat").astype(int),
    "IsPaid": df.IsPaid,
    "IsLander": (df.PageType == "Lander").astype(int),
})
X = StandardScaler().fit_transform(F)
K = 4
s8 = np.random.RandomState(7).choice(len(X), 8000, replace=False); Xs = X[s8]

km_full = KMeans(K, n_init=10, random_state=42).fit(X)            # K-Means tren toan bo du lieu
km_s = KMeans(K, n_init=10, random_state=42).fit_predict(Xs)      # K-Means tren mau
ag_s = AgglomerativeClustering(K, linkage="ward").fit_predict(Xs)  # Agglomerative tren mau
full_on_s = km_full.labels_[s8]

print("silhouette: K-Means=%.3f  Agglo=%.3f" % (silhouette_score(Xs, km_s), silhouette_score(Xs, ag_s)))
print("ARI K-Means(mau) vs Agglo(mau)      = %.3f" % adjusted_rand_score(km_s, ag_s))
print("ARI K-Means(toan bo) vs Agglo(mau)  = %.3f" % adjusted_rand_score(full_on_s, ag_s))
print("ARI K-Means(toan bo) vs K-Means(mau)= %.3f" % adjusted_rand_score(full_on_s, km_s))
print("\nBang cheo: hang = cum K-Means toan bo, cot = cum Agglo")
print(pd.crosstab(full_on_s, ag_s))

sub = F.iloc[s8].assign(IsOrder=df.IsOrder.values[s8], Revenue=df.Revenue.values[s8])
for name, lab in [("K-Means (toan bo, xem tren mau)", full_on_s), ("Agglomerative", ag_s)]:
    print("\nHo so cum", name)
    print(sub.assign(C=lab).groupby("C").agg(n=("IsOrder", "size"), Pages=("LogPageviews", lambda s: np.expm1(s).mean()),
          Depth=("FunnelDepth", "mean"), Mobile=("IsMobile", "mean"), Repeat=("IsRepeat", "mean"), Paid=("IsPaid", "mean"),
          Lander=("IsLander", "mean"), Conv=("IsOrder", "mean")).round(2).to_string())

Z = linkage(Xs, "ward")
print("\n6 lan gop cuoi (khoang cach):", np.round(Z[-6:, 2], 1).tolist())
fig, ax = plt.subplots(figsize=(10, 5))
dendrogram(Z, truncate_mode="lastp", p=30, ax=ax, color_threshold=Z[-K + 1, 2] - 1e-9, above_threshold_color="grey")
ax.axhline((Z[-K, 2] + Z[-K + 1, 2]) / 2, ls="--", c="red", lw=1)
ax.set_title("Dendrogram Agglomerative (Ward), mẫu 8.000 session — cắt ở 4 cụm")
ax.set_xlabel("Nhóm session (số trong ngoặc = số session)"); ax.set_ylabel("Khoảng cách Ward")
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=150)
print("saved", sys.argv[2])

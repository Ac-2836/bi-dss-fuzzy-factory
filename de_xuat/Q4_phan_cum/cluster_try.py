"""Thu nhanh: phan cum session (K-Means va cac thuat toan khac), xem KNN co dung duoc khong."""
import sys, time
import numpy as np, pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering, Birch
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score, roc_auc_score, accuracy_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split

df = pd.read_csv(sys.argv[1], usecols=["PageviewCount", "ReachedProducts", "ReachedProductPage", "ReachedCart",
    "ReachedShipping", "ReachedBilling", "IsOrder", "DeviceType", "VisitorType", "IsPaid", "PageType", "IsWeekend",
    "Month", "ChannelGroupName", "Revenue"])
F = pd.DataFrame({
    "LogPageviews": np.log1p(df.PageviewCount),
    "FunnelDepth": df[["ReachedProducts", "ReachedProductPage", "ReachedCart", "ReachedShipping", "ReachedBilling", "IsOrder"]].sum(axis=1),
    "IsMobile": (df.DeviceType == "mobile").astype(int),
    "IsRepeat": (df.VisitorType == "Repeat").astype(int),
    "IsPaid": df.IsPaid,
    "IsLander": (df.PageType == "Lander").astype(int),
})
X = StandardScaler().fit_transform(F)
rng = np.random.RandomState(42)
S = rng.choice(len(X), 20000, replace=False)

print("== K-Means, chon k (silhouette tinh tren mau 20.000) ==")
for k in range(2, 9):
    km = KMeans(k, n_init=4, random_state=42).fit(X)
    print(k, "inertia=%.0f" % km.inertia_, "sil=%.3f" % silhouette_score(X[S], km.labels_[S]))

K = int(sys.argv[2]) if len(sys.argv) > 2 else 4
print("\n== So sanh thuat toan, k=%d, cung mau 8.000 session ==" % K)
s8 = rng.choice(len(X), 8000, replace=False); Xs = X[s8]
algos = {
    "K-Means": lambda: KMeans(K, n_init=10, random_state=42).fit_predict(Xs),
    "Agglomerative (Ward)": lambda: AgglomerativeClustering(K, linkage="ward").fit_predict(Xs),
    "GMM": lambda: GaussianMixture(K, n_init=3, random_state=42).fit(Xs).predict(Xs),
    "BIRCH": lambda: Birch(n_clusters=K).fit_predict(Xs),
}
labels = {}
for name, f in algos.items():
    t = time.time(); lab = f(); labels[name] = lab
    print("%-22s sil=%.3f  DBI=%.3f  CH=%.0f  sizes=%s  (%.1fs)" % (name, silhouette_score(Xs, lab),
          davies_bouldin_score(Xs, lab), calinski_harabasz_score(Xs, lab), np.bincount(lab).tolist(), time.time() - t))

print("\n== Ho so cum K-Means (k=%d, toan bo du lieu) ==" % K)
km = KMeans(K, n_init=10, random_state=42).fit(X)
prof = F.assign(Cluster=km.labels_, Sessions=1, IsOrder=df.IsOrder, Revenue=df.Revenue).groupby("Cluster").agg(
    Sessions=("Sessions", "sum"), Pageviews=("LogPageviews", lambda s: np.expm1(s).mean()), Depth=("FunnelDepth", "mean"),
    Mobile=("IsMobile", "mean"), Repeat=("IsRepeat", "mean"), Paid=("IsPaid", "mean"), Lander=("IsLander", "mean"),
    Conv=("IsOrder", "mean"), RevPerSess=("Revenue", "mean"))
print(prof.round(3).to_string())

print("\n== KNN (la phan lop, can nhan) ==")
ctx = pd.get_dummies(df[["DeviceType", "VisitorType", "PageType", "ChannelGroupName"]]).assign(IsWeekend=df.IsWeekend, Month=df.Month)
idx = rng.choice(len(df), 60000, replace=False)
Xtr, Xte, ytr, yte = train_test_split(ctx.iloc[idx].values.astype(float), df.IsOrder.values[idx], test_size=0.3, random_state=42, stratify=df.IsOrder.values[idx])
knn = KNeighborsClassifier(50).fit(Xtr, ytr)
p = knn.predict_proba(Xte)[:, 1]
print("KNN du doan co mua hang (khong dung co pheu): AUC=%.3f, accuracy=%.3f (doan 'khong mua' het cung dat %.3f)" % (
    roc_auc_score(yte, p), accuracy_score(yte, knn.predict(Xte)), 1 - yte.mean()))

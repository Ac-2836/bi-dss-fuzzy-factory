# CHAPTER 5. DATA MINING: SESSION CLUSTERING

> Draft by B. Budget about 10 pages. Notebook: `5_DataMining/FuzzyFactory_Clustering.ipynb` (runs in about 40 seconds). The revenue forecast (Linear Regression, SARIMA) is in Appendix A.

## 5.1. Problem

Chapter 4 answers questions along one dimension at a time (channel, device, landing page…). Management also needs a combined view: **which behaviour groups the website visitors fall into, how large each group is and how much revenue it brings**, so that each group can get its own marketing action.

This is a **clustering** problem (unsupervised learning): the data has no group labels, and the algorithm groups sessions with similar behaviour by itself. The team chose 2 algorithms from 2 different families:

| | K-Means | Agglomerative (Ward) |
|---|---|---|
| Family | Partitioning | Hierarchical, bottom-up |
| Idea | Pick k centres, assign each point to the nearest centre, move the centres, repeat until stable | Each point starts as a cluster; each step merges the 2 clusters that increase the total within-cluster variance the least |
| k chosen in advance | Yes | No, the dendrogram is cut at the desired level |
| Complexity | Close to linear in the number of points | Quadratic in the number of points (needs a distance matrix) |

**Why not classification:** the team tried to predict whether a session buys, without using funnel flags (to avoid label leakage). The AUC was only about 0.58–0.61, and the 93.3% accuracy equals simply predicting "no purchase" for every session, since 93.2% of sessions do not buy. Such a model does not help any decision.

## 5.2. Data and features

The notebook reads `Fact_Session` joined to the dimension tables from the `FuzzyFactoryDW` warehouse (472,871 sessions). Data mining therefore reuses the warehouse built in Chapter 2 instead of a separate data source. Each session is described by 6 features:

| Feature | How it is computed | Meaning |
|---|---|---|
| LogPages | log(1 + pages viewed) | Engagement |
| FunnelDepth | number of funnel steps reached (0–6) | Purchase intent |
| IsMobile | 1 if on mobile | Device |
| IsRepeat | 1 if a returning visitor | Brand familiarity |
| IsPaid | 1 if from a paid channel | Traffic source |
| IsLander | 1 if the landing page is a lander | Landing page type |

Both algorithms use Euclidean distance, so all features are scaled with `StandardScaler` (mean 0, standard deviation 1). Without scaling, FunnelDepth (0–6) would dominate the 0/1 features.

## 5.3. Choosing the number of clusters

![Choosing k](../images/C5_01_choose_k.png)

*Figure 5.1. Inertia and silhouette of K-Means for k = 2…8.*

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Inertia (thousands) | 1,837 | 1,344 | 1,043 | 922 | 767 | 649 | 542 |
| Silhouette | 0.458 | 0.422 | 0.466 | 0.471 | 0.540 | 0.563 | 0.610 |

The team chose **k = 4**:
- Inertia drops by about 300 thousand from k = 3 to 4, but only by about 120 thousand from 4 to 5.
- Silhouette is higher at k = 4 than at k = 3. It keeps rising at k = 6–8 because 4 features are 0/1, so a larger k only splits groups by individual 0/1 combinations. Those clusters are well separated but add no business meaning.
- 4 clusters are enough to separate device and funnel depth while staying easy to explain to decision makers.

## 5.4. K-Means results

K-Means (k = 4, 10 initialisations) runs on all 472,871 sessions. Cluster names are assigned by rules read from the cluster profile (the cluster with the highest FunnelDepth, the cluster with the lowest lander share, then the remaining 2 split by device), so a re-run gives the same names.

| Cluster | Sessions | Share | Pages/session | Funnel depth | Mobile | Returning | Paid | Lander | Conversion | Revenue/session |
|---|---|---|---|---|---|---|---|---|---|---|
| Paid ad → lander, desktop | 201,645 | 42.6% | 1.77 | 0.77 | 0% | 0% | 100% | 92.6% | 0.0% | 0.00 |
| Home page / returning | 103,387 | 21.9% | 2.42 | 1.42 | 38.9% | 73.0% | 22.4% | 0% | 3.9% | 2.35 |
| Paid ad → lander, mobile | 96,641 | 20.4% | 1.74 | 0.74 | 100% | 0% | 100% | 90.8% | 0.0% | 0.00 |
| Deep funnel | 71,198 | 15.1% | 5.79 | 4.79 | 12.6% | 4.3% | 95.7% | 85.3% | 39.8% | 23.82 |

![Cluster profile](../images/C5_03_cluster_profile.png)

*Figure 5.2. Profile of the 4 K-Means clusters. Darker means a higher mean value.*

![Cluster value](../images/C5_04_cluster_value.png)

*Figure 5.3. Average revenue per session and conversion rate of each cluster.*

**Findings:**
- 63% of sessions (the 2 "Paid ad → lander" clusters) are new visitors from ads who view about 1.7 pages and leave with **no orders at all**. This is most of the ad spend that brings no revenue.
- The **Deep funnel** cluster is only 15.1% of sessions but brings **87.5% of revenue** (1.70 million USD) at a 39.8% conversion rate.
- The **Home page / returning** cluster is mostly returning visitors (73%) from free channels (only 22.4% paid). It brings 12.5% of revenue at almost no ad cost.

## 5.5. Agglomerative results

Agglomerative clustering needs the distance between every pair of sessions. For 472,871 sessions that matrix needs about 900 GB of memory, so the algorithm runs on a **random sample of 8,000 sessions**. K-Means is evaluated on the same sample for a fair comparison.

![Dendrogram](../images/C5_02_dendrogram.png)

*Figure 5.4. Agglomerative (Ward) dendrogram on a sample of 8,000 sessions. The red line cuts the tree into 4 clusters.*

The Ward distances of the last 6 merges are 69 → 74 → 84 → 99 → 145 → 161. The largest jump is from 99 to 145 (merging 3 clusters into 2), so the dendrogram alone would suggest 3 clusters. The team keeps 4 because the 4th cluster separates mobile from desktop, which is key to the device bidding decision (Question 3, Chapter 4).

The Agglomerative profile (on the sample) shows the same 4 groups as K-Means: desktop lander 42.9%, home page/returning 24.3%, mobile lander 18.6%, deep funnel 14.2% (conversion 49.4%).

## 5.6. Comparing the two algorithms

| Measure (same sample of 8,000 sessions) | K-Means | Agglomerative (Ward) |
|---|---|---|
| Silhouette (higher is better) | **0.469** | 0.455 |
| Davies-Bouldin (lower is better) | **0.866** | 1.021 |
| Trained on | All 472,871 sessions | Sample of 8,000 sessions |
| Can assign a new session | Yes (distance to 4 centres) | Not directly |

**Agreement:** the ARI (Adjusted Rand Index) between the 2 partitions is **0.754**. In the cross table, all 1,487 sessions that Agglomerative puts in the mobile cluster belong to K-Means' mobile cluster. The two algorithms mostly disagree on sessions near a border: 266 desktop lander sessions and 137 mobile lander sessions go to the "home page" cluster in Agglomerative, and 260 "deep funnel" sessions go to the desktop lander cluster.

**Conclusion:** the two algorithms take different approaches but find the same 4 groups, which shows this is a real structure in the data. The team **chooses K-Means for deployment** because it scores better, runs on all the data and can assign new sessions. Agglomerative is used to validate the number of clusters through the dendrogram.

## 5.7. Decision support recommendations

| Cluster | Recommended action | Link to Chapter 4 |
|---|---|---|
| Paid ad → lander, mobile (20.4%) | Lower mobile ad bids, redesign the mobile lander | Questions 3, 5 |
| Paid ad → lander, desktop (42.6%) | Keep A/B testing landing pages, review weak nonbrand keywords | Questions 2, 4 |
| Home page / returning (21.9%) | No paid ads for existing customers, invest in email and brand | Questions 8, 9 |
| Deep funnel (15.1%) | Reduce cart drop-off, suggest the Mini Bear cross-sell | Questions 5, 10 |

**Limitations:** most features are 0/1, so the silhouette is only moderate (about 0.47). Agglomerative can only run on a sample. Clustering describes past behaviour; it does not predict whether a given session will buy.

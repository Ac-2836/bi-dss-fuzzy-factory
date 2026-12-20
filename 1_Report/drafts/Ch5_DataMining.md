# CHƯƠNG 5. KHAI PHÁ DỮ LIỆU: PHÂN CỤM SESSION

> Bản nháp của B. Ngân sách khoảng 10 trang. Notebook: `5_DataMining/FuzzyFactory_Clustering.ipynb` (chạy khoảng 40 giây). Phần dự báo doanh thu (Linear Regression, SARIMA) nằm ở Phụ lục A.

## 5.1. Bài toán

Chương 4 trả lời các câu hỏi theo từng chiều riêng lẻ (kênh, thiết bị, trang đích…). Tuy nhiên ban giám đốc còn cần một cái nhìn tổng hợp: **khách truy cập website chia thành những nhóm hành vi nào, mỗi nhóm lớn bao nhiêu và mang lại bao nhiêu doanh thu**, để chọn hành động marketing riêng cho từng nhóm.

Đây là bài toán **phân cụm** (học không giám sát): dữ liệu không có nhãn nhóm cho trước, thuật toán tự gom các session có hành vi giống nhau vào cùng một cụm. Nhóm chọn 2 thuật toán thuộc 2 họ khác nhau:

| | K-Means | Agglomerative (Ward) |
|---|---|---|
| Họ thuật toán | Phân hoạch (partitioning) | Phân cấp (hierarchical), gộp từ dưới lên |
| Ý tưởng | Chọn k tâm cụm, gán mỗi điểm vào tâm gần nhất, cập nhật lại tâm, lặp đến khi ổn định | Mỗi điểm là 1 cụm, mỗi bước gộp 2 cụm làm tổng phương sai trong cụm tăng ít nhất |
| Cần chọn k trước | Có | Không, cắt cây dendrogram ở mức mong muốn |
| Độ phức tạp | Gần tuyến tính theo số điểm | Bình phương theo số điểm (cần ma trận khoảng cách) |

**Lý do không dùng phân lớp:** nhóm đã thử dự đoán session có mua hàng hay không mà không dùng các cờ phễu (để tránh rò rỉ nhãn). Kết quả AUC chỉ khoảng 0,58–0,61, và accuracy 93,3% chỉ bằng mức đoán "không mua" cho mọi session, vì 93,2% session không mua. Mô hình như vậy không giúp ích cho quyết định.

## 5.2. Dữ liệu và đặc trưng

Notebook đọc `Fact_Session` nối với các bảng Dim từ kho `FuzzyFactoryDW` (472.871 session). Như vậy khai phá dữ liệu dùng lại chính kho đã xây ở Chương 2, không cần nguồn dữ liệu riêng. Mỗi session được mô tả bằng 6 đặc trưng:

| Đặc trưng | Cách tính | Ý nghĩa |
|---|---|---|
| LogPages | log(1 + số trang đã xem) | Mức độ tương tác |
| FunnelDepth | số bước phễu đã qua (0–6) | Ý định mua |
| IsMobile | 1 nếu dùng mobile | Thiết bị |
| IsRepeat | 1 nếu là khách quay lại | Độ quen thương hiệu |
| IsPaid | 1 nếu đến từ kênh trả phí | Nguồn khách |
| IsLander | 1 nếu vào từ trang lander | Kiểu trang đích |

Hai thuật toán đều đo khoảng cách Euclid, nên mọi đặc trưng được chuẩn hóa bằng `StandardScaler` (trung bình 0, độ lệch chuẩn 1). Nếu không chuẩn hóa, FunnelDepth (0–6) sẽ lấn át các biến 0/1.

## 5.3. Chọn số cụm

![Chọn k](../images/C5_01_choose_k.png)

*Hình 5.1. Inertia và silhouette của K-Means với k = 2…8.*

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Inertia (nghìn) | 1.837 | 1.344 | 1.043 | 922 | 767 | 649 | 542 |
| Silhouette | 0,458 | 0,422 | 0,466 | 0,471 | 0,540 | 0,563 | 0,610 |

Nhóm chọn **k = 4**:
- Inertia giảm khoảng 300 nghìn khi đi từ k = 3 lên 4, nhưng chỉ giảm khoảng 120 nghìn từ 4 lên 5.
- Silhouette ở k = 4 cao hơn k = 3. Silhouette còn tăng ở k = 6–8, vì có 4 đặc trưng dạng 0/1 nên k lớn chỉ tách nhỏ theo từng tổ hợp 0/1. Các cụm đó tách rõ nhưng không thêm ý nghĩa kinh doanh.
- 4 cụm vừa đủ để phân biệt thiết bị và mức độ đi sâu vào phễu, vẫn dễ diễn giải cho người ra quyết định.

## 5.4. Kết quả K-Means

K-Means (k = 4, 10 lần khởi tạo) chạy trên toàn bộ 472.871 session. Tên cụm được gán theo quy tắc đọc từ hồ sơ cụm (cụm có FunnelDepth cao nhất, cụm ít vào lander nhất, rồi tách 2 cụm còn lại theo thiết bị), nên chạy lại vẫn ra cùng tên.

| Cụm | Session | Tỷ trọng | Trang/session | Độ sâu phễu | Mobile | Quay lại | Trả phí | Lander | Conversion | Doanh thu/session |
|---|---|---|---|---|---|---|---|---|---|---|
| Quảng cáo → lander, desktop | 201.645 | 42,6% | 1,77 | 0,77 | 0% | 0% | 100% | 92,6% | 0,0% | 0,00 |
| Vào trang chủ / khách quay lại | 103.387 | 21,9% | 2,42 | 1,42 | 38,9% | 73,0% | 22,4% | 0% | 3,9% | 2,35 |
| Quảng cáo → lander, mobile | 96.641 | 20,4% | 1,74 | 0,74 | 100% | 0% | 100% | 90,8% | 0,0% | 0,00 |
| Đi sâu vào phễu | 71.198 | 15,1% | 5,79 | 4,79 | 12,6% | 4,3% | 95,7% | 85,3% | 39,8% | 23,82 |

![Hồ sơ cụm](../images/C5_03_cluster_profile.png)

*Hình 5.2. Hồ sơ 4 cụm K-Means. Màu càng đậm thì giá trị trung bình càng cao.*

![Giá trị cụm](../images/C5_04_cluster_value.png)

*Hình 5.3. Doanh thu trung bình mỗi session và tỷ lệ chuyển đổi của từng cụm.*

**Nhận xét:**
- 63% session (2 cụm "Quảng cáo → lander") là khách mới đến từ quảng cáo, xem khoảng 1,7 trang rồi rời đi và **không có đơn nào**. Đây là phần lớn chi phí quảng cáo không mang lại doanh thu.
- Cụm **Đi sâu vào phễu** chỉ chiếm 15,1% session nhưng mang lại **87,5% doanh thu** (1,70 triệu USD) với tỷ lệ chuyển đổi 39,8%.
- Cụm **Vào trang chủ / khách quay lại** chủ yếu là khách quay lại (73%) đến từ kênh miễn phí (chỉ 22,4% trả phí). Cụm mang lại 12,5% doanh thu mà gần như không tốn chi phí quảng cáo.

## 5.5. Kết quả Agglomerative

Agglomerative cần ma trận khoảng cách giữa mọi cặp session. Với 472.871 session, ma trận này cần khoảng 900 GB bộ nhớ, nên thuật toán chạy trên **mẫu ngẫu nhiên 8.000 session**. K-Means được đánh giá trên cùng mẫu để so sánh công bằng.

![Dendrogram](../images/C5_02_dendrogram.png)

*Hình 5.4. Dendrogram Agglomerative (Ward) trên mẫu 8.000 session. Đường đỏ cắt cây ở 4 cụm.*

Khoảng cách Ward ở 6 lần gộp cuối là 69 → 74 → 84 → 99 → 145 → 161. Bước nhảy lớn nhất là từ 99 lên 145 (gộp 3 cụm thành 2), nên nếu chỉ nhìn dendrogram thì có thể chọn 3 cụm. Nhóm giữ 4 cụm vì cụm thứ 4 tách riêng nhóm mobile khỏi nhóm desktop, và đây là điểm then chốt cho quyết định đặt giá thầu theo thiết bị (Câu 3, Chương 4).

Hồ sơ 4 cụm Agglomerative (trên mẫu) cho cùng 4 nhóm như K-Means: lander desktop 42,9%, trang chủ/quay lại 24,3%, lander mobile 18,6%, đi sâu vào phễu 14,2% (conversion 49,4%).

## 5.6. So sánh hai thuật toán

| Chỉ số (trên cùng mẫu 8.000 session) | K-Means | Agglomerative (Ward) |
|---|---|---|
| Silhouette (cao hơn là tốt hơn) | **0,469** | 0,455 |
| Davies-Bouldin (thấp hơn là tốt hơn) | **0,866** | 1,021 |
| Dữ liệu huấn luyện | Toàn bộ 472.871 session | Mẫu 8.000 session |
| Gán nhóm cho session mới | Có (tính khoảng cách tới 4 tâm) | Không trực tiếp |

**Mức độ giống nhau:** ARI (Adjusted Rand Index) giữa 2 cách chia là **0,754**. Theo bảng chéo, cả 1.487 session mà Agglomerative xếp vào cụm mobile đều thuộc cụm mobile của K-Means. Hai thuật toán khác nhau chủ yếu ở các session nằm gần ranh giới: 266 session lander desktop và 137 session lander mobile bị Agglomerative xếp vào cụm "trang chủ", 260 session "đi sâu" bị xếp vào cụm lander desktop.

**Kết luận:** hai thuật toán dùng 2 cách tiếp cận khác nhau nhưng tìm ra cùng 4 nhóm, cho thấy đây là cấu trúc có thật trong dữ liệu. Nhóm **chọn K-Means để triển khai** vì có chỉ số tốt hơn, chạy được trên toàn bộ dữ liệu và gán nhóm được cho session mới. Agglomerative dùng để kiểm chứng số cụm qua dendrogram.

## 5.7. Đề xuất hỗ trợ ra quyết định

| Cụm | Hành động đề xuất | Liên hệ Chương 4 |
|---|---|---|
| Quảng cáo → lander, mobile (20,4%) | Giảm giá thầu quảng cáo trên mobile, làm lại trang lander mobile | Câu 3, Câu 5 |
| Quảng cáo → lander, desktop (42,6%) | Tiếp tục A/B test trang đích, xem lại từ khóa nonbrand kém hiệu quả | Câu 2, Câu 4 |
| Vào trang chủ / khách quay lại (21,9%) | Không trả phí quảng cáo cho khách cũ, đầu tư email và thương hiệu | Câu 8, Câu 9 |
| Đi sâu vào phễu (15,1%) | Giảm rơi rụng ở bước giỏ hàng, gợi ý mua kèm Mini Bear | Câu 5, Câu 10 |

**Giới hạn:** đặc trưng chủ yếu là biến 0/1 nên silhouette chỉ ở mức trung bình (khoảng 0,47). Agglomerative chỉ chạy được trên mẫu. Phân cụm mô tả hành vi trong quá khứ, không dự đoán một session cụ thể có mua hay không.

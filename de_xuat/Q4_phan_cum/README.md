# Đề xuất Q4: data mining bằng 2 thuật toán phân cụm (A gửi B)

Tài liệu thử nghiệm cho đề xuất Q4 trong `TIEN_DO.md` (mục 3). **Chưa phải quyết định chốt:** D7 vẫn là LR + SARIMA cho đến khi B đồng ý. Nếu đồng ý, B chuyển nội dung vào `5_DataMining/` rồi xóa thư mục này.

| File | Nội dung |
|---|---|
| `cluster_try.py` | Chọn k cho K-Means (k = 2..8), so 4 thuật toán ở k = 4, hồ sơ cụm K-Means trên toàn bộ dữ liệu, thử KNN |
| `cluster_agglo.py` | So khớp K-Means với Agglomerative (Ward) bằng ARI, hồ sơ cụm của cả hai, vẽ dendrogram |
| `dendrogram.png` | Dendrogram Agglomerative trên mẫu 8.000 session, đường đỏ cắt ở 4 cụm |

Đặc trưng (chuẩn hóa StandardScaler): log số trang, độ sâu phễu 0–6, mobile, khách quay lại, kênh trả phí, trang đích lander.

Chạy từ thư mục gốc repo, sau khi đã có `3_SSIS/prep/output/FuzzyFactory_Clean.csv` (tạo bằng `python 3_SSIS/prep/prepare_dw.py`):

```
python de_xuat/Q4_phan_cum/cluster_try.py 3_SSIS/prep/output/FuzzyFactory_Clean.csv 4
python de_xuat/Q4_phan_cum/cluster_agglo.py 3_SSIS/prep/output/FuzzyFactory_Clean.csv de_xuat/Q4_phan_cum/dendrogram.png
```

Kết quả chính: xem dòng Q4 trong `TIEN_DO.md`.

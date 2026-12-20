# CHƯƠNG 6. KẾT LUẬN

> Bản nháp của B. Ngân sách khoảng 3 trang (gồm tài liệu tham khảo).

## 6.1. Kết quả đạt được

- **Kho dữ liệu:** xây dựng kho `FuzzyFactoryDW` theo lược đồ snowflake với 1 bảng fact `Fact_Session` (472.871 dòng) và 9 bảng Dim. Dữ liệu được chuẩn bị bằng Python và nạp bằng SSIS (Multicast, Sort). Toàn bộ 22 chỉ số đối soát đều khớp với dữ liệu gốc.
- **Cube OLAP:** cube `FuzzyFactory` trên SSAS Multidimensional gồm 6 dimension, 19 measure và 18 calculated member. Mọi tỷ lệ được tính theo công thức tổng/tổng.
- **Phân tích:** trả lời 10 câu hỏi quản trị bằng 3 công cụ trên cùng một cube (MDX, Pivot Excel, Power BI). Cả 3 công cụ cho cùng con số, và khớp 10/10 với đáp án chuẩn tính độc lập bằng Python.
- **Khai phá dữ liệu:** phân cụm session bằng K-Means và Agglomerative, tìm ra 4 nhóm khách. Kết quả của 2 thuật toán thống nhất (ARI 0,754). Ngoài ra có mô hình dự báo doanh thu tuần bằng SARIMA, đạt độ chính xác 83% (Phụ lục A).

## 6.2. Những phát hiện chính cho người ra quyết định

1. Doanh nghiệp tăng trưởng mạnh: doanh thu năm 2014 gấp 2,74 lần năm 2013, tỷ lệ chuyển đổi tăng từ 4,14% lên 8,44%. Đỉnh doanh thu luôn rơi vào tháng 11–12.
2. Quảng cáo trả phí vẫn mang 80% lưu lượng, nhưng tỷ trọng kênh miễn phí đã tăng từ 0,9% lên 23,2%. Khách quay lại chủ yếu tự tìm về qua kênh miễn phí.
3. Mobile chuyển đổi kém desktop khoảng 3 lần, và rơi rụng ở mọi bước của phễu. Đây là điểm cần cải thiện lớn nhất.
4. 63% session là khách mới đến từ quảng cáo nhưng rời trang ngay và không mua. 15% session đi sâu vào phễu mang lại 87,5% doanh thu.
5. Mua kèm làm giá trị đơn trung bình tăng từ 49,99 lên khoảng 64 USD. Mini Bear là sản phẩm mua kèm chủ lực.

## 6.3. Hạn chế

- Dữ liệu chỉ có 3 năm, năm 2015 chỉ có 2,5 tháng. Không có dữ liệu chi phí quảng cáo nên chưa tính được ROI của từng kênh.
- Cube dùng một bảng fact theo session, nên các phân tích chi tiết theo từng món hàng phải đi qua dimension Order Mix.
- Agglomerative chỉ chạy được trên mẫu. Đặc trưng phân cụm phần lớn là biến 0/1 nên chất lượng tách cụm ở mức trung bình.
- File Power BI dùng kết nối Live tới cube, nên muốn mở được cần dựng lại kho và cube theo hướng dẫn trong repo.

## 6.4. Hướng phát triển

- Bổ sung dữ liệu chi phí quảng cáo để tính chi phí trên mỗi đơn hàng (CPA) và ROI theo campaign.
- Nạp tăng dần (incremental load) thay cho nạp lại toàn bộ, và lên lịch chạy package SSIS tự động.
- Gán cụm K-Means cho session mới ngay khi truy cập để cá nhân hóa trang đích và giá thầu.
- Cập nhật mô hình dự báo hằng tuần và đưa kết quả dự báo vào Power BI.

## Tài liệu tham khảo

1. Maven Analytics. *Maven Fuzzy Factory (Toy Store E-Commerce Database)*. Maven Analytics Data Playground.
2. Microsoft. *SQL Server Integration Services documentation*. Microsoft Learn.
3. Microsoft. *Analysis Services Multidimensional and MDX reference*. Microsoft Learn.
4. Microsoft. *Power BI: Connect to SSAS multidimensional models*. Microsoft Learn.
5. Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
6. Seabold, S. & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. *Proceedings of the 9th Python in Science Conference*.
7. Kimball, R. & Ross, M. (2013). *The Data Warehouse Toolkit* (3rd ed.). Wiley.

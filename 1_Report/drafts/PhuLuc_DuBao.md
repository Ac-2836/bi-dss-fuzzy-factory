# PHỤ LỤC A. DỰ BÁO DOANH THU THEO TUẦN (LINEAR REGRESSION VÀ SARIMA)

> Bản nháp của B. Notebook: `5_DataMining/FuzzyFactory_Forecast.ipynb` (chạy khoảng 4,5 phút). Phụ lục này bổ sung cho Chương 5: phân cụm cho biết **ai** mang lại doanh thu, còn dự báo cho biết doanh thu **sắp tới** là bao nhiêu.

**Bài toán:** dự báo doanh thu từng tuần để lập ngân sách quảng cáo và chuẩn bị hàng cho mùa lễ. Chuỗi gồm 155 tuần đủ 7 ngày (bỏ tuần đầu và tuần cuối không đủ ngày). Train 127 tuần (đến 31/08/2014), test 28 tuần (01/09/2014 → 15/03/2015, có cả mùa lễ). Tổng doanh thu đọc từ kho khớp số đối soát 1.938.509,75 USD.

![Chuỗi doanh thu](../images/PL_01_weekly_revenue.png)

*Hình A.1. Doanh thu theo tuần. Vùng cam là mùa lễ 20/11–24/12, nét đứt là ngày ra mắt sản phẩm.*

**Hai mô hình:**
- **Linear Regression:** đặc trưng gồm xu hướng (chỉ số tuần), mùa vụ Fourier chu kỳ 52 tuần, cờ mùa lễ và cờ Valentine. Hệ số `holiday` = 3.736 USD: mỗi tuần mùa lễ có thêm khoảng 3,7 nghìn USD doanh thu so với tuần thường.
- **SARIMA** trên log(doanh thu): kiểm định ADF cho thấy cần sai phân bậc 1. Chọn cấu hình theo AIC trong 72 tổ hợp, được **SARIMA(0,1,1)(0,1,0)52**. Phần dư không còn tự tương quan (Ljung-Box p = 0,65 / 0,73 / 0,74 ở lag 4 / 8 / 12).

**Kết quả trên 28 tuần test:**

| Mô hình | MAE | RMSE | MAPE | Độ chính xác (1 − MAPE) |
|---|---|---|---|---|
| **SARIMA** | 5.053 | 6.705 | 16,96% | **83,04%** |
| Linear Regression | 7.569 | 8.825 | 24,94% | 75,06% |
| Naive (giữ tuần cuối) | 8.783 | 10.623 | 28,14% | 71,86% |
| Seasonal naive (cùng kỳ năm trước) | 16.486 | 16.792 | 58,83% | 41,17% |

![Dự báo test](../images/PL_05_test_forecast.png)

*Hình A.2. Thực tế và dự báo của 2 mô hình trên 28 tuần test.*

SARIMA thắng ở cả 3 chỉ số. Linear Regression giả định xu hướng tuyến tính nên dự báo thấp đỉnh lễ 2014 (tổng 28 tuần thấp hơn thực tế 26,7%). SARIMA trên log mô hình hóa tăng trưởng theo phần trăm nên bám sát hơn, tuy vẫn cao hơn thực tế khoảng 11% ở tháng 2–3/2015.

![Dự báo 12 tuần](../images/PL_06_future_forecast.png)

*Hình A.3. Dự báo 12 tuần tiếp theo (16/03 → 01/06/2015) kèm khoảng tin cậy 95%.*

Dự báo 12 tuần tới tổng khoảng 421 nghìn USD, gần gấp đôi cùng kỳ năm 2014 (221 nghìn USD), phù hợp với tốc độ tăng trưởng của doanh nghiệp. Có thể dùng làm chỉ tiêu doanh thu quý 2/2015, lấy cận dưới 95% làm kịch bản thận trọng.

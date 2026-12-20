# CHƯƠNG 1. TỔNG QUAN BÀI TOÁN VÀ DỮ LIỆU

> Bản nháp của B (Minh Quân). Ngân sách khoảng 9 trang. Mọi con số đã đối chiếu với `4_SSAS/mdx/expected/`.

## 1.1. Bối cảnh doanh nghiệp

Maven Fuzzy Factory là một cửa hàng thương mại điện tử bán gấu bông, mở website vào tháng 3/2012. Ban đầu cửa hàng chỉ bán một sản phẩm, sau đó lần lượt ra mắt thêm ba sản phẩm:

| Sản phẩm | Ngày ra mắt | Giá bán (USD) | Giá vốn (USD) |
|---|---|---|---|
| The Original Mr. Fuzzy | 19/03/2012 | 49,99 | 19,49 |
| The Forever Love Bear | 06/01/2013 | 59,99 | 22,49 |
| The Birthday Sugar Panda | 12/12/2013 | 45,99 | 14,49 |
| The Hudson River Mini Bear | 05/02/2014 | 29,99 | 9,49 |

Gần như toàn bộ khách hàng đến website qua quảng cáo trên công cụ tìm kiếm (gsearch, bsearch) và mạng xã hội (socialbook). Từ tháng 9/2013, khách có thể mua thêm một sản phẩm thứ hai trong cùng đơn hàng (cross-sell).

Ban giám đốc phải liên tục ra các quyết định marketing: nên dồn ngân sách quảng cáo vào kênh nào, đặt giá thầu khác nhau cho desktop và mobile ra sao, nên giữ landing page nào sau mỗi đợt thử nghiệm A/B, sản phẩm nào đáng đẩy mạnh, và mua kèm có làm tăng giá trị đơn hàng hay không. Trước đồ án này, các câu hỏi trên phải trả lời bằng cách truy vấn thủ công trên các bảng giao dịch rời rạc.

## 1.2. Mục tiêu của hệ thống hỗ trợ ra quyết định

Đồ án xây dựng một hệ thống BI gồm 4 lớp:

1. **Kho dữ liệu** `FuzzyFactoryDW` trên SQL Server, nạp bằng SSIS (Chương 2).
2. **Cube OLAP** `FuzzyFactory` trên SSAS Multidimensional, gồm các measure và tỷ lệ kinh doanh tính sẵn (Chương 3).
3. **Lớp phân tích** cho 10 câu hỏi quản trị, trả lời bằng 3 công cụ trên cùng một cube: MDX, Pivot Excel và Power BI (Chương 4).
4. **Khai phá dữ liệu** bằng Python để hỗ trợ các quyết định mà báo cáo OLAP không trả lời được (Chương 5).

![Kiến trúc](../images/C2_01_etl_flow.png)

*Hình 1.1. Luồng dữ liệu từ file CSV gốc tới kho, cube và các công cụ phân tích.*

## 1.3. Mô tả dữ liệu

Dữ liệu là bộ **Maven Fuzzy Factory** của Maven Analytics, gồm 6 bảng giao dịch dạng CSV, kéo dài 3 năm (19/03/2012 → 19/03/2015, đủ 1.096 ngày liên tục).

| Bảng | Số dòng | Nội dung | Cột chính |
|---|---|---|---|
| website_sessions | 472.871 | Mỗi lượt truy cập website | website_session_id, created_at, user_id, is_repeat_session, utm_source, utm_campaign, utm_content, device_type, http_referer |
| website_pageviews | 1.188.124 | Mỗi trang được xem trong một session | website_pageview_id, website_session_id, pageview_url |
| orders | 32.313 | Mỗi đơn hàng | order_id, website_session_id, primary_product_id, items_purchased, price_usd, cogs_usd |
| order_items | 40.025 | Mỗi món trong đơn | order_item_id, order_id, product_id, is_primary_item, price_usd, cogs_usd |
| order_item_refunds | 1.731 | Mỗi món bị hoàn tiền | order_item_refund_id, order_item_id, refund_amount_usd |
| products | 4 | Danh mục sản phẩm | product_id, product_name, created_at |

**Kiểm tra chất lượng dữ liệu:**
- Khóa chính không trùng ở cả 6 bảng. Mọi khóa ngoại đều khớp 100% (mỗi đơn có đúng 1 session, mỗi món có đúng 1 đơn).
- Session nào cũng có ít nhất 1 pageview (từ 1 đến 7, trung bình 2,51 trang).
- Mỗi session có tối đa 1 đơn hàng. Mỗi đơn có 1 hoặc 2 món, và tổng tiền các món luôn bằng tiền đơn.
- Hoàn tiền luôn là hoàn toàn bộ món, không có hoàn một phần.
- Hai điểm cần xử lý khi nạp dữ liệu: file `website_sessions.csv` ghi giá trị rỗng bằng chữ `NULL`, còn file `website_pageviews.csv` đặt thời gian trong dấu ngoặc kép.
- Năm 2015 chỉ có 2,5 tháng, nên mọi so sánh theo năm có năm 2015 đều phải chú thích.

**Các chỉ số tổng dùng để đối soát** trong suốt đồ án (ETL, cube, MDX, Excel, Power BI, Python đều phải ra đúng các số này):

| Chỉ số | Giá trị | Chỉ số | Giá trị |
|---|---|---|---|
| Sessions | 472.871 | Doanh thu (USD) | 1.938.509,75 |
| Pageviews | 1.188.124 | Giá vốn (USD) | 722.370,25 |
| Bounce sessions | 211.640 (44,8%) | Món hoàn / tiền hoàn | 1.731 / 85.338,69 |
| Đơn hàng | 32.313 | Tỷ lệ chuyển đổi | 6,83% |
| Món bán ra | 40.025 | Số ngày | 1.096 |

## 1.4. Quy tắc nghiệp vụ: phân nhóm kênh

Dữ liệu gốc không có cột "kênh". Nhóm xây dựng kênh 3 tầng **Channel Group → Source → Campaign** từ hai cột `utm_source` và `http_referer`:

| Điều kiện | Channel Group | Source | Campaign |
|---|---|---|---|
| `utm_source` là gsearch hoặc bsearch | Paid Search | gsearch / bsearch | brand / nonbrand |
| `utm_source` là socialbook | Paid Social | socialbook | pilot / desktop_targeted |
| Không có `utm_source` nhưng có `http_referer` | Organic Search | gsearch / bsearch (lấy từ referer) | organic |
| Không có cả hai | Direct Type-in | direct | direct |

Kết quả có 4 nhóm kênh, 6 nguồn và 9 campaign, tạo thành một phân cấp chặt (mỗi campaign thuộc đúng một nguồn, mỗi nguồn thuộc đúng một nhóm). Cột `utm_content` (mẫu quảng cáo) luôn đi 1:1 với campaign nên được giữ làm thuộc tính của Campaign, không tách thành tầng riêng.

## 1.5. Mô hình dữ liệu

Kho được thiết kế theo **lược đồ snowflake** với **một bảng fact duy nhất `Fact_Session`**. Mỗi dòng là một session, nên một bảng fact trả lời được cả câu hỏi marketing (lưu lượng, kênh, trang đích), câu hỏi hành vi (bounce, phễu mua hàng) lẫn câu hỏi bán hàng (đơn, doanh thu, hoàn tiền).

- **Measure:** số session, pageview, bounce, 5 cờ phễu (vào trang Products → trang sản phẩm → giỏ hàng → giao hàng → thanh toán), đơn, số món, doanh thu, giá vốn, doanh thu món chính và món mua kèm, số món hoàn và tiền hoàn.
- **Dimension:** Date, Channel (snowflake 3 bảng), Device, Visitor Type, Landing Page, Order Mix (snowflake: tổ hợp sản phẩm chính × sản phẩm mua kèm → Product).
- **Tỷ lệ** (Conversion Rate, Bounce Rate, AOV, Gross Margin %…) không lưu trong fact mà được tính trong cube theo công thức tổng/tổng, để luôn đúng ở mọi mức gộp.

![Snowflake](../images/C1_02_snowflake_schema.png)

*Hình 1.2. Lược đồ snowflake của kho FuzzyFactoryDW. Chi tiết từng bảng ở Chương 3.*

## 1.6. Mười câu hỏi phân tích

Mỗi câu hỏi gắn với một quyết định cụ thể của ban giám đốc, và đã được kiểm chứng là trả lời được bằng dữ liệu.

| # | Câu hỏi | Quyết định được hỗ trợ |
|---|---|---|
| Q1 | Lưu lượng, đơn hàng, tỷ lệ chuyển đổi và doanh thu tăng trưởng thế nào theo Năm → Quý → Tháng? Tháng nào là đỉnh mùa vụ? | Đánh giá tăng trưởng, chuẩn bị hàng và ngân sách cho mùa lễ |
| Q2 | Kênh nào hiệu quả nhất khi đi sâu Channel Group → Source → Campaign? | Phân bổ lại ngân sách quảng cáo, dừng campaign kém hiệu quả |
| Q3 | Với kênh lớn nhất (gsearch nonbrand), tỷ lệ chuyển đổi của desktop và mobile chênh lệch thế nào qua các quý? | Đặt giá thầu riêng theo thiết bị |
| Q4 | Trong cùng kênh, cùng thiết bị và cùng giai đoạn, landing page nào thắng trong các đợt A/B test? | Chọn trang đích chính thức |
| Q5 | Phễu mua hàng rơi rụng nhiều nhất ở bước nào, desktop và mobile khác nhau ra sao? | Ưu tiên cải thiện trải nghiệm ở bước yếu nhất |
| Q6 | Sản phẩm chính nào dẫn doanh thu, lợi nhuận gộp và biên lợi nhuận? | Quản lý danh mục, đẩy sản phẩm biên cao |
| Q7 | Tỷ lệ hoàn tiền của từng sản phẩm biến động ra sao theo quý? Quý nào bất thường? | Kiểm soát chất lượng, làm việc với nhà cung cấp |
| Q8 | Khách quay lại đến từ kênh nào, và chuyển đổi tốt hơn khách mới bao nhiêu? | Không trả phí quảng cáo cho khách cũ, đo giá trị thương hiệu |
| Q9 | Doanh nghiệp có đang giảm phụ thuộc vào quảng cáo trả phí không? | Đánh giá sức khỏe thương hiệu, lập kế hoạch ngân sách |
| Q10 | Mua kèm thay đổi giá trị đơn hàng ra sao? Sản phẩm chính nào kéo được món mua kèm nào? | Chiến lược cross-sell, chọn cặp sản phẩm gợi ý |

## 1.7. Công cụ và môi trường

| Thành phần | Công cụ |
|---|---|
| Cơ sở dữ liệu, kho | SQL Server 2022, SSMS 22 |
| ETL | Python (pandas) chuẩn bị file phẳng, SSIS trong Visual Studio 2026 |
| OLAP | SQL Server Analysis Services (Multidimensional), MDX |
| Báo cáo | Excel 365 (PivotTable kết nối cube), Power BI Desktop (kết nối Live tới cube) |
| Khai phá dữ liệu | Python 3, pandas, scikit-learn, statsmodels, matplotlib |
| Quản lý mã nguồn | GitHub (repo chung của nhóm) |

## 1.8. Phân công

| Thành viên | Phụ trách |
|---|---|
| Khải Hưng | Thiết kế kho, SSIS, cube SSAS, MDX (Chương 2, 3 và phần MDX của Chương 4) |
| Phạm Minh Quân | Đáp án chuẩn để kiểm chứng cube, Pivot Excel, Power BI, khai phá dữ liệu, ráp báo cáo (Chương 1, 4, 5, 6) |

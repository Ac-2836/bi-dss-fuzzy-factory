# LỘ TRÌNH ĐỒ ÁN BI-DSS — Maven Fuzzy Factory (Fact_Session, Snowflake)

> Tài liệu này là kết quả giả lập toàn bộ quá trình làm đồ án trước khi bắt tay vào làm. Mọi con số dưới đây đều đã được đo trực tiếp trên dataset và trên máy này (14/12/2026), không phải ước đoán.

---

## PHẦN A — KẾT QUẢ GIẢ LẬP & PHẢN BIỆN

### A1. Môi trường máy (đã kiểm tra)

| Thành phần | Trạng thái | Ghi chú |
|---|---|---|
| SQL Server 2022 Developer (`localhost`, instance MSSQLSERVER) | Đang chạy | Instance `VNU` đang tắt, không dùng |
| SSAS 2022 (`localhost`) | Đang chạy, **Multidimensional** | Đã có DB `Lab3_SSAS`, tức toolchain từng deploy thành công |
| Visual Studio Community 2026 + SSIS Projects + SSAS Projects | Đã cài | Làm SSIS/SSAS trong VS 2026 |
| SSMS 22 | Đã cài | Chạy SQL kiểm tra, cấp quyền |
| Power BI Desktop 2.160 | Đã cài | Kết nối Live tới cube |
| Excel (Microsoft 365) | Đã cài | Pivot kết nối cube |
| Python 3.11: pandas, scikit-learn, statsmodels, matplotlib, Jupyter | Đã có | **Thiếu `pyodbc`**, cài ở Bước 11 |
| OLE DB Driver 18 và 19 cho SQL Server | Đã có | Driver 19 mặc định bắt mã hóa, dễ lỗi chứng chỉ (xem rủi ro R6) |

**Kết luận:** không phải cài thêm phần mềm lớn nào.

### A2. Dataset (đã đo)

| Bảng | Số dòng | Kiểm tra toàn vẹn |
|---|---|---|
| website_sessions | 472.871 | PK duy nhất, 394.318 user, 78.553 session quay lại |
| website_pageviews | 1.188.124 | Session nào cũng có ≥1 pageview (1–7, TB 2,51) |
| orders | 32.313 | Mỗi session tối đa 1 đơn, user_id khớp 100% với session |
| order_items | 40.025 | Đơn có 1 hoặc 2 món, tổng tiền item = tiền đơn (100%) |
| order_item_refunds | 1.731 | Hoàn toàn bộ món (không có hoàn một phần) |
| products | 4 | Giá cố định: 49,99 / 59,99 / 45,99 / 29,99 |

- Thời gian: **19/03/2012 → 19/03/2015**, có đủ 1.096 ngày liên tục. **Năm 2015 chỉ có 2,5 tháng**, so sánh theo năm phải chú thích hoặc chỉ so Q1.
- Kênh: có 9 tổ hợp `source/campaign/content/referer`, tạo thành phân cấp **chặt** ChannelGroup (4) → Source (6) → Campaign (9). Mỗi campaign có đúng 1 content (quan hệ 1:1), nên `utm_content` chỉ là **thuộc tính** của Campaign, không phải một tầng riêng.
- Landing page: `/home`, `/lander-1` … `/lander-5` (các phiên bản A/B test).
- Phễu: products 261.231 → trang sản phẩm 210.214 → cart 94.953 → shipping 64.484 → billing 52.058 → đơn 32.313.
- Bounce (session chỉ có 1 pageview): 211.640 (44,8%).
- Conversion tổng 6,83%; desktop 8,50% so với mobile 3,09%; socialbook pilot 1,08%; năm 2012 4,1% tăng lên 2015 8,4%.
- Tổ hợp đơn: 16 cặp (sản phẩm chính × sản phẩm mua kèm). Hudson Mini Bear có 581 đơn mua làm sản phẩm chính nhưng 5.018 món bán ra, phần lớn là **mua kèm**.

**Số đối soát** (dùng để kiểm tra ETL và cube sau này):

| Chỉ số | Giá trị |
|---|---|
| Sessions | 472.871 |
| Pageviews | 1.188.124 |
| Bounce sessions | 211.640 |
| Orders | 32.313 |
| Items | 40.025 |
| Revenue | 1.938.509,75 |
| COGS | 722.370,25 |
| Refund items / amount | 1.731 / 85.338,69 |
| Số ngày | 1.096 |

### A3. Giả lập từng yêu cầu: làm được không, đạt mức nào

| Yêu cầu | Làm được? | Mức hoàn thiện dự kiến | Lý do |
|---|---|---|---|
| 1. SSIS | Có | **9/10** | 6 nguồn CSV, có tổng hợp 1,19 triệu pageview (Aggregate + Lookup), làm sạch NULL, phân loại kênh (Derived Column), nạp snowflake đúng thứ tự cha→con, Lookup khóa thay thế cho fact. Đủ phong phú để trình bày mà không phải cố. |
| 2a. Schema + cube | Có | **9/10** | Snowflake có 2 nhánh thật (Kênh 3 tầng; Tổ hợp đơn → Sản phẩm). Cube có hierarchy, measure dạng distinct count, khoảng 12 calculated measure (tỷ lệ). |
| 2b. SSAS Browser + Power BI (10 câu) | Có | **9/10** | Câu hỏi gắn với quyết định thật (ngân sách kênh, bid theo thiết bị, A/B landing, phễu). Có số liệu thật để nhận xét. |
| 2c. MDX | Có | **9/10** | Dùng được TOPCOUNT, WITH MEMBER, WHERE slicer, CROSSJOIN, DESCENDANTS (drill-down), PARALLELPERIOD (tăng trưởng YoY), FILTER. |
| 2d. Pivot Excel | Có | **9/10** | Kết nối thẳng cube, 1 sheet cho mỗi câu. |
| 3. Data mining (2 thuật toán) | Có | **8/10** | Dự báo doanh thu theo tuần: Linear Regression và SARIMA. Xem A4. |
| Giới hạn 100 trang | Có rủi ro | — | Đồ án mẫu dài hơn 220 trang. Phải có ngân sách trang (Bước 12). |

**Dự kiến tổng thể: 8,5–9/10**, nếu giữ kỷ luật số trang và chụp hình đầy đủ ngay trong lúc làm.

### A4. Phản biện quan trọng nhất: Data mining

Mình đã chạy thử thật trên dữ liệu:

| Phương án | Kết quả đo | Đánh giá |
|---|---|---|
| **Phân lớp**: dự đoán session có ra đơn không (Decision Tree / Logistic Regression / Random Forest), chỉ dùng thông tin có lúc khách vào web | Chia theo thời gian: AUC ≈ **0,61**, lift ở decile đầu chỉ **1,4 lần** | **Loại.** Mô hình thực chất chỉ học được luật "desktop mua nhiều hơn mobile", điều mà Pivot table (câu Q3) đã cho thấy, nên không mang lại phát hiện mới. Thêm số trang đã xem hay các cờ phễu thì **rò rỉ nhãn**. |
| **Dự báo doanh thu theo tuần**: train đến 08/2014, dự báo một lần cho 28 tuần (09/2014 → 03/2015, có mùa lễ) | MAPE: Holt-Winters 11,4% · **SARIMA 16,5%** · Random Forest 23,5% · **Linear Regression 24,8%** · SVR 41% · Gradient Boosting 47% | **Chọn.** Trả lời câu "tương lai ra sao" mà OLAP không trả lời được. |

**Đã chốt: Linear Regression và SARIMA, dự báo doanh thu theo tuần ở tầm 28 tuần.**
- **Vì sao chọn SARIMA:** ARIMA là lõi của *Microsoft Time Series*, một trong 9 thuật toán data mining chính thức của SSAS, nên dẫn từ chính công cụ của môn học. SARIMA cũng thắng Linear Regression rõ ràng (16,5% so với 24,8%).
- **Vì sao không chọn Holt-Winters:** số tốt nhất, nhưng bản chất là phương pháp thống kê (làm trơn hàm mũ), nên giảng viên có thể không công nhận là data mining. Giữ làm dự phòng.
- **Vì sao không chọn Random Forest, Gradient Boosting, SVR, KNN:** các thuật toán cây và láng giềng không ngoại suy được xu hướng tăng. Thêm vào đó chỉ có 127 tuần để train, quá ít cho mô hình ML phức tạp.
- **Giới hạn phải ghi rõ trong báo cáo:** nếu chỉ dự báo tuần kế tiếp thì không mô hình nào hơn cách đoán "tuần sau bằng tuần này" (lệch khoảng 9%). Giá trị của mô hình nằm ở tầm dài hạn, dùng cho lập ngân sách quý và chuẩn bị hàng mùa lễ.
- Số trên là kết quả thử nhanh. Tham số SARIMA chính thức chọn bằng AIC ở Bước 11, có thể xê dịch vài phần trăm.

### A5. Phản biện về thiết kế fact theo session (đã phát hiện và sửa)

**Vấn đề:** Grain session chỉ giữ "sản phẩm chính". Tuy nhiên 19% số món là món mua kèm, riêng Mini Bear chủ yếu được bán theo kiểu mua kèm. Nếu chỉ có Dim_Product theo sản phẩm chính, doanh thu và tỷ lệ hoàn tiền theo sản phẩm sẽ **sai lệch nặng**.

**Cách sửa (không đổi grain):**
1. Thay khóa sản phẩm bằng **Dim_OrderMix** gồm 17 dòng: "No Order" và 16 tổ hợp *Sản phẩm chính × Sản phẩm mua kèm*. Bảng này snowflake lên **Dim_Product** qua `PrimaryProductKey`, tạo thành nhánh snowflake thứ hai rất tự nhiên.
2. Fact tách measure: `PrimaryRevenue` / `CrossSellRevenue`, `PrimaryRefundItems` / `CrossSellRefundItems`. Nhờ vậy tính được doanh thu và tỷ lệ hoàn **chính xác** theo vai trò sản phẩm.
3. Câu hỏi về sản phẩm phát biểu theo "sản phẩm chính dẫn đơn" và "ma trận mua kèm". Đây là góc nhìn hay hơn câu hỏi "doanh thu từng sản phẩm" thông thường.

### A6. Danh sách rủi ro và cách phòng

| # | Rủi ro | Xác suất | Cách phòng |
|---|---|---|---|
| R1 | Báo cáo vượt 100 trang | Cao | Ngân sách trang (Bước 12). Hướng dẫn thao tác GUI chỉ viết 1 lần, không lặp ở từng câu như đồ án mẫu. |
| R2 | Thiếu hoặc mất hình chụp khi viết báo cáo | Cao | **Chụp ngay khi làm**, đặt tên theo quy ước (Bước 0). Mỗi bước đều có checklist hình. |
| R3 | Tỷ lệ (conversion, bounce…) bị cộng dồn sai trong cube | Trung bình | Tỷ lệ luôn là **calculated member** = tổng/tổng, không bao giờ dùng Average hay Sum trên cột tỷ lệ. |
| R4 | So sánh năm 2015 sai vì chỉ có 2,5 tháng | Trung bình | Câu tăng trưởng so theo quý hoặc Q1 cùng kỳ, có chú thích. |
| R5 | Hoàn tiền xảy ra sau ngày mua | Thấp | Quy ước gán hoàn tiền về ngày session/đơn hàng, ghi rõ trong báo cáo. |
| R6 | Lỗi "certificate chain…" khi kết nối SQL | Trung bình | Dùng **Microsoft OLE DB Driver for SQL Server (v18)**. Nếu lỗi thì đặt `Trust Server Certificate = True`. |
| R7 | SSAS deploy hoặc process lỗi quyền đọc DW | Trung bình | Impersonation = *Use the service account* + cấp login `NT Service\MSSQLServerOLAPService` quyền `db_datareader` (Bước 7). |
| R8 | Giảng viên không mở được file .pbix (Live connection cần SSAS) | Chắc chắn | Báo cáo có ảnh đầy đủ, quay video demo, ghi chú trong README. |
| R9 | SSMS 22 không còn Cube Browser | Chắc chắn | Duyệt cube bằng tab **Browser** trong VS. |
| R10 | Dataset Maven là dataset khóa học nổi tiếng | Thấp | Trích nguồn đúng (Maven Analytics Data Playground). Phần sáng tạo nằm ở schema, câu hỏi và phân tích. |

---

## PHẦN B — THIẾT KẾ CHỐT

### B1. Snowflake schema

```
                         Dim_ChannelGroup (4)
                               ▲
                         Dim_Source (6)
                               ▲
Dim_Date (1096) ◄──┐     Dim_Campaign (9)
                   │          ▲
Dim_Device (2)  ◄──┼──── FACT_SESSION (472.871) ────► Dim_OrderMix (17) ──► Dim_Product (5)
Dim_VisitorType(2)◄┤
Dim_LandingPage(6)◄┘
```

| Bảng | Cột chính |
|---|---|
| Dim_ChannelGroup | ChannelGroupKey, ChannelGroupName (Paid Search / Paid Social / Organic Search / Direct Type-in), IsPaid |
| Dim_Source | SourceKey, SourceName, ChannelGroupKey. Khóa theo cặp (nhóm, nguồn): gsearch trả phí và gsearch organic là 2 dòng khác nhau |
| Dim_Campaign | CampaignKey, CampaignName, AdContent (thuộc tính), ChannelCode (khóa tự nhiên để Lookup), SourceKey |
| Dim_Date | DateKey (yyyymmdd), FullDate, Day, Month, MonthName, Quarter, Year, DayOfWeek, DayName, IsWeekend, WeekStart (ngày thứ Hai đầu tuần, dùng cho dự báo) |
| Dim_Device | DeviceKey, DeviceType |
| Dim_VisitorType | VisitorTypeKey, VisitorType (New/Repeat) |
| Dim_LandingPage | LandingPageKey, LandingUrl, PageType (Homepage/Lander) |
| Dim_Product | ProductKey, ProductName, LaunchDate, PriceUSD, CogsUSD (thêm dòng `0 = No Order`) |
| Dim_OrderMix | OrderMixKey, PrimaryProductKey (FK), CrossSellProductName, ItemCount, MixName |
| **Fact_Session** | SessionID (degenerate), UserID, DateKey, CampaignKey, DeviceKey, VisitorTypeKey, LandingPageKey, OrderMixKey · **Measures:** SessionCount, PageviewCount, IsBounce, ReachedProducts, ReachedProductPage, ReachedCart, ReachedShipping, ReachedBilling, IsOrder, ItemsPurchased, Revenue, COGS, PrimaryRevenue, CrossSellRevenue, RefundItems, PrimaryRefundItems, CrossSellRefundItems, RefundAmount |

**Quy tắc phân kênh** (chỉ cài ở 1 chỗ, Bước 4):

| utm_source | http_referer | → ChannelGroup / Source / Campaign (AdContent) |
|---|---|---|
| gsearch, bsearch | — | Paid Search / gsearch\|bsearch / brand\|nonbrand / g_ad_x\|b_ad_x |
| socialbook | — | Paid Social / socialbook / pilot\|desktop_targeted / social_ad_x |
| NULL | có (gsearch/bsearch) | Organic Search / gsearch\|bsearch / organic / organic |
| NULL | NULL | Direct Type-in / direct / direct / direct |

**Calculated measures trong cube:** Conversion Rate, Bounce Rate, Pages/Session, Revenue/Session, AOV, Gross Profit, Gross Margin %, Items/Order, Cross-sell Rate, Refund Rate, các tỷ lệ chuyển bước phễu (Products→Product page→Cart→Shipping→Billing→Order), Unique Users (distinct count).

### B2. 10 câu hỏi phân tích (ĐÃ CHỐT 15/12/2026)

Mỗi câu đều đã chạy thử trên dữ liệu thật. Cột "Phát hiện đã kiểm chứng" là kết quả thật, dùng làm định hướng cho phần nhận xét. Đáp án chuẩn đầy đủ sẽ làm ở bước B1c.

| # | Câu hỏi | Measure × Dimension | Phát hiện đã kiểm chứng | Quyết định hỗ trợ | MDX nổi bật |
|---|---|---|---|---|---|
| Q1 | Lưu lượng, đơn hàng, tỷ lệ chuyển đổi và doanh thu tăng trưởng thế nào theo Năm → Quý → Tháng? Tháng nào là đỉnh mùa vụ? | Sessions, Orders, Conversion Rate, Revenue, tăng trưởng YoY × Date | Conversion tăng từ 4,14% (2012) lên 8,44% (Q1/2015). Doanh thu năm 2014 gấp 2,7 lần năm 2013. Đỉnh doanh thu luôn rơi vào tháng 11–12 | Đánh giá tăng trưởng, chuẩn bị mùa lễ (nối sang Ch.5 dự báo) | Drill-down hierarchy, `PARALLELPERIOD` |
| Q2 | Kênh nào hiệu quả nhất khi drill ChannelGroup → Source → Campaign? | Sessions, Conversion, Revenue/Session, Bounce × Channel | bsearch brand tốt nhất (8,86%). socialbook pilot gần như vô dụng (1,08%, bounce 87%) | Phân bổ lại ngân sách, dừng socialbook pilot | `DESCENDANTS`, `ORDER` |
| Q3 | Với kênh lớn nhất (gsearch nonbrand, khoảng 60% traffic), tỷ lệ chuyển đổi giữa desktop và mobile chênh lệch thế nào qua các quý? | Conversion × Device × Quarter, lọc theo Campaign | Q1/2015: desktop 10,68% so với mobile 3,74%. Khoảng cách ngày càng nới rộng | Đặt bid theo thiết bị (tăng bid desktop, giảm bid mobile) | `WHERE` slicer, `CROSSJOIN` |
| Q4 | Trong cùng kênh, cùng thiết bị và cùng giai đoạn, landing page nào thắng trong các đợt A/B test? | Bounce Rate, Conversion × Landing Page × Device × Quarter | /lander-3 **chỉ dùng cho mobile** nên conversion thấp (3,4%) là do thiết bị, không phải do trang. So công bằng thì lander-5 (10,3%) thắng lander-2 (8,3%), lander-1 thắng /home | Chọn trang đích. Bài học: phải so sánh trong cùng điều kiện | Slicer theo tuple, `NON EMPTY CROSSJOIN` |
| Q5 | Phễu mua hàng rơi rụng nhiều nhất ở bước nào, desktop và mobile khác nhau ra sao? | Tỷ lệ chuyển từng bước Products → Product page → Cart → Shipping → Billing → Order × Device | Mobile: 47,2% → 32,2% → 13,6% → 8,1% → 5,7% → 3,1%. Desktop: 58,8% → … → 8,5% | Ưu tiên tối ưu UX mobile ở bước rơi rụng nhiều nhất | Calculated member tỷ lệ bước |
| Q6 | Sản phẩm chính nào dẫn doanh thu, lợi nhuận gộp và biên lợi nhuận qua các năm? | Orders, Revenue, Gross Profit, Gross Margin % × Primary Product × Year | Mr. Fuzzy chiếm 73% doanh thu nhưng biên lợi nhuận thấp nhất (62%). Panda và Mini Bear đạt khoảng 68% | Danh mục sản phẩm, đẩy sản phẩm biên cao | `TOPCOUNT`, `FORMAT_STRING` |
| Q7 | Tỷ lệ hoàn tiền của từng sản phẩm biến động thế nào theo quý? Quý nào bất thường? | Primary Refund Rate × Primary Product × Quarter | Mr. Fuzzy tăng vọt lên **10,6% ở Q3/2014** (2012Q3 cũng 8,3%). Panda 9% ngay quý ra mắt | Kiểm soát chất lượng, đổi nhà cung cấp | `FILTER` (quý có tỷ lệ > 8%) |
| Q8 | Khách quay lại đến từ kênh nào, và họ chuyển đổi tốt hơn khách mới bao nhiêu? | Sessions (tỷ trọng), Conversion × Visitor Type × Channel Group | 66% session của khách quay lại đến từ kênh **miễn phí** (organic, direct), trong khi khách mới chỉ 8%. Conversion của khách quay lại cao hơn | Định giá trị thương hiệu, không trả tiền quảng cáo cho khách cũ | `CROSSJOIN` |
| Q9 | Doanh nghiệp có đang giảm phụ thuộc vào quảng cáo trả phí không? Cơ cấu kênh thay đổi thế nào theo quý? | Tỷ trọng Sessions × Channel Group × Quarter | Paid Search giảm từ 99% (Q1/2012) xuống 77% (Q1/2015). Organic + Direct tăng từ 1% lên 23% | Đánh giá sức khỏe thương hiệu, lập kế hoạch ngân sách quảng cáo | Tỷ trọng so với tổng: `[Channel].CurrentMember.Parent` / `[All]` |
| Q10 | Mua kèm (cross-sell) thay đổi giá trị đơn hàng ra sao? Sản phẩm chính nào kéo được món mua kèm nào? | Cross-sell Rate, AOV × Quarter; Orders × Primary Product × Cross-sell Product | Cross-sell bắt đầu từ Q4/2013, ổn định khoảng 35% số đơn. AOV tăng từ 49,99 lên khoảng 64 | Chiến lược cross-sell, chọn cặp sản phẩm | Ma trận Primary × Cross-sell, `NON EMPTY` |

**Đã bỏ:** câu "theo khung giờ và thứ trong tuần" vì tỷ lệ chuyển đổi gần như không đổi (6,5–7,0%) ở mọi giờ và mọi ngày, nên không dẫn tới quyết định gì. Vì vậy **bỏ luôn `Dim_Hour`** khỏi schema.

**Measure bổ sung cho cube** (tính từ measure đã có, không cần thêm cột):
- `Cross-sell Rate = ([Items Purchased] − [Is Order]) / [Is Order]` (mỗi đơn tối đa 2 món)
- `Primary Refund Rate = [Primary Refund Items] / [Is Order]`
- `Session Share = [Session Count] / ([Session Count], [Channel].[All])`

---

## PHẦN C — LỘ TRÌNH CHI TIẾT

**Quy ước chung**
- **[Bạn]** = thao tác GUI cần người làm và chụp hình. **[Claude]** = mình làm: viết SQL, script, kiểm tra số, soạn văn bản.
- Database DW: `FuzzyFactoryDW`. SSAS DB: `FuzzyFactory_SSAS`. Cube: `FuzzyFactory`.
- **Tên hình:** `1_Report/images/C<chương>_<số 2 chữ số>_<mô-tả>.png`, ví dụ `C2_07_dft_load_staging.png`. Chụp bằng `Win+Shift+S` rồi lưu ngay. Từ tên hình, Claude sẽ tự ráp ảnh và chú thích vào docx.
- Mỗi bước có **Checklist hình**. Chưa đủ hình thì chưa qua bước sau.

---

### BƯỚC 0 — Chuẩn bị cấu trúc thư mục (~20 phút)

**Tổng quan:** dựng sẵn cấu trúc thư mục đúng như yêu cầu nộp bài, để mọi đường dẫn về sau trỏ đúng chỗ ngay từ đầu.
**Mục tiêu:** thư mục `Project` có 6 thư mục con đúng tên. Dataset nằm trong `2_Dataset`.
**Kiểm tra:** `Get-ChildItem` thấy đủ 6 thư mục. Chưa có đường dẫn nào trỏ tới `Dataset` cũ.

1. [Claude] Tạo các thư mục:
   ```
   Project/
   ├─ 1_Report/        (docx, pdf, images/)
   ├─ 2_Dataset/       (7 file CSV, đổi tên từ Dataset/)
   ├─ 3_SSIS/          (solution SSIS + sql/ chứa script DDL và kiểm tra)
   ├─ 4_SSAS/          (project SSAS, mdx/, Excel/, PowerBI/)
   ├─ 5_DataMining/    (notebook .ipynb, data/, outputs/)
   └─ 6_Videos/
   ```
2. [Claude] Đổi tên `Dataset` → `2_Dataset`. **Phải làm trước khi tạo Flat File Connection.**
3. [Bạn] Quyết định nhóm có mấy người và hạn nộp, để chia việc theo lịch ở Phần D.

---

### BƯỚC 1 — Chốt thiết kế (~1–2 giờ)

**Tổng quan:** chốt schema (B1), quy tắc phân kênh và 10 câu hỏi (B2) **trước khi** viết dòng SQL nào. Đổi thiết kế sau khi đã làm SSIS/SSAS thì phải làm lại rất nhiều.
**Mục tiêu:** có bản thiết kế được duyệt: danh sách bảng, cột, kiểu dữ liệu, khóa, 10 câu hỏi.
**Kiểm tra:** với mỗi câu hỏi, chỉ ra được nó dùng measure nào và dimension nào trong schema. Có câu nào không chỉ ra được thì sửa câu hỏi hoặc sửa schema ngay lúc này.

1. [Claude] Viết đặc tả bảng: tên cột, kiểu, PK/FK, nguồn, quy tắc biến đổi. Lưu vào `3_SSIS/sql/00_design.md`.
2. [Claude] Vẽ sơ đồ schema thành PNG cho báo cáo: `1_Report/images/C1_02_snowflake_schema.png`.
3. [Claude] Với mỗi câu hỏi, tính trước đáp án bằng pandas. Đây là **đáp án chuẩn** để đối chiếu cube về sau.
4. [Bạn] Duyệt 10 câu hỏi. Có thể đổi câu, nhưng mỗi câu phải trả lời được bằng cả Browser, MDX, Excel và Power BI.

---

### BƯỚC 2 — Tạo database và bảng (~1 giờ)

**Tổng quan:** tạo DB `FuzzyFactoryDW` gồm các bảng staging (`stg_*`) và bảng DW (`Dim_*`, `Fact_Session`) có **FK đầy đủ**. Có FK thì SSAS tự nhận quan hệ ở Bước 7.
**Mục tiêu:** có 2 script chạy lại được nhiều lần: `01_drop_all.sql` (xóa theo thứ tự con→cha) và `02_create_all.sql`. Cả hai sẽ được nhúng vào Execute SQL Task.
**Kiểm tra:** chạy `01` rồi `02` hai lần liên tiếp không lỗi. Trong SSMS, mở *Database Diagrams* thấy đúng hình snowflake ở B1.

1. [Claude] Viết `3_SSIS/sql/01_drop_all.sql`, `02_create_all.sql`, `03_checks.sql` (các câu kiểm tra theo số đối soát A2).
2. [Bạn] Mở **SSMS 22** → Connect `localhost` (Windows Authentication; nếu báo lỗi chứng chỉ thì tick *Trust server certificate*) → New Query → `CREATE DATABASE FuzzyFactoryDW;`
3. [Bạn] Mở và chạy `01`, rồi `02` (F5). Refresh để thấy các bảng.
4. [Bạn] Database Diagrams → New Diagram → thêm tất cả bảng Dim/Fact → chụp hình.

**Checklist hình:** `C2_01_create_db.png`, `C2_02_db_diagram.png`

---

### BƯỚC 3 — SSIS (1): Project, kết nối, nạp staging (~2–3 giờ)

**Tổng quan:** tạo project SSIS. Control Flow mở đầu bằng 2 Execute SQL Task (DROP, CREATE), sau đó 1 Data Flow nạp 6 file CSV vào 6 bảng `stg_*`.
**Mục tiêu:** 6 bảng staging có số dòng **khớp chính xác** với CSV.
**Kiểm tra** (chạy `03_checks.sql` phần staging):

| Bảng staging | Số dòng phải khớp |
|---|---|
| stg_website_sessions | 472.871 |
| stg_website_pageviews | 1.188.124 |
| stg_orders | 32.313 |
| stg_order_items | 40.025 |
| stg_order_item_refunds | 1.731 |
| stg_products | 4 |

1. [Bạn] Mở **Visual Studio 2026** → Create a new project → **Integration Services Project** → Name `FuzzyFactory_SSIS`, Location `...\Project\3_SSIS` → Create.
2. [Bạn] Solution Explorer → chuột phải project → Properties → Configuration Properties → General → **TargetServerVersion = SQL Server 2022**.
3. [Bạn] Đổi tên `Package.dtsx` → `Load_FuzzyFactoryDW.dtsx`.
4. [Bạn] Connection Managers (vùng dưới) → chuột phải → New OLE DB Connection → New → Provider **Microsoft OLE DB Driver for SQL Server** → Server `localhost` → Windows Auth → Database `FuzzyFactoryDW` → Test Connection. Nếu lỗi chứng chỉ thì vào All → `Trust Server Certificate = True`.
5. [Bạn] Tạo 6 **Flat File Connection**, mỗi file 1 cái: `FF_Sessions`, `FF_Pageviews`, `FF_Orders`, `FF_OrderItems`, `FF_Refunds`, `FF_Products`. Với mỗi cái:
   - General: chọn file trong `2_Dataset`, Code page **65001 (UTF-8)**, tick *Column names in the first data row*, Text qualifier `"`.
   - Advanced: đặt kiểu cột. Id: `DT_I4`. `created_at`: `DT_DBTIMESTAMP`. Tiền: `DT_NUMERIC(10,2)`. Chữ: `DT_STR(255)`. **Giữ nguyên chữ "NULL"** ở sessions, Bước 4 mới xử lý.
6. [Bạn] Kéo **Execute SQL Task** `DROP ALL TABLES` (dán `01_drop_all.sql`), rồi `CREATE ALL TABLES` (dán `02_create_all.sql`). Nối mũi tên xanh.
7. [Bạn] Kéo **Data Flow Task** `LOAD STAGING`. Bên trong làm 6 cặp *Flat File Source → OLE DB Destination* (Table or view – fast load → `stg_*`) → kiểm tra Mappings.
8. [Bạn] Start (F5) → các khối hiện tích xanh → chụp hình → chạy kiểm tra trong SSMS.

**Checklist hình:** connection manager, 1 hình Flat File Advanced, Control Flow, Data Flow LOAD STAGING sau khi chạy (có số dòng), kết quả câu kiểm tra.

---

### BƯỚC 4 — SSIS (2): Tổng hợp pageview và làm sạch session (~3 giờ)

**Tổng quan:** đây là **phần SSIS đắt giá nhất** để trình bày. Gom 1,19 triệu pageview về cấp session (số trang, bounce, landing page, các cờ phễu). Phân loại kênh cho từng session. Kết quả là bảng trung gian `stg_session_clean`, mỗi dòng là một session.
**Mục tiêu:** `stg_session_clean` có 472.871 dòng, mỗi dòng có đủ: kênh 3 tầng (+ ad content), landing, pageview_count, các cờ phễu.
**Kiểm tra:**

| Chỉ số | Phải bằng |
|---|---|
| SUM(pageview_count) | 1.188.124 |
| SUM(is_bounce) | 211.640 |
| SUM(reached_cart) | 94.953 |
| SUM(reached_billing) | 52.058 |
| Số tổ hợp kênh khác nhau | 9 |
| Số landing page khác nhau | 6 |

1. [Bạn] Data Flow `AGG PAGEVIEWS`:
   OLE DB Source (`stg_website_pageviews`)
   → **Derived Column** (`is_products`, `is_product_page`, `is_cart`, `is_shipping`, `is_billing` = 1/0 theo `pageview_url`; Claude soạn sẵn biểu thức)
   → **Aggregate** (Group by `website_session_id`; Count = `pageview_count`; Minimum `website_pageview_id` = `first_pv_id`; Maximum cho từng cờ)
   → **Lookup** (`first_pv_id` → `stg_website_pageviews.website_pageview_id`, lấy `pageview_url` làm `landing_url`)
   → Derived Column `is_bounce = pageview_count == 1 ? 1 : 0`
   → OLE DB Destination `stg_session_pv`.
2. [Bạn] Data Flow `CLEAN SESSIONS`:
   OLE DB Source (`stg_website_sessions`)
   → **Derived Column** áp dụng quy tắc phân kênh ở B1, tạo `channel_group`, `source_name`, `campaign_name`, `ad_content`, `channel_code`, `visitor_type`, `date_key`
   → **Lookup** `stg_session_pv` theo `website_session_id` (Full cache)
   → OLE DB Destination `stg_session_clean`.
3. [Bạn] Nối: `LOAD STAGING` → `AGG PAGEVIEWS` → `CLEAN SESSIONS`. Chạy, chụp hình, kiểm tra.

**Checklist hình:** Derived Column (biểu thức), Aggregate Editor, Lookup (Columns), 2 Data Flow sau khi chạy, kết quả kiểm tra.

---

### BƯỚC 5 — SSIS (3): Nạp các Dimension (~3–4 giờ)

**Tổng quan:** nạp 11 bảng Dim. Nhánh snowflake phải nạp **từ cha xuống con**, dùng Lookup để lấy khóa cha.
**Mục tiêu:**

| Bảng | Số dòng |
|---|---|
| Dim_ChannelGroup | 4 |
| Dim_Source | 6 |
| Dim_Campaign | 9 |
| Dim_Date | 1.096 |
| Dim_Device | 2 |
| Dim_VisitorType | 2 |
| Dim_LandingPage | 6 |
| Dim_Product | 5 |
| Dim_OrderMix | 17 |

**Kiểm tra:** số dòng như bảng trên. Không có khóa cha nào NULL. Join ngược từ Campaign lên ChannelGroup ra đủ 9 dòng đúng như bảng quy tắc.

1. [Bạn] Mỗi Dim là 1 Data Flow, chung một khuôn: OLE DB Source (`SELECT` cột cần) → **Sort** (tick *Remove rows with duplicate sort values*) hoặc **Aggregate** (Group by) → [Lookup khóa cha nếu là bảng con] → [Derived Column nếu có cột suy ra] → OLE DB Destination.
   - `DIM_CHANNELGROUP` → `DIM_SOURCE` (Lookup ChannelGroupKey) → `DIM_CAMPAIGN` (Lookup SourceKey).
   - `DIM_DATE`: Source lấy distinct `CAST(created_at AS date)` → Derived Column (`YEAR`, `MONTH`, `DATEPART("q",…)`, `DATEPART("dw",…)`, tên tháng và tên thứ) → Destination.
   - `DIM_DEVICE`, `DIM_VISITORTYPE`, `DIM_LANDINGPAGE` (Derived Column `PageType`).
   - `DIM_PRODUCT`: `stg_products` + Lookup giá và COGS từ `stg_order_items` (đã Aggregate).
   - `DIM_ORDERMIX`: trước hết dùng Execute SQL Task chèn dòng `0 = No Order`. Sau đó Data Flow lấy các tổ hợp primary × cross-sell từ `stg_order_items`, có 16 dòng.
2. [Bạn] Đặt các Dim độc lập (không phụ thuộc nhau) chạy song song, chuỗi snowflake chạy tuần tự. Chạy, chụp hình, kiểm tra.

**Checklist hình:** 1 hình đầy đủ cho mỗi kiểu (Sort/Aggregate, Lookup khóa cha, Derived Column của Date), Control Flow tổng, kết quả kiểm tra.
**Lưu ý số trang:** báo cáo chỉ trình bày chi tiết **3 Dim đại diện** (Campaign: snowflake + Lookup; Date: Derived Column; OrderMix: Aggregate). Các Dim còn lại gói trong 1 bảng tóm tắt.

---

### BƯỚC 6 — SSIS (4): Nạp Fact_Session và ràng buộc thứ tự (~2–3 giờ)

**Tổng quan:** nạp fact từ `stg_session_clean` LEFT JOIN đơn hàng và hoàn tiền. Thay khóa tự nhiên bằng khóa thay thế qua các Lookup.
**Mục tiêu:** Fact_Session đúng 472.871 dòng, không có FK nào NULL, khớp toàn bộ số đối soát.
**Kiểm tra** (bắt buộc khớp 100%):

| Chỉ số | Phải bằng |
|---|---|
| COUNT(*) | 472.871 |
| SUM(IsOrder) | 32.313 |
| SUM(ItemsPurchased) | 40.025 |
| SUM(Revenue) | 1.938.509,75 |
| SUM(COGS) | 722.370,25 |
| SUM(RefundItems) | 1.731 |
| SUM(RefundAmount) | 85.338,69 |
| SUM(PrimaryRevenue + CrossSellRevenue) | = SUM(Revenue) |

1. [Claude] Viết câu SQL cho OLE DB Source: session + đơn + món chính/kèm + hoàn tiền gom theo đơn.
2. [Bạn] Data Flow `LOAD FACT_SESSION`: OLE DB Source (SQL command)
   → Derived Column (`IsOrder`, thay NULL bằng 0 qua `REPLACENULL`, `SessionCount = 1`)
   → Lookup `Dim_Campaign` (theo `channel_code`) → Lookup `Dim_Device` → Lookup `Dim_VisitorType` → Lookup `Dim_LandingPage` → Lookup `Dim_OrderMix`
   → OLE DB Destination `Fact_Session`.
   Ở mỗi Lookup đặt *Specify how to handle rows with no matching entries* = **Redirect rows to no match output**, nối nhánh đó ra một Flat File `rejects.csv`. File này phải rỗng; đây cũng là bằng chứng kiểm soát chất lượng để đưa vào báo cáo.
3. [Bạn] Hoàn thiện Control Flow: `DROP → CREATE → LOAD STAGING → AGG PAGEVIEWS → CLEAN SESSIONS → [các Dim] → LOAD FACT`. Chạy **toàn bộ package từ đầu** một lần nữa để chứng minh chạy lại được.
4. [Bạn] Chụp Control Flow hoàn chỉnh (tích xanh hết) và kết quả kiểm tra.

**Checklist hình:** SQL command của Source, Lookup (Columns), Data Flow fact sau khi chạy (có số dòng), Control Flow toàn bộ, kết quả kiểm tra.

---

### BƯỚC 7 — SSAS: Dựng cube (~4–5 giờ)

**Tổng quan:** project Multidimensional gồm Data Source → DSV → các Dimension (hierarchy, attribute relationship) → Cube → Calculations → Deploy.
**Mục tiêu:** cube `FuzzyFactory` deploy và process thành công. Duyệt được mọi hierarchy. Calculated measure hiển thị đúng định dạng %, $.
**Kiểm tra:** ở tab Browser, kéo Sessions và Revenue ra tổng phải là 472.871 và 1.938.509,75. Conversion Rate tổng = **6,83%**. Drill Paid Search → gsearch → nonbrand ra 6,66%.

1. [Bạn] Trong SSMS cấp quyền: Security → Logins → New Login → `NT Service\MSSQLServerOLAPService` → User Mapping → `FuzzyFactoryDW` tick `db_datareader`.
2. [Bạn] VS 2026 → New project → **Analysis Services Multidimensional Project** → `FuzzyFactory_SSAS` tại `4_SSAS`.
3. [Bạn] Data Sources → New → Provider **Microsoft OLE DB Driver for SQL Server** → `localhost` / `FuzzyFactoryDW` → Impersonation: **Use the service account**.
4. [Bạn] Data Source Views → New → thêm 12 bảng Dim/Fact (không thêm `stg_*`) → kiểm tra các đường quan hệ hiện đủ (nhờ FK ở Bước 2).
5. [Bạn] Dimensions → New (Use existing table):
   - **Date**: hierarchy `Year → Quarter → Month → Date`. Attribute Month: KeyColumns = (Year, Month), NameColumn = MonthName. Thiết lập Attribute Relationships Date→Month→Quarter→Year.
   - **Channel** (snowflake): chọn Dim_Campaign, trình hướng dẫn gợi ý các bảng liên quan thì tick cả Source, ChannelGroup. Hierarchy `Channel Group → Source → Campaign`, Ad Content là thuộc tính. Attribute Source/Campaign dùng **KeyColumns là khóa** (vì tên `brand`, `nonbrand`, `gsearch` lặp ở nhiều nhánh cha).
   - **Order Mix** (snowflake lên Product): hierarchy `Primary Product → Cross-sell Product`.
   - **Landing Page** (`Page Type → Landing Url`), **Device**, **Visitor Type**.
6. [Bạn] Cubes → New Cube → measure group `Fact Session` → chọn các measure → thêm measure **Unique Users** = Distinct Count trên UserID (tự tạo measure group riêng).
7. [Bạn] Tab **Calculations** → New Calculated Member. Claude soạn sẵn toàn bộ script, ví dụ:
   `[Measures].[Conversion Rate] = IIF([Measures].[Session Count]=0, NULL, [Measures].[Is Order]/[Measures].[Session Count])`, FORMAT_STRING `"Percent"`.
8. [Bạn] Project Properties → Deployment → Server `localhost`, Database `FuzzyFactory_SSAS` → chuột phải project → **Deploy** → kiểm tra trên tab Browser.

**Checklist hình:** Data Source, DSV, Dimension structure + hierarchy + attribute relationships (Date, Channel), Cube structure, Calculations, Deploy thành công, Browser kiểm tra tổng.

---

### BƯỚC 8 — Kiểm chứng cube (~1 giờ)

**Tổng quan:** đối chiếu số trong cube với đáp án chuẩn đã tính bằng pandas ở Bước 1.3.
**Mục tiêu:** 10/10 câu hỏi cho kết quả cube khớp đáp án chuẩn (sai số làm tròn ≤ 0,01%).
**Kiểm tra:** bảng đối chiếu `4_SSAS/mdx/verify_report.md`.

1. [Claude] Viết 10 file MDX vào `4_SSAS/mdx/Q01.mdx` … `Q10.mdx`.
2. [Claude] Chạy MDX trực tiếp lên `localhost` qua PowerShell (provider MSOLAP), so với đáp án pandas, ghi bảng đối chiếu.
3. [Bạn] Nếu có lệch: thường là KeyColumns sai (Bước 7.5) hoặc calculated member sai. Sửa, Deploy lại, chạy lại.

---

### BƯỚC 9 — 10 câu hỏi: Cube Browser + MDX + Pivot Excel (~5–6 giờ)

**Tổng quan:** với mỗi câu, thực hiện 3 cách: (a) kéo thả trong Browser, (c) chạy MDX, (d) Pivot Excel. Chụp kết quả.
**Mục tiêu:** 30 hình kết quả cùng 1 file Excel `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx` gồm 10 sheet `Q01`…`Q10`.
**Kiểm tra:** cả 3 cách ra **cùng con số** cho mỗi câu.

1. [Bạn] **Browser:** VS → mở cube → tab Browser → Clear → kéo measure và hierarchy theo hướng dẫn từng câu của Claude → chụp `C4_Qxx_a_browser.png`.
2. [Bạn] **MDX:** SSMS → Connect → Server type **Analysis Services** → `localhost` → New Query (MDX) → chọn DB `FuzzyFactory_SSAS` → dán `Qxx.mdx` → Execute → chụp `C4_Qxx_c_mdx.png` (gồm cả code lẫn kết quả trong 1 hình).
3. [Bạn] **Excel:** Data → Get Data → From Database → **From Analysis Services** → `localhost` → chọn cube `FuzzyFactory` → PivotTable Report. Mỗi câu 1 sheet, đặt Rows/Columns/Values/Filters theo hướng dẫn. Định dạng % và $ → chụp `C4_Qxx_d_excel.png`.
4. [Claude] Soạn phần **Nhận xét** cho từng câu từ con số thật, gắn với quyết định ở B2 (3–5 câu, có số cụ thể).

---

### BƯỚC 10 — Power BI (~4–5 giờ)

**Tổng quan:** báo cáo Power BI kết nối **Live** tới cube. Mỗi câu hỏi có ít nhất 1 visual. Gom thành 4 trang theo chủ đề.
**Mục tiêu:** file `4_SSAS/PowerBI/FuzzyFactory.pbix` có 4 trang và slicer dùng chung, mỗi visual ghi tiêu đề có mã câu (Qxx).
**Kiểm tra:** số trên card và visual khớp Bước 8. Slicer Year, Device, Channel Group hoạt động trên mọi visual của trang.

1. [Bạn] Power BI Desktop → Get data → **Analysis Services** → Server `localhost`, Database `FuzzyFactory_SSAS` → **Connect live** → chọn cube.
2. [Bạn] Dựng 4 trang (Claude gửi sẵn đặc tả từng visual: loại biểu đồ, trục, measure):
   - Trang 1 *Tổng quan tăng trưởng*: Q1 (line + KPI cards).
   - Trang 2 *Hiệu quả marketing*: Q2 (decomposition tree hoặc matrix drill), Q3 (clustered column), Q8 (stacked bar), Q9 (100% stacked area theo quý).
   - Trang 3 *Hành vi trên website*: Q4 (matrix Landing × Quarter có slicer Device, conditional formatting), Q5 (**Funnel chart**).
   - Trang 4 *Sản phẩm và chất lượng*: Q6 (combo chart), Q7 (line theo quý), Q10 (matrix Primary × Cross-sell).
3. [Bạn] Thêm slicer, đồng bộ slicer giữa các trang (View → Sync slicers), đặt tiêu đề, chọn theme thống nhất.
4. [Bạn] Chụp mỗi trang 1 hình toàn trang và mỗi câu 1 hình cắt: `C4_Qxx_b_powerbi.png`.

---

### BƯỚC 11 — Data mining (~5–6 giờ)

**Tổng quan:** dự báo **doanh thu theo tuần** bằng 2 thuật toán, **Linear Regression** và **SARIMA**, rồi so sánh để chọn mô hình dùng lập kế hoạch. Notebook đọc dữ liệu **từ DW** (Fact_Session + Dim_Date) để thể hiện kho dữ liệu được tái sử dụng. Không tạo fact mới.
**Mục tiêu:** `5_DataMining/FuzzyFactory_Forecast.ipynb` chạy được từ đầu đến cuối. Có so sánh 2 thuật toán bằng MAE, RMSE, MAPE trên 28 tuần test, có dự báo 12 tuần sau 03/2015 kèm khoảng tin cậy, và có diễn giải kinh doanh.
**Kiểm tra:** Restart & Run All không lỗi. Tổng doanh thu đọc từ DW = 1.938.509,75. SARIMA tốt hơn Linear Regression (kỳ vọng MAPE khoảng 16–17% so với khoảng 25%). Có biểu đồ thực tế so với dự báo của cả 2 mô hình trên cùng một trục.

1. [Bạn hoặc Claude] Chạy `pip install pyodbc`.
2. [Claude] Viết notebook:
   1. **Đọc dữ liệu:** kết nối `localhost/FuzzyFactoryDW`, `SUM(Revenue)` theo tuần từ Fact_Session JOIN Dim_Date. Bỏ tuần đầu và tuần cuối vì không đủ 7 ngày. Còn 155 tuần.
   2. **Khám phá dữ liệu (EDA):** biểu đồ chuỗi, phân rã xu hướng và mùa vụ (seasonal decompose), đánh dấu các mốc ra mắt sản phẩm và mùa lễ.
   3. **Chia dữ liệu theo thời gian, không xáo trộn:** train đến 31/08/2014 (127 tuần), test 28 tuần.
   4. **Mô hình 1, Linear Regression:** đặc trưng gồm xu hướng (chỉ số tuần), mùa vụ Fourier (sin/cos chu kỳ 52 tuần) và biến cờ mùa lễ (20/11–24/12, nửa đầu tháng 2). Diễn giải hệ số.
   5. **Mô hình 2, SARIMA:** áp dụng trên log(doanh thu). Chọn bậc `(p,d,q)(P,D,Q,52)` bằng AIC trên tập train, thử khoảng vài chục cấu hình. Kiểm tra tính dừng (ADF), đọc ACF/PACF, kiểm tra phần dư (Ljung-Box).
   6. **Đánh giá:** MAE, RMSE, MAPE trên tập test. Thêm cách đoán ngây thơ "bằng cùng kỳ năm trước" làm mốc tham chiếu.
   7. **Dự báo:** train lại mô hình thắng trên toàn bộ dữ liệu, dự báo 12 tuần tới kèm khoảng tin cậy 95%.
   8. **Xuất kết quả:** lưu `5_DataMining/outputs/forecast.csv`. Tùy chọn nạp ngược vào Power BI.
3. [Bạn] Chạy lại notebook trên máy, chụp các hình chính: chuỗi gốc, phân rã, ACF/PACF, bảng so sánh, biểu đồ dự báo.
4. *(Dự phòng)* Nếu giảng viên chấp nhận Holt-Winters, có thể thêm vào như mốc tham chiếu thứ ba (MAPE khoảng 11%). Không thay cặp chính.

---

### BƯỚC 12 — Viết báo cáo, tối đa 100 trang (~8–10 giờ)

**Tổng quan:** ráp báo cáo theo đúng thứ tự yêu cầu, giữ ngân sách trang.
**Mục tiêu:** `1_Report/BaoCao_DoAn_BI.docx` và `.pdf` ≤ 100 trang, có mục lục, danh mục hình và bảng tự động, hình có chú thích.
**Kiểm tra:** PDF ≤ 100 trang. Mọi hình đều được nhắc tới trong văn bản. Đủ 10 câu × 4 cách. Có 2 thuật toán.

**Ngân sách trang:**

| Phần | Trang |
|---|---|
| Bìa, nhận xét GV, mục lục, danh mục hình/bảng, từ viết tắt | 7 |
| Ch.1 Tổng quan dữ liệu, bài toán DSS, schema, 10 câu hỏi | 9 |
| Ch.2 SSIS (mục 1 của yêu cầu) | 18 |
| Ch.3 Schema và dựng cube (2a) | 10 |
| Ch.4 Phân tích 10 câu: mỗi câu gồm Browser, Power BI (2b), MDX (2c), Excel (2d), nhận xét. **~4 trang/câu** | 42 |
| Ch.5 Data mining (3) | 10 |
| Ch.6 Kết luận, tài liệu tham khảo | 3 |
| **Tổng** | **99** |

**Mẹo giữ trang:** thao tác GUI chỉ mô tả **một lần** ở Ch.3. Trong Ch.4, mỗi câu chỉ ghi "cách bố trí" bằng 1 dòng. Cắt sát vùng kết quả khi chụp. Đặt 2 hình nhỏ cạnh nhau. Code MDX dùng font 9pt.

1. [Claude] Soạn toàn bộ phần chữ (Ch.1–6) với số liệu thật, ráp hình từ `1_Report/images/` theo tên, tạo caption, tạo bảng. Xuất docx bằng skill docx.
2. [Bạn] Mở Word → References → cập nhật Mục lục, Danh mục hình (Update Field) → soát chính tả, căn lề, bìa → File → Save As PDF.
3. [Claude] Kiểm tra lại PDF: số trang, hình bị thiếu, câu chưa đủ 4 cách.

---

### BƯỚC 13 — Video (bonus) và nộp Google Drive (~3–4 giờ)

**Tổng quan:** quay demo và đóng gói đúng cấu trúc thư mục nộp bài.
**Mục tiêu:** Drive có đủ 6 thư mục và đã chia sẻ cho `phungntk@uit.edu.vn`.
**Kiểm tra:** mở link ở chế độ ẩn danh bằng tài khoản khác, thấy đủ file (hoặc nhờ bạn cùng nhóm mở thử).

1. [Bạn] Quay video (Xbox Game Bar `Win+Alt+R` hoặc OBS), mỗi video 3–6 phút: SSIS chạy toàn bộ, SSAS deploy + browse, MDX/Excel, Power BI tương tác, notebook. Lưu vào `6_Videos`.
2. [Claude] Viết `README.md` ở gốc: thứ tự chạy, yêu cầu môi trường, lưu ý file .pbix là Live connection.
3. [Bạn] Dọn thư mục `bin/obj` của project trước khi nén (Claude liệt kê cụ thể).
4. [Bạn] Upload lên Google Drive → chia sẻ quyền **Viewer** (hoặc theo yêu cầu GV) cho `phungntk@uit.edu.vn` → nộp link. *Bạn tự thực hiện bước chia sẻ.*

---

## PHẦN D — TỔNG THỜI GIAN VÀ THỨ TỰ PHỤ THUỘC

```
B0 → B1 → B2 → B3 → B4 → B5 → B6 → B7 → B8 → B9 ─┬→ B12 → B13
                                              B10 ─┤
                         (sau B6 làm song song) B11 ─┘
```

| Bước | Giờ ước tính |
|---|---|
| B0–B2 Chuẩn bị, thiết kế, DB | 3–4 |
| B3–B6 SSIS | 10–13 |
| B7–B8 SSAS + kiểm chứng | 5–6 |
| B9 3 cách × 10 câu | 5–6 |
| B10 Power BI | 4–5 |
| B11 Data mining | 5–6 |
| B12 Báo cáo | 8–10 |
| B13 Video + nộp | 3–4 |
| **Tổng** | **~45–55 giờ** |

Nhóm 2 người: sau B6, một người làm B11 (chỉ cần DW), người kia làm B7→B10. Cách chia này rút ngắn được khoảng 10 giờ.

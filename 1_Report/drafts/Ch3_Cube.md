# CHƯƠNG 3. LƯỢC ĐỒ SNOWFLAKE VÀ QUÁ TRÌNH DỰNG CUBE

> Bản nháp của A (Khải Hưng). B ráp vào docx. Hình ghi **[CẦN CHỤP]** là hình chưa có.

## 3.1. Lược đồ snowflake

Kho có **một bảng fact** `Fact_Session` (mỗi dòng là 1 session) và 9 bảng Dim. Hai nhánh được chuẩn hóa thành snowflake vì đó là phân cấp chặt (mỗi con chỉ thuộc một cha):

- **Kênh:** `Dim_Campaign → Dim_Source → Dim_ChannelGroup` (9 → 6 → 4). Tên nguồn bị lặp ở hai nhánh (gsearch trả phí và gsearch organic là 2 dòng khác nhau), nên mỗi tầng có khóa riêng.
- **Sản phẩm:** `Dim_OrderMix → Dim_Product` (17 → 5). Order Mix giữ được thông tin sản phẩm mua kèm của mỗi đơn mà không cần thêm bảng fact thứ hai.

Bốn Dim còn lại để phẳng: `Dim_Date`, `Dim_Device`, `Dim_VisitorType`, `Dim_LandingPage`.

*Hình 3.1. Lược đồ snowflake của kho FuzzyFactoryDW.* **[CẦN VẼ: C3_01_snowflake.png, có thể dùng Database Diagram của SSMS]**

## 3.2. Project SSAS

Project Analysis Services **Multidimensional**: `4_SSAS/FuzzyFactory_SSAS/` (mở `FuzzyFactory_SSAS.slnx`). Deploy lên `localhost`, database `FuzzyFactory_SSAS`, cube `FuzzyFactory`.

### 3.2.1. Data Source và Data Source View

- **Data Source `FuzzyFactoryDW`:** provider Microsoft OLE DB Driver for SQL Server (MSOLEDBSQL), `localhost`, Windows Authentication. Impersonation: **Use the service account**. Tài khoản dịch vụ SSAS (`NT Service\MSSQLServerOLAPService`) được cấp login và quyền `db_datareader` trên `FuzzyFactoryDW` để Process đọc được dữ liệu.
- **Data Source View `FuzzyFactoryDW`:** 10 bảng và 9 quan hệ, đúng với khóa ngoại trong kho: 6 quan hệ từ Fact_Session tới các Dim, cùng 3 quan hệ snowflake (Campaign → Source, Source → ChannelGroup, OrderMix → Product).

### 3.2.2. Dimension

| Dimension | Bảng nguồn | Thuộc tính | Hierarchy |
|---|---|---|---|
| Date | Dim_Date | Date (khóa DateKey, tên FullDate), Month, Quarter, Year, Month Name, Day Of Week, Week Start | **Calendar**: Year → Quarter → Month → Date |
| Channel | Dim_Campaign + Dim_Source + Dim_ChannelGroup | Campaign (khóa), Ad Content, Source, Channel Group | **Channel Hierarchy**: Channel Group → Source → Campaign |
| Device | Dim_Device | Device Type | |
| Visitor Type | Dim_VisitorType | Visitor Type | |
| Landing Page | Dim_LandingPage | Landing Url (khóa), Page Type | **Landing**: Page Type → Landing Url |
| Order Mix | Dim_OrderMix + Dim_Product | Order Mix (khóa), Primary Product, Cross Sell Product | **Product Mix**: Primary Product → Cross Sell Product |

Các điểm cấu hình quan trọng:

- **KeyColumns là khóa, NameColumn là tên** cho Source và Campaign. Tên `brand`, `nonbrand` có ở cả gsearch lẫn bsearch, tên `gsearch` có ở cả Paid Search lẫn Organic Search. Nếu dùng tên làm khóa, SSAS sẽ gộp nhầm các thành viên trùng tên.
- **Attribute Relationship** khai báo đúng phân cấp: Date → Month → Quarter → Year, Campaign → Source → Channel Group. Quan hệ đặt kiểu **Rigid** vì dữ liệu lịch sử không đổi. Khai báo đúng quan hệ giúp hierarchy là *natural hierarchy* và SSAS tạo được aggregation hiệu quả.
- Thuộc tính sắp theo khóa (`OrderBy = Key`) để tháng, quý hiện đúng thứ tự thời gian.

![Dimension Channel](../images/C3_03_dim_channel_hierarchy.png)

*Hình 3.2. Dimension Channel: hierarchy Channel Group → Source → Campaign trên ba bảng snowflake.*

![Attribute Relationships](../images/C3_04_dim_channel_attr_rel.png)

*Hình 3.3. Attribute Relationships của dimension Channel.*

### 3.2.3. Cube và measure

Cube `FuzzyFactory` có 6 dimension và 2 measure group, cùng lấy từ bảng `Fact_Session`:

- **Fact Session:** 18 measure cộng dồn (Sum): Session Count, Pageview Count, Is Bounce, Reached Products, Reached Product Page, Reached Cart, Reached Shipping, Reached Billing, Is Order, Items Purchased, Revenue, COGS, Primary Revenue, Cross Sell Revenue, Refund Items, Primary Refund Items, Cross Sell Refund Items, Refund Amount.
- **Fact Session Users:** 1 measure **Distinct Count** `Unique Users` trên cột UserID. Measure Distinct Count được đặt ở measure group riêng theo khuyến nghị của SSAS, vì nó làm partition lớn hơn và xử lý chậm hơn nếu để chung.

Mọi dimension nối với fact ở mức khóa (Regular relationship). Lưu trữ MOLAP.

![Cube Structure](../images/C3_02_cube_structure.png)

*Hình 3.4. Cube Structure: measure group Fact Session, 6 dimension và Data Source View.*

### 3.2.4. Calculated member

Theo quyết định của nhóm, **mọi tỷ lệ là calculated member tính bằng tổng chia tổng**, không bao giờ lấy trung bình hay cộng dồn một cột tỷ lệ. Ví dụ tỷ lệ chuyển đổi của một quý là tổng số đơn của quý chia tổng số session của quý, chứ không phải trung bình tỷ lệ của các ngày. Các phép chia dùng `IIF(... = 0, NULL, ...)` để tránh lỗi chia cho 0.

| Calculated member | Công thức | Định dạng |
|---|---|---|
| Conversion Rate | Is Order / Session Count | Percent |
| Bounce Rate | Is Bounce / Session Count | Percent |
| Pages per Session | Pageview Count / Session Count | #,##0.00 |
| Revenue per Session | Revenue / Session Count | Currency |
| AOV | Revenue / Is Order | Currency |
| Gross Profit | Revenue − COGS | Currency |
| Gross Margin % | (Revenue − COGS) / Revenue | Percent |
| Items per Order | Items Purchased / Is Order | #,##0.00 |
| Cross-sell Rate | (Items Purchased − Is Order) / Is Order | Percent |
| Refund Rate | Refund Items / Items Purchased | Percent |
| Primary Refund Rate | Primary Refund Items / Is Order | Percent |
| Session Share | Session Count / (Session Count, [Channel].[Channel Hierarchy].[All]) | Percent |
| Step: Products Rate … Step: Order Rate | Tỷ lệ chuyển từ bước trước sang bước sau của phễu (6 measure) | Percent |

Toàn bộ script nằm trong `4_SSAS/mdx/00_calculations.mdx`.

![Calculations](../images/C3_06_calculations.png)

*Hình 3.5. Tab Calculations: calculated member Conversion Rate.*

## 3.3. Deploy, Process và kiểm chứng

Bấm **Start** trong Visual Studio để Build, Deploy và Process Full database `FuzzyFactory_SSAS`. Kết quả: *Deployment Completed Successfully*, 0 lỗi, 0 cảnh báo.

![Deploy](../images/C3_05_deploy.png)

*Hình 3.6. Deploy và Process cube thành công.*

Sau khi Process, nhóm so tổng của cube với các số đối soát của kho:

| Measure | Cube | Kỳ vọng |
|---|---|---|
| Session Count | 472.871 | 472.871 |
| Pageview Count | 1.188.124 | 1.188.124 |
| Is Bounce | 211.640 | 211.640 |
| Is Order | 32.313 | 32.313 |
| Items Purchased | 40.025 | 40.025 |
| Revenue | 1.938.509,75 | 1.938.509,75 |
| COGS | 722.370,25 | 722.370,25 |
| Refund Items / Refund Amount | 1.731 / 85.338,69 | 1.731 / 85.338,69 |
| Conversion Rate | 6,83% | 6,83% |

Ngoài ra, kết quả MDX của cả 10 câu hỏi (Chương 4) được so với **đáp án chuẩn** tính độc lập bằng pandas từ CSV gốc (`4_SSAS/mdx/expected/`), không đi qua SSIS hay SSAS: **10/10 câu khớp**. Như vậy cả ETL lẫn cube đều cho số đúng.

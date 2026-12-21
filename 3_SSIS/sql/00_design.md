# 00_design.md — Đặc tả kho dữ liệu FuzzyFactoryDW (hợp đồng giữa A và B)

> Đây là **hợp đồng** về tên bảng, tên cột, tên measure và hierarchy. Mọi bước sau (SSIS, SSAS, MDX, Excel, Power BI, notebook) đều dùng đúng các tên ở đây.
> Muốn đổi thì ghi đề xuất vào `TIEN_DO.md` mục 3 và chờ cả 2 người đồng ý (xem `AGENTS.md`).
> Dataset: `2_Dataset/flat/FuzzyFactory_Raw.csv`, làm sạch bằng `3_SSIS/prep/clean_dataset.py`. Script tạo bảng: `01_drop_all.sql`, `02_create_all.sql`. Script kiểm tra: `03_checks.sql`.

## 1. Luồng dữ liệu (quyết định D9)

Theo yêu cầu của giảng viên: **SSIS xử lý càng ít càng tốt** và chỉ dùng các khối trong bài lab (**Multicast, Sort**). Không dùng bảng tạm/staging, không drop/create bảng trong package, không dùng Lookup. SSIS đọc thẳng file dataset đã làm sạch.

```
2_Dataset/flat/FuzzyFactory_Raw.csv   (dataset thô, 43 cột, còn ô trống)
   │  python 3_SSIS/prep/clean_dataset.py   (tự đối soát, sai là dừng)
   ▼
3_SSIS/prep/output/FuzzyFactory_Clean.csv
   (1 file phẳng, 472.871 dòng × 59 cột: mỗi dòng là 1 session, có khóa + thuộc tính của mọi Dim + measure)
   │  SSIS: Flat File Source ──► Multicast ──► Sort (bỏ dòng trùng theo khóa) ──► OLE DB Destination
   ▼
FuzzyFactoryDW: 9 Dim + Fact_Session  (bảng tạo sẵn 1 lần bằng 02_create_all.sql trong SSMS)
```

Bảng được tạo **một lần** khi dựng kho. Package không drop/create bảng. Khối đầu tiên `CLEAR TABLES` (Execute SQL Task) chỉ `DELETE` dữ liệu cũ, bảng con trước bảng cha, nên package chạy lại được nhiều lần (để demo). `01_drop_all.sql` chỉ dùng khi đổi cấu trúc bảng.

## 2. Dataset và bước làm sạch

Dataset của đồ án là **1 file phẳng, mỗi dòng là 1 session**. File thô `2_Dataset/flat/FuzzyFactory_Raw.csv` (43 cột) được làm sạch bằng `3_SSIS/prep/clean_dataset.py` thành `FuzzyFactory_Clean.csv` (59 cột):

| Bước | Việc |
|---|---|
| 1 | Session không có đơn: cột tiền, số lượng, khóa = 0; `ProductName` = `No Order`; `LaunchDate` để trống |
| 2 | Đơn không mua kèm: `CrossSellProductName` = `None`, cột mua kèm = 0. Đơn không hoàn tiền: cột hoàn tiền = 0 |
| 3 | `AdContent` = `NULL` (organic, direct) → `none` |
| 4 | Tách `created_at` thành các cột của Dim_Date (DateKey `yyyymmdd`, ngày, tháng, quý, năm, thứ, cuối tuần, đầu tuần) |
| 5 | Thêm `SessionCount = 1`, `IsBounce` (1 trang), `IsOrder`, `MixName` |
| 6 | Sắp theo `SessionID`, tự đối soát 21 chỉ số với `AGENTS.md` mục 4. Có chỉ số sai thì dừng, không ghi file |

Định dạng file Clean: UTF-8, dấu phẩy, có dòng tiêu đề, xuống dòng CRLF, số thập phân dùng dấu chấm, ngày dạng `yyyy-mm-dd`. Ô rỗng là NULL (chỉ có `LaunchDate` của dòng No Order). Thứ tự cột: 26 cột của `Fact_Session` đứng đầu, sau đó là thuộc tính các Dim. Mỗi khóa Dim chỉ đi với đúng 1 bộ thuộc tính, nên Sort bỏ trùng theo khóa cho ra đúng bảng Dim.

### 2.1. Các kênh trong dataset (quyết định D5)

| ChannelGroupName | SourceName | CampaignName | AdContent | Ý nghĩa |
|---|---|---|---|---|
| `Paid Search` | `gsearch` / `bsearch` | `brand` / `nonbrand` | tên mẫu quảng cáo | Quảng cáo trên máy tìm kiếm |
| `Paid Social` | `socialbook` | `pilot` / `desktop_targeted` | tên mẫu quảng cáo | Quảng cáo mạng xã hội |
| `Organic Search` | `gsearch` / `bsearch` | `organic` | `none` | Vào từ máy tìm kiếm, không qua quảng cáo |
| `Direct Type-in` | `direct` | `direct` | `none` | Gõ thẳng địa chỉ |

Kết quả có đúng **9 giá trị `ChannelCode`** (`ChannelGroupName|SourceName|CampaignName`).

### 2.2. Cờ phễu

| Cột | 1 nếu session có xem trang |
|---|---|
| ReachedProducts | `/products` |
| ReachedProductPage | 1 trong 4 trang sản phẩm (`/the-original-mr-fuzzy`, `/the-forever-love-bear`, `/the-birthday-sugar-panda`, `/the-hudson-river-mini-bear`) |
| ReachedCart | `/cart` |
| ReachedShipping | `/shipping` |
| ReachedBilling | `/billing` hoặc `/billing-2` |

## 3. Package SSIS `Load_FuzzyFactoryDW.dtsx`

Cả 4 Data Flow cùng đọc `FuzzyFactory_Clean.csv` qua 1 Flat File Connection `FF_Clean`. Tách 4 Data Flow vì có FK: bảng cha phải nạp xong trước bảng con.

```
Control Flow:  CLEAR TABLES ──► LOAD DIM LEVEL 1 ──► LOAD DIM LEVEL 2 ──► LOAD DIM LEVEL 3 ──► LOAD FACT
```

| Data Flow | Bên trong | Nhánh Sort (khóa sắp xếp, tick *Remove rows with duplicate sort values*) → bảng đích |
|---|---|---|
| LOAD DIM LEVEL 1 | Flat File Source → **Multicast** → 6 nhánh | `DateKey` → Dim_Date · `DeviceKey` → Dim_Device · `VisitorTypeKey` → Dim_VisitorType · `LandingPageKey` → Dim_LandingPage · `ChannelGroupKey` → Dim_ChannelGroup · `PrimaryProductKey` → Dim_Product (map vào cột `ProductKey`) |
| LOAD DIM LEVEL 2 | Flat File Source → **Multicast** → 2 nhánh | `SourceKey` → Dim_Source · `OrderMixKey` → Dim_OrderMix |
| LOAD DIM LEVEL 3 | Flat File Source → **Sort** | `CampaignKey` → Dim_Campaign |
| LOAD FACT | Flat File Source → OLE DB Destination | 26 cột đầu → Fact_Session |

Ở mỗi Sort chỉ để *Pass Through* các cột của bảng đích (bỏ tick cột khác) để Sort tốn ít RAM. Mọi OLE DB Destination dùng *Table or view – fast load*, tick *Check constraints*.

## 4. Bảng Dimension

Khóa đã có sẵn trong dataset (không dùng IDENTITY), nên SSIS nạp thẳng mà không cần tra khóa.

| Bảng | Cột (PK in đậm) | Ghi chú | Số dòng |
|---|---|---|---|
| **Dim_ChannelGroup** | **ChannelGroupKey** INT, ChannelGroupName VARCHAR(30) UNIQUE, IsPaid BIT | | 4 |
| **Dim_Source** | **SourceKey** INT, SourceName VARCHAR(30), ChannelGroupKey → Dim_ChannelGroup | UNIQUE(ChannelGroupKey, SourceName). gsearch trả phí và gsearch organic là 2 dòng | 6 |
| **Dim_Campaign** | **CampaignKey** INT, CampaignName VARCHAR(50), AdContent VARCHAR(50), ChannelCode VARCHAR(120) UNIQUE, SourceKey → Dim_Source | Tầng lá của nhánh kênh | 9 |
| **Dim_Date** | **DateKey** INT (yyyymmdd), FullDate DATE, DayOfMonth, Month, MonthName VARCHAR(10), MonthLabel CHAR(7) (`2014-01`), Quarter, QuarterLabel CHAR(7) (`2014-Q1`), Year, DayOfWeek (1 = Thứ Hai … 7 = Chủ nhật), DayName VARCHAR(10), IsWeekend BIT, WeekStart DATE (Thứ Hai đầu tuần) | Chỉ những ngày có session | 1.096 |
| **Dim_Device** | **DeviceKey** INT, DeviceType VARCHAR(20) UNIQUE | | 2 |
| **Dim_VisitorType** | **VisitorTypeKey** INT, VisitorType VARCHAR(10) UNIQUE | New / Repeat | 2 |
| **Dim_LandingPage** | **LandingPageKey** INT, LandingUrl VARCHAR(100) UNIQUE, PageType VARCHAR(20) | `Homepage` cho /home, `Lander` cho /lander-x | 6 |
| **Dim_Product** | **ProductKey** INT (= product_id), ProductName VARCHAR(100), LaunchDate DATE, PriceUSD DECIMAL(10,2), CogsUSD DECIMAL(10,2) | **Có thêm dòng `0 = No Order`** để snowflake từ Dim_OrderMix không bị NULL | 5 |
| **Dim_OrderMix** | **OrderMixKey** INT (= Primary × 10 + CrossSell), PrimaryProductKey → Dim_Product, CrossSellProductKey INT (0 = không mua kèm), CrossSellProductName VARCHAR(100), ItemCount INT, MixName VARCHAR(150) | `0` = No Order. Ví dụ `14` = Mr. Fuzzy + Mini Bear | 17 |

## 5. Fact_Session (1 dòng = 1 session, 472.871 dòng)

Mọi cột measure dùng kiểu `INT` hoặc `DECIMAL(10,2)`. **Không dùng TINYINT**, vì SSAS kế thừa kiểu dữ liệu nên dễ tràn số khi cộng dồn.

| Cột | Kiểu | Nguồn / cách tính |
|---|---|---|
| **SessionID** | INT PK | Mã session (degenerate dimension) |
| UserID | INT | Dùng cho measure Distinct Count |
| DateKey | INT → Dim_Date | `yyyymmdd` của thời điểm session |
| CampaignKey | INT → Dim_Campaign | Theo ChannelCode |
| DeviceKey | INT → Dim_Device | Theo DeviceType |
| VisitorTypeKey | INT → Dim_VisitorType | New / Repeat |
| LandingPageKey | INT → Dim_LandingPage | Theo trang đầu tiên của session |
| OrderMixKey | INT → Dim_OrderMix | 0 nếu không có đơn, ngược lại primary × 10 + cross-sell |
| SessionCount | INT | Luôn bằng 1 |
| PageviewCount, IsBounce | INT | Số trang đã xem; IsBounce = 1 nếu chỉ xem 1 trang |
| ReachedProducts, ReachedProductPage, ReachedCart, ReachedShipping, ReachedBilling | INT | Cờ phễu (mục 2.2) |
| IsOrder | INT | 1 nếu session có đơn |
| ItemsPurchased | INT | 0 / 1 / 2 |
| Revenue, COGS | DECIMAL(10,2) | Doanh thu, giá vốn của đơn (0 nếu không có đơn) |
| PrimaryRevenue, CrossSellRevenue | DECIMAL(10,2) | Doanh thu món chính / món mua kèm |
| RefundItems, PrimaryRefundItems, CrossSellRefundItems | INT | Số món bị hoàn, tách theo vai trò |
| RefundAmount | DECIMAL(10,2) | Tổng tiền hoàn của đơn |

## 6. Cube FuzzyFactory (SSAS)

### Measures gốc (Sum)

Session Count, Pageview Count, Is Bounce, Reached Products, Reached Product Page, Reached Cart, Reached Shipping, Reached Billing, Is Order, Items Purchased, Revenue, COGS, Primary Revenue, Cross Sell Revenue, Refund Items, Primary Refund Items, Cross Sell Refund Items, Refund Amount.

Thêm 1 measure **Distinct Count**: `Unique Users` (trên cột UserID).

### Calculated measures (quyết định D6: luôn là tổng/tổng)

| Tên | Công thức MDX | Định dạng |
|---|---|---|
| Conversion Rate | `IIF([Session Count]=0, NULL, [Is Order]/[Session Count])` | Percent |
| Bounce Rate | `IIF([Session Count]=0, NULL, [Is Bounce]/[Session Count])` | Percent |
| Pages per Session | `[Pageview Count]/[Session Count]` | #,##0.00 |
| Revenue per Session | `[Revenue]/[Session Count]` | Currency |
| AOV | `IIF([Is Order]=0, NULL, [Revenue]/[Is Order])` | Currency |
| Gross Profit | `[Revenue]-[COGS]` | Currency |
| Gross Margin % | `IIF([Revenue]=0, NULL, ([Revenue]-[COGS])/[Revenue])` | Percent |
| Items per Order | `[Items Purchased]/[Is Order]` | #,##0.00 |
| Cross-sell Rate | `IIF([Is Order]=0, NULL, ([Items Purchased]-[Is Order])/[Is Order])` | Percent |
| Refund Rate | `IIF([Items Purchased]=0, NULL, [Refund Items]/[Items Purchased])` | Percent |
| Primary Refund Rate | `IIF([Is Order]=0, NULL, [Primary Refund Items]/[Is Order])` | Percent |
| Session Share | `[Session Count]/([Session Count], [Channel].[Channel Hierarchy].[All])` | Percent |
| Step: Products Rate | `[Reached Products]/[Session Count]` | Percent |
| Step: Product Page Rate | `[Reached Product Page]/[Reached Products]` | Percent |
| Step: Cart Rate | `[Reached Cart]/[Reached Product Page]` | Percent |
| Step: Shipping Rate | `[Reached Shipping]/[Reached Cart]` | Percent |
| Step: Billing Rate | `[Reached Billing]/[Reached Shipping]` | Percent |
| Step: Order Rate | `[Is Order]/[Reached Billing]` | Percent |

Các tỷ lệ chuyển bước trong phễu dùng `IIF` để chặn chia cho 0, giống các dòng trên.

### Dimension và hierarchy

| Dimension (SSAS) | Bảng | Hierarchy |
|---|---|---|
| Date | Dim_Date | **Calendar**: Year → Quarter → Month → Date |
| Channel | Dim_Campaign + Dim_Source + Dim_ChannelGroup | **Channel Hierarchy**: Channel Group → Source → Campaign |
| Order Mix | Dim_OrderMix + Dim_Product | **Product Mix**: Primary Product → Cross-sell Product |
| Landing Page | Dim_LandingPage | **Landing**: Page Type → Landing Url |
| Device | Dim_Device | (thuộc tính Device Type) |
| Visitor Type | Dim_VisitorType | (thuộc tính Visitor Type) |

Attribute `Source` và `Campaign` dùng **KeyColumns là khóa** (SourceKey, CampaignKey) và NameColumn là tên, vì tên bị lặp ở nhiều nhánh cha.

## 7. Số kiểm tra (chạy `03_checks.sql`, mọi dòng phải PASS)

Xem bảng số đối soát ở `AGENTS.md` mục 4. `03_checks.sql` tự so sánh và in PASS/FAIL cho từng chỉ số.

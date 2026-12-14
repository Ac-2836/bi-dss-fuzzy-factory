# 00_design.md — Đặc tả kho dữ liệu FuzzyFactoryDW (hợp đồng giữa A và B)

> Đây là **hợp đồng** về tên bảng, tên cột, tên measure và hierarchy. Mọi bước sau (SSIS, SSAS, MDX, Excel, Power BI, notebook) đều dùng đúng các tên ở đây.
> Muốn đổi thì ghi đề xuất vào `TIEN_DO.md` mục 3 và chờ cả 2 người đồng ý (xem `AGENTS.md`).
> Script tạo bảng: `01_drop_all.sql`, `02_create_all.sql`. Script kiểm tra: `03_checks.sql`.

## 1. Luồng dữ liệu

```
CSV ──► stg_* (6 bảng, giữ nguyên dữ liệu gốc)
         │
         ├─ stg_website_pageviews ──Aggregate──► stg_session_pv      (1 dòng/session: số trang, landing, cờ phễu)
         └─ stg_website_sessions + stg_session_pv ──► stg_session_clean (1 dòng/session: kênh 3 tầng, thiết bị, landing…)
                                                            │
                              Dim_* ◄───────────────────────┤
                              Fact_Session ◄────────────────┘ (+ stg_orders, stg_order_items, stg_order_item_refunds)
```

## 2. Bảng staging (nạp thẳng từ CSV)

Kiểu dữ liệu khớp với Flat File Connection: id `DT_I4` → `INT`; `created_at` `DT_DBTIMESTAMP` → `DATETIME`; tiền `DT_NUMERIC(10,2)` → `DECIMAL(10,2)`; chữ `DT_STR` → `VARCHAR`. Ở `stg_website_sessions`, giá trị rỗng được **giữ nguyên chuỗi `'NULL'`**, đến `stg_session_clean` mới xử lý.

| Bảng | Cột (PK in đậm) | Số dòng |
|---|---|---|
| stg_website_sessions | **website_session_id**, created_at, user_id, is_repeat_session, utm_source, utm_campaign, utm_content, device_type, http_referer | 472.871 |
| stg_website_pageviews | **website_pageview_id**, created_at, website_session_id, pageview_url | 1.188.124 |
| stg_orders | **order_id**, created_at, website_session_id, user_id, primary_product_id, items_purchased, price_usd, cogs_usd | 32.313 |
| stg_order_items | **order_item_id**, created_at, order_id, product_id, is_primary_item, price_usd, cogs_usd | 40.025 |
| stg_order_item_refunds | **order_item_refund_id**, created_at, order_item_id, order_id, refund_amount_usd | 1.731 |
| stg_products | **product_id**, created_at, product_name | 4 |

## 3. Bảng trung gian

### stg_session_pv: tổng hợp pageview về từng session (Bước 4, Data Flow `AGG PAGEVIEWS`)

| Cột | Kiểu | Cách tính |
|---|---|---|
| **website_session_id** | INT | Group by |
| pageview_count | INT | Đếm số pageview |
| first_pv_id | INT | MIN(website_pageview_id) |
| landing_url | VARCHAR(100) | `pageview_url` của `first_pv_id` (Lookup) |
| is_bounce | INT | 1 nếu `pageview_count = 1` |
| reached_products | INT | MAX(url = `/products`) |
| reached_product_page | INT | MAX(url là 1 trong 4 trang sản phẩm) |
| reached_cart | INT | MAX(url = `/cart`) |
| reached_shipping | INT | MAX(url = `/shipping`) |
| reached_billing | INT | MAX(url = `/billing` hoặc `/billing-2`) |

### stg_session_clean: session đã làm sạch (Bước 4, Data Flow `CLEAN SESSIONS`)

| Cột | Kiểu | Cách tính |
|---|---|---|
| **website_session_id** | INT | |
| created_at | DATETIME | |
| user_id | INT | |
| date_key | INT | `YEAR*10000 + MONTH*100 + DAY` |
| device_type | VARCHAR(20) | `desktop` / `mobile` |
| visitor_type | VARCHAR(10) | `is_repeat_session = 1` → `Repeat`, ngược lại `New` |
| channel_group | VARCHAR(30) | Xem quy tắc ở mục 3.1 |
| source_name | VARCHAR(30) | Xem quy tắc ở mục 3.1 |
| campaign_name | VARCHAR(50) | Xem quy tắc ở mục 3.1 |
| ad_content | VARCHAR(50) | Xem quy tắc ở mục 3.1 |
| channel_code | VARCHAR(120) | `channel_group + "\|" + source_name + "\|" + campaign_name`, **khóa tự nhiên** để Lookup `Dim_Campaign` |
| landing_url, pageview_count, is_bounce, reached_* | | Lấy từ `stg_session_pv` (Lookup theo `website_session_id`) |

#### 3.1. Quy tắc phân kênh (quyết định D5)

| Điều kiện | channel_group | source_name | campaign_name | ad_content |
|---|---|---|---|---|
| `utm_source` ∈ {gsearch, bsearch} | `Paid Search` | utm_source | utm_campaign | utm_content |
| `utm_source` = socialbook | `Paid Social` | `socialbook` | utm_campaign | utm_content |
| `utm_source` = 'NULL' và `http_referer` ≠ 'NULL' | `Organic Search` | tên lấy từ referer (`gsearch`/`bsearch`) | `organic` | `none` |
| `utm_source` = 'NULL' và `http_referer` = 'NULL' | `Direct Type-in` | `direct` | `direct` | `none` |

Kết quả có đúng **9 giá trị `channel_code`**.

## 4. Bảng Dimension

| Bảng | Cột (PK in đậm) | Ghi chú | Số dòng |
|---|---|---|---|
| **Dim_ChannelGroup** | **ChannelGroupKey** INT IDENTITY, ChannelGroupName VARCHAR(30) UNIQUE, IsPaid BIT | | 4 |
| **Dim_Source** | **SourceKey** INT IDENTITY, SourceName VARCHAR(30), ChannelGroupKey → Dim_ChannelGroup | UNIQUE(ChannelGroupKey, SourceName). gsearch trả phí và gsearch organic là 2 dòng | 6 |
| **Dim_Campaign** | **CampaignKey** INT IDENTITY, CampaignName VARCHAR(50), AdContent VARCHAR(50), ChannelCode VARCHAR(120) UNIQUE, SourceKey → Dim_Source | Tầng lá của nhánh kênh | 9 |
| **Dim_Date** | **DateKey** INT (yyyymmdd), FullDate DATE, DayOfMonth, Month, MonthName VARCHAR(10), MonthLabel CHAR(7) (`2014-01`), Quarter, QuarterLabel CHAR(7) (`2014-Q1`), Year, DayOfWeek (1 = Thứ Hai … 7 = Chủ nhật), DayName VARCHAR(10), IsWeekend BIT, WeekStart DATE (Thứ Hai đầu tuần) | Chỉ những ngày có session | 1.096 |
| **Dim_Device** | **DeviceKey** INT IDENTITY, DeviceType VARCHAR(20) UNIQUE | | 2 |
| **Dim_VisitorType** | **VisitorTypeKey** INT IDENTITY, VisitorType VARCHAR(10) UNIQUE | New / Repeat | 2 |
| **Dim_LandingPage** | **LandingPageKey** INT IDENTITY, LandingUrl VARCHAR(100) UNIQUE, PageType VARCHAR(20) | `Homepage` cho /home, `Lander` cho /lander-x | 6 |
| **Dim_Product** | **ProductKey** INT (= product_id), ProductName VARCHAR(100), LaunchDate DATE, PriceUSD DECIMAL(10,2), CogsUSD DECIMAL(10,2) | **Có thêm dòng `0 = No Order`** để snowflake từ Dim_OrderMix không bị NULL | 5 |
| **Dim_OrderMix** | **OrderMixKey** INT (= Primary × 10 + CrossSell), PrimaryProductKey → Dim_Product, CrossSellProductKey INT (0 = không mua kèm), CrossSellProductName VARCHAR(100), ItemCount INT, MixName VARCHAR(150) | `0` = No Order. Ví dụ `14` = Mr. Fuzzy + Mini Bear | 17 |

## 5. Fact_Session (1 dòng = 1 session, 472.871 dòng)

Mọi cột measure dùng kiểu `INT` hoặc `DECIMAL(10,2)`. **Không dùng TINYINT**, vì SSAS kế thừa kiểu dữ liệu nên dễ tràn số khi cộng dồn.

| Cột | Kiểu | Nguồn / cách tính |
|---|---|---|
| **SessionID** | INT PK | website_session_id (degenerate dimension) |
| UserID | INT | Dùng cho measure Distinct Count |
| DateKey | INT → Dim_Date | date_key |
| CampaignKey | INT → Dim_Campaign | Lookup theo channel_code |
| DeviceKey | INT → Dim_Device | Lookup |
| VisitorTypeKey | INT → Dim_VisitorType | Lookup |
| LandingPageKey | INT → Dim_LandingPage | Lookup |
| OrderMixKey | INT → Dim_OrderMix | 0 nếu không có đơn, ngược lại primary × 10 + cross-sell |
| SessionCount | INT | Luôn bằng 1 |
| PageviewCount, IsBounce | INT | Lấy từ stg_session_clean |
| ReachedProducts, ReachedProductPage, ReachedCart, ReachedShipping, ReachedBilling | INT | Lấy từ stg_session_clean |
| IsOrder | INT | 1 nếu session có đơn |
| ItemsPurchased | INT | 0 / 1 / 2 |
| Revenue, COGS | DECIMAL(10,2) | price_usd, cogs_usd của đơn (0 nếu không có đơn) |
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

# CHƯƠNG 2. CHỌN VÀ NẠP DỮ LIỆU VÀO KHO BẰNG SSIS

> Bản nháp của A (Khải Hưng). B ráp vào docx. Hình nằm trong `1_Report/images/`.

## 2.1. Nguyên tắc ETL của nhóm

Nhóm làm theo yêu cầu của giảng viên về ETL:

1. **SSIS xử lý càng ít càng tốt.** Dataset đầu vào đã ở dạng phẳng và sạch, nên package chỉ đọc file, tách thành từng bảng và nạp vào kho. Không có bước biến đổi nào trong package.
2. **Không dùng bảng tạm (staging)** và **không drop/create bảng trong package.** Kho được tạo **một lần** bằng script `3_SSIS/sql/02_create_all.sql` chạy trong SSMS. Package không tạo, không xóa bảng. Khối đầu tiên của package chỉ xóa **dữ liệu** cũ (lệnh `DELETE`) để chạy lại được nhiều lần.
3. **Không dùng Lookup.** Package chỉ dùng các khối có trong bài lab: **Flat File Source, Multicast, Sort, OLE DB Destination**.

Luồng dữ liệu tổng thể:

![Luồng dữ liệu](../images/C2_01_etl_flow.png)

*Hình 2.1. Luồng dữ liệu từ dataset tới kho, cube và báo cáo.*

## 2.2. Bộ dữ liệu

Dữ liệu đầu vào của đồ án là **một file phẳng duy nhất** `FuzzyFactory_Clean.csv`, tổng hợp từ bộ dữ liệu bán hàng trực tuyến Maven Fuzzy Factory (cửa hàng gấu bông, 19/03/2012 → 19/03/2015).

| Đặc điểm | Giá trị |
|---|---|
| Số dòng | 472.871, mỗi dòng là **1 session** (1 lượt truy cập website) |
| Số cột | 59: 26 cột đầu là khóa và số đo của session, 33 cột sau là thuộc tính mô tả |
| Định dạng | CSV, UTF-8, dấu phẩy, có dòng tiêu đề, số thập phân dùng dấu chấm, ngày `yyyy-mm-dd` |
| Ô rỗng | Chỉ có `LaunchDate` ở các session không có đơn hàng (không gắn với sản phẩm nào) |

Nhóm chọn **hạt là session** (bảng `Fact_Session`) để phân tích được cả marketing (kênh, trang đích, thiết bị) lẫn phễu chuyển đổi, thay vì chỉ phân tích doanh số như khi chọn hạt là đơn hàng. 93% session không mua hàng, và chính các session này cho biết khách rời đi ở đâu.

## 2.3. Ý nghĩa các cột

### 2.3.1. Khóa và số đo của session (26 cột đầu)

| Cột | Ý nghĩa |
|---|---|
| SessionID, UserID | Mã session, mã khách |
| DateKey | Ngày của session, dạng `yyyymmdd` |
| CampaignKey, DeviceKey, VisitorTypeKey, LandingPageKey, OrderMixKey | Mã kênh quảng cáo, thiết bị, khách mới/quay lại, trang đích, tổ hợp sản phẩm của đơn |
| SessionCount | Luôn bằng 1, dùng để đếm session |
| PageviewCount | Số trang đã xem trong session |
| IsBounce | 1 nếu session chỉ xem 1 trang rồi thoát |
| ReachedProducts … ReachedBilling | 5 cờ phễu: 1 nếu session đã tới bước đó (mục 2.3.3) |
| IsOrder, ItemsPurchased | 1 nếu session có đơn; số món trong đơn (0, 1 hoặc 2) |
| Revenue, COGS | Doanh thu và giá vốn của đơn, **0 nếu không có đơn** |
| PrimaryRevenue, CrossSellRevenue | Doanh thu tách theo món chính và món mua kèm |
| RefundItems, PrimaryRefundItems, CrossSellRefundItems, RefundAmount | Số món bị hoàn (tổng và theo vai trò), số tiền hoàn |

Session không mua vẫn có đủ dòng, các cột tiền bằng 0 và `OrderMixKey = 0` (No Order). Nhờ vậy tổng không bị NULL và mọi session đều được đếm khi tính tỷ lệ chuyển đổi.

### 2.3.2. Kênh truy cập

Mỗi session thuộc đúng 1 trong 9 campaign, theo phân cấp 3 tầng **nhóm kênh → nguồn → campaign**:

| Nhóm kênh | Nguồn | Campaign | Ý nghĩa |
|---|---|---|---|
| Paid Search | gsearch, bsearch | brand, nonbrand | Quảng cáo trên công cụ tìm kiếm |
| Paid Social | socialbook | pilot, desktop_targeted | Quảng cáo mạng xã hội |
| Organic Search | gsearch, bsearch | organic | Khách tự tìm thấy, không qua quảng cáo |
| Direct Type-in | direct | direct | Khách gõ thẳng địa chỉ website |

Có 4 nhóm kênh, 6 nguồn, 9 campaign. Cột `AdContent` là mẫu quảng cáo (ví dụ `g_ad_1`), 1:1 với campaign nên là thuộc tính của Campaign, không phải một tầng riêng. `gsearch` có ở cả Paid Search lẫn Organic Search nên là 2 nguồn khác nhau.

### 2.3.3. Cờ phễu

| Cột | = 1 nếu session có xem |
|---|---|
| ReachedProducts | `/products` |
| ReachedProductPage | 1 trong 4 trang sản phẩm |
| ReachedCart | `/cart` |
| ReachedShipping | `/shipping` |
| ReachedBilling | `/billing` hoặc `/billing-2` |

### 2.3.4. Order Mix

Mỗi đơn có tối đa 2 món: 1 món chính và tối đa 1 món mua kèm. `OrderMixKey = sản phẩm chính × 10 + sản phẩm mua kèm` (ví dụ `14` = Mr. Fuzzy + Mini Bear, `0` = không có đơn). Các cột `ProductName`, `CrossSellProductName`, `MixName` là tên món chính, tên món mua kèm và tên cả tổ hợp. Nhờ vậy cube phân tích được cả sản phẩm chính lẫn sản phẩm mua kèm mà vẫn giữ 1 bảng fact.

### 2.3.5. Điều kiện để Sort tạo đúng bảng Dim

Trong dataset, mỗi giá trị khóa Dim luôn đi với đúng **1 bộ thuộc tính** (ví dụ `DeviceKey = 2` luôn là `mobile`). Nhóm đã kiểm tra điều này cho cả 9 khóa. Đây là điều kiện để package chỉ cần **Sort bỏ trùng theo khóa** mà vẫn ra đúng bảng Dim: nếu cùng một khóa có 2 bộ thuộc tính khác nhau thì Sort sẽ giữ ngẫu nhiên 1 dòng và sai dữ liệu.

## 2.4. Tạo kho dữ liệu

Kho `FuzzyFactoryDW` gồm 10 bảng, 9 khóa ngoại, tạo **một lần** bằng `3_SSIS/sql/02_create_all.sql` trong SSMS. Khóa chính của Dim không dùng IDENTITY vì khóa đã có sẵn trong dataset. Mọi cột measure dùng `INT` hoặc `DECIMAL(10,2)` (không dùng TINYINT, vì SSAS kế thừa kiểu dữ liệu và dễ tràn số khi cộng dồn).

| Bảng | Khóa chính | Khóa ngoại | Số dòng |
|---|---|---|---|
| Dim_ChannelGroup | ChannelGroupKey | | 4 |
| Dim_Source | SourceKey | ChannelGroupKey | 6 |
| Dim_Campaign | CampaignKey | SourceKey | 9 |
| Dim_Date | DateKey (yyyymmdd) | | 1.096 |
| Dim_Device | DeviceKey | | 2 |
| Dim_VisitorType | VisitorTypeKey | | 2 |
| Dim_LandingPage | LandingPageKey | | 6 |
| Dim_Product | ProductKey | | 5 |
| Dim_OrderMix | OrderMixKey | PrimaryProductKey → Dim_Product | 17 |
| Fact_Session | SessionID | DateKey, CampaignKey, DeviceKey, VisitorTypeKey, LandingPageKey, OrderMixKey | 472.871 |

Sơ đồ quan hệ giữa các bảng được vẽ ở Hình 3.1 (Chương 3).

## 2.5. Package SSIS `Load_FuzzyFactoryDW.dtsx`

Project: `3_SSIS/FuzzyFactory_SSIS/` (mở `FuzzyFactory_SSIS.slnx`), Target Server Version SQL Server 2022.

### 2.5.1. Connection Manager

| Tên | Loại | Cấu hình |
|---|---|---|
| `FF_Clean` | Flat File | File dataset `FuzzyFactory_Clean.csv`. Delimited, dấu phẩy, có dòng tiêu đề. **Locale = English (United States)** để đọc đúng dấu chấm thập phân trên máy để vùng Việt Nam. Kiểu cột: khóa và cờ `DT_I4`, tiền `DT_NUMERIC(10,2)`, ngày `DT_DBDATE`, chữ `DT_STR` |
| `OLEDB_FuzzyFactoryDW` | OLE DB | Microsoft OLE DB Driver for SQL Server, `localhost`, database `FuzzyFactoryDW`, Windows Authentication |

Đường dẫn file của `FF_Clean` là đường dẫn tuyệt đối, khi chạy trên máy khác phải sửa lại.

![Flat File Connection](../images/C2_03_flatfile_connection.png)

*Hình 2.2. Cấu hình Flat File Connection `FF_Clean`: trang General (Locale English (United States), có dòng tiêu đề) và trang Advanced (kiểu dữ liệu từng cột).*

### 2.5.2. Control Flow

Control Flow gồm 1 Execute SQL Task và 4 Data Flow Task, nối bằng ràng buộc Success:

```
CLEAR TABLES → LOAD DIM LEVEL 1 → LOAD DIM LEVEL 2 → LOAD DIM LEVEL 3 → LOAD FACT
```

**CLEAR TABLES** là Execute SQL Task chạy các lệnh `DELETE FROM` trên 10 bảng. Bảng con xóa trước bảng cha (Fact_Session, rồi Dim_Campaign, Dim_Source, Dim_OrderMix, cuối cùng là các Dim còn lại) để không vi phạm khóa ngoại. Khối này chỉ xóa dữ liệu, không xóa hay tạo lại bảng, nên cấu trúc kho vẫn là cấu trúc tạo một lần bằng `02_create_all.sql`. Nhờ khối này, package chạy lại bao nhiêu lần cũng ra cùng một kết quả. Không có khối này thì lần chạy thứ hai sẽ lỗi trùng khóa chính.

Phải tách thành 4 Data Flow vì kho có khóa ngoại: bảng cha phải có dữ liệu trước bảng con. Level 1 gồm các Dim không phụ thuộc bảng nào, Level 2 gồm Dim_Source (cần Dim_ChannelGroup) và Dim_OrderMix (cần Dim_Product), Level 3 là Dim_Campaign (cần Dim_Source), cuối cùng là Fact_Session (cần mọi Dim).

![Control Flow](../images/C2_04_control_flow.png)

*Hình 2.3. Control Flow của package sau khi chạy: cả 5 khối đều xanh.*

### 2.5.3. Data Flow

Cả 4 Data Flow cùng đọc file phẳng qua `FF_Clean`:

| Data Flow | Cấu trúc | Nhánh Sort → bảng đích |
|---|---|---|
| LOAD DIM LEVEL 1 | Flat File Source → **Multicast** → 6 nhánh **Sort** | DateKey → Dim_Date · DeviceKey → Dim_Device · VisitorTypeKey → Dim_VisitorType · LandingPageKey → Dim_LandingPage · ChannelGroupKey → Dim_ChannelGroup · PrimaryProductKey → Dim_Product |
| LOAD DIM LEVEL 2 | Flat File Source → **Multicast** → 2 nhánh **Sort** | SourceKey → Dim_Source · OrderMixKey → Dim_OrderMix |
| LOAD DIM LEVEL 3 | Flat File Source → **Sort** | CampaignKey → Dim_Campaign |
| LOAD FACT | Flat File Source → OLE DB Destination | 26 cột đầu → Fact_Session |

Vai trò từng khối:

- **Flat File Source** đọc 472.871 dòng. Ở nhánh Dim_Product bật *Retain null values* để giữ `LaunchDate` rỗng của dòng No Order.
- **Multicast** nhân luồng dữ liệu thành nhiều nhánh giống hệt nhau, mỗi nhánh đi tới 1 bảng Dim. Nhờ đó file chỉ đọc 1 lần cho cả 6 bảng.
- **Sort** sắp theo khóa của Dim và tick **Remove rows with duplicate sort values**. 472.871 dòng vào, mỗi khóa chỉ còn 1 dòng ra (ví dụ 1.096 ngày, 2 thiết bị). Chỉ để *Pass Through* các cột của bảng đích để Sort dùng ít bộ nhớ. Đây là cách tạo bảng Dim từ file phẳng **không cần bảng tạm và không cần Lookup**.
- **OLE DB Destination** dùng *Table or view – fast load*, tick *Check constraints* để SQL Server kiểm tra khóa ngoại khi nạp. Ở nhánh Dim_Product, cột `PrimaryProductKey` được map vào `ProductKey`.

![Data Flow LOAD DIM LEVEL 1](../images/C2_05_dft_dim_level1.png)

*Hình 2.4. Data Flow LOAD DIM LEVEL 1 khi chạy: 472.871 dòng qua Multicast, mỗi nhánh Sort ra đúng số dòng của Dim (5, 4, 6, 2, 2, 1.096).*

![Sort editor](../images/C2_06_sort_editor.png)

*Hình 2.5. Cấu hình Sort Transformation (khóa sắp xếp, Remove rows with duplicate sort values).*

![Data Flow LEVEL 2, LEVEL 3, FACT](../images/C2_07_dft_level2_3_fact.png)

*Hình 2.6. Data Flow LOAD DIM LEVEL 2, LEVEL 3 và LOAD FACT.*

## 2.6. Chạy package và kiểm tra

Thứ tự dựng kho trên một máy mới:

1. SSMS: tạo database `FuzzyFactoryDW`, chạy `02_create_all.sql` (10 bảng rỗng).
2. Mở project SSIS trong Visual Studio, sửa đường dẫn `FF_Clean` tới file dataset theo máy, bấm **Start**.
3. SSMS: chạy `3_SSIS/sql/03_checks.sql`.

Kết quả chạy: package báo *Package execution completed with success*, khối CLEAR TABLES và cả 4 Data Flow đều xanh. Output ghi `Fact_Session wrote 472871 rows`.

`03_checks.sql` so sánh kho với các số đối soát tính độc lập trên dataset. Kết quả **22/22 PASS**, và không có khóa ngoại nào ở trạng thái untrusted:

| Chỉ số | Giá trị trong kho | Kết quả |
|---|---|---|
| Sessions | 472.871 | PASS |
| Pageviews | 1.188.124 | PASS |
| Bounce sessions | 211.640 | PASS |
| Orders | 32.313 | PASS |
| Items | 40.025 | PASS |
| Revenue | 1.938.509,75 | PASS |
| COGS | 722.370,25 | PASS |
| Refund items / amount | 1.731 / 85.338,69 | PASS |
| Số ngày | 1.096 | PASS |
| ChannelGroup / Source / Campaign | 4 / 6 / 9 | PASS |
| OrderMix / Product | 17 / 5 | PASS |
| Device / VisitorType / LandingPage | 2 / 2 / 6 | PASS |
| Conversion tổng | 6,83% | PASS |

![03_checks](../images/C2_08_checks.png)

*Hình 2.7. Kết quả `03_checks.sql` trong SSMS: 22/22 PASS.*

## 2.7. Nhận xét

- Dataset đã ở dạng phẳng và sạch nên package rất gọn: chỉ đọc file, tách nhánh, bỏ trùng và ghi bảng, không có bước biến đổi nào.
- Đổi lại, Sort phải đọc toàn bộ 472.871 dòng ở mỗi nhánh để tạo những bảng Dim chỉ vài dòng. Với dữ liệu lớn hơn nhiều, nên tách file Dim riêng thay vì dùng một file phẳng.
- Mỗi lần chạy, package xóa dữ liệu cũ rồi nạp lại toàn bộ (full reload). Với 472.871 dòng, một lần chạy mất khoảng 30 giây. Nạp tăng dần (incremental) nằm ngoài phạm vi đồ án.

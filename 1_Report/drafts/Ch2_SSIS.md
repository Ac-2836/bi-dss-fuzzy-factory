# CHƯƠNG 2. CHỌN VÀ NẠP DỮ LIỆU VÀO KHO BẰNG SSIS

> Bản nháp của A (Khải Hưng). B ráp vào docx. Hình nằm trong `1_Report/images/`.

## 2.1. Nguyên tắc ETL của nhóm

Nhóm làm theo yêu cầu của giảng viên về ETL:

1. **SSIS xử lý càng ít càng tốt.** Dữ liệu thực tế rất lớn, nên mỗi bước biến đổi đặt trong package đều tốn tài nguyên khi chạy lại. Mọi bước làm sạch, gom nhóm, phân kênh và gán khóa được làm **trước** bằng Python.
2. **Không dùng bảng tạm (staging)** và **không drop/create bảng trong package.** Kho được tạo **một lần** bằng script `3_SSIS/sql/02_create_all.sql` chạy trong SSMS. Package không tạo, không xóa bảng. Khối đầu tiên của package chỉ xóa **dữ liệu** cũ (lệnh `DELETE`) để chạy lại được nhiều lần.
3. **Không dùng Lookup.** Package chỉ dùng các khối có trong bài lab: **Flat File Source, Multicast, Sort, OLE DB Destination**.

Luồng dữ liệu tổng thể:

![Luồng ETL](../images/C2_01_etl_flow.png)

*Hình 2.1. Luồng dữ liệu từ CSV gốc tới kho.*

## 2.2. Chọn dữ liệu

Bộ dữ liệu Maven Fuzzy Factory có 6 file CSV được dùng (19/03/2012 → 19/03/2015):

| File | Số dòng | Dùng để |
|---|---|---|
| website_sessions.csv | 472.871 | Hạt (grain) của bảng fact: mỗi dòng là 1 session. Lấy kênh (utm_source, utm_campaign, utm_content, http_referer), thiết bị, khách mới/quay lại |
| website_pageviews.csv | 1.188.124 | Số trang xem, trang đích (landing page), cờ phễu mua hàng |
| orders.csv | 32.313 | Đơn hàng gắn với session |
| order_items.csv | 40.025 | Sản phẩm chính và sản phẩm mua kèm của đơn |
| order_item_refunds.csv | 1.731 | Hoàn tiền theo món |
| products.csv | 4 | Thông tin sản phẩm |

Nhóm chọn **hạt là session** (bảng `Fact_Session`) để phân tích được cả marketing (kênh, trang đích, thiết bị) lẫn phễu chuyển đổi, thay vì chỉ phân tích doanh số như khi chọn hạt là đơn hàng.

## 2.3. Chuẩn bị dữ liệu bằng Python

Script `3_SSIS/prep/prepare_dw.py` (pandas) làm 7 bước:

| Bước | Việc | Kết quả |
|---|---|---|
| 1 | Gom 1.188.124 pageview về từng session: đếm số trang, lấy trang đầu làm landing page, gắn 5 cờ phễu, `IsBounce = 1` nếu session chỉ có 1 trang | 1 dòng/session |
| 2 | Phân kênh theo quy tắc ở mục 2.3.1 | 9 tổ hợp kênh |
| 3 | Tạo 9 bảng Dim, **gán sẵn khóa thay thế cố định**, thêm dòng `0 = No Order` cho Dim_Product và Dim_OrderMix | 9 Dim |
| 4 | Gom order_items và refunds về từng đơn: doanh thu món chính/mua kèm, số món hoàn theo vai trò, `OrderMixKey` | 1 dòng/đơn |
| 5 | Ghép session + pageview + đơn hàng (left join), thay khóa tự nhiên bằng khóa thay thế, NULL → 0 | Fact |
| 6 | Tự đối soát 22 chỉ số (bảng 2.4) | 22 PASS |
| 7 | Ghép fact với 9 Dim thành **1 file phẳng**, kiểm tra mỗi khóa Dim chỉ có đúng 1 bộ thuộc tính | 19 PASS, ghi file |

Bước 7 là điều kiện để package SSIS chỉ cần **Sort bỏ trùng theo khóa** mà vẫn ra đúng bảng Dim: nếu cùng một `SourceKey` mà có 2 tên nguồn khác nhau thì Sort sẽ giữ ngẫu nhiên 1 dòng và sai dữ liệu. Script kiểm tra điều này cho cả 9 khóa và dừng lại nếu có lỗi.

Định dạng file ra: UTF-8, dấu phẩy, có dòng tiêu đề, xuống dòng CRLF, số thập phân dùng dấu chấm, ngày `yyyy-mm-dd`. Ô rỗng duy nhất là `LaunchDate` của dòng No Order. 26 cột đầu là cột của `Fact_Session`, sau đó là thuộc tính các Dim.

### 2.3.1. Quy tắc phân kênh (quy tắc nghiệp vụ của nhóm)

| Điều kiện | Channel Group | Source | Campaign |
|---|---|---|---|
| `utm_source` ∈ {gsearch, bsearch} | Paid Search | utm_source | utm_campaign |
| `utm_source` = socialbook | Paid Social | socialbook | utm_campaign |
| `utm_source` rỗng, có `http_referer` | Organic Search | lấy từ referer (gsearch/bsearch) | organic |
| `utm_source` rỗng, `http_referer` rỗng | Direct Type-in | direct | direct |

Kết quả có 4 nhóm kênh, 6 nguồn, 9 campaign. `utm_content` là 1:1 với campaign nên được giữ làm thuộc tính `AdContent` của Campaign, không tạo thêm tầng.

### 2.3.2. Cờ phễu

| Cột | = 1 nếu session có xem |
|---|---|
| ReachedProducts | `/products` |
| ReachedProductPage | 1 trong 4 trang sản phẩm |
| ReachedCart | `/cart` |
| ReachedShipping | `/shipping` |
| ReachedBilling | `/billing` hoặc `/billing-2` |

### 2.3.3. Order Mix

Mỗi đơn có tối đa 2 món: 1 món chính và tối đa 1 món mua kèm. `OrderMixKey = sản phẩm chính × 10 + sản phẩm mua kèm` (ví dụ `14` = Mr. Fuzzy + Mini Bear, `0` = không có đơn). Nhờ vậy cube phân tích được cả sản phẩm chính lẫn sản phẩm mua kèm mà vẫn giữ 1 bảng fact.

## 2.4. Tạo kho dữ liệu

Kho `FuzzyFactoryDW` gồm 10 bảng, 9 khóa ngoại, tạo **một lần** bằng `3_SSIS/sql/02_create_all.sql` trong SSMS. Khóa chính của Dim không dùng IDENTITY vì khóa đã được Python gán sẵn. Mọi cột measure dùng `INT` hoặc `DECIMAL(10,2)` (không dùng TINYINT, vì SSAS kế thừa kiểu dữ liệu và dễ tràn số khi cộng dồn).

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
| `FF_Clean` | Flat File | File `3_SSIS/prep/output/FuzzyFactory_Clean.csv`. Delimited, dấu phẩy, có dòng tiêu đề. **Locale = English (United States)** để đọc đúng dấu chấm thập phân trên máy để vùng Việt Nam. Kiểu cột: khóa và cờ `DT_I4`, tiền `DT_NUMERIC(10,2)`, ngày `DT_DBDATE`, chữ `DT_STR` |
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
2. `python 3_SSIS/prep/prepare_dw.py` (ghi `FuzzyFactory_Clean.csv`, in 22 + 19 PASS).
3. Mở project SSIS trong Visual Studio, sửa đường dẫn `FF_Clean` theo máy, bấm **Start**.
4. SSMS: chạy `3_SSIS/sql/03_checks.sql`.

Kết quả chạy: package báo *Package execution completed with success*, khối CLEAR TABLES và cả 4 Data Flow đều xanh. Output ghi `Fact_Session wrote 472871 rows`.

`03_checks.sql` so sánh kho với các số tính độc lập từ CSV gốc. Kết quả **22/22 PASS**, và không có khóa ngoại nào ở trạng thái untrusted:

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

- Đẩy toàn bộ phần biến đổi sang Python giúp package rất gọn: chỉ còn đọc file, tách nhánh, bỏ trùng và ghi bảng. Logic nghiệp vụ (phân kênh, phễu, Order Mix) nằm ở một chỗ, có kiểm tra tự động.
- Đổi lại, Sort phải đọc toàn bộ 472.871 dòng ở mỗi nhánh để tạo những bảng Dim chỉ vài dòng. Với dữ liệu lớn hơn nhiều, nên tách file Dim riêng thay vì dùng một file phẳng.
- Mỗi lần chạy, package xóa dữ liệu cũ rồi nạp lại toàn bộ (full reload). Với 472.871 dòng, một lần chạy mất khoảng 30 giây. Nạp tăng dần (incremental) nằm ngoài phạm vi đồ án.

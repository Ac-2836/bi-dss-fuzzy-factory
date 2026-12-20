# Hướng dẫn Power BI cho 10 câu (B10)

**Kết quả cần có:** file `4_SSAS/PowerBI/FuzzyFactory.pbix` gồm 4 trang. Mỗi câu chụp 1 hình cắt sát visual, lưu vào `1_Report/images/C4_Qxx_b_powerbi.png`. Mỗi trang chụp thêm 1 hình toàn trang `C4_PBI_trang1.png` … `C4_PBI_trang4.png` để dùng trong video và phụ lục.
**Trước khi làm:** cube đã được deploy trên máy bạn. Mọi số phải khớp `4_SSAS/mdx/expected/`.

## 1. Kết nối

1. Mở Power BI Desktop → **Get data → Analysis Services**.
2. Server: `localhost`, Database: `FuzzyFactory_SSAS`. Chọn **Connect live** → OK → chọn cube `FuzzyFactory`.
3. Ở khung Data bên phải sẽ thấy các nhóm measure và các dimension (Date, Channel, Device, Landing Page, Order Mix, Visitor Type).

**Lưu ý với kết nối Live:** không tạo được measure DAX mới, mọi tỷ lệ đều lấy sẵn từ cube (Conversion Rate, Bounce Rate…). Đây là điều tốt: số trên Power BI chắc chắn giống MDX và Excel.

## 2. Ba slicer dùng chung

Ở trang 1, thêm 3 slicer: `Date › Year`, `Device › Device Type`, `Channel › Channel Group`. Sau đó vào **View → Sync slicers** và tick cả 4 trang để slicer đồng bộ giữa các trang.
**Khi chụp hình từng câu, để slicer ở All**, trừ những chỗ bảng dưới ghi bộ lọc riêng.

Bộ lọc riêng của từng visual: chọn visual → khung **Filters → Filters on this visual** → kéo field vào → tick giá trị.

**Lọc campaign gsearch nonbrand (Q3, Q4):** đặt cùng lúc 3 bộ lọc `Channel Group` = Paid Search, `Source` = gsearch, `Campaign` = nonbrand. Phải đủ cả 3 vì tên `gsearch` có ở cả Paid Search lẫn Organic Search, còn `nonbrand` có ở cả gsearch lẫn bsearch. Nếu danh sách hiện 2 dòng `nonbrand` thì tick cả hai, vì 2 bộ lọc kia đã giới hạn lại đúng 1 campaign. Kiểm tra: Session Count của visual khi bỏ Device phải là 282.706.

## 3. Bố trí 4 trang

### Trang 1: Tổng quan tăng trưởng

| Câu | Visual | Cách đặt | Đối chiếu |
|---|---|---|---|
| Q1 | 4 **Card** | Session Count · Is Order · Revenue · Conversion Rate | 472.871 · 32.313 · 1.938.509,75 · 6,83% |
| Q1 | **Line and clustered column chart** | X-axis: `Date › Calendar` (bấm mũi tên đôi để drill Year → Quarter → Month). Column y-axis: Revenue. Line y-axis: Conversion Rate | Doanh thu 2014 = 1.075.612,19. Đỉnh tháng 12/2014 |

### Trang 2: Hiệu quả marketing

| Câu | Visual | Cách đặt | Đối chiếu |
|---|---|---|---|
| Q2 | **Matrix** | Rows: `Channel › Channel Hierarchy` (bấm + để mở tới Campaign). Values: Session Count, Conversion Rate, Revenue per Session, Bounce Rate. Conditional formatting: Background color cho Conversion Rate | bsearch brand 8,86%, socialbook pilot 1,08% |
| Q3 | **Clustered column chart** | X-axis: `Date › Quarter`. Legend: Device Type. Y-axis: Conversion Rate. Filter on this visual: gsearch nonbrand (xem mục 2) | 2015-Q1: desktop 10,68%, mobile 3,74% |
| Q8 | **100% stacked bar chart** | Y-axis: Visitor Type. Legend: Channel Group. X-axis: Session Count. Thêm 1 **Clustered bar** nhỏ: Visitor Type × Conversion Rate | Repeat: Organic + Direct ≈ 66,6%; New ≈ 7,9% |
| Q9 | **100% stacked area chart** | X-axis: `Date › Quarter`. Legend: Channel Group. Y-axis: Session Count | Paid Search 99,1% (2012-Q1) → 76,8% (2015-Q1) |

### Trang 3: Hành vi trên website

| Câu | Visual | Cách đặt | Đối chiếu |
|---|---|---|---|
| Q4 | **Matrix** | Rows: `Date › Quarter`. Columns: `Landing Url`. Values: Conversion Rate (conditional formatting dạng màu nền). Filter on this visual: gsearch nonbrand (xem mục 2), Device Type = desktop | 2014-Q3: lander-5 10,34%, lander-2 8,27% |
| Q5 | **Funnel** (2 cái, đặt cạnh nhau) | Không đặt Category. Values lần lượt: Session Count, Reached Products, Reached Product Page, Reached Cart, Reached Shipping, Reached Billing, Is Order. Visual trái lọc Device Type = desktop, visual phải lọc mobile | Mobile: 145.844 → 68.906 → 47.000 → 19.798 → 11.792 → 8.336 → 4.508 |

### Trang 4: Sản phẩm và chất lượng

| Câu | Visual | Cách đặt | Đối chiếu |
|---|---|---|---|
| Q6 | **Line and clustered column chart** | X-axis: `Order Mix › Primary Product`. Column: Revenue, Gross Profit. Line: Gross Margin %. Filter on this visual: bỏ `No Order` | Mr. Fuzzy 1.419.767,82 USD, biên 62,0% |
| Q7 | **Line chart** | X-axis: `Date › Quarter`. Legend: Primary Product (bỏ No Order). Y-axis: Primary Refund Rate. Khung Analytics (kính lúp) → **Constant line** = 0,08, đặt tên "Ngưỡng 8%" | Mr. Fuzzy 2014-Q3 = 10,61% |
| Q10 | **Matrix** + **Line and clustered column** | Matrix: Rows Primary Product, Columns Cross Sell Product, Values Is Order (bỏ No Order). Combo: X-axis Quarter, Column AOV, Line Cross-sell Rate | Mr. Fuzzy + Mini Bear = 3.126 đơn. AOV 2014-Q3 = 64,49 |

## 4. Hoàn thiện

- Mỗi visual đặt tiêu đề bắt đầu bằng mã câu, ví dụ `Q3. Conversion gsearch nonbrand theo thiết bị`.
- Chọn 1 theme cho cả file: **View → Themes**.
- Lưu: `4_SSAS/PowerBI/FuzzyFactory.pbix`. Commit: `git add 4_SSAS/PowerBI 1_Report/images` → `git commit -m "[B] B10: Power BI 4 trang"` → `git push`.
- File .pbix là kết nối Live, máy không có cube sẽ không mở được dữ liệu. Vì vậy hình chụp và video là bằng chứng chính.

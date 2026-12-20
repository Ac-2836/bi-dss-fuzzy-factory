# Hướng dẫn Pivot Excel cho 10 câu (B9b)

**Kết quả cần có:** file `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx`, gồm 10 sheet `Q01`…`Q10`. Mỗi sheet chụp 1 hình và lưu vào `1_Report/images/C4_Qxx_d_excel.png`.
**Trước khi làm:** cube `FuzzyFactory` đã được deploy và process trên máy bạn (mốc S2). Số liệu để đối chiếu nằm trong `4_SSAS/mdx/expected/` (xem `README.md` ở thư mục đó).

## 1. Kết nối 1 lần

1. Mở Excel, chọn Blank workbook.
2. **Data → Get Data → From Database → From Analysis Services.**
3. Server name: `localhost`. Log on credentials: **Use Windows Authentication**. Bấm Next.
4. Chọn database `FuzzyFactory_SSAS`, cube `FuzzyFactory`. Bấm Next, rồi Finish.
5. Chọn **PivotTable Report**, đặt ở **New worksheet**, bấm OK. Đổi tên sheet thành `Q01`.
6. Với các câu sau: **Data → Existing Connections** → chọn kết nối `localhost FuzzyFactory_SSAS FuzzyFactory` → PivotTable Report → New worksheet. Mọi sheet dùng chung 1 kết nối.

**Mẹo chung:**
- Trong PivotTable Fields, measure nằm ở nhóm **Fact Session** (Σ), còn các tỷ lệ (Conversion Rate…) nằm trong nhóm **Values**. Dimension nằm ở phía dưới.
- Kéo **hierarchy** (biểu tượng nhiều tầng, ví dụ `Calendar`, `Channel Hierarchy`) để drill được bằng dấu +.
- Định dạng số: chuột phải vào cột → Value Field Settings → Number Format. Thường thì cube đã định dạng sẵn % và $.
- Bỏ dòng `No Order`: bấm mũi tên lọc ở Row Labels rồi bỏ tick `No Order`.
- Chụp hình: `Win + Shift + S`, cắt sát vùng pivot, dán vào Paint rồi lưu đúng tên file.

## 2. Bố trí từng câu

| Sheet | Filters | Rows | Columns | Values | Đối chiếu (expected) |
|---|---|---|---|---|---|
| Q01 | — | `Date › Calendar` (mở Year → Quarter) | — | Session Count, Is Order, Conversion Rate, Revenue | `Q01_year`: 2014 Revenue 1.075.612,19, Conversion 2015 = 8,44% |
| Q02 | — | `Channel › Channel Hierarchy` (mở hết tới Campaign) | — | Session Count, Conversion Rate, Revenue per Session, Bounce Rate | `Q02_campaign`: bsearch brand 8,86%, socialbook pilot 1,08% |
| Q03 | `Channel Hierarchy` = Paid Search › gsearch › nonbrand | `Date › Calendar` › Quarter | `Device › Device Type` | Conversion Rate | 2015-Q1 desktop 10,68%, mobile 3,74% |
| Q04 | `Channel Hierarchy` = gsearch nonbrand; `Device Type` = desktop | `Date › Calendar` › Quarter | `Landing Page › Landing Url` | Conversion Rate (thêm Bounce Rate nếu đủ chỗ) | 2014-Q3: lander-5 10,34%, lander-2 8,27% |
| Q05 | — | `Device Type` | — | Reached Products, Reached Product Page, Reached Cart, Reached Shipping, Reached Billing, Is Order, cùng 6 measure `Step: … Rate` | Mobile Step: Cart Rate = 42,1% |
| Q06 | `Year` (để All, chụp thêm 1 năm nếu muốn) | `Order Mix › Primary Product` (bỏ No Order) | — | Is Order, Revenue, Gross Profit, Gross Margin % | Mr. Fuzzy margin 62,0%, Sugar Panda 67,7% |
| Q07 | — | `Date › Calendar` › Quarter | `Order Mix › Primary Product` (bỏ No Order) | Primary Refund Rate | Mr. Fuzzy 2014-Q3 = 10,61% |
| Q08 | — | `Visitor Type` | `Channel › Channel Group` | Session Count, đặt **Show Values As → % of Row Total**; thêm 1 pivot nhỏ: Rows `Visitor Type`, Values Conversion Rate | Repeat: Organic 34,5% + Direct 32,1%; Conversion Repeat 7,83%, New 6,64% |
| Q09 | — | `Date › Calendar` › Quarter | `Channel › Channel Group` | Session Count, **Show Values As → % of Row Total** | Paid Search 99,1% (2012-Q1) → 76,8% (2015-Q1) |
| Q10 | — | `Order Mix › Primary Product` (bỏ No Order) | `Order Mix › Cross Sell Product` | Is Order. Thêm 1 pivot bên dưới: Rows `Calendar` › Quarter, Values Cross-sell Rate, AOV | Mr. Fuzzy + Mini Bear = 3.126 đơn; AOV 2014-Q3 = 64,49 |

**Cách đặt bộ lọc theo campaign (Q03, Q04):** kéo `Channel Hierarchy` vào Filters → bấm mũi tên → tick **Select Multiple Items** → bỏ All → mở Paid Search → gsearch → tick `nonbrand`.

**Q08, Q09 dùng "% of Row Total":** trong vùng Values, bấm mũi tên ở Session Count → Value Field Settings → tab **Show Values As** → `% of Row Total`. Như vậy mỗi dòng cộng lại bằng 100%, đúng với ý nghĩa tỷ trọng.

## 3. Kiểm tra trước khi nộp

- Mỗi sheet ra **đúng số** ở cột "Đối chiếu". Nếu lệch thì kiểm tra bộ lọc trước tiên.
- Lưu file: **File → Save As** → `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx`.
- Commit: `git add 4_SSAS/Excel 1_Report/images` → `git commit -m "[B] B9b: Pivot Excel 10 câu"` → `git push`.
